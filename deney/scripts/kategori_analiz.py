#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
kategori_analiz.py — test1319 sonuçlarının SORU TÜRÜNE göre ayrıştırılması (KEŞİFSEL; ön-kayıtta yok).
LLM çağrısı yok; yalnız mevcut test kayıtları okunur. Kol tanımları k5_analiz.py ile birebir aynıdır
(Analiz sınıfı yeniden kullanılır): CoT, SC-k kanonik (havuz s9–s11), H01 t=1 çoğunluk kararı, L1 = H01 tur-0 (SC-3).

Kategoriler sonuçlardan bağımsız, yalnız sorudan ve GSM8K altın çözümünden türetilir:
  adim : altın çözümdeki akıl yürütme satırı sayısı (veri_hazirla.n_steps_of): 2 | 3 | 4 | 5+
  islem: altın çözümdeki <<...>> hesap ek açıklamaları ve soru metni:
         TC  = yalnız toplama/çıkarma
         CB  = çarpma/bölme içerir, oran/kesir yok
         OKY = oran/kesir/yüzde/ondalık (soru metninde %, 'percent', kesir sözcüğü ya da a/b; ya da tam sayı olmayan ara sonuç)

Her kategori × karşılaştırma × seed için: doğruluklar, McNemar b/c, süreklilik düzeltmeli χ² p (makaleyle aynı) ve kesin
binom p; Holm düzeltmesi seed içinde, boyut başına tüm (kategori × karşılaştırma) hücreleri üzerinde. Ayrıca seed
ortalamalı problem farkı için problem-bootstrap %95 GA (B=10 000) ve kategoriler arası farklılık (heterojenlik) için
etiket-permütasyon testi (B=10 000).

Kullanım (WS kökünden):  env/.venv/bin/python -I scripts/kategori_analiz.py
Çıktı: sonuclar/kategori-analiz/{kategori-analiz.json, kategori-analiz.md, kategoriler.csv}
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_analiz as K  # noqa: E402

CIKTI = WS / "sonuclar/kategori-analiz"
RNG = 20261113
B = 10000
KAYIT = json.loads((WS / "sonuclar/k5-analiz.json").read_text(encoding="utf-8"))["kayitlar"]

KESIR_SOZ = re.compile(r"\b(half|halves|third|thirds|quarter|quarters|fourth|fifths?|sixths?|eighths?|tenths?|"
                       r"fraction|ratio|percent|percentage)\b|%|\b\d+\s*/\s*\d+\b|\b\d*\.\d+\b", re.I)
HESAP = re.compile(r"<<([^=>]*)=([^>]*)>>")


def tam_mi(s: str) -> bool:
    s = s.strip().replace(",", "")
    try:
        return Fraction(s).denominator == 1
    except (ValueError, ZeroDivisionError):
        return True


def kategoriler(r: dict) -> dict:
    n = r["n_steps"]
    adim = str(n) if n <= 4 else "5+"
    hes = HESAP.findall(r["answer"])
    ifade = "".join(a for a, _ in hes)
    if KESIR_SOZ.search(r["question"]) or any(not tam_mi(s) for _, s in hes):
        islem = "OKY"
    elif "*" in ifade or "/" in ifade or "x" in ifade.lower():
        islem = "CB"
    else:
        islem = "TC"
    return {"adim": adim, "islem": islem}


BOYUT = {"adim": ["2", "3", "4", "5+"], "islem": ["TC", "CB", "OKY"]}
AD = {"adim": {"2": "2 adım", "3": "3 adım", "4": "4 adım", "5+": "5+ adım"},
      "islem": {"TC": "Yalnız toplama/çıkarma", "CB": "Çarpma/bölme (tam sayı)", "OKY": "Oran/kesir/yüzde"}}


def args_ns():
    y = lambda ad, anahtarlar: [KAYIT[ad][str(k)]["yol"] for k in anahtarlar]  # noqa: E731
    return argparse.Namespace(split="test1319", cot=y("cot", [0, 1, 2]), sc=y("sc", [9, 10, 11]),
                              h01=y("h01", [0, 1, 2]), t4=None, t5=None)


