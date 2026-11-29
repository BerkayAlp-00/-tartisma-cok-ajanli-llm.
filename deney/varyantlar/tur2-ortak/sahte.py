#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""sahte.py — Tur 2 testleri için belirlenimci sahte LLM ve sahte H01 kaydı üreticisi (API'ye istek ATMAZ)."""
from __future__ import annotations

import json
import threading
from types import SimpleNamespace

import tur2_ortak as T

DC, P = T.DC, T.P
SORU = "Tom has 3 apples and buys {question} 4 more. How many apples does he have? (braces {} test)"
ALTIN = "Tom has 3 + 4 = <<3+4=7>>7 apples.\n#### 7"
GOLD = 7


def cozum(v, t, j, seed):
    if v is None:
        return f"#### Agent {'abc'[j]} round {'xyz'[t]}: I cannot decide. Using {{x}} and ```code```."
    return f"#### Agent {j} round {t} (seed {seed}). Using {{x}} and ```code``` here.\nFinal: \\boxed{{{v}}}"


class SahteLLM:
    """seed → (t, r, j) = ((seed % 1000) // 100, (seed % 100) // 10, seed % 10). yanit(t, r, j, mesajlar, seed) →
    (content, finish_reason). Her çağrının (t, r, j, seed, mesajlar) kaydı tutulur."""

    def __init__(self, yanit):
        self.yanit, self.kayit, self.k = yanit, [], threading.Lock()

    def __call__(self, mesajlar, seed):
        t, r, j = (seed % 1000) // 100, (seed % 100) // 10, seed % 10
        with self.k:
            self.kayit.append((t, r, j, seed, [dict(m) for m in mesajlar]))
        content, fr = self.yanit(t, r, j, mesajlar, seed)
        return SimpleNamespace(content=content, prompt_eval_count=10 + len(mesajlar), eval_count=50 + j + 10 * t + r,
                               done_reason=fr, hata=None, sure_sn=0.01, n_yeniden_deneme=0,
                               ekstra={"yanit_model": "ministral-8b-2512", "yanit_id": f"id{seed}"})


def tablo_yanit(tablo: dict, ozel: dict | None = None):
    """tablo[(t, j)] = pred değeri (r = 0 Solver)."""
    ozel = ozel or {}

    def f(t, r, j, mesajlar, seed):
        if (t, r, j) in ozel:
            return ozel[(t, r, j)]
        return cozum(tablo[(t, j)], t, j, seed), "stop"
    return f


def h01_kaydi_yap(t0, t1, t2=(7, 7, 7), S=0, soru=SORU, gold=GOLD, altin=ALTIN, pid="p0", cot=None, ozel=None):
    """H01 akışıyla (DC.problem_kos, R=2) sahte H01 satırı (JSON gidiş-dönüşlü)."""
    tablo = {**{(0, j): v for j, v in enumerate(t0)}, **{(1, j): v for j, v in enumerate(t1)},
             **{(2, j): v for j, v in enumerate(t2)}}
    llm = SahteLLM(tablo_yanit(tablo, ozel))
    k = DC.problem_kos(soru, gold, S, 2, llm, DC.sizinti_denetleyici(altin))
    sat = {"id": pid, "gold": gold, "n_steps": 3, "split": "val300", "seed_S": S, "R": 2, **k,
           "cot_eslesik_dogru": cot, "sure_sn": 0.1}
    return json.loads(json.dumps(sat)), llm
