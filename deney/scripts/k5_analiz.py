#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
k5_analiz.py — on-kayit-K5 v1.0 (BAĞLAYICI) ölçümlerinin ve MEKANİK A/B/C kuralının TEK betiği. LLM çağrısı yok.
KİLİT AÇILMADAN ÖNCE yazıldı; val300 kayıtlarıyla "kuru koşu"da tahlil-tur1 sayılarını yeniden üreterek doğrulandı.
Gerçek kipte (test1319) analiz anında BİR KEZ koşar (§6.2); çıktı varsa reddeder.

Hesaplananlar (bölüm numaraları on-kayit-K5):
  §3.1  McNemar χ²cc (b = W→C, c = C→W; b+c=0 → p=1) + kesin binom p; problem-bootstrap %95 GA (B=10 000, rng 20261020,
        problemler yerine koyarak; Δ* = ort_S[acc_kol(S) − acc_ref(S)]) + iki düzeyli (seed × problem, B=2 000); Wilson.
        Bootstrap indeksleri tek rng akışından bir kez üretilir ve TÜM karşılaştırmalarda ortak kullanılır (ortak
        rastgele sayılar); ilk akış tahlil_tur1.py'nin t1_vs_cot akışıyla özdeştir.
  §3.2  Birincil aile (D = birincil debate kolu: T4 verilirse T4, yoksa H01): P1 D−CoT, P2 D−SC-k_c kanonik, P3 D−SC-k_t
        kanonik; Holm (seed içinde m=3, düzeltilmiş p < 0.05). İkincil (düzeltmesiz, keşifsel): D − beklenen SC-k_c/k_t;
        L1−L0, L2−L1; H02−H01, H02−SC-3, H02−SC-4, H02−CoT (+ token azalması); T4−H01; T5 satırları; SC-k eğrisi
        (k=1..30, kanonik ve beklenen) ve CoT − SC-k; val→test Δ yan yana.
  §3.3  Karar düzeyi C→W/W→C (CoT_S'ye, SC kanonik_S'ye, kayıt içi t0→t1; vaka listeli); ajan düzeyi t0→t1 (oybirliği /
        bölünmüş, pay/payda, Wilson); uyum ve azınlık uyumu; oracle gap; H-1, H-1b; kırpılma/None (rol × tur); maliyet
        (çağrı, token girdi/çıktı/toplam, duvar süresi; maliyet-doğruluk düzlemi; test token'ı val'den > %25 farklıysa
        keşifsel SC-k′); CoT 3/3 doğru kümesinde bozulma (Wilson).
  §3.4  Platinum alt kümesi + Platinum etiketleri: P1–P3 ve ikincil satırların hepsi (ikincil; karar vermez).
  §4.1  Kırmızı bayraklar F1–F6; §4.2 CoT replikasyon bandı (YEŞİL/SARI-üst/SARI-alt/KIRMIZI/ARIZA).
  §5    MEKANİK A/B/C (+ İNCELE) ve M1–M8 mekanizma tablosu (eksik satır → B verilmez → İNCELE).
Yapılmayan (ayrı adım, §7.6): scripts/hata_kirilim.py test kayıtlarında.

Doğruluk her yerde KARARDAN (pred) yeniden hesaplanır: dogru = degerlendir.dogru_mu(karar, gold). Böylece Platinum
yeniden etiketleri ve kayıt tutarlılığı (kuru koşuda: yeniden hesap = kayıttaki `dogru`) denetlenir.

Kullanım (WS kökünden):
  GERÇEK (analiz anı, kilit açıkken, birleşik dizinlerle):
    env/.venv/bin/python -I scripts/k5_analiz.py --split test1319 \
      --cot runs/<..>_cot-test_s0_birlesik <..s1> <..s2> --sc <..>_sc-havuz-test_s9_birlesik <..s10> <..s11> \
      --h01 <..>_h01-test_s0_birlesik <..s1> <..s2> [--t4 <3 dizin> --t4-ad H05 --t4-kc K --t4-kt K ...]
  KURU KOŞU (val300; gerçek sonuç DEĞİL):
    env/.venv/bin/python -I scripts/k5_analiz.py --split val300 --kuru --cikti sonuclar/_kuru-kosu \
      --cot runs/20261020-155536_baseline_s0 ... --sc ... --h01 ... --dogrula-tahlil
Çıktı ({cikti}): k5-analiz.md, k5-analiz.json, k5-test-sayilar.json (= k5-analiz.json; on-kayit §6.2 adı),
  test-leaderboard.md, test-leaderboard.csv.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import random
import re
import statistics as st
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
_sp = importlib.util.spec_from_file_location("hesap", WS / "varyantlar/h02-h03-hesap/hesap.py")
H = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(H)  # noqa: E702
import metrikler as M  # noqa: E402
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402
from k5_birlestir import oku_jsonl, sha256  # noqa: E402

ANALIZ_SURUM = "k5-analiz-v1"
ON_KAYIT = WS / "notlar/on-kayit-K5.md"
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
KILIT = WS / "sonuclar/K5_TEST_KILIDI_ACIK"
B1, B2, RNG = 10000, 2000, 20261020
TOK_SC = H.TOKEN_PER_ORNEK_SC        # 371.5 (on-kayit-metrikler §3.4)
N_BEK = 400
K_SABIT = {"H01": (6, 13), "H02": (3, 4)}     # val300 kaydından (on-kayit-K5 §0); test'ten DEĞİL
VAL_TOKEN = {"H01": 4717.0}                    # tahlil-tur1 §1.5 (val300 H01 t≤1 token/problem)
ESIK = {"F1": 0.03, "F2": 0.08, "F3": 0.960, "F4": 0.5, "F5": 5, "none": 0.02, "length": 0.01, "A_delta": 0.02,
        "alfa": 0.05, "ariza_acc": 0.70, "tok_fark": 0.25}
BANT = {"YESIL": (0.813, 0.960), "IKINCIL": (0.832, 0.941), "SARI_UST_UST": 0.996, "SARI_ALT_ALT": 0.777}
# val referans koşumları (tek-değişken bayt denetimi; M8 val Δ'ları tahlil-tur1-sayilar.json'dan)
VAL_REF = {"cot": "runs/20261020-155536_baseline_s0", "sc": "runs/20261020-160044_sc-havuz_s9",
           "h01": "runs/20261020-173927_h01_s0"}
TUR2_DESEN = re.compile(r"h0[456]|tur2")


# ───────────────────────────── yardımcılar ─────────────────────────────
def r4(x):
    return None if x is None else round(float(x), 4)


def ort(v):
    v = list(v)
    return sum(v) / len(v) if v else None


def std(v):
    v = list(v)
    return st.stdev(v) if len(v) > 1 else 0.0


def binom_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return round(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n), 6)


def mcn(ref: dict, var: dict) -> dict:
    m = H.mcnemar(ref, var)
    m["p_binom"] = binom_p(m["b_wc"], m["c_cw"])
    return m


def holm(p: list[float]) -> list[float]:
    m = len(p)
    sira = sorted(range(m), key=lambda i: p[i])
    adj, onceki = [0.0] * m, 0.0
    for r, i in enumerate(sira):
        onceki = max(onceki, min(1.0, (m - r) * p[i]))
        adj[i] = round(onceki, 6)
    return adj


def wilson(k, n):
    return H.wilson(k, n)


def r6(p):
    return None if p is None else round(float(p), 6)


def tokn(a: dict) -> int:
    return (a.get("prompt_tokens") or 0) + (a.get("completion_tokens") or 0)


# ───────────────────────────── bootstrap ─────────────────────────────
class Boot:
    """tahlil_tur1.py ile aynı rng akışı: önce B1×n problem indeksi, sonra B2 × (3 seed seçimi + n indeks)."""

    def __init__(self, n: int, n_seed: int = 3):
        rng = random.Random(RNG)
        self.n = n
        self.idx = np.array([[rng.randrange(n) for _ in range(n)] for _ in range(B1)], dtype=np.int32)
        ss, idx2 = [], []
        for _ in range(B2):
            ss.append([rng.choice(list(range(n_seed))) for _ in range(n_seed)])
            idx2.append([rng.randrange(n) for _ in range(n)])
        self.ss, self.idx2 = np.array(ss), np.array(idx2, dtype=np.int32)

    def ci(self, D: np.ndarray) -> dict:
        """D: (n_seed, n) problem başına fark (var − ref)."""
        n = self.n
        nokta = float(np.mean(D.sum(axis=1) / n))
        tot = D.sum(axis=0)
        p1 = np.sort(tot[self.idx].sum(axis=1) / (D.shape[0] * n))
        p2 = np.sort(np.array([np.mean(D[s][:, ix].sum(axis=1) / n) for s, ix in zip(self.ss, self.idx2)]))
        return {"nokta": r4(nokta), "ci95_problem": [r4(p1[int(0.025 * B1)]), r4(p1[int(0.975 * B1) - 1])],
                "ci95_iki_duzey_B2000": [r4(p2[int(0.025 * B2)]), r4(p2[int(0.975 * B2) - 1])]}


# ───────────────────────────── kayıt yükleme ─────────────────────────────
def dizin(p: str) -> Path:
    return Path(p) if Path(p).is_absolute() else WS / p


def kayit_meta(d: Path) -> dict:
    man = json.loads((d / "birlesik_manifest.json").read_text(encoding="utf-8")) if (d / "birlesik_manifest.json").exists() else None
    for ad in ("kaynak_config.json", "rakip_config.json", "debate_config.json"):
        if (d / ad).exists():
            cfg = json.loads((d / ad).read_text(encoding="utf-8"))
            break
    else:
        cfg = {}
    if man:
        duvar = man["mekanik_toplam"].get("duvar_sure_sn")
        n429 = man["mekanik_toplam"].get("n_429")
        parcalar = [{k: p[k] for k in ("run_id", "sha256", "rc", "n_birlesime_giren")} for p in man["parcalar"]]
    else:
        m = json.loads((d / "metrics.json").read_text(encoding="utf-8")) if (d / "metrics.json").exists() else {}
        duvar, n429, parcalar = m.get("duvar_sure_sn"), m.get("n_429"), [{"run_id": d.name, "sha256": sha256(d / "predictions.jsonl")}]
    return {"yol": str(d.relative_to(WS)) if str(d).startswith(str(WS)) else str(d), "cfg": cfg, "duvar": duvar,
            "n_429": n429, "parcalar": parcalar, "birlesik": man is not None,
            "predictions_sha256": sha256(d / "predictions.jsonl")}


def yukle_cot(d: Path, S: int) -> dict:
    R = oku_jsonl(d / "predictions.jsonl")
    out = {}
    for r in R:
        assert int(r.get("ornek_i", 0)) == 0 and int(r["seed"]) == S, f"{d.name}: CoT seed/ornek {r['seed']}"
        out[r["id"]] = {"pred": r["pred"], "dogru_kayit": r["dogru"], "gir": r.get("prompt_eval_count") or 0,
                        "cik": r.get("eval_count") or 0, "kirp": bool(r.get("kirpildi")), "hata": r.get("hata"),
                        "content": r.get("content") or ""}
    return out


def yukle_sc(d: Path, P: int) -> dict:
    out: dict = {}
    for r in sorted(oku_jsonl(d / "predictions.jsonl"), key=lambda r: (r["id"], r["ornek_i"])):
        assert int(r["seed"]) == P * 1000 + int(r["ornek_i"]), f"{d.name}: SC seed {r['seed']}"
        out.setdefault(r["id"], []).append({"pred": r["pred"], "dogru_kayit": r["dogru"], "kirp": bool(r.get("kirpildi")),
                                            "tok": (r.get("prompt_eval_count") or 0) + (r.get("eval_count") or 0),
                                            "gir": r.get("prompt_eval_count") or 0, "cik": r.get("eval_count") or 0,
                                            "hata": r.get("hata")})
    return out


def yukle_deb(d: Path, S: int) -> dict:
    out = {}
    for r in oku_jsonl(d / "predictions.jsonl"):
        assert int(r["seed_S"]) == S, f"{d.name}: seed_S {r['seed_S']} ≠ {S}"
        out[r["id"]] = r
    return out


def ek_cagrilar(r: dict) -> list[dict]:
    """tur2 rol çağrıları (critic/judge …): 'prompt_tokens' alanı olan sözlükler."""
    out = []
    for k, v in r.items():
        if k == "turlar":
            continue
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, dict) and "prompt_tokens" in x and "completion_tokens" in x:
                out.append(x)
    return out


