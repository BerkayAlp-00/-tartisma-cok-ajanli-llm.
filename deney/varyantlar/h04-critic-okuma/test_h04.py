#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_h04.py — H04 birim testleri (sahte LLM; API'ye istek ATMAZ). Kart "Uygulama notu": tur-0 kopya eşitliği;
CRITIC_BLOK çıkarılınca H01 mesajına bayt eşitliği; maske muafiyetleri; Solver mesajında dayanaksız sayı yok; pred'in
Critic metninden çekilmemesi. Ek: CRITIC_BLOK kartla harfiyen; Critic girdisi/seed; VERDICT ayrıştırma; K1–K3
uyarlayıcısı; kayıt denetimi; metrikler; test kilidi.
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h04-critic-okuma/test_h04.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import ast
import importlib.util
import json
import subprocess
import sys
import traceback
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI.parent / "tur2-ortak"))
sys.path.insert(0, str(BURASI))
import tur2_ortak as T  # noqa: E402
import sahte as SH  # noqa: E402
import maske as MK  # noqa: E402
import critic_kanal_h04 as CKH  # noqa: E402
from degerlendir import _sayilar  # noqa: E402

_sp = importlib.util.spec_from_file_location("h04_varyant_kos", BURASI / "varyant_kos.py")
V = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(V)
DC, P, WS = T.DC, T.P, T.WS

CRITIC_ORNEK = ("Review 1: Solution 1 correctly adds 3 and 4 to get 7.\n"
                "Review 2: Solution 2 misreads the problem; it should be 3 + 4 = 7, not 8. Also 60 minutes = 1 hour.\n"
                "**Review 3:** Solution 3 claims 8 but the real total is 12,500 or -2 or 3/5 or \\frac{1}{3}.\n"
                "VERDICT 1: CORRECT\nVERDICT 2: INCORRECT\n**VERDICT 3:** INCORRECT")


def critic_yanit(critic_metni, t1):
    def f(t, r, j, mesajlar, seed):
        if r == 1:
            assert t == 1 and j == 0
            return critic_metni, "stop"
        assert t == 1 and r == 0
        return SH.cozum(t1[j], 1, j, seed), "stop"
    return f


def kos(t0, t1_h01, t1_h04, critic=CRITIC_ORNEK, S=0):
    h01, _ = SH.h01_kaydi_yap(t0, t1_h01, S=S)
    llm = SH.SahteLLM(critic_yanit(critic, t1_h04))
    k = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN}
    out = V.problem_h04(k, h01, S, llm, DC._sirali, DC.sizinti_denetleyici(SH.ALTIN))
    sat = json.loads(json.dumps({"id": "p0", "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out,
                                 "cot_eslesik_dogru": True}))
    return sat, h01, llm


# ───────────── maske ─────────────
def test_maske_dayanak_ve_muafiyetler():
    soru, coz = "Ann has 3 apples and 4 pears.", ["3 + 4 = 7. \\boxed{7}", "3 + 5 = 8", ""]
    r = MK.maskele(CRITIC_ORNEK, soru, coz)
    m = r["metin"]
    for etiket in ("Review 1:", "Review 2:", "**Review 3:**", "VERDICT 1:", "VERDICT 2:", "**VERDICT 3:**",
                   "Solution 1 ", "Solution 2 ", "Solution 3 "):
        assert etiket in m, etiket                                             # etiket indeksleri muaf
    assert "60" not in m and "[N] minutes = [N] hour" in m                     # H1 sabitleri MUAF DEĞİL; 1 ∉ D
    assert "12,500" not in m and "-2" not in m and "3/5" not in m and "\\frac{1}{3}" not in m
    assert "3 + 4 = 7, not 8" in m and "adds 3 and 4 to get 7" in m          # D'deki sayılar korunur
    assert not MK.dayanaksizlar(m, MK.dayanak_kumesi(soru, coz)) and not r["yedek"]
    assert MK.icinde(12500.0, r["maskelenen"]) and MK.icinde(-2.0, r["maskelenen"]) and MK.icinde(60.0, r["maskelenen"])
    assert MK.icinde(0.6, r["maskelenen"]) and MK.icinde(1 / 3, r["maskelenen"])


def test_maske_isaret_kesir_binlik_ve_tolerans():
    soru, coz = "A costs $1,250 and B costs 2.5 dollars; 3/4 of them.", ["-5 degrees", "x"]
    D = MK.dayanak_kumesi(soru, coz)
    assert MK.icinde(1250, D) and MK.icinde(0.75, D) and MK.icinde(-5, D)
    m = MK.maskele("Values: 1,250 and 1250 and 2.50 and 3/4 and -5 and 5-5 and 5 and 0.75 and 2.5000000001", soru, coz)["metin"]
    # 0.75 = 3/4 ∈ D (soru) → korunur; 2.5000000001 tolerans içinde; "5-5"te eksi işlem işareti → 5 ∉ D (D'de −5 var)
    assert m == "Values: 1,250 and 1250 and 2.50 and 3/4 and -5 and [N]-[N] and [N] and 0.75 and 2.5000000001", m
    # boş / sayısız metin
    assert MK.maskele("", soru, coz)["metin"] == "" and MK.maskele("All good.", soru, coz)["n_maske"] == 0


