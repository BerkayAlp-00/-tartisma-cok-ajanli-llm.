#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ek_analiz.py — notlar/on-kayit-ek.md v1.0 (BAĞLAYICI) §4–§8: EK kolların (E1 H07 ToT; E2a H04-test; E2 H08) TEK analiz betiği.
LLM çağrısı yok. EK TEST AÇILMADAN ÖNCE yazıldı ve val300 kuru koşusuyla (sahte ek-kol kayıtları) sınandı.

Sıra (biri tutmazsa analiz KOŞMAZ, rc=3):
  (1) REGRESYON — k5_analiz.calistir() mevcut CoT/SC/H01 kayıtlarıyla yeniden koşulur ve referans JSON'a karşı (test:
      sonuclar/k5-analiz.json; val kuru: sonuclar/_kuru-kosu/k5-analiz.json) P1–P3 (seed başına acc/Δ/b/c/p_cc/p_Holm,
      bootstrap nokta+GA), L1−L0, L2−L1, SC-k eğrisi (k=1..30 kanonik+beklenen), acc tablosu, H-1/H-1b (CoT tabanı, H01
      t0/t1 seed başına), mekanik karar alanında 4 ondalık EŞİTLİK aranır. Val kuru koşusunda ek olarak
      k5_analiz.tahlil_dogrula (tahlil-tur1) ve tahlil-tur2 H04/H05 sayıları (Δ vs H01, b/c, bootstrap GA — tahlil_tur2.bootstrap
      aynı rng akışı; H-1/H-1b t1; Judge H-1) yeniden üretilir.
  (2) EK KOLLAR — Aile E1 (m=3, seed içinde Holm): Q1 ToT − CoT, Q2 H01 − ToT, Q3 ToT − SC-k_t^ToT (kanonik).
      Aile E2 (m=4): R1 H08 − CoT, R2 H08 − SC-8, R3 H08 − SC-k_t^H08, R4 H08 − H01. "Lehte anlamlı" = b > c ∧ p_Holm < 0.05.
      İkincil (düzeltmesiz): ToT − SC-1, H02 − ToT, H08 − ToT, H04-test − H01 (Critic payı), H08 − H04-test (Judge payı),
      beklenen SC-k satırları; Platinum alt kümesi (test); val → test tablosu (--val-json).
      Sınıflar (yalnız tanımlayıcı; K5 kararını değiştirmez): H07 güçlü/zayıf/ayırt edilemez (Q1); H08 TAM MİMARİ ÜSTÜN
      (R1–R3, K5 §5 A1–A4 aynısı) ve R4 sınıfı ROLLER KATKI VERMEZ / ROLLER ZARAR VERİR.
      Görülmemiş-iyi (§7): F1, F2, F4 (test, Platinum), F5, F6 + kart eşikleri. Mekanizma: ToT uzman uyumu, H08 zinciri
      (L1 → L2 → L2c → L2cj), Judge ezme/havuz dışı/yanlış onay, Critic yanlış alarm, ajan t0→t1. Maliyet-doğruluk düzlemi.
      Kurgusal hata (§6): metrikler.h1 / h1b_aritmetik (DONMUŞ) — CoT, H01 (regresyondan), ToT (baglam None), H04-test t0/t1
      (debate baglam kuralı), H08 Judge (baglam = üç tur-1 content'i); H-ana-1/2/3, oracle gap, Critic yanlış alarm, Judge
      yanlış onay.
k eşleşmesi (§0): k_c^ToT = 1, k_c^H08 = 8; k_t = round(val token/problem ÷ 371.5) ∈ [1, 30] VAL kaydından. Test kipinde
--tot-kt ve --h08-kt ZORUNLU (§10 ek satırı); val kipinde kayıttan hesaplanır.

Kullanım (WS kökünden):
  KURU KOŞU (val300, sahte ek kayıtlarıyla; gerçek sonuç DEĞİL) — scripts/ek_kuru_kosu.py bunu çağırır:
    env/.venv/bin/python -I scripts/ek_analiz.py --split val300 --kuru --cikti sonuclar/_kuru-kosu-ek \\
      --cot <3> --sc <3> --h01 <3> --tot <3> --h04t <3> --h08 <3> [--sahte-beyan]
  TEST K5 REGRESYONU (yalnız adım 1; ek kayıt gerekmez):
    env/.venv/bin/python -I scripts/ek_analiz.py --split test1319 --yalniz-regresyon --cikti sonuclar/_kuru-kosu-ek --cot ... --sc ... --h01 ...
  GERÇEK (analiz anı, ek kilit açıkken, birleşik dizinlerle, BİR KEZ):
    env/.venv/bin/python -I scripts/ek_analiz.py --split test1319 --cikti sonuclar --cot <K5 birleşik> --sc <..> --h01 <..> \\
      --tot <h07-tot-test birleşik ×3> --h04t <h04-test birleşik ×3> --h08 <h08-test birleşik ×3> --tot-kt K --h08-kt K \\
      --val-json sonuclar/ek-analiz-val.json
Çıktı ({cikti}): ek-analiz.json, ek-analiz.md, ek-<split>-leaderboard.md/.csv, kurgusal-hata-tablosu.md
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import re
import statistics as st
import sys
import time
from datetime import datetime
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_analiz as K  # noqa: E402
import metrikler as M  # noqa: E402
import tahlil_tur2 as T2M  # noqa: E402
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402

H = K.H
EK_SURUM = "ek-analiz-v1"
ON_KAYIT_EK = WS / "notlar/on-kayit-ek.md"
KILIT = WS / "sonuclar/K5_TEST_KILIDI_ACIK"
TOK_SC = H.TOKEN_PER_ORNEK_SC
SS = (0, 1, 2)
KC = {"ToT": 1, "H08": 8}
ESIK = {"F1": 0.03, "F2": 0.08, "F4": 0.5, "F5_test": 5, "alfa": 0.05, "A_delta": 0.02,
        "tot_none": 0.05, "none": 0.02, "length": 0.01, "judge_none": 0.03,
        "H07_tot_cot": 0.04, "H07_test_ort": 0.960, "val_oracle": 0.0234, "H07_F5_val": 3,
        "H08_judge_payi": 0.015, "H08_havuz_disi_dogru_test": 5, "H08_havuz_disi_dogru_val": 3, "H08_vs_h01_val": 0.01}
ALTIN_SUPHE2 = {"train-5515", "train-5599"}


def r4(x):
    return None if x is None else round(float(x), 4)


def ort(v):
    v = list(v)
    return sum(v) / len(v) if v else None


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def jnorm(x):
    return json.loads(json.dumps(x, ensure_ascii=False, default=str))


def oku(d: Path) -> list[dict]:
    return [json.loads(s) for s in open(d / "predictions.jsonl", encoding="utf-8") if s.strip()]


# ───────────────────────────── (1) regresyon ─────────────────────────────
def k5_ns(a, cikti: str) -> argparse.Namespace:
    pid, pgo = a.platinum_ids, a.platinum_gold
    if a.split != "test1319":          # val kuru referansı Platinum VEKİLİ ile üretildi (k5_kuru_kosu.py)
        pid, pgo = "sonuclar/_kuru-kosu/platinum_vekil_ids.json", "sonuclar/_kuru-kosu/platinum_vekil_gold.json"
    return argparse.Namespace(split=a.split, cot=a.cot, sc=a.sc, h01=a.h01, t4=None, t4_ad="T4", t4_kc=None, t4_kt=None,
                              t4_val_token=None, t4_val_d_cot=None, t4_val_d_sckc=None, t4_val_d_sckt=None,
                              t4_havuz_disi_esik=None, t5=None, t5_ad="T5", t5_kc=None, t5_kt=None,
                              platinum_ids=pid, platinum_gold=pgo, platinum_yok=pid is None,
                              cikti=cikti, kuru=a.split != "test1319", dogrula_tahlil=a.split != "test1319", h1_atla=False,
                              ikinci_kez_beyanli=False)


def regresyon_karsilastir(O: dict, R: dict) -> list[dict]:
    """O = yeni k5_analiz.calistir çıktısı, R = referans JSON. 4 ondalık eşitlik."""
    O, R = jnorm(O), jnorm(R)
    out = []

    def es(ad, a_, b_):
        if isinstance(a_, float) or isinstance(b_, float):
            ok = a_ is not None and b_ is not None and abs(float(a_) - float(b_)) < 5e-5
        else:
            ok = a_ == b_
        out.append({"ad": ad, "yeni": a_, "referans": b_, "esit": bool(ok)})
    for bolum in ("tam", "platinum"):
        if bolum not in R or "birincil" not in R[bolum] or "birincil" not in O.get(bolum, {}):
            continue
        for P in ("P1", "P2", "P3"):
            a_, b_ = O[bolum]["birincil"][P], R[bolum]["birincil"][P]
            es(f"{bolum} {P} ad", a_["ad"], b_["ad"])
            es(f"{bolum} {P} delta_ort", a_["delta_ort"], b_["delta_ort"])
            for S in ("0", "1", "2"):
                for x in ("acc_var", "acc_ref", "delta", "b_wc", "c_cw", "p_cc", "p_binom", "p_holm", "lehte_anlamli",
                          "aleyhte_anlamli", "w_c_ids", "c_w_ids"):
                    es(f"{bolum} {P} s{S} {x}", a_["seed"][S][x], b_["seed"][S][x])
            for x in ("nokta", "ci95_problem", "ci95_iki_duzey_B2000"):
                es(f"{bolum} {P} bootstrap {x}", a_["bootstrap"][x], b_["bootstrap"][x])
        for L in ("L1_vs_L0", "L2_vs_L1", "H02_vs_H01", "H02_vs_CoT"):
            a_, b_ = O[bolum]["ikincil"][L], R[bolum]["ikincil"][L]
            es(f"{bolum} {L} delta_ort", a_["delta_ort"], b_["delta_ort"])
            es(f"{bolum} {L} bootstrap", a_["bootstrap"], b_["bootstrap"])
        for ea, eb in zip(O[bolum]["sc_egrisi"], R[bolum]["sc_egrisi"]):
            es(f"{bolum} SC-{ea['k']} kanonik/beklenen", [ea["kanonik_ort"], ea["beklenen"], ea["kanonik_seed"]],
               [eb["kanonik_ort"], eb["beklenen"], eb["kanonik_seed"]])
        es(f"{bolum} acc tablosu", O[bolum]["acc"], R[bolum]["acc"])
        es(f"{bolum} oracle30", O[bolum]["oracle30"], R[bolum]["oracle30"])
    g, gr = O["gecis_mekanizma"], R["gecis_mekanizma"]
    es("H-1 CoT tabanı", g["H1_cot_taban"], gr["H1_cot_taban"])
    for S in ("0", "1", "2"):
        for t in ("t0", "t1"):
            es(f"H01 s{S} H-1/H-1b {t}", [g["H1"][S][t]["h1_oran"], g["H1"][S][t]["h1b_oran"]],
               [gr["H1"][S][t]["h1_oran"], gr["H1"][S][t]["h1b_oran"]])
    es("kayıt içi t0→t1 toplam", g["kayit_ici_toplam"], gr["kayit_ici_toplam"])
    es("ajan t0→t1 toplam", {k: {x: v[x] for x in ("cw_n", "cw_payda", "wc_n", "wc_payda")} for k, v in g["ajan_t0_t1"]["toplam"].items()},
       {k: {x: v[x] for x in ("cw_n", "cw_payda", "wc_n", "wc_payda")} for k, v in gr["ajan_t0_t1"]["toplam"].items()})
    es("maliyet H01 token/problem", O["maliyet"]["H01 (t≤1, ana)"]["token_per_problem"], R["maliyet"]["H01 (t≤1, ana)"]["token_per_problem"])
    es("bayrak listesi", O["karar"]["bayraklar_var"], R["karar"]["bayraklar_var"])
    es("mekanik karar", O["karar"]["mekanik_karar"], R["karar"]["mekanik_karar"])
    return out


def tur2_dogrula(A, h04: dict, h05: dict) -> list[dict]:
    """val: tahlil-tur2-sayilar.json H04/H05 (Δ vs H01, b/c, bootstrap vs_h01 — tahlil_tur2.bootstrap; H-1 t1; Judge H-1)."""
    T2 = json.loads((WS / "sonuclar/tahlil-tur2-sayilar.json").read_text(encoding="utf-8"))
    ids, gold = A.ids, A.gold
    h01 = {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS}
    out = []

    def es(ad, a_, b_, tol=5e-5):
        ok = (abs(float(a_) - float(b_)) < tol) if isinstance(a_, float) or isinstance(b_, float) else a_ == b_
        out.append({"ad": ad, "yeni": a_, "referans": b_, "esit": bool(ok)})
    for kol, D, karar in (("H04", h04, lambda r: r["karar"]), ("H05", h05, lambda r: r["karar"])):
        V = {S: {i: dogru_mu(karar(D[S][i]), gold[i]) for i in ids} for S in SS}
        for S in SS:
            ref = T2["kart"][kol]["seed"][str(S)]
            m = K.mcn(h01[S], V[S])
            es(f"tur2 {kol} s{S} acc", r4(ort(int(V[S][i]) for i in ids)), ref["acc"])
            es(f"tur2 {kol} s{S} Δ vs H01", r4(ort(int(V[S][i]) - int(h01[S][i]) for i in ids)), ref["delta_vs_h01"])
            es(f"tur2 {kol} s{S} b/c vs H01", [m["b_wc"], m["c_cw"]], [ref["mcnemar_vs_h01"]["b_wc"], ref["mcnemar_vs_h01"]["c_cw"]])
            if kol == "H04":
                h1 = A.h1(D, S, 1)
                es(f"tur2 H04 s{S} H-1 t1", h1["h1_oran"], ref["H1_t1"]["h1_oran"])
                es(f"tur2 H04 s{S} H-1b t1", h1["h1b_oran"], ref["H1_t1"]["h1b_oran"])
            else:
                jh = r4(sum(bool(M.h1(A.veri[i]["question"], D[S][i]["judge"]["content"] or "", baglam="\n".join(
                    a["content"] or "" for a in A.h01[S][i]["turlar"][1]["ajanlar"]))) for i in ids) / len(ids))
                es(f"tur2 H05 s{S} Judge H-1", jh, ref["kart"]["judge_H1"])
        b = T2M.bootstrap(V, h01, ids)
        es(f"tur2 {kol} bootstrap vs_h01", b, T2["kart"][kol]["bootstrap"]["vs_h01"])
    return out


# ───────────────────────────── (2) ek kayıtlar ─────────────────────────────
def yukle_tot(d: Path, S: int) -> dict:
    out = {}
    for r in oku(d):
        assert int(r.get("ornek_i", 0)) == 0 and int(r["seed"]) == 200000 + 1000 * S, f"{d.name}: ToT seed {r['seed']} ≠ {200000 + 1000 * S}"
        out[r["id"]] = {"pred": r["pred"], "gir": r.get("prompt_eval_count") or 0, "cik": r.get("eval_count") or 0,
                        "kirp": bool(r.get("kirpildi")), "hata": r.get("hata"), "content": r.get("content") or "",
                        "uzman_uyum": bool(r.get("uzman_uyum")), "kural": r.get("cikarma_kurali")}
    return out


def tokn(x: dict) -> int:
    return (x.get("prompt_tokens") or 0) + (x.get("completion_tokens") or 0)


def deb_token(r: dict, judge: bool) -> int:
    t = sum(tokn(a) for u in r["turlar"][:2] for a in u["ajanlar"]) + tokn(r.get("critic") or {})
    return t + (tokn(r["judge"]) if judge else 0)


def k_t(token_per_problem: float) -> int:
    return min(30, max(1, H.yuvarla(token_per_problem / TOK_SC)))


def holm_uygula(aile: dict, A) -> None:
    for S in A.SS:
        adj = K.holm([aile[x]["seed"][S]["p_cc"] for x in aile])
        for x, pa in zip(aile, adj):
            s = aile[x]["seed"][S]
            s["p_holm"] = pa
            s["lehte_anlamli"] = bool(s["b_wc"] > s["c_cw"] and pa < ESIK["alfa"])
            s["aleyhte_anlamli"] = bool(s["b_wc"] < s["c_cw"] and pa < ESIK["alfa"])
    for x in aile.values():
        x["n_seed_lehte_anlamli"] = sum(x["seed"][S]["lehte_anlamli"] for S in A.SS)
        x["n_seed_aleyhte_anlamli"] = sum(x["seed"][S]["aleyhte_anlamli"] for S in A.SS)


def wilson(k, n):
    return K.wilson(k, n)


class Ek:
    def __init__(self, a, A):
        self.a, self.A = a, A
        ids = A.ids
        self.tot = {S: yukle_tot(K.dizin(p), S) for S, p in enumerate(a.tot)}
        self.h04t = {S: K.yukle_deb(K.dizin(p), S) for S, p in enumerate(a.h04t)}
        self.h08 = {S: K.yukle_deb(K.dizin(p), S) for S, p in enumerate(a.h08)}
        for ad, D in (("tot", self.tot), ("h04t", self.h04t), ("h08", self.h08)):
            for S, d in D.items():
                assert sorted(d) == ids, f"{ad}[{S}]: id kümesi split ile aynı değil ({len(d)} ≠ {len(ids)})"
        self.meta = {"tot": {S: K.kayit_meta(K.dizin(p)) for S, p in enumerate(a.tot)},
                     "h04t": {S: K.kayit_meta(K.dizin(p)) for S, p in enumerate(a.h04t)},
                     "h08": {S: K.kayit_meta(K.dizin(p)) for S, p in enumerate(a.h08)}}

    def dog_tot(self, S, gold, ids):
        return {i: dogru_mu(self.tot[S][i]["pred"], gold[i]) for i in ids}

    def dog_deb(self, D, S, gold, ids, alan="karar"):
        return {i: dogru_mu(D[S][i][alan], gold[i]) for i in ids}

    def tokenlar(self) -> dict:
        n = len(self.A.ids)
        o = {"ToT": [sum(x["gir"] + x["cik"] for x in self.tot[S].values()) / n for S in SS],
             "H04-test": [sum(deb_token(r, False) for r in self.h04t[S].values()) / n for S in SS],
             "H08": [sum(deb_token(r, True) for r in self.h08[S].values()) / n for S in SS]}
        return {k: {"token_per_problem_seed": [round(x, 1) for x in v], "token_per_problem": round(ort(v), 1)} for k, v in o.items()}


def cekirdek_ek(A, E, ids, gold, kt: dict, etiket: str) -> dict:
    boot = K.Boot(len(ids))
    cot = {S: A.dog(A.k_cot(S), gold, ids) for S in SS}
    h01 = {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS}
    h02 = {S: A.dog(A.k_h02(S)[0], gold, ids) for S in SS}
    tot = {S: E.dog_tot(S, gold, ids) for S in SS}
    h04t = {S: E.dog_deb(E.h04t, S, gold, ids, "karar_cogunluk_t1") for S in SS}
    h08 = {S: E.dog_deb(E.h08, S, gold, ids, "karar") for S in SS}
    ks = sorted({1, KC["H08"], kt["ToT"], kt["H08"]})
    kan = {k: {S: A.sc_kan(S, k, gold, ids) for S in SS} for k in ks}
    bek = {k: A.sc_bek_problem(k, gold, ids) for k in ks}
    O = {"etiket": etiket, "n": len(ids)}
    E1 = {"Q1": A.kiyas("ToT − CoT", tot, cot, ids, boot, "E1 birincil"),
          "Q2": A.kiyas("H01 − ToT", h01, tot, ids, boot, "E1 birincil (lehte = H01 iyi)"),
          "Q3": A.kiyas(f"ToT − SC-{kt['ToT']} kanonik (eşit token)", tot, kan[kt["ToT"]], ids, boot, "E1 birincil")}
    holm_uygula(E1, A)
    E2 = {"R1": A.kiyas("H08 − CoT", h08, cot, ids, boot, "E2 birincil"),
          "R2": A.kiyas(f"H08 − SC-{KC['H08']} kanonik (eşit çağrı)", h08, kan[KC["H08"]], ids, boot, "E2 birincil"),
          "R3": A.kiyas(f"H08 − SC-{kt['H08']} kanonik (eşit token)", h08, kan[kt["H08"]], ids, boot, "E2 birincil"),
          "R4": A.kiyas("H08 − H01 (rollerin katkısı)", h08, h01, ids, boot, "E2 birincil")}
    holm_uygula(E2, A)
    O["E1"], O["E2"] = E1, E2
    O["ikincil"] = {
        "ToT_vs_SC1": A.kiyas("ToT − SC-1 kanonik (eşit çağrı)", tot, kan[1], ids, boot, "ikincil"),
        "ToT_vs_SCkt_beklenen": A.kiyas(f"ToT − beklenen SC-{kt['ToT']}", tot, bek[kt["ToT"]], ids, boot, "ikincil"),
        "ToT_vs_SC1_beklenen": A.kiyas("ToT − beklenen SC-1", tot, bek[1], ids, boot, "ikincil"),
        "H02_vs_ToT": A.kiyas("H02 − ToT", h02, tot, ids, boot, "ikincil"),
        "H08_vs_ToT": A.kiyas("H08 − ToT", h08, tot, ids, boot, "ikincil"),
        "H04t_vs_H01": A.kiyas("H04-test − H01 (Critic payı, L2c − L2)", h04t, h01, ids, boot, "ikincil"),
        "H08_vs_H04t": A.kiyas("H08 − H04-test (Judge payı, L2cj − L2c)", h08, h04t, ids, boot, "ikincil"),
        "H04t_vs_CoT": A.kiyas("H04-test − CoT", h04t, cot, ids, boot, "ikincil"),
        "H08_vs_SC8_beklenen": A.kiyas(f"H08 − beklenen SC-{KC['H08']}", h08, bek[KC["H08"]], ids, boot, "ikincil"),
        "H08_vs_SCkt_beklenen": A.kiyas(f"H08 − beklenen SC-{kt['H08']}", h08, bek[kt["H08"]], ids, boot, "ikincil"),
    }
    O["acc"] = {ad: {"seed": [r4(ort(int(d[S][i]) for i in ids)) for S in SS]}
                for ad, d in (("CoT", cot), ("H01", h01), ("H02", h02), ("ToT", tot), ("H04-test", h04t), ("H08", h08),
                              *((f"SC-{k}", kan[k]) for k in ks))}
    for v in O["acc"].values():
        v["ort"], v["std"] = r4(ort(v["seed"])), r4(K.std(v["seed"]))
    O["_ic"] = {"cot": cot, "h01": h01, "tot": tot, "h04t": h04t, "h08": h08, "kan": kan, "bek": bek}
    return O


def mekanizma(A, E) -> dict:
    ids, gold = A.ids, A.gold
    n = len(ids)
    M_ = {"ToT": {}, "H08": {}, "H04-test": {}}
    # ToT
    for S in SS:
        T = E.tot[S]
        cot = A.cot[S]
        u = [i for i in ids if T[i]["uzman_uyum"]]
        d = [i for i in ids if not T[i]["uzman_uyum"]]
        cm = st.median(cot[i]["cik"] for i in ids)
        tm = st.median(T[i]["cik"] for i in ids)
        M_["ToT"][S] = {"uzman_uyum_orani": r4(len(u) / n), "acc_uzman_uyumlu": r4(ort(dogru_mu(T[i]["pred"], gold[i]) for i in u)),
                        "acc_uzman_uyumsuz": r4(ort(dogru_mu(T[i]["pred"], gold[i]) for i in d)),
                        "boxed_orani": r4(sum(str(T[i]["kural"]).startswith("boxed") for i in ids) / n),
                        "none_orani": r4(sum(T[i]["pred"] is None for i in ids) / n),
                        "kirpildi_orani": r4(sum(T[i]["kirp"] for i in ids) / n),
                        "kalici_hata": sum(T[i]["hata"] is not None for i in ids),
                        "cikti_medyan": tm, "cikti_medyan_orani_vs_cot": r4(tm / cm) if cm else None,
                        "cikti_gt1000_orani": r4(sum(T[i]["cik"] > 1000 for i in ids) / n),
                        "ortak_yanlis_cevap_vs_cot": sum((not dogru_mu(T[i]["pred"], gold[i])) and (not dogru_mu(cot[i]["pred"], gold[i]))
                                                         and T[i]["pred"] is not None and cot[i]["pred"] is not None
                                                         and abs(float(T[i]["pred"]) - float(cot[i]["pred"])) < 1e-6 for i in ids)}
    # H04-test (Critic) ve H08 (Judge)
    for S in SS:
        D4, D8 = E.h04t[S], E.h08[S]
        ya = yd = du = dd = 0
        for i in ids:
            for a0, v in zip(D4[i]["turlar"][0]["ajanlar"], D4[i]["critic"]["verdict"]):
                if dogru_mu(a0["pred"], gold[i]):
                    yd += 1; ya += int(v == "INCORRECT")  # noqa: E702
                else:
                    dd += 1; du += int(v == "INCORRECT")  # noqa: E702
        aj = A.ajan_gecis(E.h04t, S, gold)
        M_["H04-test"][S] = {"critic_yanlis_alarm": [ya, yd, r4(ya / yd) if yd else None, wilson(ya, yd)],
                             "critic_duyarlilik": [du, dd, r4(du / dd) if dd else None, wilson(du, dd)],
                             "ajan_t0_t1": aj, "uyum_t1": A.uyum(E.h04t, S, 1),
                             "none_son_karar": r4(sum(D4[i]["karar_cogunluk_t1"] is None for i in ids) / n),
                             "t1_kirpildi_ajan": r4(sum(a.get("finish_reason") == "length" for i in ids for a in D4[i]["turlar"][1]["ajanlar"]) / (3 * n)),
                             "critic_kirpildi": r4(sum(D4[i]["critic"].get("finish_reason") == "length" for i in ids) / n),
                             "kalici_hata": sum(x.get("hata") is not None for i in ids for x in
                                                [*D4[i]["turlar"][1]["ajanlar"], D4[i]["critic"]])}
        h01d = A.dog(A.k_deb(A.h01, S, 1), gold, ids)
        L1 = {i: dogru_mu(D8[i]["karar_cogunluk_t0"], gold[i]) for i in ids}
        L2c = {i: dogru_mu(D4[i]["karar_cogunluk_t1"], gold[i]) for i in ids}
        L2cj = {i: dogru_mu(D8[i]["karar"], gold[i]) for i in ids}
        ez = [i for i in ids if D8[i]["ezme"]]
        yanlis_cog = [i for i in ids if not dogru_mu(D8[i]["karar_cogunluk"], gold[i])]
        yanlis_onay = sum(D8[i]["judge"]["pred"] is not None and T2M_esit(D8[i]["judge"]["pred"], D8[i]["karar_cogunluk"]) for i in yanlis_cog)
        M_["H08"][S] = {
            "zincir_acc": {"L1_tur0": r4(ort(int(L1[i]) for i in ids)), "L2_H01": r4(ort(int(h01d[i]) for i in ids)),
                           "L2c_H04test": r4(ort(int(L2c[i]) for i in ids)), "L2cj_H08": r4(ort(int(L2cj[i]) for i in ids))},
            "zincir_gecis": {"L1→L2c": _bc(L1, L2c), "L2c→L2cj": _bc(L2c, L2cj), "L2→L2cj": _bc(h01d, L2cj)},
            "judge_geri_aldi_critic_cw": sum(h01d[i] and not L2c[i] and L2cj[i] for i in ids),
            "judge_bozdu_h04_dogru": sum(L2c[i] and not L2cj[i] for i in ids),
            "ezme_n": len(ez), "ezme_isabet": [sum(L2cj[i] for i in ez), len(ez)], "ezme_oybirligi_n": sum(D8[i]["bolunme"] == "3/3" for i in ez),
            "havuz_disi_n": sum(bool(D8[i]["havuz_disi"]) for i in ids),
            "havuz_disi_dogru_n": sum(bool(D8[i]["havuz_disi"]) and L2cj[i] for i in ids),
            "havuz_disi_dogru_ids": sorted(i for i in ids if D8[i]["havuz_disi"] and L2cj[i]),
            "judge_yanlis_onay": [yanlis_onay, len(yanlis_cog), r4(yanlis_onay / len(yanlis_cog)) if yanlis_cog else None,
                                  wilson(yanlis_onay, len(yanlis_cog))],
            "judge_none": r4(sum(D8[i]["judge"]["pred"] is None for i in ids) / n),
            "judge_kirpildi": r4(sum(D8[i]["judge"].get("finish_reason") == "length" for i in ids) / n),
            "son_karar_none": r4(sum(D8[i]["karar"] is None for i in ids) / n),
            "kalici_hata": sum(D8[i]["judge"].get("hata") is not None for i in ids),
            "judge_seed_hatali": sum(int(D8[i]["judge"]["seed"]) != 100120 + 1000 * S for i in ids),
            "h04_kopya_bayt_esit_degil": sum(json.dumps(D8[i]["turlar"], sort_keys=True) != json.dumps(D4[i]["turlar"], sort_keys=True)
                                             or json.dumps(D8[i]["critic"], sort_keys=True) != json.dumps(D4[i]["critic"], sort_keys=True) for i in ids),
            "tur0_h01_bayt_esit_degil": sum(json.dumps(D4[i]["turlar"][0], sort_keys=True) != json.dumps(A.h01[S][i]["turlar"][0], sort_keys=True) for i in ids),
            "M3_problem_ids": sorted(i for i in ids if any(abs(float(x) - float(gold[i])) < 1e-6 for x in D4[i]["critic"].get("maskelenen_sayilar") or [])),
        }
    return M_


def T2M_esit(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6


def _bc(ref: dict, var: dict) -> dict:
    m = K.mcn(ref, var)
    return {"W→C": m["b_wc"], "C→W": m["c_cw"], "p_cc": m["p_cc"], "W→C_ids": m["w_c_ids"], "C→W_ids": m["c_w_ids"]}


def kurgusal_hata(A, E, O_k5: dict) -> dict:
    """§6: H-1/H-1b (metrikler.py DONMUŞ), H-ana, oracle gap, rol ekleri. CoT ve H01 değerleri regresyon koşusundan."""
    ids, gold, n = A.ids, A.gold, len(A.ids)
    out = {"CoT": {"H1_taban": O_k5["gecis_mekanizma"]["H1_cot_taban"]}, "H01": {"H1": O_k5["gecis_mekanizma"]["H1"]}}

    def h1_say(pairs):
        d, y, b = [0, 0], [0, 0], [0, 0]
        for soru, c, bag, ok in pairs:
            x = bool(M.h1(soru, c, baglam=bag))
            _, hat = M.h1b_aritmetik(c)
            g = d if ok else y
            g[0] += int(x); g[1] += 1  # noqa: E702
            b[0] += int(any(not z["yuvarlama"] for z in hat)); b[1] += 1  # noqa: E702
        return {"h1_dogru": d, "h1_yanlis": y, "h1": [d[0] + y[0], d[1] + y[1]], "h1_oran": r4((d[0] + y[0]) / max(1, d[1] + y[1])),
                "h1_wilson": wilson(d[0] + y[0], d[1] + y[1]), "h1b": b, "h1b_oran": r4(b[0] / max(1, b[1])), "h1b_wilson": wilson(*b)}
    out["ToT"] = {"H1": {S: h1_say([(A.veri[i]["question"], E.tot[S][i]["content"], None, dogru_mu(E.tot[S][i]["pred"], gold[i]))
                                     for i in ids]) for S in SS}}
    out["H04-test"] = {"H1": {S: {f"t{t}": A.h1(E.h04t, S, t) for t in (0, 1)} for S in SS}}
    out["H08"] = {"H1_judge": {S: h1_say([(A.veri[i]["question"], E.h08[S][i]["judge"]["content"] or "",
                                           "\n".join(a["content"] or "" for a in E.h08[S][i]["turlar"][1]["ajanlar"]),
                                           dogru_mu(E.h08[S][i]["judge"]["pred"], gold[i])) for i in ids]) for S in SS}}
    # 3-seed toplamları
    for kol, alan in (("ToT", "H1"), ("H08", "H1_judge")):
        t = {"h1": [sum(out[kol][alan][S]["h1"][k] for S in SS) for k in (0, 1)],
             "h1b": [sum(out[kol][alan][S]["h1b"][k] for S in SS) for k in (0, 1)]}
        t["h1_oran"], t["h1b_oran"] = r4(t["h1"][0] / t["h1"][1]), r4(t["h1b"][0] / t["h1b"][1])
        t["h1_wilson"], t["h1b_wilson"] = wilson(*t["h1"]), wilson(*t["h1b"])
        out[kol][alan + "_toplam"] = t
    # oracle gap (tek çıktılı kollar tanımsız)
    for kol, D, judge in (("H04-test", E.h04t, False), ("H08", E.h08, True)):
        g = {}
        for S in SS:
            acc = ort(dogru_mu(D[S][i]["karar"] if judge else D[S][i]["karar_cogunluk_t1"], gold[i]) for i in ids)
            orc = ort(any(dogru_mu(a["pred"], gold[i]) for u in D[S][i]["turlar"][:2] for a in u["ajanlar"])
                      or (judge and dogru_mu(D[S][i]["judge"]["pred"], gold[i])) for i in ids)
            g[S] = {"oracle": r4(orc), "gap": r4(orc - acc)}
        out[kol]["oracle_gap"] = g
    out["ToT"]["oracle_gap"] = "— (tek çıktı)"
    out["not"] = ("t ≥ 1 ve Judge'da H-1 düşüşü kısmen TANIMDAN gelir (önceki turun/akranların sayıları baglam'da dayanaklı); "
                  "karşılaştırılabilir taban yalnız baglam=None satırlarıdır (CoT, SC örneği, ToT, Solver t0). ToT content'i birden "
                  "çok 'uzmanın' adımlarını içerir; ayrılan uzmanların ifadeleri de sayılır (on-kayit-ek §6 yorum kuralları).")
    return out


def bayraklar(A, E, C: dict, MK: dict, kt: dict, test: bool, f4_kume) -> dict:
    ids, gold = A.ids, A.gold
    ic = C["_ic"]
    cot = ic["cot"]
    c30 = {i: sum(dogru_mu(p, gold[i]) for p in H.kanonik_dizi(A.havuz, 0, i)) for i in ids}
    hic = [i for i in ids if c30[i] == 0 and not any(cot[S][i] for S in SS)]
    F = {}
    for kol, var, P1, sc_rows, kc in (("ToT", ic["tot"], C["E1"]["Q1"], [C["ikincil"]["ToT_vs_SC1"], C["E1"]["Q3"],
                                                                    C["ikincil"]["ToT_vs_SC1_beklenen"], C["ikincil"]["ToT_vs_SCkt_beklenen"]], 1),
                                      ("H08", ic["h08"], C["E2"]["R1"], [C["E2"]["R2"], C["E2"]["R3"], C["ikincil"]["H08_vs_SC8_beklenen"],
                                                                     C["ikincil"]["H08_vs_SCkt_beklenen"]], 8)):
        f = {}
        scd = {r["ad"]: r["delta_ort"] for r in sc_rows}
        f["F1"] = {"var": any(v > ESIK["F1"] for v in scd.values()), "deger": scd, "esik": ESIK["F1"]}
        f["F2"] = {"var": P1["delta_ort"] > ESIK["F2"], "deger": P1["delta_ort"], "esik": ESIK["F2"]}
        net = P1["b_toplam"] - P1["c_toplam"]
        if f4_kume is None:
            f["F4"] = {"var": None, "durum": "yapılamadı (Platinum yok / val)"}
        else:
            b_ = sum(i in f4_kume for S in SS for i in P1["seed"][S]["w_c_ids"])
            c_ = sum(i in f4_kume for S in SS for i in P1["seed"][S]["c_w_ids"])
            pay = (b_ - c_) / net if net > 0 else None
            f["F4"] = {"var": bool(net > 0 and pay is not None and pay >= ESIK["F4"]), "net_wc": net, "net_wc_f4": b_ - c_, "pay": r4(pay)}
        f5 = sorted({i for i in hic for S in SS if var[S][i]})
        esik5 = ESIK["F5_test"] if test else (ESIK["H07_F5_val"] if kol == "ToT" else ESIK["F5_test"])
        f["F5"] = {"var": len(f5) >= esik5, "n_problem": len(f5), "ids": f5, "esik": esik5, "n_havuz_ve_cot_disi": len(hic)}
        if kol == "ToT":
            mk = MK["ToT"]
            none_m = max(mk[S]["none_orani"] for S in SS); len_m = max(mk[S]["kirpildi_orani"] for S in SS)
            kal = sum(mk[S]["kalici_hata"] for S in SS)
            f["F6"] = {"son_karar_none_maks": none_m, "none_ihlal": none_m > ESIK["tot_none"], "kirpildi_maks": len_m,
                       "kirpildi_ihlal": len_m > ESIK["length"], "kalici_hata": kal, "kalici_ihlal": kal > 0}
            f["kart"] = {"ToT_CoT_>+4": P1["delta_ort"] > ESIK["H07_tot_cot"]}
            if test:
                f["kart"]["test_ToT_ort_>0.960"] = C["acc"]["ToT"]["ort"] > ESIK["H07_test_ort"]
            else:
                f["kart"]["val_ToT_CoT_>+2.34"] = P1["delta_ort"] > ESIK["val_oracle"]
        else:
            m8, m4 = MK["H08"], MK["H04-test"]
            none_m = max(m8[S]["son_karar_none"] for S in SS)
            jn = max(m8[S]["judge_none"] for S in SS); jl = max(m8[S]["judge_kirpildi"] for S in SS)
            t1l = max(m4[S]["t1_kirpildi_ajan"] for S in SS)
            kal = sum(m8[S]["kalici_hata"] + m4[S]["kalici_hata"] for S in SS)
            f["F6"] = {"son_karar_none_maks": none_m, "none_ihlal": none_m > ESIK["none"], "judge_none_maks": jn,
                       "judge_none_ihlal": jn > ESIK["judge_none"], "judge_kirpildi_maks": jl, "judge_kirpildi_ihlal": jl > ESIK["length"],
                       "t1_kirpildi_maks": t1l, "t1_kirpildi_ihlal": t1l > ESIK["length"], "kalici_hata": kal, "kalici_ihlal": kal > 0,
                       "judge_seed_hatali": sum(m8[S]["judge_seed_hatali"] for S in SS),
                       "seed_ihlal": sum(m8[S]["judge_seed_hatali"] for S in SS) > 0,
                       "h04_kopya_bayt_esit_degil": sum(m8[S]["h04_kopya_bayt_esit_degil"] for S in SS),
                       "kopya_ihlal": sum(m8[S]["h04_kopya_bayt_esit_degil"] for S in SS) > 0,
                       "tur0_h01_bayt_esit_degil": sum(m8[S]["tur0_h01_bayt_esit_degil"] for S in SS),
                       "tur0_ihlal": sum(m8[S]["tur0_h01_bayt_esit_degil"] for S in SS) > 0}
            hd = sum(m8[S]["havuz_disi_dogru_n"] for S in SS)
            judge_payi = C["ikincil"]["H08_vs_H04t"]["delta_ort"]
            f["kart"] = {"judge_payi_>+1.5": judge_payi > ESIK["H08_judge_payi"],
                         "havuz_disi_dogru_esik": hd >= (ESIK["H08_havuz_disi_dogru_test"] if test else ESIK["H08_havuz_disi_dogru_val"]),
                         "havuz_disi_dogru_n_3seed": hd}
            if not test:
                f["kart"]["val_H08_H01_>+1.0"] = C["E2"]["R4"]["delta_ort"] > ESIK["H08_vs_h01_val"]
                f["kart"]["val_H08_CoT_>+2.34"] = P1["delta_ort"] > ESIK["val_oracle"]
                wc = [i for S in SS for i in P1["seed"][S]["w_c_ids"]]
                m3 = set().union(*[set(m8[S]["M3_problem_ids"]) for S in SS])
                pay = sum(i in (ALTIN_SUPHE2 | m3) for i in wc) / len(wc) if wc else 0.0
                f["kart"]["val_WC_>=50%_altin_suphe_veya_M3"] = pay >= 0.5 and bool(wc)
        f["F6"]["var"] = any(v for k, v in f["F6"].items() if k.endswith("_ihlal"))
        f["var_listesi"] = [k for k in ("F1", "F2", "F4", "F5", "F6") if f[k].get("var")] + [k for k, v in f["kart"].items()
                                                                                             if v is True and not k.endswith("_n_3seed")]
        F[kol] = f
    return F


def siniflar(C: dict, F: dict) -> dict:
    Q1 = C["E1"]["Q1"]
    h07 = ("ToT CoT'tan güçlü" if Q1["n_seed_lehte_anlamli"] >= 2 else
           "ToT CoT'tan zayıf" if Q1["n_seed_aleyhte_anlamli"] >= 2 else "ayırt edilemez")
    R = C["E2"]
    sc_d = [R["R2"]["delta_ort"], R["R3"]["delta_ort"], C["ikincil"]["H08_vs_SC8_beklenen"]["delta_ort"],
            C["ikincil"]["H08_vs_SCkt_beklenen"]["delta_ort"]]
    ustun = (all(R[x]["n_seed_lehte_anlamli"] >= 2 for x in ("R1", "R2", "R3")) and R["R1"]["delta_ort"] >= ESIK["A_delta"]
             and all(v >= ESIK["A_delta"] for v in sc_d) and not F["H08"]["var_listesi"])
    r4s = ("ROLLER ZARAR VERİR" if R["R4"]["n_seed_aleyhte_anlamli"] >= 2 else
           "ROLLER KATKI VERMEZ" if R["R4"]["n_seed_lehte_anlamli"] < 2 else "R4 ≥2/3 seed lehte anlamlı (kartta adlandırılmış sınıf yok)")
    return {"H07": h07 + (" (teşhisli: bayrak " + ", ".join(F["ToT"]["var_listesi"]) + ")" if F["ToT"]["var_listesi"] else ""),
            "H08_R1_R3": "TAM MİMARİ ÜSTÜN" if ustun else "üstünlük koşulları sağlanmadı",
            "H08_R4": r4s + (" (teşhisli: bayrak " + ", ".join(F["H08"]["var_listesi"]) + ")" if F["H08"]["var_listesi"] else ""),
            "not": "Sınıflar yalnız tanımlayıcıdır; K5 kararı (B) değişmez (on-kayit-ek §4). 'TAM MİMARİ ÜSTÜN' çıkarsa şef kullanıcıya bildirir."}


def calistir(a) -> dict:
    t0 = time.time()
    O = {"surum": EK_SURUM, "kip": ("KURU KOŞU (val300; SAHTE ek kayıtlar — gerçek sonuç DEĞİL)" if a.sahte_beyan else
                                   "VAL ek tahlili (keşifsel; Holm uygulanır ama karar vermez)") if a.split != "test1319" else (
             "TEST K5 REGRESYONU (yalnız mevcut CoT/SC/H01 kayıtları; ek kol yok, yeni test çağrısı yok)" if a.yalniz_regresyon
             else "GERÇEK (test1319, bir kez)"),
         "split": a.split, "zaman": datetime.now().isoformat(timespec="seconds"), "betik_sha256": sha256(Path(__file__).resolve()),
         "on_kayit_ek_sha256": sha256(ON_KAYIT_EK), "k5_analiz_sha256": sha256(WS / "scripts/k5_analiz.py"),
         "metrikler_sha256": sha256(WS / "scripts/metrikler.py")}
    # (1) regresyon
    ns = k5_ns(a, a.cikti)
    O5 = K.calistir(ns)
    ref_yol = WS / ("sonuclar/k5-analiz.json" if a.split == "test1319" else "sonuclar/_kuru-kosu/k5-analiz.json")
    R5 = json.loads(ref_yol.read_text(encoding="utf-8"))
    reg = regresyon_karsilastir(O5, R5)
    if a.split != "test1319":
        reg += [{"ad": "tahlil-tur1 " + x["ad"], "yeni": x["k5_analiz"], "referans": x["tahlil_tur1"], "esit": x["esit"]}
                for x in K.tahlil_dogrula(O5)]
    A = K.Analiz(ns)
    if a.split != "test1319":
        h04v = {S: K.yukle_deb(WS / p, S) for S, p in enumerate(a.tur2_h04)}
        h05v = {S: K.yukle_deb(WS / p, S) for S, p in enumerate(a.tur2_h05)}
        reg += tur2_dogrula(A, h04v, h05v)
    O["regresyon"] = {"referans": str(ref_yol.relative_to(WS)), "referans_sha256": sha256(ref_yol), "n": len(reg),
                      "esit": sum(x["esit"] for x in reg), "esit_degil": [x for x in reg if not x["esit"]], "satirlar": reg}
    O["k5_yeniden_uretim_ozet"] = {"P": {x: O5["tam"]["birincil"][x]["delta_ort"] for x in ("P1", "P2", "P3")},
                                   "karar": O5["karar"]["mekanik_karar"], "H1_cot_taban": O5["gecis_mekanizma"]["H1_cot_taban"]}
    if O["regresyon"]["esit_degil"]:
        O["durum"] = "DURDU — regresyon tutmadı (on-kayit-ek §6/§8: analiz koşmaz)"
        return O
    if a.yalniz_regresyon:
        O["durum"] = "yalnız regresyon (ek kayıt verilmedi)"
        O["sure_sn"] = round(time.time() - t0, 1)
        return O
    # (2) ek kollar
    E = Ek(a, A)
    O["kayitlar"] = {k: {str(S): {x: v for x, v in m.items() if x != "cfg"} for S, m in d.items()} for k, d in E.meta.items()}
    TOK = E.tokenlar()
    if a.split == "test1319":
        kt = {"ToT": a.tot_kt, "H08": a.h08_kt}
        kaynak_k = "§10 ek satırı (val kaydından; CLI)"
    else:
        kt = {"ToT": k_t(TOK["ToT"]["token_per_problem"]), "H08": k_t(TOK["H08"]["token_per_problem"])}
        kaynak_k = "bu val kaydından: round(token/problem ÷ 371.5)"
    O["k"] = {"k_c": dict(KC), "k_t": kt, "kaynak": kaynak_k, "token": TOK,
              "test_token_val_farki_kesifsel": None}
    if a.split == "test1319" and a.val_tok_tot and a.val_tok_h08:
        O["k"]["test_token_val_farki_kesifsel"] = {
            "ToT": r4(TOK["ToT"]["token_per_problem"] / a.val_tok_tot), "H08": r4(TOK["H08"]["token_per_problem"] / a.val_tok_h08),
            "kural": "> %25 fark → SC-k′ satırı keşifsel (kart)"}
    C = cekirdek_ek(A, E, A.ids, A.gold, kt, "tam küme")
    MK = mekanizma(A, E)
    plat = None
    f4_kume = None
    if a.split == "test1319" and a.platinum_ids and K.dizin(a.platinum_ids).exists():
        pi = json.loads(K.dizin(a.platinum_ids).read_text(encoding="utf-8"))
        pg = json.loads(K.dizin(a.platinum_gold).read_text(encoding="utf-8")) if a.platinum_gold else {"gold": {}}
        p_ids = sorted(set(pi["ids"]) & set(A.ids))
        p_gold = {i: pg["gold"].get(i, A.gold[i]) for i in p_ids}
        plat = cekirdek_ek(A, E, p_ids, p_gold, kt, "Platinum alt kümesi + Platinum etiketleri (ikincil)")
        plat.pop("_ic")
        f4_kume = (set(A.ids) - set(p_ids)) | set(pg["gold"])
    F = bayraklar(A, E, C, MK, kt, a.split == "test1319", f4_kume)
    KH = kurgusal_hata(A, E, O5)
    C.pop("_ic")
    O["tam"], O["platinum"] = C, plat or {"durum": "yapılamadı / val"}
    O["mekanizma"], O["bayraklar"], O["kurgusal_hata"] = MK, F, KH
    O["siniflar"] = siniflar(C, F)
    # maliyet-doğruluk düzlemi
    mal = O5["maliyet"]
    sc_tok = mal["SC-havuz(10)"]["ornek_basina_token"]
    duz = [{"kol": "CoT", "cagri": 1, "token": mal["CoT"]["token_per_problem"], "acc": O5["tam"]["cot_ort"]},
           {"kol": "H01", "cagri": mal["H01 (t≤1, ana)"]["cagri_per_problem"], "token": mal["H01 (t≤1, ana)"]["token_per_problem"],
            "acc": O5["tam"]["acc"]["H01"]["ort"]},
           {"kol": "H02", "cagri": mal["H02"]["cagri_per_problem"], "token": mal["H02"]["token_per_problem"], "acc": O5["tam"]["acc"]["H02"]["ort"]},
           {"kol": "ToT", "cagri": 1, "token": TOK["ToT"]["token_per_problem"], "acc": C["acc"]["ToT"]["ort"]},
           {"kol": "H04-test", "cagri": 7, "token": TOK["H04-test"]["token_per_problem"], "acc": C["acc"]["H04-test"]["ort"]},
           {"kol": "H08", "cagri": 8, "token": TOK["H08"]["token_per_problem"], "acc": C["acc"]["H08"]["ort"]}]
    duz += [{"kol": f"SC-{e['k']} (beklenen)", "cagri": e["k"], "token": round(e["k"] * sc_tok, 1), "acc": e["beklenen"]}
            for e in O5["tam"]["sc_egrisi"]]
    O["maliyet_dogruluk_duzlemi"] = duz
    # val → test
    if a.val_json:
        V = json.loads(K.dizin(a.val_json).read_text(encoding="utf-8"))
        vt = {}
        for aile, xs in (("E1", ("Q1", "Q2", "Q3")), ("E2", ("R1", "R2", "R3", "R4"))):
            for x in xs:
                v_, t_ = V["tam"][aile][x]["delta_ort"], C[aile][x]["delta_ort"]
                vt[x] = {"val": v_, "test": t_, "isaret_ayni": (v_ == 0 or t_ == 0 or math.copysign(1, v_) == math.copysign(1, t_)),
                         "fark": r4(t_ - v_)}
        for x in ("H04t_vs_H01", "H08_vs_H04t", "ToT_vs_SC1", "H08_vs_ToT"):
            v_, t_ = V["tam"]["ikincil"][x]["delta_ort"], C["ikincil"][x]["delta_ort"]
            vt[x] = {"val": v_, "test": t_, "fark": r4(t_ - v_)}
        O["val_test"] = vt
    O["durum"] = "TAMAM"
    O["sure_sn"] = round(time.time() - t0, 1)
    return O


# ───────────────────────────── yazım ─────────────────────────────
def f(x, nd=2, isaret=True):
    if x is None:
        return "—"
    return (f"{100 * x:+.{nd}f}" if isaret else f"{100 * x:.{nd}f}")


def satir(r: dict) -> str:
    s = {int(k): v for k, v in r["seed"].items()}
    bc = "b_wc" in s[0]
    hs = " / ".join(f"{s[S]['b_wc']}/{s[S]['c_cw']}" for S in SS) if bc else "—"
    ph = " / ".join(f"{s[S].get('p_holm', s[S].get('p_cc')):.3g}" for S in SS) if bc else "—"
    ga = r["bootstrap"]["ci95_problem"]
    return (f"| {r['ad']} | {f(r['acc_var_ort_std'][0], 2, False)} | {f(r['delta_ort'])} | "
            f"{', '.join(f(x) for x in r['delta_seed'])} | {hs} | {ph} | "
            f"[{f(ga[0])}, {f(ga[1])}] | {r.get('n_seed_lehte_anlamli', '—')}/{r.get('n_seed_aleyhte_anlamli', '—')} |")


def md_yaz(O: dict) -> str:
    L = [f"# EK analiz — {O['kip']}", "",
         f"*{EK_SURUM} · {O['zaman']} · split `{O['split']}` · on-kayit-ek sha256 `{O['on_kayit_ek_sha256'][:16]}…` · betik `{O['betik_sha256'][:16]}…`*", "",
         "## 1. Regresyon (K5 çekirdeği yeniden üretimi)", "",
         f"Referans `{O['regresyon']['referans']}`: **{O['regresyon']['esit']}/{O['regresyon']['n']} eşit**. "
         f"P1–P3 Δ (yeniden): {', '.join(f'{k} {f(v)}' for k, v in O['k5_yeniden_uretim_ozet']['P'].items())}; "
         f"K5 mekanik karar (yeniden): {O['k5_yeniden_uretim_ozet']['karar']}."]
    if O["regresyon"]["esit_degil"]:
        L += ["", "**EŞİT OLMAYANLAR (analiz koşmadı):**"] + [f"- {x['ad']}: yeni {x['yeni']} · referans {x['referans']}" for x in O["regresyon"]["esit_degil"][:40]]
    if O.get("durum") != "TAMAM":
        L += ["", f"Durum: **{O.get('durum')}**"]
        return "\n".join(L) + "\n"
    C = O["tam"]
    hdr = ["| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |",
           "|---|---|---|---|---|---|---|---|"]
    L += ["", f"## 2. Doğruluk (3 seed; n = {C['n']})", "", "| kol | seed | ort ± std |", "|---|---|---|"]
    L += [f"| {k} | {', '.join(f(x, 2, False) for x in v['seed'])} | {f(v['ort'], 2, False)} ± {f(v['std'], 2, False)} |" for k, v in C["acc"].items()]
    L += ["", f"k eşleşmesi: k_c ToT {O['k']['k_c']['ToT']}, H08 {O['k']['k_c']['H08']}; k_t ToT {O['k']['k_t']['ToT']}, H08 {O['k']['k_t']['H08']} "
          f"({O['k']['kaynak']}); token/problem ToT {O['k']['token']['ToT']['token_per_problem']}, H04-test {O['k']['token']['H04-test']['token_per_problem']}, "
          f"H08 {O['k']['token']['H08']['token_per_problem']}.",
          "", "## 3. Aile E1 (H07 ToT; m = 3, Holm seed içinde)", ""] + hdr + [satir(C["E1"][x]) for x in ("Q1", "Q2", "Q3")]
    L += ["", "## 4. Aile E2 (H08; m = 4)", ""] + hdr + [satir(C["E2"][x]) for x in ("R1", "R2", "R3", "R4")]
    L += ["", "## 5. İkincil satırlar (düzeltmesiz, keşifsel)", ""] + hdr + [satir(v) for v in C["ikincil"].values()]
    S_ = O["siniflar"]
    L += ["", "## 6. Sınıflar (tanımlayıcı)", "", f"- H07: **{S_['H07']}**", f"- H08 (R1–R3): **{S_['H08_R1_R3']}**",
          f"- H08 (R4): **{S_['H08_R4']}**", f"- {S_['not']}"]
    L += ["", "## 7. Görülmemiş-iyi / mekanik bayraklar", ""]
    for kol, b in O["bayraklar"].items():
        L.append(f"- {kol}: bayrak {b['var_listesi'] or 'yok'} · F1 {b['F1']['deger']} · F2 {f(b['F2']['deger'])} · F5 {b['F5']['n_problem']} "
                 f"(eşik {b['F5']['esik']}) · F6 {'İHLAL' if b['F6']['var'] else 'temiz'} · kart {b['kart']}")
    MK = O["mekanizma"]
    L += ["", "## 8. Mekanizma", "", "| seed | ToT uzman uyumu | acc uyumlu/uyumsuz | boxed | çıktı medyan / CoT | H04-test Critic yanlış alarm | "
          "H08 zincir L1→L2→L2c→L2cj | ezme (isabet) | havuz dışı (doğru) | Judge yanlış onay |", "|---|---|---|---|---|---|---|---|---|---|"]
    for S in SS:
        t, c, h = MK["ToT"][str(S)], MK["H04-test"][str(S)], MK["H08"][str(S)]
        z = h["zincir_acc"]
        L.append(f"| {S} | {f(t['uzman_uyum_orani'], 1, False)} | {f(t['acc_uzman_uyumlu'], 2, False)} / {f(t['acc_uzman_uyumsuz'], 2, False)} | "
                 f"{f(t['boxed_orani'], 1, False)} | {t['cikti_medyan_orani_vs_cot']} | {c['critic_yanlis_alarm'][0]}/{c['critic_yanlis_alarm'][1]} | "
                 f"{f(z['L1_tur0'], 2, False)} → {f(z['L2_H01'], 2, False)} → {f(z['L2c_H04test'], 2, False)} → {f(z['L2cj_H08'], 2, False)} | "
                 f"{h['ezme_n']} ({h['ezme_isabet'][0]}/{h['ezme_isabet'][1]}) | {h['havuz_disi_n']} ({h['havuz_disi_dogru_n']}) | "
                 f"{h['judge_yanlis_onay'][0]}/{h['judge_yanlis_onay'][1]} |")
    L += ["", "Kurgusal hata tablosu: `kurgusal-hata-tablosu.md`."]
    if "val_test" in O:
        L += ["", "## 9. val → test", "", "| satır | val Δ | test Δ | fark |", "|---|---|---|---|"]
        L += [f"| {k} | {f(v['val'])} | {f(v['test'])} | {f(v['fark'])} |" for k, v in O["val_test"].items()]
    L += ["", f"*Süre {O['sure_sn']} s. Analizden sonra test'e dayalı istem/eşik/kart/kol değişikliği yasaktır (on-kayit-ek §8).*"]
    return "\n".join(L) + "\n"


def kurgusal_md(O: dict) -> str:
    KH = O["kurgusal_hata"]
    L = [f"# Kurgusal hata tablosu — EK kollar ({O['kip']})", "",
         "*on-kayit-ek §6; metrikler.py H1 v2.1 DONMUŞ + h1b_aritmetik; tanım eklenmedi. Oranlar yüzde, 3 seed havuzlu; Wilson %95 GA.*", "",
         "| kol | içerik / baglam | H-1 (pay/payda) | Wilson | H-1b | Wilson |", "|---|---|---|---|---|---|"]
    ct = KH["CoT"]["H1_taban"]
    L.append(f"| CoT | tek yanıt / None | {f(ct['h1_oran'], 2, False)} ({ct['h1'][0]}/{ct['h1'][1]}) | — | {f(ct['h1b_oran'], 2, False)} ({ct['h1b'][0]}/{ct['h1b'][1]}) | — |")
    for t in ("t0", "t1"):
        L.append(f"| H01 {t} | Solver {t} | {', '.join(str(KH['H01']['H1'][str(S)][t]['h1_oran']) for S in SS)} (seed) | — | "
                 f"{', '.join(str(KH['H01']['H1'][str(S)][t]['h1b_oran']) for S in SS)} | — |")
    for kol, alan, aciklama in (("ToT", "H1_toplam", "tek yanıt (uzmanlar dahil) / None"), ("H08", "H1_judge_toplam", "Judge / üç tur-1 çözümü")):
        x = KH[kol][alan]
        L.append(f"| {kol} | {aciklama} | {f(x['h1_oran'], 2, False)} ({x['h1'][0]}/{x['h1'][1]}) | {x['h1_wilson']} | "
                 f"{f(x['h1b_oran'], 2, False)} ({x['h1b'][0]}/{x['h1b'][1]}) | {x['h1b_wilson']} |")
    for t in ("t0", "t1"):
        L.append(f"| H04-test {t} | Solver {t} (debate baglam kuralı) | "
                 f"{', '.join(str(KH['H04-test']['H1'][str(S)][t]['h1_oran']) for S in SS)} (seed) | — | "
                 f"{', '.join(str(KH['H04-test']['H1'][str(S)][t]['h1b_oran']) for S in SS)} | — |")
    L += ["", "Oracle gap (puan): " + "; ".join(f"{k} " + ", ".join(f(KH[k]['oracle_gap'][str(S)]['gap']) for S in SS) for k in ("H04-test", "H08"))
          + "; ToT —.", "", f"*{KH['not']}*"]
    return "\n".join(L) + "\n"


def leaderboard(O: dict, cikti: Path):
    C = O["tam"]
    ad = f"ek-{'test' if O['split'] == 'test1319' else 'val'}-leaderboard"
    rows = [{"kol": k, "acc_ort": v["ort"], "acc_std": v["std"], "seed": v["seed"]} for k, v in C["acc"].items()]
    with open(cikti / f"{ad}.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=["kol", "acc_ort", "acc_std", "seed"]); w.writeheader(); w.writerows(rows)  # noqa: E702
    L = [f"# {ad} — {O['kip']}", "", "| kol | acc ort ± std | seed |", "|---|---|---|"]
    L += [f"| {r['kol']} | {f(r['acc_ort'], 2, False)} ± {f(r['acc_std'], 2, False)} | {', '.join(f(x, 2, False) for x in r['seed'])} |" for r in rows]
    (cikti / f"{ad}.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=("val300", "test1319"))
    ap.add_argument("--cot", nargs=3, required=True); ap.add_argument("--sc", nargs=3, required=True)
    ap.add_argument("--h01", nargs=3, required=True)
    ap.add_argument("--tot", nargs=3); ap.add_argument("--h04t", nargs=3); ap.add_argument("--h08", nargs=3)
    ap.add_argument("--tot-kt", type=int); ap.add_argument("--h08-kt", type=int)
    ap.add_argument("--val-tok-tot", type=float); ap.add_argument("--val-tok-h08", type=float)
    ap.add_argument("--val-json", default=None)
    ap.add_argument("--tur2-h04", nargs=3, default=["runs/20261020-202502_h04_s0", "runs/20261020-203209_h04_s1", "runs/20261020-203914_h04_s2"])
    ap.add_argument("--tur2-h05", nargs=3, default=["runs/20261020-200344_h05_s0", "runs/20261020-200529_h05_s1", "runs/20261020-200731_h05_s2"])
    ap.add_argument("--platinum-ids", default="data/splits/test_platinum_ids.json")
    ap.add_argument("--platinum-gold", default="data/splits/test_platinum_gold.json")
    ap.add_argument("--cikti", default="sonuclar")
    ap.add_argument("--kuru", action="store_true")
    ap.add_argument("--sahte-beyan", action="store_true", help="ek kayıtlar sahte (kuru koşu)")
    ap.add_argument("--yalniz-regresyon", action="store_true")
    ap.add_argument("--ikinci-kez-beyanli", action="store_true")
    a = ap.parse_args()
    cikti = K.dizin(a.cikti)
    gercek = a.split == "test1319" and not a.yalniz_regresyon
    if gercek:
        if not KILIT.exists():
            print(f"[ek_analiz] RED: test kilidi kapalı ({KILIT} yok)", file=sys.stderr); return 2
        if (cikti / "ek-analiz.json").exists() and not a.ikinci_kez_beyanli:
            print("[ek_analiz] RED: analiz zaten koşulmuş (§8 bir kez)", file=sys.stderr); return 2
        if a.tot_kt is None or a.h08_kt is None:
            print("[ek_analiz] RED: test kipinde --tot-kt ve --h08-kt (val'den, §10 ek satırı) zorunlu", file=sys.stderr); return 2
    else:
        if "_kuru-kosu-ek" not in str(cikti) and not (a.split == "val300" and not a.kuru):
            print("[ek_analiz] RED: kuru koşu / yalnız-regresyon çıktısı sonuclar/_kuru-kosu-ek altında olmalı", file=sys.stderr); return 2
    if not a.yalniz_regresyon and not (a.tot and a.h04t and a.h08):
        print("[ek_analiz] RED: --tot, --h04t, --h08 (3'er dizin) gerekli (ya da --yalniz-regresyon)", file=sys.stderr); return 2
    if a.split != "test1319":
        a.platinum_ids = None
    elif a.platinum_ids and not K.dizin(a.platinum_ids).exists():
        a.platinum_ids = None
    cikti.mkdir(parents=True, exist_ok=True)
    O = jnorm(calistir(a))
    on = "ek-analiz" if not a.yalniz_regresyon else f"ek-regresyon-{a.split}"
    if a.split == "val300" and not a.kuru and not a.yalniz_regresyon:
        on = "ek-analiz-val"
    (cikti / f"{on}.json").write_text(json.dumps(O, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (cikti / f"{on}.md").write_text(md_yaz(O), encoding="utf-8")
    if O.get("durum") == "TAMAM":
        (cikti / "kurgusal-hata-tablosu.md").write_text(kurgusal_md(O), encoding="utf-8")
        leaderboard(O, cikti)
    print(f"[ek_analiz] {O['kip']} · regresyon {O['regresyon']['esit']}/{O['regresyon']['n']} eşit · durum {O.get('durum')} → {cikti}/{on}.json")
    for x in O["regresyon"]["esit_degil"][:20]:
        print(f"   ✗ {x['ad']}: yeni {x['yeni']} · referans {x['referans']}")
    if O.get("durum") == "TAMAM" and a.split != "test1319":
        print(f"[ek_analiz] sınıflar (val/kuru, karar değil): {O['siniflar']['H07']} · {O['siniflar']['H08_R1_R3']} · {O['siniflar']['H08_R4']}")
    return 0 if O.get("durum") in ("TAMAM", "yalnız regresyon (ek kayıt verilmedi)") else 3


if __name__ == "__main__":
    sys.exit(main())
