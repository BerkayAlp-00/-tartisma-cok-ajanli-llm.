#!/usr/bin/env python3
"""K2 Veri hazirlama — GSM8K (openai/gsm8k, config 'main').

Yeniden kosulabilir ve deterministiktir: ayni revision + ayni seed -> ayni dosyalar (sha256 ayni).

Kullanim (WS kokunden):
    export HF_HOME=$PWD/data/hf_cache
    env/.venv/bin/python -I scripts/veri_hazirla.py --data-dir data

Uretilenler (data-dir altinda):
    raw/train.jsonl, raw/test.jsonl              ham {question, answer}, orijinal sira (test 0444)
    splits/val300.jsonl                          train'den seed'li 300 (permutasyon sirasi)
    splits/smoke20.jsonl                         val300'un ilk 20'si (test'ten DEGIL)
    splits/train_rest.jsonl                      val disi train (7173), orijinal sira
    splits/test1319.jsonl                        KILITLI test (yalniz K5), salt-okunur (0444)
    splits/val300_seed20261012.json              split indeksleri + yontem (V3)
    data_manifest.json                           tum sayilar

Ollama'ya istek atmaz. Test dosyasi yalniz sizinti/dagilim istatistigi icin okunur.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np

REPO = "openai/gsm8k"
CONFIG = "main"
REVISION = "740312add88f781978c0658806c59bc2815b9866"  # HF commit sha (2026-10-12 cozuldu)
EXPECTED = {"train": 7473, "test": 1319}
PARQUET = {"train": "main/train-00000-of-00001.parquet", "test": "main/test-00000-of-00001.parquet"}
SEED = 20261012
N_VAL = 300
N_SMOKE = 20
NGRAM = 8
JACCARD_THR = 0.8


# ---------------------------------------------------------------- yardimcilar
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_jsonl(path: str, rows: list[dict], readonly: bool = False) -> None:
    """Atomik yazim; salt-okunur hedefin uzerine de yazabilir (os.replace)."""
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".jsonl")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=False) + "\n")
    os.chmod(tmp, 0o444 if readonly else 0o644)
    os.replace(tmp, path)


def write_text(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


GOLD_RE = re.compile(r"####\s*(.+?)\s*$")


def parse_gold(answer: str):
    """'####' sonrasi sayi. Normalizasyon: virgul, $, %, bosluk, sondaki nokta silinir."""
    lines = answer.strip().split("\n")
    m = GOLD_RE.search(lines[-1])
    if not m or answer.count("####") != 1:
        return None, None
    raw = m.group(1)
    s = raw.replace(",", "").replace("$", "").replace("%", "").replace(" ", "").rstrip(".")
    try:
        if re.fullmatch(r"-?\d+", s):
            return int(s), raw
        v = float(s)
        return (int(v) if v.is_integer() else v), raw
    except ValueError:
        return None, raw


def n_steps_of(answer: str) -> int:
    """Altin cozumde '####' satirindan onceki bos olmayan satir sayisi."""
    lines = [ln for ln in answer.strip().split("\n") if ln.strip()]
    return sum(1 for ln in lines if not ln.lstrip().startswith("####"))


def norm_text(q: str) -> str:
    return re.sub(r"\s+", " ", q.lower()).strip()


def word_tokens(q: str) -> list[str]:
    return re.findall(r"\w+", norm_text(q))


def ngram_set(tokens: list[str], n: int) -> set:
    if len(tokens) < n:
        return {tuple(tokens)}
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def describe(vals: list[float]) -> dict:
    return {
        "n": len(vals),
        "ort": round(statistics.fmean(vals), 3),
        "medyan": statistics.median(vals),
        "std": round(statistics.pstdev(vals), 3),
        "min": min(vals),
        "maks": max(vals),
    }


# ---------------------------------------------------------------- ana akis
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True, help="WS/data dizini")
    ap.add_argument("--revision", default=REVISION)
    ap.add_argument("--offline", action="store_true", help="HF API cagrisi yapma (yalniz onbellek)")
    ap.add_argument("--test-kilitli", action="store_true",
                    help="test icerigi analiz edilmez: yalniz sayi, dosya hash'i ve normalize-hash cakismasi "
                         "(dagilim, yakin-kopya ve ornek metinleri atlanir; uretilen dosyalar AYNI)")
    args = ap.parse_args()

    data_dir = os.path.abspath(args.data_dir)
    if not os.environ.get("HF_HOME"):
        print("HATA: HF_HOME ayarli degil (data/hf_cache olmali)", file=sys.stderr)
        return 2

    from huggingface_hub import HfApi, hf_hub_download
    import datasets

    man: dict = {"kaynak": {"repo": REPO, "config": CONFIG, "revision": args.revision,
                            "datasets_surum": datasets.__version__,
                            "hf_home": os.environ["HF_HOME"]}}

    # --- V2: resmi LFS sha256 <-> indirilen parquet sha256
    official = {}
    if not args.offline:
        info = HfApi().dataset_info(REPO, revision=args.revision, files_metadata=True)
        man["kaynak"]["hf_sha_dogrulama"] = info.sha
        man["kaynak"]["hf_last_modified"] = str(info.last_modified)
        man["kaynak"]["kart_lisans"] = (info.card_data or {}).get("license")
        for s in info.siblings:
            if s.lfs:
                official[s.rfilename] = {"sha256": s.lfs.sha256, "boyut": s.size}
    parquet_chk = {}
    for split, rf in PARQUET.items():
        p = hf_hub_download(REPO, rf, repo_type="dataset", revision=args.revision)
        meas = sha256_file(p)
        off = official.get(rf, {})
        parquet_chk[split] = {"dosya": rf, "boyut_bayt": os.path.getsize(p), "sha256_olculen": meas,
                              "sha256_resmi_lfs": off.get("sha256"),
                              "eslesme": (meas == off.get("sha256")) if off else None}
    man["parquet_butunluk"] = parquet_chk

    # --- V1: programatik yukleme (ayni revision)
    ds = datasets.load_dataset(REPO, CONFIG, revision=args.revision)
    raw = {sp: [{"question": r["question"], "answer": r["answer"]} for r in ds[sp]] for sp in ("train", "test")}
    for sp, n in EXPECTED.items():
        assert len(raw[sp]) == n, f"{sp}: {len(raw[sp])} != {n}"
    man["resmi_split"] = {sp: len(raw[sp]) for sp in raw}
    man["ek_bolumler"] = sorted(k for k in ds.keys() if k not in raw)

    write_jsonl(os.path.join(data_dir, "raw", "train.jsonl"), raw["train"])
    write_jsonl(os.path.join(data_dir, "raw", "test.jsonl"), raw["test"], readonly=True)

    # --- altin cevap + id + sha1 + n_steps
    proc = {}
    parse_fail = {}
    gold_raw_forms = Counter()
    for sp in ("train", "test"):
        rows, fails = [], []
        for i, r in enumerate(raw[sp]):
            g, gr = parse_gold(r["answer"])
            if g is None:
                fails.append(f"{sp}-{i}")
            elif gr is not None and not re.fullmatch(r"-?\d+", gr) and (sp == "train" or not args.test_kilitli):
                gold_raw_forms[gr] += 1
            rows.append({
                "id": f"{sp}-{i}",
                "orig_split": sp,
                "orig_idx": i,
                "question": r["question"],
                "answer": r["answer"],
                "gold": g,
                "n_steps": n_steps_of(r["answer"]),
                "question_sha1": hashlib.sha1(r["question"].encode("utf-8")).hexdigest(),
            })
        proc[sp] = rows
        parse_fail[sp] = fails
    man["altin_cevap"] = {
        "ayrisamayan": {sp: len(v) for sp, v in parse_fail.items()},
        "ayrisamayan_id": parse_fail,
        "normalize_edilen_ham_bicim_kapsami": "train" if args.test_kilitli else "train+test",
        "normalize_edilen_ham_bicim_sayisi": sum(gold_raw_forms.values()),
        "normalize_edilen_ham_bicimler": dict(sorted(gold_raw_forms.items())),
    }

    # --- V3/V4: seed'li val300
    rng = np.random.default_rng(SEED)
    perm = rng.permutation(EXPECTED["train"])
    val_idx = [int(x) for x in perm[:N_VAL]]
    val_set = set(val_idx)
    val = [proc["train"][i] for i in val_idx]                  # permutasyon sirasi
    train_rest = [r for r in proc["train"] if r["orig_idx"] not in val_set]  # orijinal sira
    smoke = val[:N_SMOKE]
    test = proc["test"]
    sdir = os.path.join(data_dir, "splits")
    write_jsonl(os.path.join(sdir, "val300.jsonl"), val)
    write_jsonl(os.path.join(sdir, "smoke20.jsonl"), smoke)
    write_jsonl(os.path.join(sdir, "train_rest.jsonl"), train_rest)
    write_jsonl(os.path.join(sdir, "test1319.jsonl"), test, readonly=True)
    split_meta = {
        "yontem": "numpy.random.default_rng(seed).permutation(7473)[:300]; val sirasi permutasyon "
                  "sirasidir; smoke20 = val300[:20]; train_rest = kalan 7173, orijinal sira",
        "seed": SEED, "numpy_surum": np.__version__, "oran_val/train": round(N_VAL / EXPECTED["train"], 6),
        "val300_orig_idx": val_idx, "smoke20_orig_idx": val_idx[:N_SMOKE],
    }
    meta_path = os.path.join(sdir, f"val300_seed{SEED}.json")
    write_text(meta_path, json.dumps(split_meta, ensure_ascii=False, indent=1) + "\n")
    man["split"] = {"seed": SEED, "yontem": split_meta["yontem"],
                    "sayilar": {"train_rest": len(train_rest), "val300": len(val),
                                "smoke20": len(smoke), "test1319": len(test)},
                    "smoke20_val_alt_kumesi": all(r["orig_idx"] in val_set for r in smoke)}

    # --- V5-hash: normalize soru metni sha256 cakismasi (her iki kipte; test icin yalniz hash)
    def nhash(q: str) -> str:
        return hashlib.sha256(norm_text(q).encode("utf-8")).hexdigest()

    H = {"train": [nhash(r["question"]) for r in proc["train"]],
         "train_rest": [nhash(r["question"]) for r in train_rest],
         "val300": [nhash(r["question"]) for r in val],
         "smoke20": [nhash(r["question"]) for r in smoke],
         "test1319": [nhash(r["question"]) for r in test]}
    S = {k: set(v) for k, v in H.items()}

    def kesisim(a, b):
        # a kumesindeki orneklerden normalize hash'i b'de bulunanlarin sayisi + farkli hash sayisi
        return {"ornek_" + a: sum(1 for h in H[a] if h in S[b]), "farkli_hash": len(S[a] & S[b])}

    man["sizinti_hash"] = {
        "yontem": "sha256(re.sub(r'\\s+',' ', soru.lower()).strip()); yalniz 'question' alani",
        "train_rest_val300": kesisim("train_rest", "val300"),
        "train_test": kesisim("test1319", "train"),
        "train_rest_test": kesisim("test1319", "train_rest"),
        "val300_test": kesisim("val300", "test1319"),
        "smoke20_test": kesisim("smoke20", "test1319"),
        "smoke20_val300_disinda": sum(1 for h in H["smoke20"] if h not in S["val300"]),
        "split_ici_kopya": {k: len(v) - len(S[k]) for k, v in H.items()},
        "orig_idx_ayrikligi_train_rest_val300": len({r["orig_idx"] for r in train_rest} & val_set),
        "orig_idx_birlesim_train": len({r["orig_idx"] for r in train_rest} | val_set),
    }
    man["test_kilitli_kip"] = bool(args.test_kilitli)

    if args.test_kilitli:
        def dist_k(rows):
            ql = [len(r["question"].split()) for r in rows]
            ns = [r["n_steps"] for r in rows]
            gold = [r["gold"] for r in rows if r["gold"] is not None]
            hist = Counter(ns)
            return {"soru_uzunlugu_kelime": describe(ql), "n_steps": describe(ns),
                    "n_steps_hist": {str(k): hist[k] for k in sorted(hist)},
                    "gold_negatif_n": sum(g < 0 for g in gold),
                    "gold_ondalik_n": sum(isinstance(g, float) for g in gold),
                    "gold_ge1000_n": sum(abs(g) >= 1000 for g in gold),
                    "gold_medyan": statistics.median(gold), "gold_maks": max(gold)}
        man["dagilim"] = {"val300": dist_k(val), "train_rest": dist_k(train_rest),
                          "train_tumu": dist_k(proc["train"]), "smoke20": dist_k(smoke),
                          "test1319": "KILITLI - analiz edilmedi (yalniz satir sayisi ve sha256)"}
    else:
        # --- V5: sizinti denetimi
        tr_norm = defaultdict(list)
        for r in proc["train"]:
            tr_norm[norm_text(r["question"])].append(r["id"])
        te_norm = defaultdict(list)
        for r in test:
            te_norm[norm_text(r["question"])].append(r["id"])
        exact_pairs = [(tid, trid) for q, tids in te_norm.items() if q in tr_norm
                       for tid in tids for trid in tr_norm[q]]
        exact_test_items = sorted({p[0] for p in exact_pairs})
        sha_tr = {r["question_sha1"] for r in proc["train"]}
        sha_overlap = sum(1 for r in test if r["question_sha1"] in sha_tr)
        dup_within = {sp: sum(len(v) - 1 for v in d.values() if len(v) > 1)
                      for sp, d in (("train", tr_norm), ("test", te_norm))}

        # 8-gram Jaccard: ters indeks ile tum train-test ciftleri (ortak gram >=1 olanlar)
        tr_grams = [ngram_set(word_tokens(r["question"]), NGRAM) for r in proc["train"]]
        inv = defaultdict(list)
        for j, gs in enumerate(tr_grams):
            for g in gs:
                inv[g].append(j)
        near_pairs, max_j_per_test, closest = [], [], []
        thr_counts = {0.3: 0, 0.5: 0, 0.8: 0}
        for i, r in enumerate(test):
            gs = ngram_set(word_tokens(r["question"]), NGRAM)
            shared = Counter()
            for g in gs:
                for j in inv.get(g, ()):
                    shared[j] += 1
            best, best_j = 0.0, None
            for j, c in shared.items():
                jac = c / (len(gs) + len(tr_grams[j]) - c)
                if jac > best or (jac == best and best_j is not None and j < best_j):
                    best, best_j = jac, j
                if jac >= JACCARD_THR:
                    near_pairs.append((round(jac, 4), r["id"], proc["train"][j]["id"]))
            max_j_per_test.append(best)
            if best_j is not None:
                closest.append((round(best, 4), r["id"], proc["train"][best_j]["id"]))  # en yakin train
            for t in thr_counts:
                if best >= t:
                    thr_counts[t] += 1
        near_pairs.sort(key=lambda x: (-x[0], x[1], x[2]))
        by_id_tr = {r["id"]: r for r in proc["train"]}
        by_id_te = {r["id"]: r for r in test}
        examples = [{"jaccard": jv, "test_id": a, "train_id": b,
                     "test_q": by_id_te[a]["question"], "train_q": by_id_tr[b]["question"],
                     "test_gold": by_id_te[a]["gold"], "train_gold": by_id_tr[b]["gold"]}
                    for jv, a, b in near_pairs[:5]]
        closest.sort(key=lambda x: (-x[0], x[1], x[2]))
        closest5 = [{"jaccard": jv, "test_id": a, "train_id": b,
                     "test_q": by_id_te[a]["question"], "train_q": by_id_tr[b]["question"],
                     "test_gold": by_id_te[a]["gold"], "train_gold": by_id_tr[b]["gold"],
                     "train_val300_icinde": by_id_tr[b]["orig_idx"] in val_set}
                    for jv, a, b in closest[:5]]

        # tamamlayici: kelime-kumesi (unigram) Jaccard, tum 1319x7473 cift (seyrek matris)
        from scipy import sparse
        vocab = {}

        def bow(rows):
            ri, ci = [], []
            for k, rr in enumerate(rows):
                for w in set(word_tokens(rr["question"])):
                    ri.append(k); ci.append(vocab.setdefault(w, len(vocab)))
            return ri, ci
        tri, trc = bow(proc["train"]); tei, tec = bow(test)
        A = sparse.csr_matrix((np.ones(len(tri), dtype=np.int32), (tri, trc)), shape=(len(proc["train"]), len(vocab)))
        B = sparse.csr_matrix((np.ones(len(tei), dtype=np.int32), (tei, tec)), shape=(len(test), len(vocab)))
        inter = (B @ A.T).toarray().astype(np.float64)
        sa = np.asarray(A.sum(1)).ravel(); sb = np.asarray(B.sum(1)).ravel()
        jw = inter / (sb[:, None] + sa[None, :] - inter)
        bow_best = jw.max(1)
        bow_thr = {str(t): int((bow_best >= t).sum()) for t in (0.5, 0.6, 0.7, 0.8, 0.9)}
        bi, bj = np.nonzero(jw >= JACCARD_THR)
        bow_pairs = sorted(((round(float(jw[a, b]), 4), test[a]["id"], proc["train"][b]["id"]) for a, b in zip(bi, bj)),
                           key=lambda x: (-x[0], x[1], x[2]))
        bow_ex = [{"jaccard": jv, "test_id": a, "train_id": b,
                   "test_q": by_id_te[a]["question"], "train_q": by_id_tr[b]["question"],
                   "test_gold": by_id_te[a]["gold"], "train_gold": by_id_tr[b]["gold"]}
                  for jv, a, b in bow_pairs[:5]]
        ci6, cj6 = np.nonzero(jw >= 0.6)
        bow_pairs06 = sorted(((round(float(jw[a, b]), 4), test[a]["id"], proc["train"][b]["id"],
                               int(proc["train"][b]["orig_idx"] in val_set)) for a, b in zip(ci6, cj6)),
                             key=lambda x: (-x[0], x[1], x[2]))
        bow_val = [p for p in bow_pairs if by_id_tr[p[2]]["orig_idx"] in val_set]

        near_val = [p for p in near_pairs if by_id_tr[p[2]]["orig_idx"] in val_set]
        val_norm = {norm_text(r["question"]) for r in val}
        val_sha = {r["question_sha1"] for r in val}
        man["sizinti"] = {
            "a_train_test_birebir_normalize": {"cift": len(exact_pairs), "test_ornek": len(exact_test_items),
                                               "ornek_id": exact_pairs[:20]},
            "a_train_test_sha1_ham": sha_overlap,
            "split_ici_normalize_kopya": dup_within,
            "b_8gram_jaccard": {"esik": JACCARD_THR, "n": NGRAM, "tokenizasyon": "kucuk harf, \\w+ kelimeleri",
                                "cift_sayisi": len(near_pairs),
                                "etkilenen_test_ornek": len({p[1] for p in near_pairs}),
                                "etkilenen_train_ornek": len({p[2] for p in near_pairs}),
                                "maks_jaccard_esik_ustu_test_sayisi": {str(k): v for k, v in thr_counts.items()},
                                "test_maks_jaccard_dagilim": describe(max_j_per_test),
                                "tum_ciftler": near_pairs, "ornekler_ilk5": examples,
                                "esik_alti_en_yakin5": closest5},
            "b2_tamamlayici_kelime_kumesi_jaccard": {"esik": JACCARD_THR,
                                "cift_sayisi": len(bow_pairs),
                                "etkilenen_test_ornek": len({p[1] for p in bow_pairs}),
                                "maks_jaccard_esik_ustu_test_sayisi": bow_thr,
                                "tum_ciftler": bow_pairs, "ornekler_ilk5": bow_ex,
                                "val300_ile_cift": len(bow_val), "val300_ciftler": bow_val,
                                "ciftler_ge_0.6(jac,test,train,val300_mi)": bow_pairs06},
            "c_val300_test": {"birebir_normalize": sum(1 for q in te_norm if q in val_norm),
                              "sha1": sum(1 for r in test if r["question_sha1"] in val_sha),
                              "8gram_jaccard_ge_0.8_cift": len(near_val), "ciftler": near_val},
            "smoke20_test": sum(1 for r in smoke if norm_text(r["question"]) in te_norm),
        }

        # --- dagilim istatistikleri
        from scipy import stats as sst

        def dist(rows):
            ql = [len(r["question"].split()) for r in rows]
            ns = [r["n_steps"] for r in rows]
            gold = [r["gold"] for r in rows if r["gold"] is not None]
            hist = Counter(ns)
            return {
                "soru_uzunlugu_kelime": describe(ql),
                "n_steps": describe(ns),
                "n_steps_hist": {str(k): hist[k] for k in sorted(hist)},
                "gold_negatif_oran": round(sum(g < 0 for g in gold) / len(gold), 4),
                "gold_ondalik_oran": round(sum(isinstance(g, float) for g in gold) / len(gold), 4),
                "gold_ge1000_oran": round(sum(abs(g) >= 1000 for g in gold) / len(gold), 4),
                "gold_negatif_n": sum(g < 0 for g in gold),
                "gold_ondalik_n": sum(isinstance(g, float) for g in gold),
                "gold_ge1000_n": sum(abs(g) >= 1000 for g in gold),
                "gold_medyan": statistics.median(gold),
                "gold_maks": max(gold),
            }

        man["dagilim"] = {"val300": dist(val), "test1319": dist(test), "train_tumu": dist(proc["train"]),
                          "smoke20": dist(smoke)}
        v_ns = [r["n_steps"] for r in val]
        t_ns = [r["n_steps"] for r in test]
        v_ql = [len(r["question"].split()) for r in val]
        t_ql = [len(r["question"].split()) for r in test]
        ks_ns = sst.ks_2samp(v_ns, t_ns)
        ks_ql = sst.ks_2samp(v_ql, t_ql)
        mw_ns = sst.mannwhitneyu(v_ns, t_ns, alternative="two-sided")
        # ki-kare: n_steps kutulari <=2,3,4,5,6,>=7
        bins = ["<=2", "3", "4", "5", "6", ">=7"]

        def binc(xs):
            c = Counter(("<=2" if x <= 2 else ">=7" if x >= 7 else str(x)) for x in xs)
            return [c[b] for b in bins]

        tab = np.array([binc(v_ns), binc(t_ns)])
        chi = sst.chi2_contingency(tab)
        man["temsiliyet_val300_vs_test"] = {
            "ks_n_steps": {"D": round(float(ks_ns.statistic), 4), "p": round(float(ks_ns.pvalue), 4),
                           "not": "ayrik veride KS muhafazakar"},
            "mannwhitney_n_steps": {"U": float(mw_ns.statistic), "p": round(float(mw_ns.pvalue), 4)},
            "chi2_n_steps_kutulu": {"kutular": bins, "val": tab[0].tolist(), "test": tab[1].tolist(),
                                    "chi2": round(float(chi.statistic), 3), "sd": int(chi.dof),
                                    "p": round(float(chi.pvalue), 4),
                                    "min_beklenen": round(float(chi.expected_freq.min()), 2)},
            "ks_soru_uzunlugu": {"D": round(float(ks_ql.statistic), 4), "p": round(float(ks_ql.pvalue), 4)},
        }

    # --- dosya listesi (hash)
    files = {}
    for rel in ("raw/train.jsonl", "raw/test.jsonl", "splits/val300.jsonl", "splits/smoke20.jsonl",
                "splits/train_rest.jsonl", "splits/test1319.jsonl", f"splits/val300_seed{SEED}.json"):
        p = os.path.join(data_dir, rel)
        with open(p, "rb") as f:
            nl = sum(1 for _ in f) if rel.endswith(".jsonl") else None
        files[rel] = {"satir": nl, "boyut_bayt": os.path.getsize(p), "sha256": sha256_file(p),
                      "kip": oct(os.stat(p).st_mode & 0o777)}
    man["dosyalar"] = files
    man["kilitli"] = ["splits/test1319.jsonl", "raw/test.jsonl"]
    man["olusturma_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    write_text(os.path.join(data_dir, "data_manifest.json"),
               json.dumps(man, ensure_ascii=False, indent=1) + "\n")

    # --- konsol ozeti
    print(json.dumps({"split": man["split"]["sayilar"], "altin_ayrisamayan": man["altin_cevap"]["ayrisamayan"],
                      "parquet": {k: v["eslesme"] for k, v in parquet_chk.items()},
                      "sizinti_hash": man["sizinti_hash"],
                      "files": {k: v["sha256"][:16] for k, v in files.items()}}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