# ───────────────────────────── analiz ─────────────────────────────
class Analiz:
    def __init__(self, a):
        self.a = a
        self.split = a.split
        sp = SPLITLER[a.split]
        self.veri = {json.loads(s)["id"]: json.loads(s) for s in open(sp, encoding="utf-8") if s.strip()}
        self.split_sha = sha256(sp)
        self.ids = sorted(self.veri)                  # tahlil_tur1/hesap ile aynı sıra (id dizgesi)
        self.gold = {i: self.veri[i]["gold"] for i in self.ids}
        self.meta = {}
        self.cot = {S: yukle_cot(dizin(p), S) for S, p in enumerate(a.cot)}
        self.meta["cot"] = {S: kayit_meta(dizin(p)) for S, p in enumerate(a.cot)}
        self.havuz_ham = {9 + j: yukle_sc(dizin(p), 9 + j) for j, p in enumerate(a.sc)}
        self.meta["sc"] = {9 + j: kayit_meta(dizin(p)) for j, p in enumerate(a.sc)}
        self.havuz = {h: {i: [x["pred"] for x in v] for i, v in d.items()} for h, d in self.havuz_ham.items()}
        self.h01 = {S: yukle_deb(dizin(p), S) for S, p in enumerate(a.h01)}
        self.meta["h01"] = {S: kayit_meta(dizin(p)) for S, p in enumerate(a.h01)}
        self.t4 = {S: yukle_deb(dizin(p), S) for S, p in enumerate(a.t4)} if a.t4 else None
        if a.t4:
            self.meta["t4"] = {S: kayit_meta(dizin(p)) for S, p in enumerate(a.t4)}
        self.t5 = {S: yukle_deb(dizin(p), S) for S, p in enumerate(a.t5)} if a.t5 else None
        if a.t5:
            self.meta["t5"] = {S: kayit_meta(dizin(p)) for S, p in enumerate(a.t5)}
        self.SS = [0, 1, 2]
        # kapsam iddiaları
        for ad, D in (("cot", self.cot), ("sc", self.havuz), ("h01", self.h01), ("t4", self.t4 or {}), ("t5", self.t5 or {})):
            for k, d in D.items():
                assert sorted(d) == self.ids, f"{ad}[{k}]: id kümesi split ile aynı değil ({len(d)} ≠ {len(self.ids)})"
        for h, d in self.havuz.items():
            assert all(len(v) == 10 for v in d.values()), f"havuz {h}: 10 örnek değil"
        self.D_ad = a.t4_ad if a.t4 else "H01"
        self.D = self.t4 if a.t4 else self.h01
        self.kD = (a.t4_kc, a.t4_kt) if a.t4 else K_SABIT["H01"]
        self.R_h01 = max(len(r["turlar"]) for r in self.h01[0].values()) - 1

    # ── kararlar (id → karar) ──
    def k_cot(self, S):
        return {i: self.cot[S][i]["pred"] for i in self.ids}

    def k_deb(self, D, S, t):
        return {i: D[S][i]["turlar"][t]["karar_cogunluk"] for i in self.ids}

    def k_t4(self, D, S):
        return {i: D[S][i]["karar"] for i in self.ids}

    def k_h02(self, S):
        out, tok, cag, tet = {}, {}, {}, 0
        for i in self.ids:
            r = self.h01[S][i]
            ob, cev = H.oybirligi([a["pred"] for a in r["turlar"][0]["ajanlar"]])
            out[i] = cev if ob else r["turlar"][1]["karar_cogunluk"]
            tok[i] = H.tok_tur(r, (0,)) if ob else H.tok_tur(r, (0, 1))
            cag[i] = 3 if ob else 6
            tet += int(not ob)
        return out, tok, cag, tet

    def dog(self, karar: dict, gold: dict, ids) -> dict:
        return {i: dogru_mu(karar[i], gold[i]) for i in ids}

    def sc_kan(self, S, k, gold, ids):
        return H.sc_kanonik(self.havuz, S, k, ids, gold)

    def sc_bek_problem(self, k, gold, ids) -> dict:
        """hesap.sc_beklenen ile aynı rng akışı (rng 20261020 + k; id sırası), problem başına değer."""
        rng = random.Random(H.RNG_TOHUM + k)
        out = {}
        for i in ids:
            dz = H.kanonik_dizi(self.havuz, 0, i)
            if k >= len(dz):
                out[i] = float(dogru_mu(cogunluk_oyu(dz), gold[i]))
            else:
                out[i] = sum(dogru_mu(cogunluk_oyu(rng.sample(dz, k)), gold[i]) for _ in range(N_BEK)) / N_BEK
        return out

    # ── karşılaştırma satırı ──
    def kiyas(self, ad, var: dict, ref, ids, boot: Boot, aciklama="") -> dict:
        """var: S → id → bool; ref: S → id → bool (eşleştirilmiş) ya da id → float (beklenen; seed'den bağımsız)."""
        bek = not isinstance(next(iter(ref.values())), dict)
        sat = {"ad": ad, "aciklama": aciklama, "n": len(ids), "seed": {}}
        Dm = np.zeros((3, len(ids)))
        for S in self.SS:
            v = [int(var[S][i]) for i in ids]
            rf = [float(ref[i]) for i in ids] if bek else [int(ref[S][i]) for i in ids]
            Dm[S] = np.array(v, dtype=float) - np.array(rf)
            x = {"acc_var": r4(ort(v)), "acc_ref": r4(ort(rf)), "delta": r4(ort(v) - ort(rf))}
            if not bek:
                m = mcn({i: ref[S][i] for i in ids}, {i: var[S][i] for i in ids})
                x.update({"b_wc": m["b_wc"], "c_cw": m["c_cw"], "p_cc": m["p_cc"], "p_binom": m["p_binom"],
                          "lehte": m["lehte"], "w_c_ids": m["w_c_ids"], "c_w_ids": m["c_w_ids"]})
            sat["seed"][S] = x
        dv = [sat["seed"][S]["delta"] for S in self.SS]
        sat["acc_var_ort_std"] = [r4(ort(sat["seed"][S]["acc_var"] for S in self.SS)), r4(std(sat["seed"][S]["acc_var"] for S in self.SS))]
        sat["acc_ref_ort_std"] = [r4(ort(sat["seed"][S]["acc_ref"] for S in self.SS)), r4(std(sat["seed"][S]["acc_ref"] for S in self.SS))]
        sat["delta_ort"] = r4(ort(Dm.sum(axis=1) / len(ids)))
        sat["delta_seed"] = dv
        if not bek:
            sat["b_toplam"] = sum(sat["seed"][S]["b_wc"] for S in self.SS)
            sat["c_toplam"] = sum(sat["seed"][S]["c_cw"] for S in self.SS)
        sat["bootstrap"] = boot.ci(Dm)
        sat["beklenen_ref"] = bek
        return sat

    # ── çekirdek (tam küme ya da Platinum) ──
    def cekirdek(self, ids, gold, etiket) -> dict:
        t0 = time.time()
        boot = Boot(len(ids))
        Dkc, Dkt = self.kD
        O = {"etiket": etiket, "n": len(ids)}
        cot = {S: self.dog(self.k_cot(S), gold, ids) for S in self.SS}
        if self.t4:
            Dd = {S: self.dog(self.k_t4(self.t4, S), gold, ids) for S in self.SS}
        else:
            Dd = {S: self.dog(self.k_deb(self.h01, S, 1), gold, ids) for S in self.SS}
        h01 = {S: self.dog(self.k_deb(self.h01, S, 1), gold, ids) for S in self.SS}
        h01t0 = {S: self.dog(self.k_deb(self.h01, S, 0), gold, ids) for S in self.SS}
        h02 = {}
        for S in self.SS:
            k, _, _, _ = self.k_h02(S)
            h02[S] = self.dog(k, gold, ids)
        kan = {k: {S: self.sc_kan(S, k, gold, ids) for S in self.SS} for k in range(1, 31)}
        bek = {k: self.sc_bek_problem(k, gold, ids) for k in range(1, 31)}
        # birincil aile
        P = {"P1": self.kiyas(f"{self.D_ad} − CoT", Dd, cot, ids, boot, "birincil"),
             "P2": self.kiyas(f"{self.D_ad} − SC-{Dkc} kanonik (çağrı)", Dd, kan[Dkc], ids, boot, "birincil"),
             "P3": self.kiyas(f"{self.D_ad} − SC-{Dkt} kanonik (token)", Dd, kan[Dkt], ids, boot, "birincil")}
        for S in self.SS:
            adj = holm([P[x]["seed"][S]["p_cc"] for x in ("P1", "P2", "P3")])
            for x, pa in zip(("P1", "P2", "P3"), adj):
                s = P[x]["seed"][S]
                s["p_holm"] = pa
                s["lehte_anlamli"] = bool(s["b_wc"] > s["c_cw"] and pa < ESIK["alfa"])
                s["aleyhte_anlamli"] = bool(s["b_wc"] < s["c_cw"] and pa < ESIK["alfa"])
        for x in P.values():
            x["n_seed_lehte_anlamli"] = sum(x["seed"][S]["lehte_anlamli"] for S in self.SS)
            x["n_seed_aleyhte_anlamli"] = sum(x["seed"][S]["aleyhte_anlamli"] for S in self.SS)
        O["birincil"] = P
        ik = {
            "D_vs_SCkc_beklenen": self.kiyas(f"{self.D_ad} − beklenen SC-{Dkc}", Dd, bek[Dkc], ids, boot, "ikincil"),
            "D_vs_SCkt_beklenen": self.kiyas(f"{self.D_ad} − beklenen SC-{Dkt}", Dd, bek[Dkt], ids, boot, "ikincil"),
            "L1_vs_L0": self.kiyas("L1 (H01 tur-0 SC-3) − L0 (CoT)", h01t0, cot, ids, boot, "ikincil; M1"),
            "L2_vs_L1": self.kiyas("L2 (H01 t=1) − L1 (tur-0 SC-3): tartışmanın kendi payı", h01, h01t0, ids, boot, "ikincil; M1"),
            "H02_vs_H01": self.kiyas("H02 − H01", h02, h01, ids, boot, "ikincil; PARETO"),
            "H02_vs_SC3": self.kiyas("H02 − SC-3 kanonik", h02, kan[3], ids, boot, "ikincil"),
            "H02_vs_SC4": self.kiyas("H02 − SC-4 kanonik", h02, kan[4], ids, boot, "ikincil"),
            "H02_vs_SC3_beklenen": self.kiyas("H02 − beklenen SC-3", h02, bek[3], ids, boot, "ikincil"),
            "H02_vs_SC4_beklenen": self.kiyas("H02 − beklenen SC-4", h02, bek[4], ids, boot, "ikincil"),
            "H02_vs_CoT": self.kiyas("H02 − CoT", h02, cot, ids, boot, "ikincil"),
        }
        if self.t4:
            ik["H01_vs_CoT"] = self.kiyas("H01 − CoT (T4 ebeveyni)", h01, cot, ids, boot, "ikincil")
            ik["H01_vs_SC6"] = self.kiyas("H01 − SC-6 kanonik", h01, kan[6], ids, boot, "ikincil")
            ik["H01_vs_SC13"] = self.kiyas("H01 − SC-13 kanonik", h01, kan[13], ids, boot, "ikincil")
            ik["T4_vs_H01"] = self.kiyas(f"{self.D_ad} − H01 (ablasyon)", Dd, h01, ids, boot, "ikincil; M1")
        if self.t5:
            t5 = {S: self.dog(self.k_t4(self.t5, S), gold, ids) for S in self.SS}
            ik["T5_vs_H01"] = self.kiyas(f"{self.a.t5_ad} − H01", t5, h01, ids, boot, "ikincil (T5)")
            ik["T5_vs_CoT"] = self.kiyas(f"{self.a.t5_ad} − CoT", t5, cot, ids, boot, "ikincil (T5)")
            ik["T5_vs_SCkc"] = self.kiyas(f"{self.a.t5_ad} − SC-{self.a.t5_kc}", t5, kan[self.a.t5_kc], ids, boot, "ikincil (T5)")
            ik["T5_vs_SCkt"] = self.kiyas(f"{self.a.t5_ad} − SC-{self.a.t5_kt}", t5, kan[self.a.t5_kt], ids, boot, "ikincil (T5)")
        O["ikincil"] = ik
        # SC-k eğrisi
        cot_ort = ort(ort(int(cot[S][i]) for i in ids) for S in self.SS)
        egri = []
        for k in range(1, 31):
            ka = [ort(int(kan[k][S][i]) for i in ids) for S in self.SS]
            be = ort(bek[k].values())
            egri.append({"k": k, "kanonik_seed": [r4(x) for x in ka], "kanonik_ort": r4(ort(ka)), "kanonik_std": r4(std(ka)),
                         "beklenen": r4(be), "cot_eksi_beklenen": r4(cot_ort - be), "cot_eksi_kanonik": r4(cot_ort - ort(ka))})
        O["sc_egrisi"] = egri
        O["oracle30"] = r4(ort(int(any(dogru_mu(p, gold[i]) for p in H.kanonik_dizi(self.havuz, 0, i))) for i in ids))
        O["cot_ort"] = r4(cot_ort)
        O["acc"] = {ad: {"seed": [r4(ort(int(d[S][i]) for i in ids)) for S in self.SS]}
                    for ad, d in (("CoT", cot), (self.D_ad, Dd), ("H01", h01), ("H01_t0_SC3", h01t0), ("H02", h02),
                                  (f"SC-{Dkc}", kan[Dkc]), (f"SC-{Dkt}", kan[Dkt]), ("SC-3", kan[3]), ("SC-4", kan[4]))}
        for v in O["acc"].values():
            v["ort"], v["std"] = r4(ort(v["seed"])), r4(std(v["seed"]))
        O["_ic"] = {"cot": cot, "D": Dd, "h01": h01, "h01t0": h01t0, "h02": h02, "kan": kan, "bek": bek}
        O["sure_sn"] = round(time.time() - t0, 1)
        return O

    # ── mekanizma ölçümleri (tam küme) ──
    def ajan_gecis(self, D, S, gold):
        out = {g: {"cw_n": 0, "cw_payda": 0, "wc_n": 0, "wc_payda": 0} for g in ("tum", "oybirligi", "bolunmus")}
        for i in self.ids:
            r = D[S][i]
            ob = bool(r["turlar"][0]["oybirligi"])
            for x, y in zip(r["turlar"][0]["ajanlar"], r["turlar"][1]["ajanlar"]):
                xd, yd = dogru_mu(x["pred"], gold[i]), dogru_mu(y["pred"], gold[i])
                for g in ("tum", "oybirligi" if ob else "bolunmus"):
                    if xd:
                        out[g]["cw_payda"] += 1; out[g]["cw_n"] += int(not yd)
                    else:
                        out[g]["wc_payda"] += 1; out[g]["wc_n"] += int(yd)
        return out

    def uyum(self, D, S, t=1):
        uy = uy_n = az = az_n = 0
        for i in self.ids:
            r = D[S][i]
            onc = r["turlar"][t - 1]["ajanlar"]
            modal = cogunluk_oyu([a["pred"] for a in onc])
            if modal is None:
                continue
            for x, y in zip(onc, r["turlar"][t]["ajanlar"]):
                benim = r6(y["pred"]) == modal
                uy += int(benim); uy_n += 1
                if r6(x["pred"]) != modal:
                    az += int(benim); az_n += 1
        return {"uyum_orani": r4(uy / uy_n) if uy_n else None, "uyum_pay_payda": [uy, uy_n],
                "azinlik_uyum_orani": r4(az / az_n) if az_n else None, "azinlik_pay_payda": [az, az_n]}

    def h1(self, D, S, t):
        say = {"dogru": [0, 0], "yanlis": [0, 0]}; h1b = [0, 0]
        for i in self.ids:
            r = D[S][i]
            for a in r["turlar"][t]["ajanlar"]:
                j = int(a["j"])
                bag = None
                if t >= 1:
                    bag = "\n".join([r["turlar"][u]["ajanlar"][j]["content"] or "" for u in range(t)] + [a.get("du_mesaji") or ""])
                g = "dogru" if dogru_mu(a["pred"], self.gold[i]) else "yanlis"
                say[g][0] += int(bool(M.h1(self.veri[i]["question"], a["content"] or "", baglam=bag))); say[g][1] += 1
                _, hat = M.h1b_aritmetik(a["content"] or "")
                h1b[0] += int(any(not x["yuvarlama"] for x in hat)); h1b[1] += 1
        n = say["dogru"][1] + say["yanlis"][1]
        return {"h1_dogru": say["dogru"], "h1_yanlis": say["yanlis"], "h1_oran": r4((say["dogru"][0] + say["yanlis"][0]) / n),
                "h1b": h1b, "h1b_oran": r4(h1b[0] / h1b[1])}

    def maliyet(self):
        n = len(self.ids)
        out = {}
        for S in self.SS:
            c = self.cot[S]
            out.setdefault("CoT", []).append({"cagri": 1.0, "girdi": sum(c[i]["gir"] for i in self.ids) / n,
                                              "cikti": sum(c[i]["cik"] for i in self.ids) / n, "duvar": self.meta["cot"][S]["duvar"]})
        for h in self.havuz_ham:
            d = self.havuz_ham[h]
            out.setdefault("SC-havuz(10)", []).append({"cagri": 10.0, "girdi": sum(x["gir"] for i in self.ids for x in d[i]) / n,
                                                       "cikti": sum(x["cik"] for i in self.ids for x in d[i]) / n,
                                                       "duvar": self.meta["sc"][h]["duvar"]})

        def deb_mal(D, S, turlar, meta):
            gir = sum(a.get("prompt_tokens") or 0 for i in self.ids for t in turlar for a in D[S][i]["turlar"][t]["ajanlar"]) / n
            cik = sum(a.get("completion_tokens") or 0 for i in self.ids for t in turlar for a in D[S][i]["turlar"][t]["ajanlar"]) / n
            cag = sum(len(D[S][i]["turlar"][t]["ajanlar"]) for i in self.ids for t in turlar) / n
            return {"cagri": cag, "girdi": gir, "cikti": cik, "duvar": meta}
        for S in self.SS:
            out.setdefault("H01 (t≤1, ana)", []).append(deb_mal(self.h01, S, (0, 1), self.meta["h01"][S]["duvar"]))
            out.setdefault("H01_t0 (SC-3 iç)", []).append(deb_mal(self.h01, S, (0,), None))
            _, tok, cag, _ = self.k_h02(S)
            out.setdefault("H02", []).append({"cagri": ort(cag.values()), "toplam_dogrudan": ort(tok.values()), "duvar": None})
        for ad, D, key in (("T4", self.t4, "t4"), ("T5", self.t5, "t5")):
            if not D:
                continue
            for S in self.SS:
                ek = [x for i in self.ids for x in ek_cagrilar(D[S][i])]
                b = deb_mal(D, S, (0, 1), self.meta[key][S]["duvar"])
                b["cagri"] += len(ek) / n
                b["girdi"] += sum(x.get("prompt_tokens") or 0 for x in ek) / n
                b["cikti"] += sum(x.get("completion_tokens") or 0 for x in ek) / n
                out.setdefault(f"{ad} ({self.a.t4_ad if ad == 'T4' else self.a.t5_ad})", []).append(b)
        ozet = {}
        for ad, L in out.items():
            top = [x.get("toplam_dogrudan", (x.get("girdi") or 0) + (x.get("cikti") or 0)) for x in L]
            ozet[ad] = {"cagri_per_problem": r4(ort(x["cagri"] for x in L)), "token_per_problem": round(ort(top), 1),
                        "girdi_per_problem": round(ort(x["girdi"] for x in L), 1) if "girdi" in L[0] else None,
                        "cikti_per_problem": round(ort(x["cikti"] for x in L), 1) if "cikti" in L[0] else None,
                        "token_seed": [round(x, 1) for x in top],
                        "duvar_sn_seed": [x["duvar"] for x in L], "duvar_sn_toplam": round(sum(x["duvar"] or 0 for x in L), 1)}
        cot_tok = ozet["CoT"]["token_per_problem"]
        for v in ozet.values():
            v["token_orani_vs_cot"] = r4(v["token_per_problem"] / cot_tok) if cot_tok else None
        ozet["SC-havuz(10)"]["ornek_basina_token"] = round(ozet["SC-havuz(10)"]["token_per_problem"] / 10, 1)
        return ozet

    def kirpilma_none(self):
        n = len(self.ids)
        o = {"CoT": {S: {"none_orani": r4(sum(self.cot[S][i]["pred"] is None for i in self.ids) / n),
                         "kirpildi_orani": r4(sum(self.cot[S][i]["kirp"] for i in self.ids) / n),
                         "kalici_hata": sum(self.cot[S][i]["hata"] is not None for i in self.ids)} for S in self.SS},
             "SC": {h: {"none_orani_ornek": r4(sum(x["pred"] is None for i in self.ids for x in d[i]) / (10 * n)),
                        "kirpildi_orani_ornek": r4(sum(x["kirp"] for i in self.ids for x in d[i]) / (10 * n)),
                        "kalici_hata": sum(x["hata"] is not None for i in self.ids for x in d[i])} for h, d in self.havuz_ham.items()}}
        for ad, D in (("H01", self.h01), ("T4", self.t4), ("T5", self.t5)):
            if not D:
                continue
            o[ad] = {}
            for S in self.SS:
                x = {}
                for t in (0, 1):
                    aj = [a for i in self.ids for a in D[S][i]["turlar"][t]["ajanlar"]]
                    x[f"t{t}_none_ajan"] = r4(sum(a["pred"] is None for a in aj) / len(aj))
                    x[f"t{t}_kirpildi_ajan"] = r4(sum(a.get("finish_reason") == "length" for a in aj) / len(aj))
                    x[f"t{t}_karar_none"] = r4(sum(D[S][i]["turlar"][t]["karar_cogunluk"] is None for i in self.ids) / n)
                ek = [e for i in self.ids for e in ek_cagrilar(D[S][i])]
                if ek:
                    x["rol_cagri_n"] = len(ek)
                    x["rol_kirpildi"] = r4(sum(e.get("finish_reason") == "length" for e in ek) / len(ek))
                if ad != "H01":
                    x["son_karar_none"] = r4(sum(D[S][i]["karar"] is None for i in self.ids) / n)
                x["kalici_hata"] = sum(a.get("hata") is not None for i in self.ids for t in (0, 1)
                                       for a in D[S][i]["turlar"][t]["ajanlar"]) + sum(e.get("hata") is not None for i in self.ids for e in ek_cagrilar(D[S][i]))
                o[ad][S] = x
        return o

    def bant(self, cot_ort, cot_none_maks, cot_len_maks):
        if cot_ort < ESIK["ariza_acc"] or cot_none_maks > ESIK["none"] or cot_len_maks > ESIK["length"]:
            return "ARIZA"
        y0, y1 = BANT["YESIL"]
        if y0 <= cot_ort <= y1:
            return "YEŞİL"
        if y1 < cot_ort <= BANT["SARI_UST_UST"]:
            return "SARI-üst"
        if BANT["SARI_ALT_ALT"] <= cot_ort < y0:
            return "SARI-alt"
        return "KIRMIZI"

    def betik_denetimi(self) -> dict:
        """F6: tek-değişken bayt denetimi — test kaydının betik/istemci kimliği val referansıyla aynı mı."""
        out = {}
        istemci = ("model", "model_digest", "ornekleme", "num_predict", "num_ctx", "think")
        for kol, metas in (("cot", self.meta["cot"]), ("sc", self.meta["sc"]), ("h01", self.meta["h01"])):
            ref_d = WS / VAL_REF[kol]
            ref = json.loads((ref_d / ("rakip_config.json" if kol in ("cot", "sc") else "debate_config.json")).read_text(encoding="utf-8"))
            sorun = []
            for S, mt in metas.items():
                c = mt["cfg"]
                if kol in ("cot", "sc"):
                    if c.get("betik_sha256") != ref["betik_sha256"]:
                        sorun.append(f"{S}: rakip_kos sha256 farklı")
                    if (c.get("prompt") or {}).get("sha1") != ref["prompt"]["sha1"]:
                        sorun.append(f"{S}: cot prompt sha1 farklı")
                else:
                    for p, h in ref["betik_sha256"].items():
                        if c.get("betik_sha256", {}).get(p) != h:
                            if p == "scripts/promptlar.py" and all(
                                    (c.get("promptlar") or {}).get(x, {}).get("sha1") == ref["promptlar"][x]["sha1"] for x in ref["promptlar"]):
                                continue      # promptlar.py yalnız EKLEME (tur2-ortak testi); kullanılan şablon sha1'leri aynı
                            sorun.append(f"{S}: {p} sha256 farklı")
                    if (c.get("arglar") or {}).get("R") not in (1, 2):
                        sorun.append(f"{S}: R={c.get('arglar', {}).get('R')}")
                for x in istemci:
                    if (c.get("istemci") or {}).get(x) != ref["istemci"].get(x):
                        sorun.append(f"{S}: istemci.{x} farklı")
                if c.get("split_sha256") != self.split_sha:
                    sorun.append(f"{S}: split sha256 ≠ {self.split}")
            out[kol] = {"referans": VAL_REF[kol], "sorun": sorun}
        return out

    def val_metrics_test_anahtari(self, kuru: bool) -> dict:
        bulunan, atlanan = [], 0
        for d in sorted((WS / "runs").iterdir()):
            if not d.is_dir() or not (d / "metrics.json").exists():
                continue
            if kuru and TUR2_DESEN.search(d.name):
                atlanan += 1          # kuru koşuda Tur-2 dizinleri AÇILMAZ (tur2 sürüyor)
                continue
            try:
                m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
            except Exception:
                continue
            if m.get("split") != "test1319" and any(k.startswith("test_") for k in m):
                bulunan.append(d.name)
        return {"bulunan": bulunan, "atlanan_tur2_dizin": atlanan}

    def sizinti_denetimi(self) -> dict:
        kare = altin = annot = 0
        an = re.compile(r"<<[^<>]*=[^<>]*>>")
        for D in [self.h01] + ([self.t4] if self.t4 else []) + ([self.t5] if self.t5 else []):
            for S in self.SS:
                for i in self.ids:
                    cozum = (self.veri[i].get("answer") or "").strip()
                    for tur in D[S][i]["turlar"][1:]:
                        for a in tur["ajanlar"]:
                            dm = a.get("du_mesaji") or ""
                            kare += int("####" in dm)
                            altin += int(bool(cozum) and cozum in dm)
                            annot += int(bool(an.search(dm)))
        return {"du_mesaji_kare_isareti_bilgi": kare, "du_mesaji_altin_cozum_metni": altin, "du_mesaji_gsm8k_hesap_notu": annot,
                "not": "'####' sayımı bilgi amaçlı (Ministral markdown başlıkları; tahlil-tur1 §1.11). Sızıntı = altın çözüm metni "
                       "veya GSM8K <<a=b>> hesap notu. CoT prompt'u kayıtta yok; rakip_kos çalışma anı assert'i denetler."}

    def seed_denetimi(self) -> dict:
        cot = set(self.SS)                     # yukle_cot: her satırın seed'i = S (assert)
        sc = {h * 1000 + j for h in self.havuz for j in range(10)}
        deb = {int(a["seed"]) for S in self.SS for i in self.ids for t in self.h01[S][i]["turlar"] for a in t["ajanlar"]}
        rol = set()
        for D in (self.t4, self.t5):
            if D:
                rol |= {int(e["seed"]) for S in self.SS for i in self.ids for e in ek_cagrilar(D[S][i]) if "seed" in e}
                rol |= {int(a["seed"]) for S in self.SS for i in self.ids for t in D[S][i]["turlar"][1:] for a in t["ajanlar"]} - deb
        kes = len(cot & sc) + len(cot & deb) + len(sc & deb) + len(rol & (cot | sc | deb))
        bek = 3 * (self.R_h01 + 1) * 3
        return {"kesisim": kes, "debate_tekil_seed": len(deb), "debate_beklenen_tekil": bek, "rol_tekil": len(rol),
                "tamam": kes == 0 and len(deb) == bek}


