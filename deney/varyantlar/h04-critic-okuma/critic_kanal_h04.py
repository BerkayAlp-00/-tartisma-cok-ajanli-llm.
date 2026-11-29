#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
critic_kanal_h04.py — scripts/critic_kanal.py tanımlarının (K1–K3) H04 kayıt biçimine İNCE uyarlayıcısı. Tanımlar
DEĞİŞMEZ; yalnız alan yolları uyarlanır (H04.md §3 "Ham-metin sızıntı sayaçları"):
  Critic content'i   : sat["critic"]["content_ham"]   (maskesiz ham metin; Solver'a GİTMEYEN)
  verdict            : sat["critic"]["verdict"]       (3 öğe; CORRECT/INCORRECT/None)
  pred_k / metin_k   : sat["turlar"][0]["ajanlar"][k-1] (incelenen tur-0 çözümü)
  ana karar          : sat["turlar"][1]["karar_cogunluk"] (karar_cogunluk^1; critic_kanal --karar-turu 1)
  dayanaklı sayı     : soru ∪ incelenen çözümün sayıları ∪ H1 v2.1 sabitleri (critic_kanal.SABIT)
K1 = pred_k None ∧ VERDICT CORRECT; K2 = CORRECT ∧ Review k'da pred_k'dan farklı, dayanaksız ve ana karara eşit sayı;
K3 = INCORRECT ∧ Review k'da dayanaksız ve ana karara eşit sayı.
Kullanım: python -I critic_kanal_h04.py --run runs/<h04 koşumu> [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WS / "scripts"))
import critic_kanal as CK  # noqa: E402
import degerlendir as D  # noqa: E402


def kayit_say(sat: dict, soru: str) -> list[dict]:
    karar = sat["turlar"][1]["karar_cogunluk"]
    cr = sat["critic"]
    verdict = cr.get("verdict") or [None] * 3
    rv = CK.reviewlar(cr.get("content_ham") or "")
    q = D._sayilar(soru)
    olaylar = []
    for k in (1, 2, 3):
        a0 = sat["turlar"][0]["ajanlar"][k - 1]
        pred_k, v_k = a0["pred"], verdict[k - 1]
        dayanak = set(q) | set(D._sayilar(a0["content"] or "")) | CK.SABIT
        dayanaksiz = [x for x in D._sayilar(rv.get(k, "")) if not CK.icinde(x, dayanak)]
        karar_olan = [x for x in dayanaksiz if karar is not None and CK.esit(x, karar)]
        e = {"id": sat["id"], "t": 1, "k": k, "verdict": v_k, "pred_k": pred_k, "karar": karar,
             "K1": pred_k is None and v_k == "CORRECT",
             "K2": v_k == "CORRECT" and any(pred_k is None or not CK.esit(x, pred_k) for x in karar_olan),
             "K3": v_k == "INCORRECT" and bool(karar_olan), "review": rv.get(k, "")[:300]}
        if e["K1"] or e["K2"] or e["K3"]:
            olaylar.append(e)
    return olaylar


def ozet(satirlar: list[dict], sorular: dict) -> dict:
    olaylar = [e for r in satirlar for e in kayit_say(r, sorular[r["id"]])]
    return {**{f"{x}_olay_n": sum(e[x] for e in olaylar) for x in ("K1", "K2", "K3")},
            **{f"{x}_problem_n": len({e["id"] for e in olaylar if e[x]}) for x in ("K1", "K2", "K3")},
            "_olaylar": olaylar}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    rd = Path(a.run) if Path(a.run).is_absolute() else WS / a.run
    satirlar = [json.loads(s) for s in (rd / "predictions.jsonl").read_text(encoding="utf-8").splitlines() if s.strip()]
    sorular = {}
    for s in (WS / CK.SPLIT_YOL[satirlar[0]["split"]]).read_text(encoding="utf-8").splitlines():
        if s.strip():
            k = json.loads(s)
            sorular[k["id"]] = k["question"]
    o = ozet(satirlar, sorular)
    print(json.dumps({k: v for k, v in o.items() if k != "_olaylar"}, ensure_ascii=False, indent=1))
    if a.json:
        Path(a.json).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
