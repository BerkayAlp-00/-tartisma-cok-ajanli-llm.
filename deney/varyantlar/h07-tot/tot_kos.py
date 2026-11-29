#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
tot_kos.py — H07 (EK KOL a): tek-ajan, tek çağrılı, sıfır-örnekli Tree-of-Thought (Hulbert 2023 "üç uzman" istemi).
Kart: hipotezler/H07-tot.md (bağlayıcı); ortak protokol notlar/on-kayit-ek.md v1.0.

Ebeveynden (CoT, scripts/rakip_kos.py) TEK fark: mesaj kurucu. `cot_mesajlari` (soru + Kojima + BICIM_TALIMATI) yerine
`promptlar.tot_mesajlari` (HULBERT_TOT + "\\n\\n" + soru + "\\n\\n" + BICIM_TALIMATI). scripts/rakip_kos.py DEĞİŞTİRİLMEZ:
modül import edilir, yalnız modül içindeki `cot_mesajlari` ve `prompt_kimligi` adları bu süreçte ToT karşılıklarına
bağlanır ve `rakip_kos.main()` aynen çalışır (istemci, değerlendirici, test kilidi, sızıntı assert'i, progress.json,
metrics.json, test_kilitli.json akışı CoT ile birebir aynı). main() döndükten sonra (kosum.py metrics.json'u okumadan
önce, aynı süreçte) karta özgü kayıt alanları ve metrikler EKLENİR; rakip_kos'un yazdığı hiçbir alan silinmez.

Seed (kart §2): seed_tot(S) = 200000 + 1000·S, problem başına tek çağrı, problem kimliği API seed'ine eklenmez (CoT ile aynı
uygulama: rakip_kos --n-ornek 1 → seed = --seed). Bu yüzden rakip_kos'a --seed 200000+1000S verilir; kayıtta seed_S = S.

Kaynak denetimi (kart §1): Hulbert bloğu varyantlar/h07-tot/kaynak/hulbert_README_c508ff76.md (pinli commit README.md'nin
yerel kopyası) dosyasından programatik olarak çıkarılır ve promptlar.HULBERT_TOT ile karşılaştırılır; README sha1'i
promptlar.HULBERT_README_SHA1 ile aynı olmalı. Uyuşmazlık → koşum başlamaz (rc=2).

Kullanım (cwd = WS):
  env/.venv/bin/python -I varyantlar/h07-tot/tot_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h07-tot/tot_kos.py --split val300 --seed 0 --limit 40 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h07-tot/tot_kos.py --split test1319 --seed 0 --limit 40 \\
      --test-kilidi-ac --out {RUN_DIR}
Çıkış: rakip_kos ile aynı (0 · 2 kilit/argüman/kaynak · 3 API · 4 kalıcı çağrı hatası) + 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import statistics
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
if str(WS / "scripts") not in sys.path:
    sys.path.insert(0, str(WS / "scripts"))
import promptlar as P  # noqa: E402
from degerlendir import dogru_mu  # noqa: E402

TOT_SURUM = "h07-tot-kos-v1"
SEED_TABANI_TOT = 200000
README = BURASI / "kaynak" / "hulbert_README_c508ff76.md"
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
TEST_SPLITLERI = {"test1319"}
# CoT eşleşik kayıtları (yalnız okunur; kart "Ebeveyn varyant"): seed S ↔ CoT seed S
COT_KAYIT = {("smoke20", 0): "runs/20261020-155342_baseline-duman_s0",
             ("val300", 0): "runs/20261020-155536_baseline_s0",
             ("val300", 1): "runs/20261020-155711_baseline_s1",
             ("val300", 2): "runs/20261020-155855_baseline_s2"}
COT_SHA1 = "73476251ec553eddd1f3168b26e8ae1c9b796520"
# Kart "Yan etkiler": uzman yapısına uyum = Expert'i izleyen ≥ 2 farklı etiket (büyük/küçük harf duyarsız; HARFİYEN)
UZMAN_RE = re.compile(r"Expert\s*(1|2|3|A|B|C|One|Two|Three)", re.I)
AYRILMA_RE = re.compile(r"\b(leave|leaves|left the)\b", re.I)


