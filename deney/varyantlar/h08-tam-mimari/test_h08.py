#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_h08.py — H08 birim testleri (sahte LLM; API'ye istek ATMAZ) + H04/H05 REGRESYONU gerçek kayıtlarda.
Kart "Uygulama notu": Judge girdisi = H04 tur-1 content'leri bayt eşit; yedek = H04 karar_cogunluk^1; H04 kaydının sha256'sı
config'e yazılır; ezme/havuz dışı tanımları H05 ile aynı sonuç; test kilidi. Ek: H04 alanları bayt eşit kopya; kayıt
denetimi temiz/bozuk; metrikler (8 çağrı/problem, token Critic dahil); *_vs_h04 / *_vs_h01 sarmalı; birleşik-farkında
yükleyici (val birleşik kaydında tur2_ortak.h01_kaydi ile aynı dönüş; bozuk manifest RED); kaynak çözümü; h04_test_kos
alt sınıfı; gerçek val H04/H05 kayıtlarında H04/H05 denetimlerinin temiz geçmesi (bileşen kodları değişmedi).
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h08-tam-mimari/test_h08.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "varyantlar" / "tur2-ortak"))
sys.path.insert(0, str(BURASI))
import tur2_ortak as T  # noqa: E402
import sahte as SH  # noqa: E402
import kayit_kaynak as KK  # noqa: E402

_sp = importlib.util.spec_from_file_location("h08_varyant_kos", BURASI / "varyant_kos.py")
V = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(V)  # noqa: E702
_sp = importlib.util.spec_from_file_location("h04_test_kos", BURASI / "h04_test_kos.py")
HT = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(HT)  # noqa: E702
V4, V5, DC, P = V.V4, V.V5, T.DC, T.P
PY = WS / "env/.venv/bin/python"
CRITIC = ("Review 1: Solution 1 reads the problem correctly.\nReview 2: Solution 2 misreads 'each'.\n"
          "Review 3: fine.\nVERDICT 1: CORRECT\nVERDICT 2: INCORRECT\nVERDICT 3: CORRECT")
H04_VAL = {S: r for S, r in enumerate(("runs/20261020-202502_h04_s0", "runs/20261020-203209_h04_s1", "runs/20261020-203914_h04_s2"))}
H05_VAL = {S: r for S, r in enumerate(("runs/20261020-200344_h05_s0", "runs/20261020-200529_h05_s1", "runs/20261020-200731_h05_s2"))}


def h04_kaydi_yap(t0, t1_h01, t1_h04, S=0, pid="p0"):
    """Sahte H01 kaydı + H04 akışı (V4.problem_h04, sahte Critic/tur-1) → (h04 satırı, h01 satırı), kos_ana biçiminde."""
    h01, _ = SH.h01_kaydi_yap(t0, t1_h01, S=S, pid=pid)

    def y(t, r, j, mesajlar, seed):
        if r == 1:
            return CRITIC, "stop"
        return SH.cozum(t1_h04[j], 1, j, seed), "stop"
    llm = SH.SahteLLM(y)
    k = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN}
    out = V4.problem_h04(k, h01, S, llm, DC._sirali, DC.sizinti_denetleyici(SH.ALTIN))
    h04 = json.loads(json.dumps({"id": pid, "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out,
                                 "tur0_kaynak_run": "sahte_h01", "cot_eslesik_dogru": True, "kaynak_run": "sahte_h01"}))
    return h04, h01


def judge_yanit(v):
    def f(t, r, j, mesajlar, seed):
        assert (t, r, j) == (1, 2, 0), "yalnız Judge çağrılmalı"
        return ("I cannot decide." if v is None else f"Checked. \\boxed{{{v}}}"), "stop"
    return f


def kos(t0, t1_h01, t1_h04, jv, S=0, pid="p0"):
    h04, h01 = h04_kaydi_yap(t0, t1_h01, t1_h04, S=S, pid=pid)
    llm = SH.SahteLLM(judge_yanit(jv))
    k = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN, "n_steps": 3}
    out = V.problem_h08(k, h04, h01, S, llm, DC.sizinti_denetleyici(SH.ALTIN))
    sat = json.loads(json.dumps({"id": pid, "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out,
                                 "cot_eslesik_dogru": h04["cot_eslesik_dogru"], "kaynak_run": "sahte_h04"}))
    return sat, h04, h01, llm