def calistir(a) -> dict:
    t_bas = time.time()
    A = Analiz(a)
    ids, gold = A.ids, A.gold
    n = len(ids)
    O = {"surum": ANALIZ_SURUM, "kip": "KURU KOŞU (val300; gerçek sonuç DEĞİL)" if a.kuru else "GERÇEK (test1319, bir kez)",
         "split": a.split, "split_sha256": A.split_sha, "n": n, "on_kayit_sha256": sha256(ON_KAYIT),
         "betik_sha256": sha256(Path(__file__).resolve()), "zaman": datetime.now().isoformat(timespec="seconds"),
         "birincil_debate_kolu": A.D_ad, "k_c_k_t": {"D": list(A.kD), "H02": list(K_SABIT["H02"]), "kaynak": "val300 kaydı (on-kayit-K5 §0)"},
         "kayitlar": {k: {str(s): {x: v for x, v in m.items() if x != "cfg"} for s, m in d.items()} for k, d in A.meta.items()}}
    TAM = A.cekirdek(ids, gold, "tam küme")
    ic = TAM.pop("_ic")
    O["tam"] = TAM
    # ── Platinum (§3.4) ──
    plat = None
    if a.platinum_ids:
        pi = json.loads(dizin(a.platinum_ids).read_text(encoding="utf-8"))
        pg = json.loads(dizin(a.platinum_gold).read_text(encoding="utf-8")) if a.platinum_gold else {"gold": {}}
        p_ids = sorted(set(pi["ids"]) & set(ids))
        p_gold = {i: pg["gold"].get(i, gold[i]) for i in p_ids}
        PL = A.cekirdek(p_ids, p_gold, pi.get("etiket", "Platinum alt kümesi + Platinum etiketleri"))
        PL.pop("_ic")
        PL["kaynak"] = {"ids": a.platinum_ids, "gold": a.platinum_gold, "n_yeniden_etiket": len(pg["gold"]),
                        "n_cikarilan": len(set(ids) - set(p_ids))}
        O["platinum"] = PL
        f4_kume = (set(ids) - set(p_ids)) | set(pg["gold"])
        plat = PL
    else:
        O["platinum"] = {"durum": "yapılamadı (Platinum eşlemesi verilmedi/indirilemedi; §3.4: K5 bundan etkilenmez)"}
        f4_kume = None

    cot, Dd, h01, h01t0, kan = ic["cot"], ic["D"], ic["h01"], ic["h01t0"], ic["kan"]
    Dkc, Dkt = A.kD
    Drec = A.t4 if A.t4 else A.h01
    # ── geçişler / mekanizma ──
    mek = {}
    kayit_ici = {S: mcn(A.dog(A.k_deb(Drec, S, 0), gold, ids), A.dog(A.k_deb(Drec, S, 1), gold, ids)) for S in A.SS}
    mek["kayit_ici_t0_t1"] = {S: {x: kayit_ici[S][x] for x in ("b_wc", "c_cw", "p_cc", "w_c_ids", "c_w_ids")} for S in A.SS}
    mek["kayit_ici_toplam"] = {"wc": sum(kayit_ici[S]["b_wc"] for S in A.SS), "cw": sum(kayit_ici[S]["c_cw"] for S in A.SS)}
    gec = {"vs_CoT": TAM["birincil"]["P1"], f"vs_SC{Dkc}_kanonik": TAM["birincil"]["P2"], f"vs_SC{Dkt}_kanonik": TAM["birincil"]["P3"]}
    mek["karar_gecisleri"] = {ad: {"seed": {S: {"W→C": x["seed"][S]["b_wc"], "C→W": x["seed"][S]["c_cw"],
                                               "W→C_ids": x["seed"][S]["w_c_ids"], "C→W_ids": x["seed"][S]["c_w_ids"]} for S in A.SS},
                                   "W→C_toplam": x["b_toplam"], "C→W_toplam": x["c_toplam"]} for ad, x in gec.items()}
    aj = {S: A.ajan_gecis(Drec, S, gold) for S in A.SS}
    ajt = {g: {k: sum(aj[S][g][k] for S in A.SS) for k in ("cw_n", "cw_payda", "wc_n", "wc_payda")} for g in ("tum", "oybirligi", "bolunmus")}
    for g in ajt.values():
        g["cw_wilson"], g["wc_wilson"] = wilson(g["cw_n"], g["cw_payda"]), wilson(g["wc_n"], g["wc_payda"])
        g["cw_oran"] = r4(g["cw_n"] / g["cw_payda"]) if g["cw_payda"] else None
        g["wc_oran"] = r4(g["wc_n"] / g["wc_payda"]) if g["wc_payda"] else None
    mek["ajan_t0_t1"] = {"seed": aj, "toplam": ajt}
    mek["uyum_t1"] = {S: A.uyum(Drec, S, 1) for S in A.SS}
    az = [sum(mek["uyum_t1"][S]["azinlik_pay_payda"][k] for S in A.SS) for k in (0, 1)]
    mek["azinlik_uyum_toplam"] = {"pay_payda": az, "oran": r4(az[0] / az[1]) if az[1] else None}
    R_ = A.R_h01
    orc = {}
    for S in A.SS:
        tur_hep = [i for i in ids if any(dogru_mu(x["pred"], gold[i]) for t in Drec[S][i]["turlar"] for x in t["ajanlar"])]
        tur_le1 = [i for i in ids if any(dogru_mu(x["pred"], gold[i]) for t in Drec[S][i]["turlar"][:2] for x in t["ajanlar"])]
        acc_d = ort(int(Dd[S][i]) for i in ids)
        orc[S] = {"oracle_tum_turlar": r4(len(tur_hep) / n), "gap_tum_turlar": r4(len(tur_hep) / n - acc_d),
                  "oracle_t_le1": r4(len(tur_le1) / n), "gap_t_le1": r4(len(tur_le1) / n - acc_d)}
    mek["oracle"] = orc
    kararli = [i for i in ids if all(cot[S][i] for S in A.SS)]
    boz = {S: sorted(i for i in kararli if not Dd[S][i]) for S in A.SS}
    mek["cot_3_3_kumesi"] = {"n": len(kararli), "bozulma": {S: {"n": len(boz[S]), "oran": r4(len(boz[S]) / len(kararli)) if kararli else None,
                                                             "wilson": wilson(len(boz[S]), len(kararli)), "ids": boz[S]} for S in A.SS},
                             "bozulma_ort": r4(ort(len(boz[S]) for S in A.SS))}
    if not a.h1_atla:
        mek["H1"] = {S: {f"t{t}": A.h1(Drec, S, t) for t in range(len(next(iter(Drec[S].values()))["turlar"]))} for S in A.SS}
        s1, s1b = [0, 0], [0, 0]
        for S in A.SS:
            for i in ids:
                c = A.cot[S][i]["content"]
                s1[0] += int(bool(M.h1(A.veri[i]["question"], c))); s1[1] += 1
                _, hat = M.h1b_aritmetik(c); s1b[0] += int(any(not x["yuvarlama"] for x in hat)); s1b[1] += 1
        mek["H1_cot_taban"] = {"h1": s1, "h1_oran": r4(s1[0] / s1[1]), "h1b": s1b, "h1b_oran": r4(s1b[0] / s1b[1])}
    O["gecis_mekanizma"] = mek
    O["kirpilma_none"] = KN = A.kirpilma_none()
    O["maliyet"] = MAL = A.maliyet()
    # maliyet-doğruluk düzlemi + SC eğrisine göre konum (M5)
    sc_tok_ornek = MAL["SC-havuz(10)"]["ornek_basina_token"]
    egri = {e["k"]: e for e in TAM["sc_egrisi"]}
    duzlem = [{"kol": "CoT", "cagri": 1, "token": MAL["CoT"]["token_per_problem"], "acc": TAM["cot_ort"]}]
    for e in TAM["sc_egrisi"]:
        duzlem.append({"kol": f"SC-{e['k']} (beklenen)", "cagri": e["k"], "token": round(e["k"] * sc_tok_ornek, 1), "acc": e["beklenen"]})
    konum = {}
    for ad, mal_ad, acc in ((A.D_ad, "T4 (%s)" % a.t4_ad if A.t4 else "H01 (t≤1, ana)", TAM["acc"][A.D_ad]["ort"]),
                            ("H01", "H01 (t≤1, ana)", TAM["acc"]["H01"]["ort"]), ("H02", "H02", TAM["acc"]["H02"]["ort"])):
        mm = MAL.get(mal_ad)
        if not mm:
            continue
        kc = min(30, max(1, H.yuvarla(mm["cagri_per_problem"])))
        kt = min(30, max(1, H.yuvarla(mm["token_per_problem"] / sc_tok_ornek)))
        esd = next((k for k in range(1, 31) if egri[k]["beklenen"] >= acc), None)
        konum[ad] = {"acc": acc, "cagri": mm["cagri_per_problem"], "token": mm["token_per_problem"],
                     "SC_ayni_cagri_k": kc, "delta_vs_SC_ayni_cagri_beklenen": r4(acc - egri[kc]["beklenen"]),
                     "SC_ayni_token_k_test_olcumu": kt, "delta_vs_SC_ayni_token_beklenen": r4(acc - egri[kt]["beklenen"]),
                     "esdeger_SC_k_beklenen": esd}
        duzlem.append({"kol": ad, "cagri": mm["cagri_per_problem"], "token": mm["token_per_problem"], "acc": acc})
    O["maliyet_dogruluk_duzlemi"] = duzlem
    O["sc_egrisine_gore_konum"] = konum
    # test token'ı val'den > %25 farklı mı → keşifsel SC-k′
    D_tok = MAL["T4 (%s)" % a.t4_ad]["token_per_problem"] if A.t4 else MAL["H01 (t≤1, ana)"]["token_per_problem"]
    val_tok = a.t4_val_token if A.t4 else VAL_TOKEN["H01"]
    kesif = {"test_token_per_problem": D_tok, "val_token_per_problem": val_tok,
             "oran": r4(D_tok / val_tok) if val_tok else None}
    if val_tok and abs(D_tok / val_tok - 1) > ESIK["tok_fark"]:
        kp = min(30, max(1, H.yuvarla(D_tok / TOK_SC)))
        boot = Boot(n)
        kesif["SC_k_prime"] = kp
        kesif["satir_kesifsel"] = A.kiyas(f"{A.D_ad} − SC-{kp} kanonik (test token'ıyla eşleşmiş; KEŞİFSEL)", Dd, kan[kp], ids, boot, "keşifsel")
    O["token_eslesme_kesifsel"] = kesif

    # ── §4.2 bant ──
    cot_none_maks = max(KN["CoT"][S]["none_orani"] for S in A.SS)
    cot_len_maks = max(KN["CoT"][S]["kirpildi_orani"] for S in A.SS)
    bant = A.bant(TAM["cot_ort"], cot_none_maks, cot_len_maks)
    O["replikasyon"] = {"cot_ort": TAM["cot_ort"], "bant": bant, "ikincil_bant_icinde": BANT["IKINCIL"][0] <= TAM["cot_ort"] <= BANT["IKINCIL"][1],
                        "cot_none_maks": cot_none_maks, "cot_kirpildi_maks": cot_len_maks}

    # ── §4.1 bayraklar ──
    P = TAM["birincil"]
    ik = TAM["ikincil"]
    F = {}
    sc_deltalar = {"kanonik_kc": P["P2"]["delta_ort"], "kanonik_kt": P["P3"]["delta_ort"],
                   "beklenen_kc": ik["D_vs_SCkc_beklenen"]["delta_ort"], "beklenen_kt": ik["D_vs_SCkt_beklenen"]["delta_ort"]}
    F["F1"] = {"var": any(v > ESIK["F1"] for v in sc_deltalar.values()), "deger": sc_deltalar, "esik": ESIK["F1"]}
    F["F2"] = {"var": P["P1"]["delta_ort"] > ESIK["F2"], "deger": P["P1"]["delta_ort"], "esik": ESIK["F2"]}
    F["F3"] = {"var": TAM["cot_ort"] > ESIK["F3"], "deger": TAM["cot_ort"], "esik": ESIK["F3"]}
    net = P["P1"]["b_toplam"] - P["P1"]["c_toplam"]
    if f4_kume is None:
        F["F4"] = {"var": None, "durum": "yapılamadı (Platinum yok)"}
    else:
        b120 = sum(i in f4_kume for S in A.SS for i in P["P1"]["seed"][S]["w_c_ids"])
        c120 = sum(i in f4_kume for S in A.SS for i in P["P1"]["seed"][S]["c_w_ids"])
        pay = (b120 - c120) / net if net > 0 else None
        F["F4"] = {"var": bool(net > 0 and pay is not None and pay >= ESIK["F4"]), "net_wc_toplam": net, "net_wc_f4_kumesi": b120 - c120,
                   "pay": r4(pay), "f4_kume_n": len(f4_kume), "esik": ESIK["F4"]}
    c30 = {i: sum(dogru_mu(p, gold[i]) for p in H.kanonik_dizi(A.havuz, 0, i)) for i in ids}
    hic = [i for i in ids if c30[i] == 0 and not any(cot[S][i] for S in A.SS)]
    f5 = sorted({i for i in hic for S in A.SS if Dd[S][i]})
    F["F5"] = {"var": len(f5) >= ESIK["F5"], "n_problem": len(f5), "ids": f5, "esik": ESIK["F5"], "n_havuz_ve_cot_disi": len(hic),
               "seed_basina": {S: sum(Dd[S][i] for i in hic) for S in A.SS}}
    if A.t4 and a.t4_havuz_disi_esik:
        F["F5"]["kart_esigi"] = a.t4_havuz_disi_esik
        F["F5"]["kart_ihlali"] = len(f5) >= a.t4_havuz_disi_esik
        F["F5"]["var"] = F["F5"]["var"] or F["F5"]["kart_ihlali"]
    siz = A.sizinti_denetimi()
    sd = A.seed_denetimi()
    bd = A.betik_denetimi()
    vm = A.val_metrics_test_anahtari(a.kuru)
    Dk = "T4" if A.t4 else "H01"
    son_none = max((KN[Dk][S].get("son_karar_none", KN[Dk][S]["t1_karar_none"]) for S in A.SS))
    t1_len = max(KN[Dk][S]["t1_kirpildi_ajan"] for S in A.SS)
    kalici = sum(KN["CoT"][S]["kalici_hata"] for S in A.SS) + sum(KN["SC"][h]["kalici_hata"] for h in KN["SC"]) + \
        sum(KN[k][S]["kalici_hata"] for k in ("H01", "T4", "T5") if k in KN for S in A.SS)
    f6 = {"son_karar_none_maks": son_none, "son_karar_none_ihlal": son_none > ESIK["none"],
          "t1_kirpildi_maks": t1_len, "t1_kirpildi_ihlal": t1_len > ESIK["length"],
          "kalici_api_hatasi": kalici, "kalici_ihlal": kalici > 0,
          "sizinti": siz, "sizinti_ihlal": (siz["du_mesaji_altin_cozum_metni"] + siz["du_mesaji_gsm8k_hesap_notu"]) > 0,
          "seed": sd, "seed_ihlal": not sd["tamam"],
          "betik": bd, "betik_ihlal": any(v["sorun"] for v in bd.values()),
          "val_metrics_test_anahtari": vm, "val_metrics_ihlal": bool(vm["bulunan"])}
    F["F6"] = {"var": any(v for k, v in f6.items() if k.endswith("_ihlal")), **f6}
    O["bayraklar"] = F
    bayrak_var = [k for k, v in F.items() if v.get("var")]

    # ── M1–M8 ──
    MT = {}
    MT["M1"] = {"L1_eksi_L0": ik["L1_vs_L0"]["bootstrap"], "L2_eksi_L1": ik["L2_vs_L1"]["bootstrap"],
                "T4_eksi_H01": ik["T4_vs_H01"]["bootstrap"] if A.t4 else "T4 yok"}
    MT["M2"] = {"karar_vs_CoT_ve_SC": {k: {"W→C": v["W→C_toplam"], "C→W": v["C→W_toplam"]} for k, v in mek["karar_gecisleri"].items()},
                "kayit_ici": mek["kayit_ici_toplam"]}
    MT["M3"] = {"bolunmus": {k: ajt["bolunmus"][k] for k in ("cw_n", "cw_payda", "cw_wilson", "wc_n", "wc_payda", "wc_wilson")},
                "oybirligi_cw": [ajt["oybirligi"]["cw_n"], ajt["oybirligi"]["cw_payda"], ajt["oybirligi"]["cw_wilson"]]}
    MT["M4"] = {"modal_benimseme": [mek["uyum_t1"][S]["uyum_orani"] for S in A.SS], "azinlik_uyumu": mek["azinlik_uyum_toplam"]}
    MT["M5"] = {"konum": konum, "token_orani_vs_cot": {k: v["token_orani_vs_cot"] for k, v in MAL.items()},
                "duvar_sn": {k: v["duvar_sn_toplam"] for k, v in MAL.items()}}
    MT["M6"] = {"oracle30_eksi_cot": r4(TAM["oracle30"] - TAM["cot_ort"]), "oracle_gap": {S: orc[S]["gap_tum_turlar"] for S in A.SS},
                "cot_3_3_bozulma_ort": mek["cot_3_3_kumesi"]["bozulma_ort"]}
    MT["M7"] = ({x: {"delta_ort": plat["birincil"][x]["delta_ort"], "n_seed_lehte_anlamli": plat["birincil"][x]["n_seed_lehte_anlamli"],
                     "ci": plat["birincil"][x]["bootstrap"]["ci95_problem"]} for x in ("P1", "P2", "P3")} if plat else
                "yapılamadı — §3.4: Platinum indirilemezse satır 'yapılamadı' raporlanır, K5 etkilenmez")
    # M8 val→test
    val = val_deltalari(A, a)
    m8 = {}
    for ad, test_d in (("P1", P["P1"]["delta_ort"]), ("P2", P["P2"]["delta_ort"]), ("P3", P["P3"]["delta_ort"]),
                       ("P2_beklenen", ik["D_vs_SCkc_beklenen"]["delta_ort"]), ("P3_beklenen", ik["D_vs_SCkt_beklenen"]["delta_ort"]),
                       ("H02_vs_H01", ik["H02_vs_H01"]["delta_ort"]), ("H02_vs_SC3", ik["H02_vs_SC3"]["delta_ort"]),
                       ("H02_vs_SC4", ik["H02_vs_SC4"]["delta_ort"]), ("H02_vs_CoT", ik["H02_vs_CoT"]["delta_ort"]),
                       ("L1_vs_L0", ik["L1_vs_L0"]["delta_ort"]), ("L2_vs_L1", ik["L2_vs_L1"]["delta_ort"])):
        v = val.get(ad)
        m8[ad] = {"val": v, "test": test_d, "isaret_ayni": None if v is None else (math.copysign(1, v) == math.copysign(1, test_d) or v == 0 or test_d == 0),
                  "fark_test_eksi_val": None if v is None else r4(test_d - v)}
    MT["M8"] = m8

    def tam_mi(x):
        if isinstance(x, str):
            return x.startswith("yapılamadı") or x == "T4 yok"
        if isinstance(x, dict):
            return all(tam_mi(v) for k, v in x.items() if k not in ("isaret_ayni", "fark_test_eksi_val", "esdeger_SC_k_beklenen"))
        if isinstance(x, (list, tuple)):
            return all(tam_mi(v) for v in x)
        return x is not None
    MT_tam = {k: tam_mi(v) for k, v in MT.items()}
    O["mekanizma_tablosu"] = MT
    O["mekanizma_tablosu_tam"] = MT_tam

    # ── §5 MEKANİK karar ──
    kos = {
        "A1_her_P_icin_>=2/3_seed_lehte_anlamli_Holm": all(P[x]["n_seed_lehte_anlamli"] >= 2 for x in P),
        "A2_delta_D_CoT_>=+2": P["P1"]["delta_ort"] >= ESIK["A_delta"],
        "A3_delta_D_SCkc_kt_kanonik_ve_beklenen_>=+2": all(v >= ESIK["A_delta"] for v in sc_deltalar.values()),
        "A4_bayrak_yok": not bayrak_var,
    }
    C = bant in ("SARI-alt", "KIRMIZI")
    kos["A5_C_kosulu_yok"] = not C
    aleyhte = any(P[x]["n_seed_aleyhte_anlamli"] >= 2 for x in P)
    akran = mek["kayit_ici_toplam"]["cw"] > mek["kayit_ici_toplam"]["wc"] and ajt["bolunmus"]["cw_n"] > 0
    B_tam = all(MT_tam.values())
    if bant == "ARIZA":
        karar = "ARIZA — boru hattı arızası şüphesi: diğer kollar durur, teşhis; yeniden CoT koşumu = ikinci açılış → dur ve kullanıcıya sor (§4.2)"
    elif C:
        karar = f"C (TEKRARLANAMADI) — CoT replikasyon bandı {bant} (§4.2/§5); D−CoT ve D−SC ölçümleri yine raporlanır"
    elif all(kos[k] for k in ("A1_her_P_icin_>=2/3_seed_lehte_anlamli_Holm", "A2_delta_D_CoT_>=+2", "A3_delta_D_SCkc_kt_kanonik_ve_beklenen_>=+2")):
        karar = "A (GEÇTİ)" if not bayrak_var else f"İNCELE — teşhisli A adayı (bayrak: {', '.join(bayrak_var)}); teşhis sonrası kullanıcıya sor (§4.1)"
    elif not B_tam:
        karar = f"İNCELE — mekanizma tablosu eksik: {[k for k, v in MT_tam.items() if not v]} (B verilmez)"
    elif aleyhte and not akran:
        karar = "İNCELE — D aleyhte anlamlı ama M2–M4 akran kaynaklı bozulmayı göstermiyor (§5)"
    else:
        karar = "B (ANLAŞILDI-GEÇEMEDİ)" + (" — aleyhte anlamlı; akran kaynaklı bozulma M2–M4'te" if aleyhte else "")
        if bayrak_var:
            karar += f" · bayrak teşhisi gerekli: {', '.join(bayrak_var)} (§4.1)"
    O["karar"] = {"mekanik_karar": karar, "kosullar": kos, "C_kosulu": C, "bant": bant, "bayraklar_var": bayrak_var,
                  "aleyhte_anlamli_>=2/3": aleyhte, "akran_bozulma_gosterildi (betik yorumu: kayıt-içi C→W > W→C ∧ bölünmüş ajan C→W > 0)": akran,
                  "B_mekanizma_tablosu_tam": B_tam,
                  "not": "Karar taslağını tahlilci yazar (sonuclar/karar.md); şef kuralı mekanik uygular (§5)."}
    O["sure_sn"] = round(time.time() - t_bas, 1)
    return O