def mcn(ref, var, ids):
    b = sum((not ref[i]) and var[i] for i in ids)
    c = sum(ref[i] and not var[i] for i in ids)
    m = K.H.mcnemar({i: ref[i] for i in ids}, {i: var[i] for i in ids})
    return b, c, m["p_cc"], K.binom_p(b, c)


def main() -> int:
    A = K.Analiz(args_ns())
    ids, gold, SS = A.ids, A.gold, A.SS
    kat = {i: kategoriler(A.veri[i]) for i in ids}

    kol = {"CoT": {S: A.dog(A.k_cot(S), gold, ids) for S in SS},
           "L1 (tur-0, SC-3)": {S: A.dog(A.k_deb(A.h01, S, 0), gold, ids) for S in SS},
           "H01": {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS}}
    for k in (3, 6, 13, 30):
        kol[f"SC-{k}"] = {S: A.sc_kan(S, k, gold, ids) for S in SS}

    KIYAS = [("SC-6", "CoT"), ("SC-13", "CoT"), ("H01", "CoT"), ("H01", "SC-6"), ("H01", "SC-13"),
             ("L1 (tur-0, SC-3)", "CoT"), ("H01", "L1 (tur-0, SC-3)")]

    rng = np.random.default_rng(RNG)
    O = {"aciklama": "KEŞİFSEL kategori ayrıştırması; ön-kayıtlı değil, karar vermez.", "n": len(ids),
         "kategori_sayilari": {}, "dogruluk": {}, "kiyas": {}, "heterojenlik": {}}

    # doğrulama: tüm küme b/c makaledeki test_primary ile aynı olmalı
    dogrulama = {}
    for v, r in (("H01", "CoT"), ("H01", "SC-6"), ("H01", "SC-13")):
        dogrulama[f"{v} − {r}"] = [mcn(kol[r][S], kol[v][S], ids)[:2] for S in SS]
    O["tum_kume_bc_dogrulama"] = dogrulama

    for bt, kats in BOYUT.items():
        grup = {g: [i for i in ids if kat[i][bt] == g] for g in kats}
        O["kategori_sayilari"][bt] = {g: len(v) for g, v in grup.items()}
        O["dogruluk"][bt] = {g: {k: K.r4(np.mean([np.mean([kol[k][S][i] for i in v]) for S in SS])) for k in kol}
                             for g, v in grup.items()}
        hucre = []
        for v_ad, r_ad in KIYAS:
            ad = f"{v_ad} − {r_ad}"
            # problem başına seed ortalamalı fark
            d = {i: np.mean([int(kol[v_ad][S][i]) - int(kol[r_ad][S][i]) for S in SS]) for i in ids}
            for g, gi in grup.items():
                x = np.array([d[i] for i in gi])
                bs = np.sort(x[rng.integers(0, len(x), size=(B, len(x)))].mean(axis=1))
                sat = {"boyut": bt, "kategori": g, "kiyas": ad, "n": len(gi), "delta_pp": K.r4(100 * x.mean()),
                       "ga95_pp": [K.r4(100 * bs[int(0.025 * B)]), K.r4(100 * bs[int(0.975 * B) - 1])], "seed": {}}
                for S in SS:
                    b, c, pcc, pbin = mcn(kol[r_ad][S], kol[v_ad][S], gi)
                    sat["seed"][S] = {"b": b, "c": c, "p_cc": pcc, "p_binom": pbin}
                hucre.append(sat)
            # heterojenlik: kategori etiketlerini karıştırarak ağırlıklı kategori-arası varyans
            x = np.array([d[i] for i in ids])
            etk = np.array([kats.index(kat[i][bt]) for i in ids])

            def ist(e):
                m = x.mean()
                return sum((e == j).sum() * (x[e == j].mean() - m) ** 2 for j in range(len(kats)))
            gozlenen = ist(etk)
            perm = np.array([ist(rng.permutation(etk)) for _ in range(B)])
            O["heterojenlik"].setdefault(bt, {})[ad] = K.r4((1 + (perm >= gozlenen).sum()) / (B + 1))
        # Holm: seed içinde, boyuttaki tüm hücreler
        for S in SS:
            adj = K.holm([h["seed"][S]["p_cc"] for h in hucre])
            for h, pa in zip(hucre, adj):
                s = h["seed"][S]
                s["p_holm"] = pa
                s["lehte_anlamli"] = bool(s["b"] > s["c"] and pa < 0.05)
                s["aleyhte_anlamli"] = bool(s["b"] < s["c"] and pa < 0.05)
        for h in hucre:
            h["n_seed_lehte"] = sum(h["seed"][S]["lehte_anlamli"] for S in SS)
            h["n_seed_aleyhte"] = sum(h["seed"][S]["aleyhte_anlamli"] for S in SS)
            h["n_seed_ham_p05_lehte"] = sum(h["seed"][S]["b"] > h["seed"][S]["c"] and h["seed"][S]["p_cc"] < 0.05 for S in SS)
        O["kiyas"][bt] = hucre

    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "kategori-analiz.json").write_text(json.dumps(O, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(CIKTI / "kategoriler.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "n_steps", "adim", "islem"])
        for i in ids:
            w.writerow([i, A.veri[i]["n_steps"], kat[i]["adim"], kat[i]["islem"]])
    (CIKTI / "kategori-analiz.md").write_text(md(O), encoding="utf-8")
    print(md(O))
    return 0


def md(O) -> str:
    L = ["# Soru türüne göre ayrıştırma (test1319, KEŞİFSEL)", "",
         "Kategoriler yalnız sorudan ve altın çözümden türetildi; ön-kayıtta yoktu, karar vermez. Kol tanımları k5_analiz.py ile aynı.",
         "", "Tüm küme b/c doğrulaması (makale tab:test-primary ile aynı olmalı): "
         + "; ".join(f"{k}: " + ", ".join(f"{b}/{c}" for b, c in v) for k, v in O["tum_kume_bc_dogrulama"].items()), ""]
    for bt in BOYUT:
        L += [f"## Boyut: {bt}", "", "### Doğruluk (3 seed ortalaması, %)", "",
              "| Kategori | n | " + " | ".join(O["dogruluk"][bt][BOYUT[bt][0]]) + " |",
              "|---|---|" + "---|" * len(O["dogruluk"][bt][BOYUT[bt][0]])]
        for g in BOYUT[bt]:
            L.append(f"| {AD[bt][g]} | {O['kategori_sayilari'][bt][g]} | "
                     + " | ".join(f"{100 * a:.1f}" for a in O["dogruluk"][bt][g].values()) + " |")
        L += ["", "### Karşılaştırmalar", "",
              "| Karşılaştırma | Kategori | n | Δ (pp) [%95 GA] | s0 b/c (p, p_Holm) | s1 b/c (p, p_Holm) | s2 b/c (p, p_Holm) | Lehte (Holm) | Aleyhte (Holm) |",
              "|---|---|---|---|---|---|---|---|---|"]
        for h in O["kiyas"][bt]:
            s = h["seed"]
            L.append(f"| {h['kiyas']} | {AD[bt][h['kategori']]} | {h['n']} | {h['delta_pp']:+.2f} [{h['ga95_pp'][0]:+.2f}, {h['ga95_pp'][1]:+.2f}] | "
                     + " | ".join(f"{s[S]['b']}/{s[S]['c']} ({s[S]['p_cc']:.3f}, {s[S]['p_holm']:.3f})" for S in (0, 1, 2))
                     + f" | {h['n_seed_lehte']}/3 | {h['n_seed_aleyhte']}/3 |")
        L += ["", "### Heterojenlik (kategoriler arasında Δ farklı mı? permütasyon p)", ""]
        L += [f"- {k}: p = {v:.4f}" for k, v in O["heterojenlik"][bt].items()]
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    raise SystemExit(main())