# ───────────── sahte LLM testleri ─────────────
def test_judge_girdisi_h04_tur1_bayt_esit():
    sat, h04, h01, llm = kos([7, 8, 8], [8, 8, 8], [7, 7, 8], 7)
    assert len(llm.kayit) == 1 and llm.kayit[0][1] == 2
    ms = llm.kayit[0][4]
    beklenen = P.debate_mesaj("judge", SH.SORU, [a["content"] for a in h04["turlar"][1]["ajanlar"]])
    assert ms == beklenen and sat["judge"]["prompt_sha1"] == DC.mesaj_sha1(beklenen)
    for a, b in zip(h01["turlar"][1]["ajanlar"], h04["turlar"][1]["ajanlar"]):   # farklı H01 tur-1 content'i Judge'a GİTMEZ
        if a["content"] != b["content"]:
            assert a["content"] not in ms[0]["content"]
    for a in h04["turlar"][1]["ajanlar"]:
        assert f"\n{a['content']}\n\n" in ms[0]["content"]
    assert h04["critic"]["content_ham"] not in ms[0]["content"]   # Judge Critic metnini görmez
    assert SH.ALTIN not in ms[0]["content"]


def test_seed_ve_tek_cagri():
    for S in (0, 1, 2):
        sat, _, _, llm = kos([7, 8, 8], [7, 7, 8], [7, 7, 8], 7, S=S)
        assert llm.kayit[0][3] == 100120 + 1000 * S == sat["judge"]["seed"] and len(llm.kayit) == 1


def test_yedek_h04_cogunlugu():
    sat, h04, _, _ = kos([7, 7, 8], [8, 8, 8], [7, 7, 8], None)       # H01^1 = 8 (yanlış), H04^1 = 7 → yedek 7
    assert sat["yedek_kullanildi"] and sat["karar_hakem"] == h04["karar_cogunluk_t1"] == 7.0 and sat["dogru"]
    assert sat["h01_dogru"] is False and sat["h04_dogru"] is True and sat["karar_hakem_kati"] is None
    sat, h04, _, _ = kos([7, 7, 8], [7, 7, 7], [None, None, None], None)
    assert sat["karar_hakem"] is None and sat["dogru"] is False


def test_ezme_havuz_disi_h05_ile_ayni():
    vakalar = [([7, 8, 8], [8, 8, 8], [8, 8, 7], 7), ([7, 7, 7], [7, 7, 7], [7, 7, 7], 9), ([7, 7, 7], [7, 7, 7], [7, 7, 7], 7.0000001),
               ([7, 7, 7], [7, 7, 7], [None, 8, 9], 9), ([7, 8, 9], [7, 8, 9], [7, 8, 9], None)]
    anahtar = ("judge", "predler", "bolunme", "oybirligi", "karar_cogunluk", "karar_hakem", "karar_hakem_kati", "ezme",
               "havuz_disi", "azinlik_secti", "yedek_kullanildi", "dogru_cogunluk", "dogru_hakem", "dogru_hakem_kati", "karar", "dogru")
    for t0, t1a, t1b, jv in vakalar:
        sat, h04, _, _ = kos(t0, t1a, t1b, jv)
        k = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN}
        o5 = json.loads(json.dumps(V5.problem_h05(k, h04, 0, "t1", SH.SahteLLM(judge_yanit(jv)), DC.sizinti_denetleyici(SH.ALTIN))))
        for x in anahtar:
            a_, b_ = sat[x], o5[x]
            if x == "judge":
                a_ = {k_: v for k_, v in a_.items() if k_ != "sure_sn"}; b_ = {k_: v for k_, v in b_.items() if k_ != "sure_sn"}  # noqa: E702
            assert a_ == b_, (x, a_, b_)
        assert sat["n_cagri_cozum_kayit"] == o5["n_cagri_cozum_kayit"] + 1 == 7
        assert sat["token_cozum_kayit"] == o5["token_cozum_kayit"] + h04["critic"]["prompt_tokens"] + h04["critic"]["completion_tokens"]