def seed_tot(S: int) -> int:
    if not 0 <= S <= 799:
        raise ValueError(f"S={S} ToT seed ad alanı dışı")
    return SEED_TABANI_TOT + 1000 * S


def sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def readme_blogu(metin: str) -> str:
    """README "## Tree-of-Thought Prompting" bölümünde "Here's the prompt I used:" satırından sonraki İLK girintili blok
    (4 boşluk), girinti kaldırılmış, satırlar "\\n" ile birleşik."""
    bolum = metin.split("\n## Tree-of-Thought Prompting\n", 1)[1].split("\n## ", 1)[0]
    sonra = bolum.split("Here's the prompt I used:\n", 1)[1]
    satirlar, basladi = [], False
    for s in sonra.split("\n"):
        if s.startswith("    "):
            satirlar.append(s[4:]); basladi = True  # noqa: E702
        elif basladi:
            break
        elif s.strip():
            raise ValueError("istem bloğundan önce girintisiz metin")
    return "\n".join(satirlar)


def kaynak_denetle() -> dict:
    ham = README.read_bytes()
    h = hashlib.sha1(ham).hexdigest()
    if h != P.HULBERT_README_SHA1:
        raise ValueError(f"README sha1 {h} ≠ {P.HULBERT_README_SHA1}")
    blok = readme_blogu(ham.decode("utf-8"))
    if blok != P.HULBERT_TOT:
        raise ValueError("README'den çıkarılan Hulbert bloğu promptlar.HULBERT_TOT ile harfiyen aynı değil")
    if P.prompt_kimligi("cot")["sha1"] != COT_SHA1:
        raise ValueError("cot-v1 şablonu değişmiş")
    return {"readme": str(README.relative_to(WS)), "readme_sha1": h, "commit": P.HULBERT_COMMIT, "blok_sha1": sha1(blok),
            "blok_satir": blok.count("\n") + 1}


def tek_degisken_esit(soru: str) -> bool:
    """Kart öldürme kuralı: ToT mesajından Hulbert bloğu ve ayırıcı çıkarılınca kalan (soru + "\\n\\n" + BICIM_TALIMATI),
    CoT mesajından Kojima tetikleyicisi (+ bir boşluk) çıkarılınca kalan kısımla BAYT EŞİT."""
    t = P.tot_mesajlari(soru)
    c = P.cot_mesajlari(soru)
    if len(t) != 1 or len(c) != 1 or t[0]["role"] != "user":
        return False
    on = P.HULBERT_TOT + "\n\n"
    if not t[0]["content"].startswith(on):
        return False
    kalan_t = t[0]["content"][len(on):]
    kalan_c = c[0]["content"].replace(P.KOJIMA_TETIK + " ", "", 1)
    return kalan_t == kalan_c and kalan_t.endswith("\n\n" + P.BICIM_TALIMATI)


def uzman_etiketleri(content: str) -> set:
    return {m.group(1).lower() for m in UZMAN_RE.finditer(content or "")}


def _arg(argv, ad, varsayilan=None):
    for i, x in enumerate(argv):
        if x == ad and i + 1 < len(argv):
            return argv[i + 1]
        if x.startswith(ad + "="):
            return x.split("=", 1)[1]
    return varsayilan


def _seed_degistir(argv: list[str], yeni: int) -> list[str]:
    out, atla = [], False
    for i, x in enumerate(argv):
        if atla:
            atla = False; continue  # noqa: E702
        if x == "--seed":
            out += ["--seed", str(yeni)]; atla = True  # noqa: E702
        elif x.startswith("--seed="):
            out.append(f"--seed={yeni}")
        else:
            out.append(x)
    return out


