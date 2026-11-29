#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_h05.py — H05 birim testleri (sahte LLM; API'ye istek ATMAZ). Kart "Uygulama notu": Judge girdisi = kayıttaki
content'ler (bayt eşit); yedek kuralı (None → çoğunluk; katı = yanlış); havuz dışı / ezme tanımı; seed. Ek: Judge
oybirliğinde de çağrılır; Solver çağrısı yok; t0 dalı; sızıntı; kayıt denetimi; metrikler; test kilidi.
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h05-judge/test_h05.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import traceback
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI.parent / "tur2-ortak"))
import tur2_ortak as T  # noqa: E402
import sahte as SH  # noqa: E402

_sp = importlib.util.spec_from_file_location("h05_varyant_kos", BURASI / "varyant_kos.py")
V = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(V)
DC, P, WS = T.DC, T.P, T.WS


def judge_yanit(v, fr="stop"):
    def f(t, r, j, mesajlar, seed):
        assert r == 2 and j == 0, "yalnız Judge çağrılmalı"
        if v is None:
            return "I think all solutions are plausible; I cannot decide.", fr
        return f"After checking, the answer is \\boxed{{{v}}}", fr
    return f


def kos(t0, t1, jv, S=0, dal="t1", fr="stop"):
    h01, _ = SH.h01_kaydi_yap(t0, t1, S=S)
    llm = SH.SahteLLM(judge_yanit(jv, fr))
    k = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN, "n_steps": 3}
    out = V.problem_h05(k, h01, S, dal, llm, DC.sizinti_denetleyici(SH.ALTIN))
    sat = json.loads(json.dumps({"id": "p0", "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out,
                                 "cot_eslesik_dogru": True}))
    return sat, h01, llm


def test_judge_sablonu_degismedi():
    assert P.prompt_kimligi("judge")["sha1"] == "3a975126705911f8082d3383e8ef1c0c0f14e01c"
    assert P.prompt_kimligi("judge")["surum"] == "judge-v1"


def test_judge_girdisi_kayittaki_contentler_bayt_esit():
    sat, h01, llm = kos([7, 8, 8], [7, 7, 8], 7)
    assert len(llm.kayit) == 1
    ms = llm.kayit[0][4]
    assert len(ms) == 1 and ms[0]["role"] == "user"
    beklenen = P.debate_mesaj("judge", SH.SORU, [a["content"] for a in h01["turlar"][1]["ajanlar"]])
    assert ms == beklenen
    for i, a in enumerate(h01["turlar"][1]["ajanlar"]):
        assert f"Solution {i + 1}:\n{a['content']}\n\n" in ms[0]["content"]
    for a in h01["turlar"][0]["ajanlar"]:                                    # ana dal: tur-0 content'i Judge'a GİTMEZ
        assert a["content"] not in ms[0]["content"]
    assert sat["judge"]["prompt_sha1"] == DC.mesaj_sha1(beklenen)
    assert SH.ALTIN not in ms[0]["content"] and str(SH.GOLD) + "\n####" not in ms[0]["content"]


def test_seed_ve_dal():
    for S in (0, 1, 2):
        sat, h01, llm = kos([7, 8, 8], [7, 7, 8], 7, S=S)
        assert llm.kayit[0][3] == 100120 + 1000 * S == sat["judge"]["seed"]
        sat, h01, llm = kos([7, 8, 8], [7, 7, 8], 7, S=S, dal="t0")
        assert llm.kayit[0][3] == 100020 + 1000 * S
        assert llm.kayit[0][4] == P.debate_mesaj("judge", SH.SORU, [a["content"] for a in h01["turlar"][0]["ajanlar"]])
        assert sat["karar_cogunluk"] == h01["turlar"][0]["karar_cogunluk"] and sat["n_cagri_cozum_kayit"] == 3


def test_yedek_kurali():
    sat, _, _ = kos([7, 7, 7], [7, 7, 8], None)                              # Judge None → çoğunluk (7)
    assert sat["karar_hakem"] == 7.0 and sat["dogru"] is True and sat["yedek_kullanildi"] is True
    assert sat["karar_hakem_kati"] is None and sat["dogru_hakem_kati"] is False and sat["ezme"] is False
    sat, _, _ = kos([7, 7, 7], [None, None, None], None)                     # ikisi de None → yanlış
    assert sat["karar_hakem"] is None and sat["dogru"] is False