def test_h04_alanlari_bayt_esit_kopya_ve_denetim():
    sat, h04, h01, _ = kos([7, 8, 8], [8, 8, 8], [7, 7, 8], 8)
    assert T.jdump(sat["turlar"]) == T.jdump(h04["turlar"]) and T.jdump(sat["critic"]) == T.jdump(h04["critic"])
    assert V.denetle_h08(SH.SORU, sat, h04, h01) == []
    b = json.loads(json.dumps(h04)); b["turlar"][1]["ajanlar"][0]["content"] += " "
    assert any("sha1" in x or "kurulamadı" in x for x in V.denetle_h08(SH.SORU, sat, b, h01))
    b = json.loads(json.dumps(sat)); b["critic"]["content_maskeli"] += "x"
    assert any("critic kopyası" in x for x in V.denetle_h08(SH.SORU, b, h04, h01))
    b = json.loads(json.dumps(sat)); b["judge"]["seed"] = 5
    assert any("seed" in x for x in V.denetle_h08(SH.SORU, b, h04, h01))
    h01b = json.loads(json.dumps(h01)); h01b["turlar"][0]["ajanlar"][2]["content"] += "!"
    assert any(x.startswith("H04 zinciri") for x in V.denetle_h08(SH.SORU, sat, h04, h01b))
    b = json.loads(json.dumps(h04)); b["turlar"][1]["ajanlar"][1]["solver_mesaj_dayanaksiz"] = [42.0]
    assert any("dayanaksız" in x for x in V.denetle_h08(SH.SORU, sat, b, h01))
    assert any("dayanaksız" in x for x in HT.KartH04Test().denetle(SH.SORU, b, h01))
    assert HT.KartH04Test().denetle(SH.SORU, h04, h01) == []
    sat, h04, h01, _ = kos([7, 7, 8], [8, 8, 8], [7, 7, 8], None)
    b = json.loads(json.dumps(sat)); b["karar_hakem"] = 8.0; b["karar"] = 8.0
    assert any("yedek" in x for x in V.denetle_h08(SH.SORU, b, h04, h01))


def test_metrikler_ve_kiyas_sarmali():
    vakalar = [([7, 7, 7], [7, 7, 7], [7, 7, 7], 7), ([7, 8, 8], [8, 8, 8], [8, 8, 7], 7), ([7, 7, 7], [7, 7, 7], [7, 7, 7], 9),
               ([7, 7, 8], [8, 8, 8], [7, 7, 8], None)]
    sat, h04, h01, sor = [], {}, {}, {}
    for i, (t0, a_, b_, jv) in enumerate(vakalar):
        s, h4, h1, _ = kos(t0, a_, b_, jv, pid=f"p{i}")
        sat.append(s); h04[f"p{i}"] = h4; h01[f"p{i}"] = h1; sor[f"p{i}"] = SH.SORU  # noqa: E702
    m = V.metrikler_h08(sat, h04, h01, sor, 1)
    assert m["cagri_per_problem"] == 8.0 and m["yeni_cagri_kart"] == 1 and m["cagri_per_problem_yeni"] == 1
    assert m["val_accuracy"] == 0.75 and m["val_accuracy_h04_cogunluk"] == 0.75 and m["val_accuracy_h01"] == 0.5
    assert m["delta_vs_h04"] == 0.0 and m["val_critic_payi_L2c_eksi_L2"] == 0.25
    assert m["judge_geri_aldi_critic_cw_n"] == 0 and m["judge_bozdu_h04_dogru_n"] == 1 and m["yedek_h04_esit_degil_n"] == 0
    assert m["judge_girdi_bayt_esit_degil_n"] == 0 and m["judge_eksik_n"] == 0 and m["ezme_n"] == 2
    for x in ("critic_yanlis_alarm", "critic_duyarlilik", "M1", "maske_kacak_n", "K1", "tur0_bayt_esit_degil_n",
              "critic_blok_cikarilinca_h01_esit_degil_n", "kirpildi_orani_t1", "none_orani_judge", "kirpildi_orani_judge",
              "kirpildi_orani_critic", "none_orani_critic_verdict", "none_orani_karar_h08"):
        assert x in m, x
    assert m["tur0_bayt_esit_degil_n"] == 0 and m["critic_blok_cikarilinca_h01_esit_degil_n"] == 0
    tok_critic = sum(h04[s["id"]]["critic"]["prompt_tokens"] + h04[s["id"]]["critic"]["completion_tokens"] for s in sat) / 4
    assert abs(m["token_per_problem"] - (m["h04_kaynak_token_per_problem"] + m["judge_token_per_problem"])) < 1e-3
    assert tok_critic > 0
    assert not any(k.startswith("test_") for k in m)
    kart = V.KartH08(); kart.h01_gercek = h01
    km = V.kiyas_sarmali(kart)(sat, h04, "h08")
    assert km["delta_vs_h04"] == 0.0 and km["delta_vs_h01"] == 0.25 and km["h08_delta_vs_h01"] == 0.25
    assert km["mcnemar_b_wc_vs_h01"] == 2 and km["mcnemar_c_cw_vs_h01"] == 1
    assert km["mcnemar_b_wc_vs_h04"] == 1 and km["mcnemar_c_cw_vs_h04"] == 1 and "val_accuracy_h04_eslesik" in km