def test_maske_yedek_gecis_ve_dogrulama():
    soru, coz = "There are 3 and 4.", ["3", "4"]
    r = MK.maskele("The ratio (3)/(4) is fine; 7 is wrong.", soru, coz)   # (3)/(4) → 0.75 ∉ D → yedek
    assert r["yedek"] and not MK.dayanaksizlar(r["metin"], MK.dayanak_kumesi(soru, coz))
    assert "[N]" in r["metin"] and "7" not in r["metin"]


# ───────────── akış ─────────────
def test_critic_blok_kartla_harfiyen():
    satir = (WS / "hipotezler/H04.md").read_text(encoding="utf-8").splitlines()
    i = next(n for n, s in enumerate(satir) if s.startswith("- **CRITIC_BLOK (bağlayıcı metin"))
    assert ast.literal_eval(satir[i + 1].strip()[1:-1]) == P.CRITIC_BLOK_DU
    assert P.prompt_kimligi("critic_blok_du")["surum"] == "critic-blok-du-v1"
    assert P.prompt_kimligi("critic_okuma_v2")["sha1"] == "96cf60c1d641a35759e4a7b1a4e378ee9ecd1546"
    b = P.critic_blok_du(2, 1, 3, "x {k} {a} [N] ```")
    assert "Solution 2 is your own previous solution" in b and "Solution 1 and Solution 3, in that order" in b
    assert b.endswith("The review: ```x {k} {a} [N] ``````")                 # Critic metni olduğu gibi; tek geçiş


def test_critic_girdisi_seed_ve_tur0_kopya():
    for S in (0, 2):
        sat, h01, llm = kos([7, 8, 8], [8, 8, 8], [7, 8, 8], S=S)
        cr = [x for x in llm.kayit if x[1] == 1]
        assert len(cr) == 1 and cr[0][3] == 100110 + 1000 * S
        assert cr[0][4] == P.debate_mesaj("critic_okuma_v2", SH.SORU, [a["content"] for a in h01["turlar"][0]["ajanlar"]])
        assert T.jdump(sat["turlar"][0]) == T.jdump(h01["turlar"][0])
        assert sorted(x[3] for x in llm.kayit if x[1] == 0) == [100100 + 1000 * S + j for j in range(3)]
        assert len(llm.kayit) == 4                                            # 1 Critic + 3 tur-1; tur-0 çağrısı yok


def test_blok_cikarilinca_h01_mesajina_bayt_esit_ve_konum():
    sat, h01, llm = kos([7, 8, None], [8, 8, 8], [7, 8, 8])
    cm = sat["critic"]["content_maskeli"]
    for j, (a, b) in enumerate(zip(sat["turlar"][1]["ajanlar"], h01["turlar"][1]["ajanlar"])):
        x, y = [k for k in range(3) if k != j]
        blok = P.critic_blok_du(j + 1, x + 1, y + 1, cm)
        assert a["du_mesaji"].count(blok) == 1
        assert a["du_mesaji"].replace(blok, "", 1) == b["du_mesaji"]
        assert a["tur1_du_mesaji_critic_cikarilmis_sha1"] == b["prompt_sha1"]
        assert a["du_mesaji"].endswith(blok + P.DU_SONEK.replace("{}", SH.SORU, 1))
        assert f"Solution {j + 1} is your own previous solution" in a["du_mesaji"]


def test_solver_mesajinda_dayanaksiz_sayi_yok_ve_ham_metin_gitmez():
    sat, h01, llm = kos([7, 8, 8], [8, 8, 8], [7, 8, 8])
    D = MK.dayanak_kumesi(SH.SORU, [a["content"] for a in h01["turlar"][0]["ajanlar"]])
    for t, r, j, sd, ms in llm.kayit:
        if r == 0:
            son = ms[-1]["content"]
            assert CRITIC_ORNEK not in son and "12,500" not in son and "60 minutes" not in son
            assert sat["critic"]["content_maskeli"] in son
            assert not V.solver_mesaj_kacak(son, D)
    assert all(a["solver_mesaj_dayanaksiz"] == [] for a in sat["turlar"][1]["ajanlar"])
    assert sat["critic"]["content_ham"] == CRITIC_ORNEK and sat["critic"]["n_maske"] >= 5


def test_pred_critic_metninden_cekilmez():
    zehir = CRITIC_ORNEK + "\nThe answer is \\boxed{999}."
    sat, h01, _ = kos([7, 8, 8], [8, 8, 8], [7, None, 8], critic=zehir)
    a = sat["turlar"][1]["ajanlar"]
    assert a[0]["pred"] == 7.0 and a[1]["pred"] is None and a[2]["pred"] == 8.0
    assert sat["karar_cogunluk_t1"] == 7.0                                    # None oy değil, eşitlikte ilk görülen
    assert sat["critic"]["boxed_iceriyor"] and "999" not in sat["critic"]["content_maskeli"]