def test_ezme_ve_havuz_disi():
    sat, _, _ = kos([7, 8, 8], [8, 8, 7], 7)                                 # 2/1, Judge azınlığı seçer (doğru)
    assert sat["ezme"] and not sat["havuz_disi"] and sat["azinlik_secti"] is True and sat["dogru"] is True
    assert sat["dogru_cogunluk"] is False
    sat, _, _ = kos([7, 7, 7], [7, 7, 7], 9)                                 # oybirliğini havuz dışı yanlışla ezer
    assert sat["ezme"] and sat["havuz_disi"] and sat["dogru"] is False and sat["bolunme"] == "3/3"
    sat, _, _ = kos([7, 7, 7], [7, 7, 7], 7.0000001)                         # tolerans içinde → ezme yok
    assert not sat["ezme"] and not sat["havuz_disi"]
    sat, _, _ = kos([7, 7, 7], [None, 8, 9], 9)                              # None'lu dilim; 9 havuzda
    assert sat["ezme"] and not sat["havuz_disi"] and sat["bolunme"] == "None'lu"


def test_judge_oybirliginde_de_cagrilir_ve_solver_cagrisi_yok():
    sat, _, llm = kos([7, 7, 7], [7, 7, 7], 7)
    assert len(llm.kayit) == 1 and llm.kayit[0][1] == 2


def test_denetim_temiz_ve_bozuk():
    sat, h01, _ = kos([7, 8, 8], [7, 7, 8], 7)
    assert V.denetle_h05(SH.SORU, sat, h01) == []
    h01b = json.loads(json.dumps(h01)); h01b["turlar"][1]["ajanlar"][1]["content"] += " "
    assert any("yeniden kurulamadı" in x or "sha1" in x for x in V.denetle_h05(SH.SORU, sat, h01b))
    b = json.loads(json.dumps(sat)); b["judge"]["seed"] = 1
    assert any("seed" in x for x in V.denetle_h05(SH.SORU, b, h01))


def test_metrikler():
    vakalar = [([7, 7, 7], [7, 7, 7], 7), ([7, 8, 8], [8, 8, 7], 7), ([7, 7, 7], [7, 7, 7], 9), ([7, 7, 8], [7, 7, 8], None)]
    satirlar, h01 = [], {}
    for i, (t0, t1, jv) in enumerate(vakalar):
        sat, h, _ = kos(t0, t1, jv)
        sat["id"] = h["id"] = f"p{i}"
        satirlar.append(sat); h01[f"p{i}"] = h
    m = V.metrikler_h05(satirlar, h01)
    assert m["val_accuracy"] == 0.75 and m["val_accuracy_cogunluk"] == 0.75 and m["val_accuracy_kati"] == 0.5
    assert m["ezme_n"] == 2 and m["ezme_isabet"] == 0.5 and m["ezme_wc_n"] == 1 and m["ezme_cw_n"] == 1
    assert m["oybirligi_ezme_n"] == 1 and m["havuz_disi_n"] == 1 and m["havuz_disi_dogru_n"] == 0
    assert m["judge_none_n"] == 1 and m["judge_none_orani"] == 0.25 and m["judge_eksik_n"] == 0
    assert m["azinlik_secme_n"] == 1 and m["cagri_per_problem"] == 7.0 and m["judge_girdi_bayt_esit_degil_n"] == 0
    assert m["delta_vs_ebeveyn"] == 0.0
    km = T.kiyas_metrikleri(satirlar, h01, "h05")
    assert km["delta_vs_h01"] == 0.0 and km["mcnemar_b_wc_vs_h01"] == 1 and km["mcnemar_c_cw_vs_h01"] == 1
    assert not any(k.startswith("test_") for k in m)


def test_test_kilidi_reddeder():
    py = WS / "env/.venv/bin/python"
    for ek in ([], ["--test-kilidi-ac"]):
        r = subprocess.run([str(py), "-I", str(BURASI / "varyant_kos.py"), "--split", "test1319", "--seed", "0",
                            *ek, "--out", "/nonexistent-dir-h05/x"], capture_output=True, text=True)
        assert r.returncode == 2 and "KİLİTLİ" in r.stderr, r.stderr


def main() -> int:
    testler = [(n, f) for n, f in globals().items() if n.startswith("test_") and callable(f)]
    hata = 0
    for n, f in testler:
        try:
            f()
            print(f"  OK   {n}")
        except Exception:  # noqa: BLE001
            hata += 1
            print(f"  FAIL {n}\n{traceback.format_exc()}")
    print(f"{len(testler)} test, başarısız: {hata}")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