# ───────────── kaynak / yükleyici ─────────────
def _ns(**k):
    d = dict(split="val300", seed=0, offset=0, limit=None, ids=None, h01_run=None, kaynak_run=None, kaynak_varyant=None)
    d.update(k)
    return argparse.Namespace(**d)


def test_hazirla_kaynak_sha256_configde():
    for S in (0, 1, 2):
        kart = V.KartH08()
        a = _ns(seed=S, kaynak_run=H04_VAL[S])
        kart.hazirla(a)
        c = kart.ekstra_cfg(a)
        assert a.h01_run == H04_VAL[S]
        assert c["kaynak_h04_predictions_sha256"] == hashlib.sha256((WS / H04_VAL[S] / "predictions.jsonl").read_bytes()).hexdigest()
        h04cfg = json.loads((WS / H04_VAL[S] / "debate_config.json").read_text(encoding="utf-8"))
        assert c["gercek_h01_run"] == h04cfg["ebeveyn_h01_run"] and c["gercek_h01_predictions_sha256"] == h04cfg["ebeveyn_h01_predictions_sha256"]
        assert len(kart.h01_gercek) == 300 and c["yeni_cagri_per_problem_kol"] == 1
    kart = V.KartH08()
    a = _ns(split="smoke20", kaynak_run="runs/20261020-200151_h04-duman_s0")
    kart.hazirla(a)
    assert kart.ekstra_cfg(a)["gercek_h01_run"] == "runs/20261020-173615_h01-duman_s0"
    kart = V.KartH08()                                               # kaynak çözümü (val300 [0:40], varyant "h04")
    a = _ns(kaynak_varyant="h04", limit=40)
    kart.hazirla(a)
    assert a.h01_run == H04_VAL[0]
    for kotu in (_ns(kaynak_run="runs/20261020-173927_h01_s0"), _ns(kaynak_run=H04_VAL[1]), _ns(h01_run="x", kaynak_run=H04_VAL[0]),
                 _ns(), _ns(kaynak_varyant="h04-yok")):
        try:
            V.KartH08().hazirla(kotu)
            raise AssertionError(kotu)
        except SystemExit as e:
            assert e.code == 2


