#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""test_hesap.py — hesap.py tetik/karar/token kurallarının sentetik kayıtla sınanması (LLM yok, dosya yazmaz).
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h02-h03-hesap/test_hesap.py → rc=0 ⇔ hepsi geçti"""
from __future__ import annotations

import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hesap as H  # noqa: E402


def ajan(pred, gold, ct=200, pt=100, fr="stop"):
    return {"pred": pred, "dogru": pred is not None and abs(pred - gold) < 1e-6, "completion_tokens": ct,
            "prompt_tokens": pt, "finish_reason": fr, "kirpildi": fr == "length"}


def kayit(pid, gold, t0, t1, t2=None, ozel0=None):
    from degerlendir import cogunluk_oyu, dogru_mu
    T = []
    for t, pr in enumerate([t0, t1] + ([t2] if t2 else [])):
        aj = [ajan(p, gold, pt=100 + 900 * t) for p in pr]
        if t == 0 and ozel0:
            aj[0].update(ozel0)
        kc = cogunluk_oyu([a["pred"] for a in aj])
        T.append({"ajanlar": aj, "karar_cogunluk": kc, "dogru_karar": dogru_mu(kc, gold),
                  "bolunme": "None'lu" if any(p is None for p in pr) else {1: "3/3", 2: "2/1", 3: "1/1/1"}[len(set(pr))]})
    k = {"id": pid, "gold": gold, "seed_S": 0, "turlar": T}
    for t, x in enumerate(T):
        k[f"karar_cogunluk_t{t}"], k[f"dogru_t{t}"] = x["karar_cogunluk"], x["dogru_karar"]
    return k


def test_h02_kurallari():
    K = [kayit("a", 7, [7, 7, 7], [7, 8, 8]),          # oybirliği doğru, H01 bozuyor → H02 korur
         kayit("b", 7, [7, 8, 8], [7, 7, 8]),          # bölünmüş → tartışma, H01 doğru
         kayit("c", 7, [None, 7, 7], [7, 7, 7]),       # 2 + None oybirliği DEĞİL → tetik
         kayit("d", 7, [5, 5, 5], [7, 7, 5])]          # oybirliği yanlış → H02 yanlış, H01 doğru
    r = {x["id"]: x for x in H.h02_satirlar(K, {}, set())}
    assert [r[i]["tetik"] for i in "abcd"] == [0, 1, 1, 0]
    assert r["a"]["dogru_H02"] == 1 and r["a"]["dogru_H01"] == 0 and r["a"]["cagri_H02"] == 3
    assert r["a"]["token_H02"] == 3 * 300 and r["a"]["token_H01_ana"] == 3 * 300 + 3 * 1200
    assert r["b"]["token_H02"] == r["b"]["token_H01_ana"] and r["b"]["cagri_H02"] == 6
    assert r["d"]["dogru_H02"] == 0 and r["d"]["dogru_H01"] == 1
    assert r["c"]["tetik_2orn"] == 1 and r["a"]["tetik_2orn"] == 0 and r["a"]["cagri_H02_2orn"] == 2
    o = H.h02_ozet(list(r.values()), 0, {}, {})
    assert o["oybirligi_dilimi"]["H01_cw_ids"] == ["a"] and o["oybirligi_dilimi"]["H01_wc_ids"] == ["d"]
    assert o["delta_H02_H01"] == 0.0 and o["n_tetik"] == 2


def test_h03_kurallari():
    K = [kayit("a", 7, [8, 7, 7], [7, 7, 7], ozel0={"completion_tokens": 1500}),        # uzun → tetik, kurtarma
         kayit("b", 7, [8, 7, 7], [7, 7, 7], ozel0={"completion_tokens": 1000}),        # = 1000 tetik DEĞİL (> 1000)
         kayit("c", 7, [7, 8, 8], [8, 8, 8], ozel0={"finish_reason": "length"}),        # kırpık → tetik, bozulma
         kayit("d", 7, [None, 7, 7], [7, 7, 7]),                                         # None → tetik
         kayit("e", 7, [7, 7, 7], [7, 7, 7], ozel0={"completion_tokens": 600})]         # yalnız 500 duyarlılığında
    r = {x["id"]: x for x in H.h03_satirlar(K, {}, set(), {})}
    assert [r[i]["tetik"] for i in "abcde"] == [1, 0, 1, 1, 0]
    assert r["a"]["tetik_nedeni"] == "gt1000" and r["c"]["tetik_nedeni"] == "length" and r["d"]["tetik_nedeni"] == "none"
    assert r["a"]["dogru_H03"] == 1 and r["b"]["dogru_H03"] == 0 and r["c"]["dogru_H03"] == 0 and r["d"]["dogru_H03"] == 1
    assert r["b"]["cagri_H03"] == 1 and r["b"]["token_H03"] == 1100 and r["a"]["cagri_H03"] == 6
    assert r["c"]["dogru_H03sc"] == 0 and r["a"]["dogru_H03sc"] == 1 and r["a"]["cagri_H03sc"] == 3
    assert r["e"]["tetik_500"] == 1 and r["b"]["tetik_500"] == 1
    o = H.h03_ozet(list(r.values()), 0, {})
    assert o["wc_vs_S00"] == 2 and o["cw_vs_S00"] == 1 and o["net_kurtarma_vs_S00"] == 1   # a, d kurtarıldı; c bozuldu
    assert o["n_tetik"] == 3 and o["tetiklenen_S00_hata_orani"] == round(2 / 3, 4)


def test_mcnemar_ve_wilson():
    m = H.mcnemar({"a": True, "b": False, "c": False}, {"a": False, "b": True, "c": True})
    assert m["b_wc"] == 2 and m["c_cw"] == 1 and abs(m["p_cc"] - 1.0) < 1e-9          # (|2−1|−1)²/3 = 0
    assert H.mcnemar({"a": True}, {"a": True})["p_cc"] == 1.0
    lo, hi = H.wilson(0, 10)
    assert lo == 0.0 and 0.27 < hi < 0.31
    assert H.auroc([1, 2, 3, 4], [False, False, True, True]) == 1.0
    assert H.yuvarla(2.5) == 3 and H.yuvarla(12.49) == 12


def main() -> int:
    hata = 0
    ts = [(n, f) for n, f in globals().items() if n.startswith("test_")]
    for n, f in ts:
        try:
            f(); print(f"  OK   {n}")
        except Exception:  # noqa: BLE001
            hata += 1; print(f"  FAIL {n}\n{traceback.format_exc()}")
    print(f"{len(ts)} test, başarısız: {hata}")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