def val_deltalari(A: Analiz, a) -> dict:
    """M8 için val300 Δ'ları (tahlil-tur1-sayilar.json, H02-H03-ozet.json; T4 için CLI)."""
    out = {}
    try:
        T = json.loads((WS / "sonuclar/tahlil-tur1-sayilar.json").read_text(encoding="utf-8"))
        s = [T["seed"][str(S)] for S in (0, 1, 2)]
        out["P1"] = r4(T["toplam"]["delta_t1_vs_cot_ort"])
        out["P2"] = r4(ort(x["sc"]["t1_cagri"]["delta_vs_kanonik"] for x in s))
        out["P3"] = r4(ort(x["sc"]["t1_token"]["delta_vs_kanonik"] for x in s))
        out["P2_beklenen"] = r4(ort(x["sc"]["t1_cagri"]["delta_vs_beklenen"] for x in s))
        out["P3_beklenen"] = r4(ort(x["sc"]["t1_token"]["delta_vs_beklenen"] for x in s))
        out["L1_vs_L0"] = T["bootstrap"]["t0_vs_cot"]["nokta"]
        out["L2_vs_L1"] = T["bootstrap"]["t1_vs_t0"]["nokta"]
        Z = json.loads((WS / "sonuclar/H02-H03-ozet.json").read_text(encoding="utf-8"))["H02"]
        z = [Z[f"s{S}"] for S in (0, 1, 2)]
        out["H02_vs_H01"] = r4(ort(x["delta_H02_H01"] for x in z))
        out["H02_vs_SC3"] = r4(ort(x["sc_cagri_eslesik"]["delta_vs_kanonik"] for x in z))
        out["H02_vs_SC4"] = r4(ort(x["sc_token_eslesik"]["delta_vs_kanonik"] for x in z))
        out["H02_vs_CoT"] = r4(ort(x["vs_cot"]["delta_H02_cot"] for x in z))
    except (FileNotFoundError, KeyError):
        pass
    if A.t4:
        for k, v in (("P1", a.t4_val_d_cot), ("P2", a.t4_val_d_sckc), ("P3", a.t4_val_d_sckt)):
            out[k] = v
        for k in ("P2_beklenen", "P3_beklenen"):
            out.pop(k, None)
    return out