def test_birlesik_farkinda_yukleyici():
    rel_b = "sonuclar/_kuru-kosu/birlesik/h01_s0"                 # k5_kuru_kosu çıktısı (val300 H01 s0 birleşik)
    if not (WS / rel_b / "birlesik_manifest.json").exists():
        raise AssertionError("kuru koşu birleşik H01 s0 yok")
    a_ = KK.kayit_yukle(rel_b, "val300", 0)
    b_ = T.h01_kaydi("runs/20261020-173927_h01_s0", "val300", 0)
    assert a_ == b_ and len(a_) == 300
    assert KK.h01_kaydi_birlesik_farkinda("runs/20261020-173927_h01_s0", "val300", 0) == b_   # normal dizinde aynı
    assert KK.kayit_meta(rel_b)["tur"] == "birlesik"
    td = Path(tempfile.mkdtemp(prefix="_test_tmp_", dir=BURASI))
    try:
        d = td / "b"; shutil.copytree(WS / rel_b, d)  # noqa: E702
        man = json.loads((d / "birlesik_manifest.json").read_text(encoding="utf-8"))
        for bozuk, mesaj in ((dict(man, predictions_sha256="0" * 64), "sha256"), (dict(man, seed=1), "split/seed"),
                             (dict(man, kol="cot"), "kolu"),
                             (dict(man, parcalar=[dict(man["parcalar"][0], rc=1)]), "rc")):
            (d / "birlesik_manifest.json").write_text(json.dumps(bozuk), encoding="utf-8")
            try:
                KK.kayit_yukle(str(d), "val300", 0)
                raise AssertionError(mesaj)
            except ValueError as e:
                assert mesaj in str(e), (mesaj, e)
    finally:
        shutil.rmtree(td, ignore_errors=True)


def test_h04_test_kos_alt_sinifi():
    k = HT.KartH04Test()
    V4t = HT.V4
    assert k.varyant == "h04-critic-okuma" and k.problem.__func__ is V4t.KartH04.problem
    assert k.yeni_cagri == 4 and k.kart_cagri == 7       # denetle: H04 denetimi + maske kaçağı (aşağıda sınanır)
    assert "varyantlar/h08-tam-mimari/h04_test_kos.py" in k.betikler and set(V4t.KartH04.betikler) <= set(k.betikler)
    h04, h01 = h04_kaydi_yap([7, 8, 8], [8, 8, 8], [7, 7, 8])
    m = k.metrikler([h04], {"p0": h01}, {"p0": SH.SORU})
    m0 = V4t.KartH04().metrikler([h04], {"p0": h01}, {"p0": SH.SORU})
    assert k.denetle(SH.SORU, h04, h01) == V4t.KartH04().denetle(SH.SORU, h04, h01) == []
    assert {x: v for x, v in m.items() if x not in ("none_orani_karar_h04", "kirpildi_orani_critic", "none_orani_critic_verdict")} == m0
    assert m["kirpildi_orani_critic"] == m0["critic_kirpildi_orani"] and m["none_orani_karar_h04"] == 0.0


def test_h01_R1_kaydinda_metrikler():
    """H01 TEST kaydı R=1: metrikler_h04 (yan-yana satırlar R=2 varsayar) sarmalla çökmez; R=2 kayıtta sonuç birebir aynı."""
    h04, h01 = h04_kaydi_yap([7, 8, 8], [8, 8, 8], [7, 7, 8])
    h01_r1 = json.loads(json.dumps(h01)); h01_r1["turlar"] = h01_r1["turlar"][:2]; h01_r1["R"] = 1  # noqa: E702
    try:
        HT.V4.KartH04().metrikler([h04], {"p0": h01_r1}, {"p0": SH.SORU})
        raise AssertionError("H04 metrikler R=1 H01'de çökmeliydi (bilinen kusur)")
    except IndexError:
        pass
    m = HT.KartH04Test().metrikler([h04], {"p0": h01_r1}, {"p0": SH.SORU})
    assert m["h01_val_accuracy"] == float(h01["dogru_t1"]) and m["tur0_bayt_esit_degil_n"] == 0
    with KK.h01_R_kisitli(DC):
        m2 = V4.metrikler_h04([h04], {"p0": h01}, {"p0": SH.SORU})
    assert m2 == V4.metrikler_h04([h04], {"p0": h01}, {"p0": SH.SORU})                    # R=2 kayıtta aynı
    assert DC.ozet_metrikler.__name__ == "ozet_metrikler"                                  # geri alındı
    sat, _, _, _ = kos([7, 8, 8], [8, 8, 8], [7, 7, 8], 7)
    mh = V.metrikler_h08([sat], {"p0": h04}, {"p0": h01_r1}, {"p0": SH.SORU}, 5)
    assert mh["cagri_per_problem"] == 8.0 and mh["cagri_per_problem_yeni"] == 5


