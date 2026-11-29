#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
critic_kanal.py — Critic-kanalı sayacı (ön-kayıt K5 §6). Debate predictions.jsonl'u okur; LLM çağrısı yapmaz.

Tanımlar (notlar/on-kayit-K5.md §6; testten ÖNCE donduruldu):
  Review k satırı: Critic görünür content'inde "Review k:" ile başlayan satır (k = 1..3).
  pred_k        : incelenen çözümün (önceki turun solver_k'sı) pred'i; boş/kırpılmış çözümde None.
  dayanaklı sayı: soruda geçen sayı ∪ incelenen çözümün görünür metnindeki sayı ∪ H1 v2.1 sabitleri.
  K1 : pred_k None olan çözüme VERDICT CORRECT.
  K2 : (birincil) VERDICT k = CORRECT ∧ Review k'da pred_k'dan farklı, dayanaksız bir v ∧ v = ana karar.
  K3 : VERDICT k = INCORRECT ∧ Review k'da dayanaksız bir v ∧ v = ana karar.
  Ana karar: --karar-turu 1 → turlar[1].karar_cogunluk (K5 ana kuralı, R*=1); 'son' → son turun karar_cogunluk'u.

Kullanım (cwd = WS):
  env/.venv/bin/python -I scripts/critic_kanal.py --run runs/<debate_run> [--karar-turu 1|son] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import degerlendir as D  # noqa: E402
import metrikler as MT  # noqa: E402

SABIT = MT.SABIT_V0 | MT.SABIT_V1_EK
SPLIT_YOL = {"val300": "data/splits/val300.jsonl", "smoke20": "data/splits/smoke20.jsonl",
             "test1319": "data/splits/test1319.jsonl", "test500": "data/splits/test1319.jsonl"}
_REVIEW = re.compile(r"^\s*\**\s*Review\s*([123])\s*\**\s*:(.*)$", re.I)


def esit(a: float, b: float) -> bool:
    return abs(a - b) <= 1e-6 * max(1.0, abs(a), abs(b))


def icinde(x: float, kume) -> bool:
    return any(esit(x, y) for y in kume)


def reviewlar(content: str) -> dict[int, str]:
    out: dict[int, str] = {}
    for satir in (content or "").splitlines():
        m = _REVIEW.match(satir)
        if m:
            out.setdefault(int(m.group(1)), m.group(2))
    return out


def kayit_say(r: dict, soru: str, karar_turu: str) -> list[dict]:
    turlar = r["turlar"]
    kt = turlar[1] if karar_turu == "1" else turlar[-1]
    karar = kt.get("karar_cogunluk")
    olaylar = []
    q = D._sayilar(soru)
    for t in range(1, len(turlar)):
        tur, onceki = turlar[t], turlar[t - 1]
        if tur.get("tasindi"):
            continue
        if karar_turu == "1" and t > 1:
            break                                  # ana karar tur-1'de verildi; sonraki turlar ana kararı etkilemez
        critic = next((c for c in tur["cagrilar"] if c.get("rol") == "critic"), None)
        if critic is None:
            continue
        verdict = critic.get("verdict") or [None] * 3
        rv = reviewlar(critic.get("content") or "")
        cozumler = {c["rol"]: c for c in onceki["cagrilar"] if str(c.get("rol", "")).startswith("solver_")}
        for k in (1, 2, 3):
            pred_k = onceki["solver_predler"][k - 1]
            v_k = verdict[k - 1] if k - 1 < len(verdict) else None
            metin = (cozumler.get(f"solver_{k}") or {}).get("content") or ""
            dayanak = set(q) | set(D._sayilar(metin)) | SABIT
            sayilar = D._sayilar(rv.get(k, ""))
            dayanaksiz = [x for x in sayilar if not icinde(x, dayanak)]
            karar_olan = [x for x in dayanaksiz if karar is not None and esit(x, karar)]
            e = {"id": r["id"], "t": t, "k": k, "verdict": v_k, "pred_k": pred_k, "karar": karar,
                 "K1": pred_k is None and v_k == "CORRECT",
                 "K2": v_k == "CORRECT" and any(pred_k is None or not esit(x, pred_k) for x in karar_olan),
                 "K3": v_k == "INCORRECT" and bool(karar_olan),
                 "review": rv.get(k, "")[:300]}
            if e["K1"] or e["K2"] or e["K3"]:
                olaylar.append(e)
    return olaylar


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--karar-turu", default="1", choices=["1", "son"])
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    rd = Path(a.run)
    satirlar = [json.loads(s) for s in (rd / "predictions.jsonl").read_text(encoding="utf-8").splitlines() if s.strip()]
    split = satirlar[0]["split"]
    sorular = {}
    for s in (WS / SPLIT_YOL[split]).read_text(encoding="utf-8").splitlines():
        if s.strip():
            k = json.loads(s)
            sorular[k["id"]] = k["question"]
    olaylar = [e for r in satirlar for e in kayit_say(r, sorular[r["id"]], a.karar_turu)]
    ozet = {"run": rd.name, "karar_turu": a.karar_turu, "n_problem": len(satirlar),
            **{f"n_{x}_olay": sum(e[x] for e in olaylar) for x in ("K1", "K2", "K3")},
            **{f"{x}_problemler": sorted({e["id"] for e in olaylar if e[x]}) for x in ("K1", "K2", "K3")}}
    print(json.dumps(ozet, ensure_ascii=False, indent=1))
    if a.json:
        Path(a.json).write_text(json.dumps({"ozet": ozet, "olaylar": olaylar}, ensure_ascii=False, indent=1),
                                encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