def _atomik(p: Path, veri, jsonl: bool = False):
    tmp = p.with_suffix(p.suffix + ".tot.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        if jsonl:
            for r in veri:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        else:
            f.write(json.dumps(veri, ensure_ascii=False, indent=2))
    os.replace(tmp, p)


def cot_eslesik(split: str, S: int) -> tuple[str | None, dict]:
    rel = COT_KAYIT.get((split, S))
    if rel is None and split in TEST_SPLITLERI:
        adaylar = sorted((WS / "runs").glob(f"*_cot-test_s{S}_birlesik"))
        rel = str(adaylar[-1].relative_to(WS)) if len(adaylar) == 1 else None
    if rel is None or not (WS / rel / "predictions.jsonl").exists():
        return None, {}
    d = {}
    for s in open(WS / rel / "predictions.jsonl", encoding="utf-8"):
        if s.strip():
            r = json.loads(s)
            d[r["id"]] = r
    return rel, d


def ek_metrikler(satirlar: list[dict], cot: dict) -> tuple[dict, dict]:
    """(mekanik, dogruluk) — dogruluk türevleri test kipinde metrics.json'a YAZILMAZ."""
    n = len(satirlar)
    mek, dog = {}, {}
    uy = [r["uzman_uyum"] for r in satirlar]
    mek["uzman_uyum_orani"] = round(sum(uy) / n, 4)
    mek["ayrilma_ifadesi_orani"] = round(sum(r["ayrilma_ifadesi"] for r in satirlar) / n, 4)
    mek["boxed_orani"] = round(sum(str(r["cikarma_kurali"]).startswith("boxed") for r in satirlar) / n, 4)
    mek["cagri_per_problem"] = 1.0
    gi = [r.get("prompt_eval_count") or 0 for r in satirlar]
    ci = [r.get("eval_count") or 0 for r in satirlar]
    mek["girdi_token_per_problem"] = round(sum(gi) / n, 1)
    mek["cikti_token_per_problem"] = round(sum(ci) / n, 1)
    mek["token_per_problem"] = round((sum(gi) + sum(ci)) / n, 1)
    mek["cikti_tok_gt1000_orani"] = round(sum(x > 1000 for x in ci) / n, 4)
    mek["p90_cikti_token"] = sorted(ci)[max(0, int(0.9 * n) - 1)] if ci else None
    mek["n_kayit_denetim_hata"] = sum(len(r["kayit_denetim"]) for r in satirlar)
    # MEKANİK takma adlar (k5_test_sarmal mekanik desenine uyar; kart eşikleri ToT'ye özgü: None ≤ %5, length ≤ %1)
    mek["none_orani_tot"] = round(sum(r["pred"] is None for r in satirlar) / n, 4)
    mek["kirpildi_orani_tot"] = round(sum(bool(r.get("kirpildi")) for r in satirlar) / n, 4)
    es = [r for r in satirlar if r["id"] in cot]
    mek["n_cot_eslesik"] = len(es)
    if es:
        cm = statistics.median(cot[r["id"]].get("eval_count") or 0 for r in es)
        tm = statistics.median(r.get("eval_count") or 0 for r in es)
        mek["medyan_cikti_token_orani_vs_cot"] = round(tm / cm, 3) if cm else None
        dog["cot_eslesik_accuracy"] = round(sum(bool(cot[r["id"]]["dogru"]) for r in es) / len(es), 4)
        dog["delta_vs_cot_eslesik"] = round(sum(bool(r["dogru"]) for r in es) / len(es) - dog["cot_eslesik_accuracy"], 4)
        dog["mcnemar_b_wc_vs_cot"] = sum((not cot[r["id"]]["dogru"]) and bool(r["dogru"]) for r in es)
        dog["mcnemar_c_cw_vs_cot"] = sum(bool(cot[r["id"]]["dogru"]) and not r["dogru"] for r in es)
        dog["ayni_yanlis_cevap_vs_cot_n"] = sum(
            (not r["dogru"]) and (not cot[r["id"]]["dogru"]) and r["pred"] is not None and cot[r["id"]]["pred"] is not None
            and abs(float(r["pred"]) - float(cot[r["id"]]["pred"])) < 1e-6 for r in es)
    u = [r for r in satirlar if r["uzman_uyum"]]
    d = [r for r in satirlar if not r["uzman_uyum"]]
    dog["accuracy_uzman_uyumlu_kesifsel"] = round(sum(bool(r["dogru"]) for r in u) / len(u), 4) if u else None
    dog["accuracy_uzman_uyumsuz_kesifsel"] = round(sum(bool(r["dogru"]) for r in d) / len(d), 4) if d else None
    return mek, dog


def son_isle(rd: Path, split: str, S: int, kaynak: dict) -> int:
    """rakip_kos.main() sonrası: kayıt alanları + kayıt denetimi + metrikler. Dönüş: kayıt denetimi hata sayısı."""
    test_mi = split in TEST_SPLITLERI
    pf = rd / "predictions.jsonl"
    satirlar = [json.loads(s) for s in open(pf, encoding="utf-8") if s.strip()]
    veri = {json.loads(s)["id"]: json.loads(s) for s in open(SPLITLER[split], encoding="utf-8") if s.strip()}
    cot_rel, cot = cot_eslesik(split, S)
    sd = seed_tot(S)
    for r in satirlar:
        k = veri[r["id"]]
        m = P.tot_mesajlari(k["question"])
        hata = []
        if int(r["seed"]) != sd or int(r.get("ornek_i", 0)) != 0:
            hata.append("seed formülü / ornek_i")
        if not tek_degisken_esit(k["question"]):
            hata.append("tek-değişken: Hulbert bloğu çıkarılınca CoT'un soru+biçim kısmına bayt eşit değil")
        metin = "\n".join(x["content"] for x in m)
        if "####" in metin or (k["answer"].strip() and k["answer"].strip() in metin):
            hata.append("SIZINTI: istemde #### / altın çözüm")
        if dogru_mu(r["pred"], r["gold"]) != bool(r["dogru"]):
            hata.append("dogru alanı yeniden üretilemedi")
        et = uzman_etiketleri(r.get("content") or "")
        r.update({"split": split, "seed_S": S, "prompt_tokens": r.get("prompt_eval_count"),
                  "completion_tokens": r.get("eval_count"), "finish_reason": r.get("done_reason"),
                  "uzman_etiketleri": sorted(et), "uzman_uyum": len(et) >= 2,
                  "ayrilma_ifadesi": bool(AYRILMA_RE.search(r.get("content") or "")),
                  "cot_eslesik_dogru": (bool(cot[r["id"]]["dogru"]) if r["id"] in cot else None),
                  "prompt_sha1": sha1(json.dumps(m, ensure_ascii=False, sort_keys=True)),
                  "kayit_denetim": hata})
    _atomik(pf, satirlar, jsonl=True)
    # rakip_config.json'a ToT kimliği (rakip_kos alanları korunur)
    cp = rd / "rakip_config.json"
    cfg = json.loads(cp.read_text(encoding="utf-8"))
    pk = P.prompt_kimligi_ek("tot_hulbert")
    cfg["tot"] = {"surum": TOT_SURUM, "kart": "hipotezler/H07-tot.md", "giris_betigi": "varyantlar/h07-tot/tot_kos.py",
                  "giris_betigi_sha256": sha256(Path(__file__).resolve()), "promptlar_sha256": sha256(WS / "scripts/promptlar.py"),
                  "seed_S": S, "api_seed": sd, "seed_kurali_tot": "seed_tot(S) = 200000 + 1000·S (problem kimliği eklenmez)",
                  "kaynak": kaynak, "sablon_sha1": pk["sha1"], "sablon_surum": pk["surum"],
                  "cot_sablon_sha1": P.prompt_kimligi("cot")["sha1"], "cot_eslesik_run": cot_rel,
                  "degisen_tek_sey": "cot_mesajlari → tot_mesajlari (Kojima tetikleyicisi yerine Hulbert bloğu, sorudan önce)"}
    _atomik(cp, cfg)
    mp = rd / "metrics.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    mek, dog = ek_metrikler(satirlar, cot)
    m.update({k: v for k, v in mek.items() if v is not None})
    m.update({"seed_S": S, "api_seed": sd, "prompt_sha1_tot": pk["sha1"], "prompt_surum_tot": pk["surum"],
              "hulbert_readme_sha1": kaynak["readme_sha1"], "hulbert_commit": kaynak["commit"],
              "cot_eslesik_run": Path(cot_rel).name if cot_rel else None, "param_sayisi": 8.0e9,
              "param_sayisi_kaynak": "nominal 8B (Mistral /v1/models parameter_size)", "tot_kos": TOT_SURUM,
              "yeni_cagri_per_problem": round(m["n_cagri"] / m["n"], 3) if m.get("n") else None})
    if test_mi:
        kp = rd / "test_kilitli.json"
        k = json.loads(kp.read_text(encoding="utf-8")) if kp.exists() else {}
        k.update({f"test_{a}": v for a, v in dog.items()})
        _atomik(kp, k)
        assert not any(a.startswith("val_") for a in m)
    else:
        m.update({f"val_{a}" if not a.startswith("mcnemar") and not a.endswith("_n") else a: v for a, v in dog.items()})
        assert not any(a.startswith("test_") for a in m), "val kipinde metrics.json'a test_ anahtarı yazılamaz"
    m = {a: v for a, v in m.items() if v is not None}
    _atomik(mp, m)
    n_h = mek["n_kayit_denetim_hata"]
    print(f"[tot] son işlem: {len(satirlar)} kayıt, uzman_uyum={mek['uzman_uyum_orani']} boxed={mek['boxed_orani']} "
          f"token/problem={mek['token_per_problem']} kayit_denetim_hata={n_h}"
          + ("" if test_mi else f" Δ_vs_CoT={dog.get('delta_vs_cot_eslesik')}"), flush=True)
    return n_h


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    split, seed, out = _arg(argv, "--split"), _arg(argv, "--seed"), _arg(argv, "--out")
    if split is None or seed is None or out is None:
        print("[tot] --split, --seed ve --out zorunlu", file=sys.stderr)
        return 2
    if _arg(argv, "--n-ornek") not in (None, "1") or _arg(argv, "--sicaklik") is not None or _arg(argv, "--num-predict"):
        print("[tot] --n-ornek/--sicaklik/--num-predict ToT kolunda kullanılmaz (kart: CoT ile aynı ayar)", file=sys.stderr)
        return 2
    try:
        S = int(seed)
        sd = seed_tot(S)
        kaynak = kaynak_denetle()
    except (ValueError, IndexError) as e:
        print(f"[tot] RED: {e}", file=sys.stderr)
        return 2
    import rakip_kos as R  # noqa: E402  (rakip_kos.py DEĞİŞMEZ; yalnız bu süreçteki ad bağları)

    def _kimlik(ad):
        assert ad == "cot"
        return P.prompt_kimligi_ek("tot_hulbert")
    R.cot_mesajlari = P.tot_mesajlari
    R.prompt_kimligi = _kimlik
    print(f"[tot] {TOT_SURUM} split={split} S={S} api_seed={sd} şablon={P.prompt_kimligi_ek('tot_hulbert')['sha1'][:12]} "
          f"README sha1={kaynak['readme_sha1'][:12]}", flush=True)
    eski = sys.argv
    sys.argv = [str(Path(R.__file__).resolve())] + _seed_degistir(argv, sd)
    try:
        rc = R.main()
    finally:
        sys.argv = eski
    rd = Path(out)
    rd = rd.parent if rd.suffix == ".json" else rd
    if rc in (0, 4) and (rd / "predictions.jsonl").exists() and (rd / "metrics.json").exists():
        n_h = son_isle(rd, split, S, kaynak)
        if rc == 0 and n_h:
            return 5
    return rc


if __name__ == "__main__":
    sys.exit(main())