def test_test_kilidi_reddeder():
    td = Path(tempfile.mkdtemp(prefix="_test_tmp_", dir=BURASI))
    kilit_acik = (WS / "sonuclar/K5_TEST_KILIDI_ACIK").exists()
    try:
        for betik, ek in ((BURASI / "varyant_kos.py", ["--kaynak-varyant", "h04-test"]),
                          (BURASI / "h04_test_kos.py", ["--h01-run", "runs/20261021-034141_h01-test_s0_birlesik"])):
            for kilit in ([], ["--test-kilidi-ac"]):
                if kilit and kilit_acik:
                    continue
                r = subprocess.run([str(PY), "-I", str(betik), "--split", "test1319", "--seed", "0", *ek, *kilit,
                                    "--out", str(td / "x")], capture_output=True, text=True, cwd=str(WS))
                assert r.returncode == 2 and "KİLİTLİ" in r.stderr, r.stderr[-400:]
        assert not (td / "x").exists()
    finally:
        shutil.rmtree(td, ignore_errors=True)


# ───────────── gerçek kayıtlarda H04/H05 regresyonu + H08 yeniden oynatma (API yok) ─────────────
def test_gercek_kayitlarda_h04_h05_denetimleri_temiz():
    sorular = {json.loads(s)["id"]: json.loads(s)["question"] for s in open(T.SPLITLER["val300"], encoding="utf-8") if s.strip()}
    for S in (0, 1, 2):
        h01 = T.h01_kaydi(T.H01_KAYIT[("val300", S)], "val300", S)
        h04 = T.h01_kaydi(H04_VAL[S], "val300", S)
        h05 = T.h01_kaydi(H05_VAL[S], "val300", S)
        for i in sorted(h04)[:100]:
            assert V4.denetle_h04(sorular[i], h04[i], h01[i]) == [], (S, i)
            assert V5.denetle_h05(sorular[i], h05[i], h01[i]) == [], (S, i)


def test_gercek_h04_uzerinde_h08_yeniden_oynatma():
    """Sahte Judge = H04 çoğunluğunu aynen yazar → H08 kararı H04 kararına eşit; denetim temiz; metrikler H04 val ile tutarlı."""
    S = 0
    veri = {json.loads(s)["id"]: json.loads(s) for s in open(T.SPLITLER["val300"], encoding="utf-8") if s.strip()}
    kart = V.KartH08()
    a = _ns(kaynak_run=H04_VAL[S], limit=40)
    kart.hazirla(a)
    h04 = T.h01_kaydi(H04_VAL[S], "val300", S)
    ids = V.secili_ids("val300", 0, 40, None)

    def jy(t, r, j, mesajlar, seed):
        return "Judge.", "stop"
    sat = []
    for i in ids:
        k = veri[i]
        llm = SH.SahteLLM(jy)
        out = kart.problem(k, h04[i], a, llm, DC._sirali, DC.sizinti_denetleyici(k["answer"]))
        s = json.loads(json.dumps({"id": i, "gold": k["gold"], "n_steps": k.get("n_steps"), "split": "val300", "seed_S": S, **out,
                                   "cot_eslesik_dogru": h04[i].get("cot_eslesik_dogru"), "kaynak_run": Path(H04_VAL[S]).name}))
        assert kart.denetle(k["question"], s, h04[i]) == [], i
        assert T.esit_veya_none(s["karar"], h04[i]["karar"]) and s["yedek_kullanildi"]
        sat.append(s)
    m = kart.metrikler(sat, h04, {i: veri[i]["question"] for i in ids})
    acc_h04 = sum(bool(h04[i]["dogru"]) for i in ids) / 40
    assert abs(m["val_accuracy"] - acc_h04) < 1e-9 and m["delta_vs_h04"] == 0.0 and m["ezme_n"] == 0
    assert m["cagri_per_problem"] == 8.0 and m["tur0_bayt_esit_degil_n"] == 0 and m["maske_kacak_n"] == 0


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