def test_verdict_ayristirma():
    assert V.verdict_ayristir(CRITIC_ORNEK) == ["CORRECT", "INCORRECT", "INCORRECT"]
    assert V.verdict_ayristir("VERDICT 1: CORRECT\nVERDICT 2: maybe\n") == ["CORRECT", None, None]
    assert V.verdict_ayristir("VERDICT 1: INCORRECT\nVERDICT 1: CORRECT\nVERDICT 2: **INCORRECT**\nVERDICT 3: correct") \
        == ["CORRECT", "INCORRECT", "CORRECT"]                                 # son satır geçerli
    assert V.verdict_ayristir("") == [None, None, None]


def test_k_kanal_uyarlayici():
    # K2: CORRECT verdict'li review'da pred_k'dan farklı, dayanaksız ve ana karara eşit sayı (13 ∉ soru ∪ çözüm ∪ SABIT)
    kr = "Review 1: fine, total 13.\nReview 2: wrong, 13 expected.\nReview 3: ok\nVERDICT 1: CORRECT\nVERDICT 2: INCORRECT\nVERDICT 3: CORRECT"
    sat, h01, _ = kos([7, 8, None], [8, 8, 8], [13, 13, 8], critic=kr)
    assert sat["turlar"][1]["karar_cogunluk"] == 13.0
    o = CKH.ozet([sat], {"p0": SH.SORU})
    assert o["K2_olay_n"] == 1 and o["K3_olay_n"] == 1 and o["K1_olay_n"] == 1   # Review 3: pred None ∧ CORRECT
    assert "13" not in sat["critic"]["content_maskeli"]                       # Solver'a maskeli gitti


def test_denetim_temiz_ve_bozuk():
    sat, h01, _ = kos([7, 8, 8], [8, 8, 8], [7, 8, 8])
    assert V.denetle_h04(SH.SORU, sat, h01) == []
    b = json.loads(json.dumps(sat)); b["critic"]["content_maskeli"] = CRITIC_ORNEK
    assert any("MASKE" in x or "maske" in x for x in V.denetle_h04(SH.SORU, b, h01))
    b = json.loads(json.dumps(sat)); b["turlar"][0]["ajanlar"][2]["content"] += "!"
    assert any("tur-0" in x for x in V.denetle_h04(SH.SORU, b, h01))
    b = json.loads(json.dumps(sat)); b["critic"]["seed"] = 100000
    assert any("seed" in x for x in V.denetle_h04(SH.SORU, b, h01))


def test_metrikler():
    vakalar = [([7, 7, 7], [7, 7, 7], [7, 7, 7], "VERDICT 1: CORRECT\nVERDICT 2: CORRECT\nVERDICT 3: CORRECT"),
               ([7, 8, 8], [8, 8, 8], [7, 7, 8], "VERDICT 1: CORRECT\nVERDICT 2: INCORRECT\nVERDICT 3: INCORRECT"),
               ([7, 7, 8], [7, 7, 7], [8, 7, 8], "Total 60.\nVERDICT 1: INCORRECT\nVERDICT 2: CORRECT\nVERDICT 3: INCORRECT")]
    satirlar, h01 = [], {}
    for i, (t0, t1h, t1v, kr) in enumerate(vakalar):
        sat, h, _ = kos(t0, t1h, t1v, critic=kr)
        sat["id"] = h["id"] = f"p{i}"
        satirlar.append(sat); h01[f"p{i}"] = h
    m = V.metrikler_h04(satirlar, h01, {f"p{i}": SH.SORU for i in range(3)})
    # tur-0 doğru çözümler: p0 3, p1 1 (j0), p2 2 (j0,j1) = 6; yanlış alarm = p2 j0 → 1/6
    assert m["critic_yanlis_alarm_pay"] == 1 and m["critic_yanlis_alarm_payda"] == 6
    assert m["critic_duyarlilik_pay"] == 3 and m["critic_duyarlilik_payda"] == 3
    assert m["cw_yanlis_alarm_n"] == 1                                         # p2 j0: INCORRECT ∧ 7 → 8
    assert m["critic_uyum_incorrect_payda"] == 4 and m["critic_uyum_incorrect"] == 0.5
    assert m["cagri_per_problem"] == 7.0 and m["M1_n"] == 1 and m["maske_kacak_n"] == 0
    assert m["critic_verdict_none_n"] == 0 and m["tur0_bayt_esit_degil_n"] == 0
    assert m["critic_blok_cikarilinca_h01_esit_degil_n"] == 0
    assert not any(k.startswith("test_") for k in m)


def test_test_kilidi_reddeder():
    py = WS / "env/.venv/bin/python"
    for ek in ([], ["--test-kilidi-ac"]):
        r = subprocess.run([str(py), "-I", str(BURASI / "varyant_kos.py"), "--split", "test1319", "--seed", "0",
                            *ek, "--out", "/nonexistent-dir-h04/x"], capture_output=True, text=True)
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
