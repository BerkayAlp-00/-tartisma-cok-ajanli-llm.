#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
model_analiz.py — Çok-model replikasyonunun TEK model analizi (KEŞİFSEL; hoca isteği 2026-11-13).
Kol tanımları makaledeki K5 ana deneyiyle aynıdır; o modelin kendi kopyasındaki k5_analiz.Analiz sınıfı kullanılır.

Karşılaştırmalar (her seed için McNemar χ²cc; Holm seed içinde, m = 5):
  SC-6 − CoT · SC-k_t − CoT · H01 − CoT · H01 − SC-6 (eşit çağrı) · H01 − SC-k_t (eşit token)
k_t modelin KENDİ test token'ından: round(H01 token/problem ÷ SC token/örnek), 1..30 aralığında.
Ayrıca soru türü ayrıştırması (kategori_analiz.py ile aynı kategoriler; Holm boyut içinde, seed içinde).

Kullanım:
  env/.venv/bin/python -I model_analiz.py --ws <model_dizini> [--cot a b c --sc a b c --h01 a b c] [--ad AD]
  Yollar verilmezse <ws>/runs/{cot-test_s0..2, sc-havuz-test_s9..11, h01-test_s0..2} kullanılır.
Çıktı: <ws>/sonuclar/model-analiz.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

KAT_BETIK = Path(__file__).resolve().parent.parent / "deney" / "scripts" / "kategori_analiz.py"
B, RNG = 10000, 20261113