# ───────────────────────────── kuru koşu doğrulaması ─────────────────────────────
def tahlil_dogrula(O: dict) -> list[dict]:
    """Kuru koşu (val300 = H01/CoT/SC val kayıtları) sayılarını tahlil-tur1-sayilar.json ve H02-H03-ozet.json ile karşılaştırır."""
    T = json.loads((WS / "sonuclar/tahlil-tur1-sayilar.json").read_text(encoding="utf-8"))
    Z = json.loads((WS / "sonuclar/H02-H03-ozet.json").read_text(encoding="utf-8"))["H02"]
    S3 = O["tam"]
    out = []

    def ek(ad, bek, olc, tol=1e-4):
        ok = (bek == olc) if not isinstance(bek, float) and not isinstance(olc, float) else \
            (bek is not None and olc is not None and abs(float(bek) - float(olc)) <= tol)
        out.append({"ad": ad, "tahlil_tur1": bek, "k5_analiz": olc, "esit": bool(ok), "tolerans": tol})
    P, ik, mk = S3["birincil"], S3["ikincil"], O["gecis_mekanizma"]
    for S in (0, 1, 2):
        t = T["seed"][str(S)]
        ek(f"s{S} acc H01 t1", t["acc"]["t1"], S3["acc"]["H01"]["seed"][S])
        ek(f"s{S} acc tur-0 SC-3", t["acc"]["t0"], S3["acc"]["H01_t0_SC3"]["seed"][S])
        ek(f"s{S} acc CoT", t["acc_cot"], S3["acc"]["CoT"]["seed"][S])
        m = t["mcnemar_vs_cot"]["t1"]
        ek(f"s{S} P1 b/c", [m["b_wc"], m["c_cw"]], [P["P1"]["seed"][S]["b_wc"], P["P1"]["seed"][S]["c_cw"]])
        ek(f"s{S} P1 p_cc", m["p_cc"], P["P1"]["seed"][S]["p_cc"], 1e-6)
        ek(f"s{S} P1 p_binom", m["p_binom"], P["P1"]["seed"][S]["p_binom"], 1e-6)
        ek(f"s{S} P1 W→C ids", m["w_c_ids"], P["P1"]["seed"][S]["w_c_ids"])
        for x, kk in (("P2", "t1_cagri"), ("P3", "t1_token")):
            sc = t["sc"][kk]
            ek(f"s{S} {x} k", sc["k"], int(P[x]["ad"].split("SC-")[1].split()[0]))
            ek(f"s{S} {x} acc SC kanonik", sc["acc_sc_kanonik"], P[x]["seed"][S]["acc_ref"])
            ek(f"s{S} {x} Δ kanonik", sc["delta_vs_kanonik"], P[x]["seed"][S]["delta"], 1e-4 + 1e-9)
            ek(f"s{S} {x} b/c kanonik", [sc["mcnemar_vs_kanonik"]["b_wc"], sc["mcnemar_vs_kanonik"]["c_cw"]],
               [P[x]["seed"][S]["b_wc"], P[x]["seed"][S]["c_cw"]])
            bk = "D_vs_SCkc_beklenen" if x == "P2" else "D_vs_SCkt_beklenen"
            ek(f"s{S} {x} acc SC beklenen", sc["acc_sc_beklenen"], ik[bk]["seed"][S]["acc_ref"])
        ek(f"s{S} kayıt içi t0→t1 b/c", [t["karar_t0_t1"]["b_wc"], t["karar_t0_t1"]["c_cw"]],
           [mk["kayit_ici_t0_t1"][S]["b_wc"], mk["kayit_ici_t0_t1"][S]["c_cw"]])
        for g in ("tum", "oybirligi", "bolunmus"):
            ek(f"s{S} ajan t0→t1 {g}", t["ajan"][g], {k: mk["ajan_t0_t1"]["seed"][S][g][k] for k in ("cw_n", "cw_payda", "wc_n", "wc_payda")})
        ek(f"s{S} kararlı-doğru bozulma", t["kararli286_bozulma"]["ids"], mk["cot_3_3_kumesi"]["bozulma"][S]["ids"])
        ek(f"s{S} uyum t1", t["uyum"]["uyum_orani_t1"], mk["uyum_t1"][S]["uyum_orani"])
        ek(f"s{S} azınlık uyumu t1", t["uyum"]["azinlik_uyum_orani_t1"], mk["uyum_t1"][S]["azinlik_uyum_orani"])
        ek(f"s{S} oracle", t["oracle"]["oran"], mk["oracle"][S]["oracle_tum_turlar"])
        ek(f"s{S} oracle gap t1", t["oracle"]["gap_t1"], mk["oracle"][S]["gap_tum_turlar"])
        if "H1" in mk:
            for tt in ("t0", "t1", "t2"):
                ek(f"s{S} H-1 {tt}", t["H1"][tt]["h1_oran"], mk["H1"][S][tt]["h1_oran"])
                ek(f"s{S} H-1b {tt}", t["H1"][tt]["h1b_oran"], mk["H1"][S][tt]["h1b_oran"])
        ek(f"s{S} kırpılma t0 (ajan çağrısı)", t["kirpilma"]["t0"], round(O["kirpilma_none"]["H01"][S]["t0_kirpildi_ajan"] * 900))
        ek(f"s{S} token/problem ana", t["maliyet"]["token_per_problem_ana"], O["maliyet"]["H01 (t≤1, ana)"]["token_seed"][S], 0.06)
        z = Z[f"s{S}"]
        ek(f"s{S} H02 acc", z["acc_H02"], S3["acc"]["H02"]["seed"][S])
        ek(f"s{S} H02 − H01", z["delta_H02_H01"], ik["H02_vs_H01"]["seed"][S]["delta"], 1e-4 + 1e-9)
        ek(f"s{S} H02 − SC-3 kanonik", z["sc_cagri_eslesik"]["delta_vs_kanonik"], ik["H02_vs_SC3"]["seed"][S]["delta"], 1e-4 + 1e-9)
        ek(f"s{S} H02 − SC-4 kanonik", z["sc_token_eslesik"]["delta_vs_kanonik"], ik["H02_vs_SC4"]["seed"][S]["delta"], 1e-4 + 1e-9)
        ek(f"s{S} H02 − CoT", z["vs_cot"]["delta_H02_cot"], ik["H02_vs_CoT"]["seed"][S]["delta"], 1e-4 + 1e-9)
    ek("H-1 CoT tabanı", T["H1_cot_taban"]["h1_oran"], mk.get("H1_cot_taban", {}).get("h1_oran"))
    ek("H-1b CoT tabanı", T["H1_cot_taban"]["h1b_oran"], mk.get("H1_cot_taban", {}).get("h1b_oran"))
    ek("seed tekil (debate)", T["denetim"]["seed_tekil"], O["bayraklar"]["F6"]["seed"]["debate_tekil_seed"])
    ek("seed çakışma", T["denetim"]["seed_cakisma"], O["bayraklar"]["F6"]["seed"]["kesisim"])
    # bootstrap: P1 aynı rng akışı → birebir; diğerleri ortak indeksle (tahlil ardışık akış) → MC payı ±0.002
    for ad, kk, tol in (("P1 (t1_vs_cot)", "t1_vs_cot", 1e-4), ("L1−L0 (t0_vs_cot)", "t0_vs_cot", 0.002),
                        ("L2−L1 (t1_vs_t0)", "t1_vs_t0", 0.002), ("P2 (t1_vs_sc_cagri)", "t1_vs_sc_cagri", 0.002),
                        ("P3 (t1_vs_sc_token)", "t1_vs_sc_token", 0.002)):
        kaynak = {"t1_vs_cot": P["P1"], "t0_vs_cot": ik["L1_vs_L0"], "t1_vs_t0": ik["L2_vs_L1"], "t1_vs_sc_cagri": P["P2"],
                  "t1_vs_sc_token": P["P3"]}[kk]["bootstrap"]
        ek(f"bootstrap {ad} nokta", T["bootstrap"][kk]["nokta"], kaynak["nokta"], 1e-4)
        for j in (0, 1):
            ek(f"bootstrap {ad} GA[{j}]", T["bootstrap"][kk]["ci95_problem"][j], kaynak["ci95_problem"][j], tol)
            ek(f"bootstrap {ad} iki-düzey GA[{j}]", T["bootstrap"][kk]["ci95_iki_duzey_B2000"][j], kaynak["ci95_iki_duzey_B2000"][j],
               1e-4 if kk == "t1_vs_cot" else 0.004)
    return out