def yukle(ad, yol):
    sp = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", required=True)
    ap.add_argument("--ad")
    ap.add_argument("--cot", nargs=3)
    ap.add_argument("--sc", nargs=3)
    ap.add_argument("--h01", nargs=3)
    a = ap.parse_args()
    ws = Path(a.ws).resolve()
    sys.path.insert(0, str(ws / "scripts"))
    K = yukle("k5_analiz", ws / "scripts/k5_analiz.py")
    # kategori tanımları tek kaynaktan (8B çalışma alanındaki betik); onun k5_analiz importu sys.path'teki kopyayı alır
    sys.modules["k5_analiz"] = K
    KA = yukle("kategori_analiz", KAT_BETIK)

    r = lambda x, s: [str(ws / "runs" / f"{x}_s{i}") for i in s]  # noqa: E731
    ns = argparse.Namespace(split="test1319", cot=a.cot or r("cot-test", (0, 1, 2)), sc=a.sc or r("sc-havuz-test", (9, 10, 11)),
                            h01=a.h01 or r("h01-test", (0, 1, 2)), t4=None, t5=None)
    A = K.Analiz(ns)
    ids, gold, SS = A.ids, A.gold, A.SS

    # token eşleşmesi (modelin kendi test kaydından)
    h01_tok = float(np.mean([K.H.tok_tur(A.h01[S][i], (0, 1)) for S in SS for i in ids]))
    sc_tok = float(np.mean([x["tok"] for d in A.havuz_ham.values() for v in d.values() for x in v]))
    kt = int(min(30, max(1, round(h01_tok / sc_tok))))

    kol = {"CoT": {S: A.dog(A.k_cot(S), gold, ids) for S in SS},
           "H01": {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS},
           "L1": {S: A.dog(A.k_deb(A.h01, S, 0), gold, ids) for S in SS}}
    for k in sorted({3, 6, 13, kt, 30}):
        kol[f"SC-{k}"] = {S: A.sc_kan(S, k, gold, ids) for S in SS}
    KIYAS = [("SC-6", "CoT"), (f"SC-{kt}", "CoT"), ("H01", "CoT"), ("H01", "SC-6"), ("H01", f"SC-{kt}")]

    boot = K.Boot(len(ids))
    O = {"model": a.ad or ws.name, "n": len(ids), "k_t": kt, "h01_token_problem": round(h01_tok, 1),
         "sc_token_ornek": round(sc_tok, 1),
         "dogruluk": {k: {"seed": [K.r4(np.mean([v[S][i] for i in ids])) for S in SS],
                          "ort": K.r4(np.mean([np.mean([v[S][i] for i in ids]) for S in SS]))} for k, v in kol.items()},
         "kiyas": {}}
    satirlar = {f"{v} − {rf}": A.kiyas(f"{v} − {rf}", kol[v], kol[rf], ids, boot, "keşifsel") for v, rf in KIYAS}
    for S in SS:
        adj = K.holm([s["seed"][S]["p_cc"] for s in satirlar.values()])
        for s, pa in zip(satirlar.values(), adj):
            x = s["seed"][S]
            x["p_holm"] = pa
            x["lehte_anlamli"] = bool(x["b_wc"] > x["c_cw"] and pa < 0.05)
            x["aleyhte_anlamli"] = bool(x["b_wc"] < x["c_cw"] and pa < 0.05)
    for ad, s in satirlar.items():
        for S in SS:
            s["seed"][S].pop("w_c_ids", None)
            s["seed"][S].pop("c_w_ids", None)
        s["n_seed_lehte"] = sum(s["seed"][S]["lehte_anlamli"] for S in SS)
        s["n_seed_aleyhte"] = sum(s["seed"][S]["aleyhte_anlamli"] for S in SS)
        O["kiyas"][ad] = s

    # soru türü ayrıştırması
    kat = {i: KA.kategoriler(A.veri[i]) for i in ids}
    rng = np.random.default_rng(RNG)
    O["kategori"] = {}
    for bt, kats in KA.BOYUT.items():
        grup = {g: [i for i in ids if kat[i][bt] == g] for g in kats}
        hucre = []
        for v, rf in KIYAS:
            d = {i: np.mean([int(kol[v][S][i]) - int(kol[rf][S][i]) for S in SS]) for i in ids}
            for g, gi in grup.items():
                x = np.array([d[i] for i in gi])
                bs = np.sort(x[rng.integers(0, len(x), size=(B, len(x)))].mean(axis=1))
                h = {"kiyas": f"{v} − {rf}", "kategori": g, "n": len(gi), "delta_pp": K.r4(100 * x.mean()),
                     "ga95_pp": [K.r4(100 * bs[int(0.025 * B)]), K.r4(100 * bs[int(0.975 * B) - 1])],
                     "acc_var": K.r4(np.mean([kol[v][S][i] for S in SS for i in gi])),
                     "acc_ref": K.r4(np.mean([kol[rf][S][i] for S in SS for i in gi])), "seed": {}}
                for S in SS:
                    b, c, pcc, _ = KA.mcn(kol[rf][S], kol[v][S], gi)
                    h["seed"][S] = {"b": b, "c": c, "p_cc": pcc}
                hucre.append(h)
        for S in SS:
            for h, pa in zip(hucre, K.holm([h["seed"][S]["p_cc"] for h in hucre])):
                h["seed"][S]["p_holm"] = pa
        for h in hucre:
            h["n_seed_ham_lehte"] = sum(h["seed"][S]["b"] > h["seed"][S]["c"] and h["seed"][S]["p_cc"] < 0.05 for S in SS)
            h["n_seed_lehte"] = sum(h["seed"][S]["b"] > h["seed"][S]["c"] and h["seed"][S]["p_holm"] < 0.05 for S in SS)
            h["n_seed_aleyhte"] = sum(h["seed"][S]["b"] < h["seed"][S]["c"] and h["seed"][S]["p_holm"] < 0.05 for S in SS)
        O["kategori"][bt] = hucre

    cikti = ws / "sonuclar/model-analiz.json"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps(O, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)),
                     encoding="utf-8")
    print(f"{O['model']}: k_t={kt}  " + "  ".join(f"{k}={v['ort']:.4f}" for k, v in O["dogruluk"].items()))
    for ad, s in O["kiyas"].items():
        print(f"  {ad}: Δ={100 * s['delta_ort']:+.2f} GA={s['bootstrap']['ci95_problem']} b/c="
              + ", ".join(f"{s['seed'][S]['b_wc']}/{s['seed'][S]['c_cw']} p_H={s['seed'][S]['p_holm']:.3f}" for S in SS)
              + f"  lehte {s['n_seed_lehte']}/3 aleyhte {s['n_seed_aleyhte']}/3")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