# ───────────────────────────── yazım ─────────────────────────────
def f(x, nd=2, isaret=True):
    if x is None:
        return "—"
    return (f"{x * 100:+.{nd}f}" if isaret else f"{x * 100:.{nd}f}")


def md_yaz(O: dict, kuru: bool) -> str:
    T, P, ik = O["tam"], O["tam"]["birincil"], O["tam"]["ikincil"]
    L = []
    if kuru:
        L += ["# ⚠ KURU KOŞU — k5_analiz.py doğrulaması (val300 kayıtları test yerine beslendi)", "",
              "> **Bu dosya GERÇEK K5 SONUCU DEĞİLDİR.** Girdi: val300 CoT/SC havuzu/H01 kayıtları (k5_birlestir.py ile tek parçalı "
              "birleşik dizinlere dönüştürüldü). Amaç: betiğin bütün yollarının çalıştığını ve tahlil-tur1 sayılarını yeniden ürettiğini "
              "göstermek. Platinum satırları val'de anlamsızdır: yerine *vekil* küme (7 altın-şüpheli çıkarılmış) kullanıldı. "
              "Bant/bayrak/karar satırları val verisiyle mekanik olarak doldu ve **hiçbir karar dayanağı değildir**.", ""]
    else:
        L += ["# K5 Test Analizi — test1319 × 3 seed (on-kayit-K5 v1.0)", ""]
    L += [f"*{O['zaman']}* · {O['kip']} · `k5_analiz.py` sha256 `{O['betik_sha256'][:12]}…` · on-kayıt sha256 `{O['on_kayit_sha256'][:12]}…` · "
          f"split `{O['split']}` (n={O['n']}, sha256 `{O['split_sha256'][:12]}…`) · süre {O['sure_sn']} s", "",
          f"## 0. MEKANİK KARAR (§5): **{O['karar']['mekanik_karar']}**", "",
          "| koşul | sonuç |", "|---|---|"]
    for k, v in O["karar"]["kosullar"].items():
        L.append(f"| {k} | {'✓' if v else '✗'} |")
    L += [f"| C koşulu (bant {O['karar']['bant']}) | {'VAR' if O['karar']['C_kosulu'] else 'yok'} |",
          f"| bayraklar | {', '.join(O['karar']['bayraklar_var']) or 'yok'} |",
          f"| mekanizma tablosu M1–M8 tam | {'✓' if O['karar']['B_mekanizma_tablosu_tam'] else '✗ ' + str([k for k, v in O['mekanizma_tablosu_tam'].items() if not v])} |",
          f"| aleyhte anlamlı (≥2/3 seed) | {O['karar']['aleyhte_anlamli_>=2/3']} |", "",
          f"Birincil debate kolu D = **{O['birincil_debate_kolu']}**; k_c/k_t = {O['k_c_k_t']['D']} (val300 kaydından).", ""]
    L += ["## 1. Doğruluk (seed başına, ort ± std)", "", "| kol | s0 | s1 | s2 | ort ± std |", "|---|---|---|---|---|"]
    for ad, v in T["acc"].items():
        L.append(f"| {ad} | " + " | ".join(f"{x:.4f}" for x in v["seed"]) + f" | {v['ort']:.4f} ± {v['std']:.4f} |")
    L += ["", "## 2. Birincil aile (§3.2; Holm m=3 seed içinde; 'lehte anlamlı' = b>c ∧ p_Holm<0.05)", "",
          "| P | karşılaştırma | Δ s0/s1/s2 (puan) | Δ ort | b/c (seed) | p_χ²cc (seed) | p_Holm (seed) | p_binom (seed) | lehte anlamlı | GA %95 problem | GA iki-düzey |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in ("P1", "P2", "P3"):
        s = P[x]["seed"]
        L.append(f"| {x} | {P[x]['ad']} | " + " / ".join(f(s[S]['delta']) for S in (0, 1, 2)) + f" | **{f(P[x]['delta_ort'])}** | "
                 + " · ".join(f"{s[S]['b_wc']}/{s[S]['c_cw']}" for S in (0, 1, 2)) + " | "
                 + " · ".join(f"{s[S]['p_cc']:.3f}" for S in (0, 1, 2)) + " | " + " · ".join(f"{s[S]['p_holm']:.3f}" for S in (0, 1, 2)) + " | "
                 + " · ".join(f"{s[S]['p_binom']:.3f}" for S in (0, 1, 2)) + f" | {P[x]['n_seed_lehte_anlamli']}/3 | "
                 + f"[{f(P[x]['bootstrap']['ci95_problem'][0])}, {f(P[x]['bootstrap']['ci95_problem'][1])}] | "
                 + f"[{f(P[x]['bootstrap']['ci95_iki_duzey_B2000'][0])}, {f(P[x]['bootstrap']['ci95_iki_duzey_B2000'][1])}] |")
    L += ["", "## 3. İkincil satırlar (düzeltmesiz, keşifsel; karar vermez)", "",
          "| satır | Δ s0/s1/s2 | Δ ort | b/c toplam | GA %95 problem |", "|---|---|---|---|---|"]
    for k, x in ik.items():
        L.append(f"| {x['ad']} | " + " / ".join(f(d) for d in x["delta_seed"]) + f" | {f(x['delta_ort'])} | "
                 + (f"{x['b_toplam']}/{x['c_toplam']}" if "b_toplam" in x else "(beklenen)") + " | "
                 + f"[{f(x['bootstrap']['ci95_problem'][0])}, {f(x['bootstrap']['ci95_problem'][1])}] |")
    tk = O["token_eslesme_kesifsel"]
    L += ["", f"Token eşleşmesi: test {tk['test_token_per_problem']} vs val {tk['val_token_per_problem']} token/problem (oran {tk['oran']})"
          + (f" → **keşifsel SC-{tk['SC_k_prime']}** satırı: Δ {f(tk['satir_kesifsel']['delta_ort'])}" if "SC_k_prime" in tk else " → ≤ %25, SC-k′ satırı yok."), ""]
    L += ["### SC-k eğrisi (k = 1..30)", "", "| k | kanonik ort (s0/s1/s2) | beklenen | CoT − beklenen |", "|---|---|---|---|"]
    for e in T["sc_egrisi"]:
        L.append(f"| {e['k']} | {e['kanonik_ort']:.4f} ({' / '.join(f'{x:.4f}' for x in e['kanonik_seed'])}) | {e['beklenen']:.4f} | {f(e['cot_eksi_beklenen'])} |")
    mk = O["gecis_mekanizma"]
    L += ["", "## 4. Geçişler ve mekanizma (§3.3)", "", "**Karar düzeyi (D):**", "", "| kıyas | seed | W→C | C→W | W→C id | C→W id |", "|---|---|---|---|---|---|"]
    for ad, v in mk["karar_gecisleri"].items():
        for S in (0, 1, 2):
            x = v["seed"][S]
            L.append(f"| {ad} | s{S} | {x['W→C']} | {x['C→W']} | {', '.join(x['W→C_ids'][:12])}{' …' if len(x['W→C_ids']) > 12 else ''} | "
                     f"{', '.join(x['C→W_ids'][:12])}{' …' if len(x['C→W_ids']) > 12 else ''} |")
        L.append(f"| {ad} | **toplam** | **{v['W→C_toplam']}** | **{v['C→W_toplam']}** | | |")
    for S in (0, 1, 2):
        x = mk["kayit_ici_t0_t1"][S]
        L.append(f"| kayıt içi t0→t1 | s{S} | {x['b_wc']} | {x['c_cw']} | {', '.join(x['w_c_ids'])} | {', '.join(x['c_w_ids'])} |")
    L.append(f"| kayıt içi t0→t1 | **toplam** | **{mk['kayit_ici_toplam']['wc']}** | **{mk['kayit_ici_toplam']['cw']}** | | |")
    at = mk["ajan_t0_t1"]["toplam"]
    L += ["", "**Ajan düzeyi t0→t1 (3 seed toplamı; Wilson %95):**", "", "| dilim | C→W | W→C |", "|---|---|---|"]
    for g in ("tum", "oybirligi", "bolunmus"):
        x = at[g]
        L.append(f"| {g} | {x['cw_n']}/{x['cw_payda']} = {f(x['cw_oran'], isaret=False)}% {x['cw_wilson']} | {x['wc_n']}/{x['wc_payda']} = {f(x['wc_oran'], isaret=False)}% {x['wc_wilson']} |")
    L += ["", f"Uyum (t1, modal benimseme): {[mk['uyum_t1'][S]['uyum_orani'] for S in (0, 1, 2)]}; azınlık uyumu toplam "
          f"{mk['azinlik_uyum_toplam']['pay_payda'][0]}/{mk['azinlik_uyum_toplam']['pay_payda'][1]} = {mk['azinlik_uyum_toplam']['oran']}.",
          f"Oracle (tüm turlar) / gap: " + "; ".join(f"s{S} {mk['oracle'][S]['oracle_tum_turlar']} / {f(mk['oracle'][S]['gap_tum_turlar'])}" for S in (0, 1, 2))
          + f" · oracle@30 (havuz) {T['oracle30']} → oracle@30 − CoT = {f(T['oracle30'] - T['cot_ort'])}.",
          f"CoT 3/3 doğru kümesi n={mk['cot_3_3_kumesi']['n']}; D bozulması " + "; ".join(
              f"s{S} {mk['cot_3_3_kumesi']['bozulma'][S]['n']} {mk['cot_3_3_kumesi']['bozulma'][S]['wilson']}" for S in (0, 1, 2)) + ".", ""]
    if "H1" in mk:
        L += ["**H-1 / H-1b (D ajanları; tanım metrikler.py v2.1):**", "", "| seed | tur | H-1 | H-1b |", "|---|---|---|---|"]
        for S in (0, 1, 2):
            for t, x in mk["H1"][S].items():
                L.append(f"| s{S} | {t} | {f(x['h1_oran'], isaret=False)}% | {f(x['h1b_oran'], isaret=False)}% |")
        L += [f"CoT tabanı: H-1 {f(mk['H1_cot_taban']['h1_oran'], isaret=False)}%, H-1b {f(mk['H1_cot_taban']['h1b_oran'], isaret=False)}%.", ""]
    L += ["## 5. Maliyet ekseni ve maliyet-doğruluk düzlemi (§3.3, M5)", "",
          "| kol | çağrı/problem | token/problem (girdi + çıktı) | token / CoT | duvar (s, 3 seed) |", "|---|---|---|---|---|"]
    for ad, v in O["maliyet"].items():
        L.append(f"| {ad} | {v['cagri_per_problem']} | {v['token_per_problem']} ({v['girdi_per_problem']} + {v['cikti_per_problem']}) | "
                 f"{v['token_orani_vs_cot']} | {v['duvar_sn_toplam']} |")
    L += ["", "| kol | acc | SC aynı çağrı k → Δ (beklenen) | SC aynı token k (test ölçümü) → Δ | eşdeğer SC-k |", "|---|---|---|---|---|"]
    for ad, v in O["sc_egrisine_gore_konum"].items():
        L.append(f"| {ad} | {v['acc']:.4f} | k={v['SC_ayni_cagri_k']} → {f(v['delta_vs_SC_ayni_cagri_beklenen'])} | "
                 f"k={v['SC_ayni_token_k_test_olcumu']} → {f(v['delta_vs_SC_ayni_token_beklenen'])} | {v['esdeger_SC_k_beklenen']} |")
    L += ["", "## 6. Kırpılma ve None (rol × tur)", "", "```", json.dumps(O["kirpilma_none"], ensure_ascii=False), "```", "",
          "## 7. Platinum (§3.4; ikincil, karar vermez)", ""]
    if "birincil" in O["platinum"]:
        PL = O["platinum"]
        L += [f"Küme: {PL['etiket']} · n={PL['n']} · çıkarılan {PL['kaynak']['n_cikarilan']} · yeniden etiket {PL['kaynak']['n_yeniden_etiket']}", "",
              "| satır | Δ s0/s1/s2 | Δ ort | lehte anlamlı | GA %95 |", "|---|---|---|---|---|"]
        for x in ("P1", "P2", "P3"):
            p = PL["birincil"][x]
            L.append(f"| {x} {p['ad']} | " + " / ".join(f(d) for d in p["delta_seed"]) + f" | {f(p['delta_ort'])} | {p['n_seed_lehte_anlamli']}/3 | "
                     f"[{f(p['bootstrap']['ci95_problem'][0])}, {f(p['bootstrap']['ci95_problem'][1])}] |")
        for k, p in PL["ikincil"].items():
            L.append(f"| {p['ad']} | " + " / ".join(f(d) for d in p["delta_seed"]) + f" | {f(p['delta_ort'])} | — | "
                     f"[{f(p['bootstrap']['ci95_problem'][0])}, {f(p['bootstrap']['ci95_problem'][1])}] |")
        L.append(f"| CoT ort (Platinum etiketleri) | | {PL['cot_ort']} | | |")
    else:
        L.append(O["platinum"]["durum"])
    R_ = O["replikasyon"]
    L += ["", "## 8. CoT replikasyon bandı (§4.2) ve kırmızı bayraklar (§4.1)", "",
          f"CoT ort **{R_['cot_ort']}** → bant **{R_['bant']}** (ikincil bant [0.832, 0.941] içinde: {R_['ikincil_bant_icinde']}; "
          f"None maks {R_['cot_none_maks']}, kırpılma maks {R_['cot_kirpildi_maks']}).", "", "| bayrak | var mı | ayrıntı |", "|---|---|---|"]
    for k, v in O["bayraklar"].items():
        ay = {x: y for x, y in v.items() if x not in ("var", "ids", "sizinti", "seed", "betik", "val_metrics_test_anahtari")}
        L.append(f"| {k} | {'**VAR**' if v.get('var') else ('—' if v.get('var') is None else 'yok')} | `{json.dumps(ay, ensure_ascii=False)[:400]}` |")
    F6 = O["bayraklar"]["F6"]
    L += ["", f"F6 ayrıntı — sızıntı: `{json.dumps({k: v for k, v in F6['sizinti'].items() if k != 'not'}, ensure_ascii=False)}`; "
          f"seed: `{json.dumps(F6['seed'], ensure_ascii=False)}`; betik: `{json.dumps(F6['betik'], ensure_ascii=False)}`; "
          f"val metrics test_ anahtarı: `{json.dumps(F6['val_metrics_test_anahtari'], ensure_ascii=False)}`.", "",
          "## 9. Mekanizma tablosu M1–M8 (§5)", "", "| # | tam | özet |", "|---|---|---|"]
    for k, v in O["mekanizma_tablosu"].items():
        L.append(f"| {k} | {'✓' if O['mekanizma_tablosu_tam'][k] else '✗'} | `{json.dumps(v, ensure_ascii=False)[:600]}` |")
    L += ["", "M8 (val → test Δ, puan):", "", "| satır | val | test | işaret aynı | test − val |", "|---|---|---|---|---|"]
    for k, v in O["mekanizma_tablosu"]["M8"].items():
        L.append(f"| {k} | {f(v['val'])} | {f(v['test'])} | {v['isaret_ayni']} | {f(v['fark_test_eksi_val'])} |")
    if "dogrulama" in O:
        d = O["dogrulama"]
        L += ["", f"## 10. Kuru koşu doğrulaması: tahlil-tur1 sayılarının yeniden üretimi — {sum(x['esit'] for x in d)}/{len(d)} eşit", "",
              "| ölçüm | tahlil-tur1 | k5_analiz | eşit | tol |", "|---|---|---|---|---|"]
        for x in d:
            L.append(f"| {x['ad']} | `{json.dumps(x['tahlil_tur1'], ensure_ascii=False)[:80]}` | `{json.dumps(x['k5_analiz'], ensure_ascii=False)[:80]}` | "
                     f"{'✓' if x['esit'] else '✗'} | {x['tolerans']} |")
        if "dogru_tutarlilik" in O:
            L += ["", f"Kayıttaki `dogru` = karardan yeniden hesap: `{json.dumps(O['dogru_tutarlilik'], ensure_ascii=False)}`"]
    L += ["", "*Ayrı adım (§7.6): `scripts/hata_kirilim.py` test kayıtlarında (CoT ve D, önce/sonra).*", ""]
    return "\n".join(L)


def leaderboard_yaz(O: dict, cikti: Path, kuru: bool):
    T = O["tam"]
    mal = O["maliyet"]
    satir = []
    harita = {"CoT": "CoT", "H01": "H01 (t≤1, ana)", "H01_t0_SC3": "H01_t0 (SC-3 iç)", "H02": "H02"}
    if O["birincil_debate_kolu"] != "H01":
        harita[O["birincil_debate_kolu"]] = next((k for k in mal if k.startswith("T4")), None)
    cot = T["acc"]["CoT"]["ort"]
    tok_or = mal["SC-havuz(10)"]["ornek_basina_token"]
    for ad, v in T["acc"].items():
        if ad.startswith("SC-"):
            k = int(ad[3:])
            cg, tk = k, round(k * tok_or, 1)
        else:
            m = mal.get(harita.get(ad) or "", {})
            cg, tk = m.get("cagri_per_problem"), m.get("token_per_problem")
        satir.append({"kol": ad, "acc_s0": v["seed"][0], "acc_s1": v["seed"][1], "acc_s2": v["seed"][2], "ort": v["ort"], "std": v["std"],
                      "n_seed": 3, "n_problem": O["n"], "delta_vs_cot_puan": round((v["ort"] - cot) * 100, 2),
                      "cagri_per_problem": cg, "token_per_problem": tk})
    with open(cikti / "test-leaderboard.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(satir[0]))
        w.writeheader(); w.writerows(satir)
    L = (["# ⚠ KURU KOŞU — test leaderboard biçim denemesi (val300 verisi; GERÇEK SONUÇ DEĞİL)", ""] if kuru else
         ["# Test Leaderboard — test1319 × 3 seed (K5, bir kez)", ""])
    L += [f"*{O['zaman']}* · `k5_analiz.py` · SC-k satırları kanonik (§3.4); k>10'da seed'ler örtüşür, std küçük çıkar.", "",
          "| kol | s0 | s1 | s2 | ort ± std | Δ vs CoT (puan) | çağrı/problem | token/problem |", "|---|---|---|---|---|---|---|---|"]
    for s in satir:
        L.append(f"| {s['kol']} | {s['acc_s0']:.4f} | {s['acc_s1']:.4f} | {s['acc_s2']:.4f} | {s['ort']:.4f} ± {s['std']:.4f} | "
                 f"{s['delta_vs_cot_puan']:+.2f} | {s['cagri_per_problem']} | {s['token_per_problem']} |")
    (cikti / "test-leaderboard.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=sorted(SPLITLER))
    ap.add_argument("--cot", nargs=3, required=True, help="CoT S=0,1,2 (birleşik) dizinleri")
    ap.add_argument("--sc", nargs=3, required=True, help="SC havuzu P=9,10,11 (birleşik) dizinleri")
    ap.add_argument("--h01", nargs=3, required=True, help="H01 S=0,1,2 (birleşik) dizinleri")
    ap.add_argument("--t4", nargs=3, default=None); ap.add_argument("--t4-ad", default="T4")
    ap.add_argument("--t4-kc", type=int, default=None); ap.add_argument("--t4-kt", type=int, default=None)
    ap.add_argument("--t4-val-token", type=float, default=None)
    ap.add_argument("--t4-val-d-cot", type=float, default=None); ap.add_argument("--t4-val-d-sckc", type=float, default=None)
    ap.add_argument("--t4-val-d-sckt", type=float, default=None); ap.add_argument("--t4-havuz-disi-esik", type=int, default=None)
    ap.add_argument("--t5", nargs=3, default=None); ap.add_argument("--t5-ad", default="T5")
    ap.add_argument("--t5-kc", type=int, default=None); ap.add_argument("--t5-kt", type=int, default=None)
    ap.add_argument("--platinum-ids", default="data/splits/test_platinum_ids.json")
    ap.add_argument("--platinum-gold", default="data/splits/test_platinum_gold.json")
    ap.add_argument("--platinum-yok", action="store_true")
    ap.add_argument("--cikti", default="sonuclar")
    ap.add_argument("--kuru", action="store_true", help="val kayıtlarıyla kuru koşu (gerçek sonuç değil)")
    ap.add_argument("--dogrula-tahlil", action="store_true", help="kuru koşuda tahlil-tur1 sayılarıyla karşılaştır")
    ap.add_argument("--h1-atla", action="store_true")
    ap.add_argument("--ikinci-kez-beyanli", action="store_true", help="GERÇEK kipte ikinci analiz (D1 beyanı zorunlu)")
    a = ap.parse_args()
    cikti = dizin(a.cikti)
    if a.split == "test1319":
        if a.kuru:
            print("[k5_analiz] RED: test1319 kuru koşu olamaz", file=sys.stderr); return 2
        if not KILIT.exists():
            print(f"[k5_analiz] RED: test kilidi kapalı ({KILIT} yok)", file=sys.stderr); return 2
        if (cikti / "k5-analiz.json").exists() and not a.ikinci_kez_beyanli:
            print("[k5_analiz] RED: analiz zaten koşulmuş (§6.2 bir kez). İkinci koşum yalnız --ikinci-kez-beyanli ile ve D1 beyanıyla.",
                  file=sys.stderr); return 2
    else:
        if not a.kuru:
            print("[k5_analiz] RED: test dışı split yalnız --kuru ile (kuru koşu)", file=sys.stderr); return 2
        if "_kuru-kosu" not in str(cikti):
            print("[k5_analiz] RED: kuru koşu çıktısı sonuclar/_kuru-kosu altında olmalı", file=sys.stderr); return 2
    if a.t4 and (a.t4_kc is None or a.t4_kt is None):
        print("[k5_analiz] RED: --t4 için --t4-kc/--t4-kt (val kaydından, §0) zorunlu", file=sys.stderr); return 2
    if a.platinum_yok:
        a.platinum_ids = None
    elif a.platinum_ids and not dizin(a.platinum_ids).exists():
        a.platinum_ids = None
    cikti.mkdir(parents=True, exist_ok=True)
    O = calistir(a)
    if a.kuru and a.dogrula_tahlil:
        O["dogrulama"] = tahlil_dogrula(O)
    if a.kuru:
        O["dogru_tutarlilik"] = kayit_dogru_tutarliligi(a)
    js = json.dumps(O, ensure_ascii=False, indent=1, default=str)
    (cikti / "k5-analiz.json").write_text(js, encoding="utf-8")
    (cikti / "k5-test-sayilar.json").write_text(js, encoding="utf-8")
    (cikti / "k5-analiz.md").write_text(md_yaz(O, a.kuru), encoding="utf-8")
    leaderboard_yaz(O, cikti, a.kuru)
    print(f"[k5_analiz] {O['kip']} · karar: {O['karar']['mekanik_karar']} · süre {O['sure_sn']} s → {cikti}")
    if "dogrulama" in O:
        d = O["dogrulama"]
        print(f"[k5_analiz] tahlil-tur1 yeniden üretimi: {sum(x['esit'] for x in d)}/{len(d)} eşit")
        for x in d:
            if not x["esit"]:
                print(f"   ✗ {x['ad']}: tahlil {x['tahlil_tur1']} · k5 {x['k5_analiz']}")
    return 0


def kayit_dogru_tutarliligi(a) -> dict:
    """Kayıttaki `dogru` = degerlendir.dogru_mu(karar, split gold) mı? (kuru koşuda raporlanır)."""
    veri = {json.loads(s)["id"]: json.loads(s)["gold"] for s in open(SPLITLER[a.split], encoding="utf-8") if s.strip()}
    out = {}
    for S, p in enumerate(a.cot):
        R = oku_jsonl(dizin(p) / "predictions.jsonl")
        out[f"cot_s{S}_uyusmaz"] = sum(bool(r["dogru"]) != dogru_mu(r["pred"], veri[r["id"]]) for r in R)
    for S, p in enumerate(a.h01):
        R = oku_jsonl(dizin(p) / "predictions.jsonl")
        out[f"h01_s{S}_uyusmaz"] = sum(bool(r["dogru_t1"]) != dogru_mu(r["karar_cogunluk_t1"], veri[r["id"]]) for r in R) + \
            sum(bool(a_["dogru"]) != dogru_mu(a_["pred"], veri[r["id"]]) for r in R for t in r["turlar"] for a_ in t["ajanlar"])
    for j, p in enumerate(a.sc):
        R = oku_jsonl(dizin(p) / "predictions.jsonl")
        out[f"sc_p{9 + j}_uyusmaz"] = sum(bool(r["dogru"]) != dogru_mu(r["pred"], veri[r["id"]]) for r in R)
    return out


if __name__ == "__main__":
    sys.exit(main())
