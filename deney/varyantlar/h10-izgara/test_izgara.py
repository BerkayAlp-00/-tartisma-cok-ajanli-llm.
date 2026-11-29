#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_izgara.py — H10 ızgara birim testleri (kart §7; sahte LLM, API'ye istek ATMAZ) + GERÇEK KAYIT regresyonları.
  Sahte LLM: §1.4 kopya eşitliği; rol bloğu çıkarılınca Du mesajına bayt eşitlik; idx = 2t−1; kendi cevabı hariç; rol bloğu
  turda tam bir kez ve doğru konumda; H04 Critic^t girdisi = S^{t−1}; maske D kümesi; seed formülü; test split reddi;
  denetim temiz/bozuk; metrikler; genelleme = H01 t2 / H04 t1 / H06 t1 akışlarıyla özdeş.
  Gerçek kayıt (kart §1.4 "Genelleme regresyonu"; koşum öncesi): H01 kaydının t ≤ 1'ine t = 2 eklenince val300 × 3 seed'in
  2 700 Du mesajı + girdi prompt_sha1'i + seed'i birebir; ek olarak H04/H06 t=1 (R=1 genellemesi) 2 700'er çağrı ve H04
  Critic^1 girdisi/maskesi; kilitli dosyaların sha256'sı önceki koşumların kaydıyla aynı.
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h10-izgara/test_izgara.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import traceback
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI))
import izgara_kos as Z  # noqa: E402
sys.path.insert(0, str(Z.WS / "varyantlar" / "tur2-ortak"))
import sahte as SH  # noqa: E402

T, DC, P, H4, MK, WS = Z.T, Z.DC, Z.P, Z.H4, Z.MK, Z.WS
SIZ = DC.sizinti_denetleyici(SH.ALTIN)
K = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN}
CR = "Review 1: ok 7.\nReview 2: wrong, 100000 and 100101 and 999.\nReview 3: fine.\nVERDICT 1: CORRECT\nVERDICT 2: INCORRECT\nVERDICT 3: CORRECT"


def jd(x):
    return json.loads(json.dumps(x))


def yanit(tablo: dict, critic: str = CR):
    """tablo[(t, j)] = pred; r=1 → Critic metni."""
    def f(t, r, j, mesajlar, seed):
        if r == 1:
            return critic, "stop"
        return SH.cozum(tablo[(t, j)], t, j, seed), "stop"
    return f


def satir(out, S=0, pid="p0"):
    return jd({"id": pid, "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out, "cot_eslesik_dogru": True})


def h01_kayit(S=0, t0=(7, 8, 8), t1=(7, 7, 8), t2=(7, 7, 7), pid="p0"):
    h, _ = SH.h01_kaydi_yap(list(t0), list(t1), list(t2), S=S, pid=pid)
    return h


def h04_kayit(S=0, t0=(7, 8, 8), t1=(7, 7, 8), pid="p0"):
    h01 = h01_kayit(S, t0, (7, 7, 7), pid=pid)
    llm = SH.SahteLLM(yanit({(1, j): v for j, v in enumerate(t1)}))
    out = H4.problem_h04(K, h01, S, llm, DC._sirali, SIZ)
    return jd({"id": pid, "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out, "cot_eslesik_dogru": True})


import importlib.util as _ilu  # noqa: E402
_sp6 = _ilu.spec_from_file_location("h06_varyant_kos", WS / "varyantlar/h06-inatcilik/varyant_kos.py")
H6 = _ilu.module_from_spec(_sp6); _sp6.loader.exec_module(H6)  # noqa: E702


def h06_kayit(S=0, t0=(7, 8, 8), t1=(7, 7, 8), pid="p0"):
    h01 = h01_kayit(S, t0, (7, 7, 7), pid=pid)
    llm = SH.SahteLLM(yanit({(1, j): v for j, v in enumerate(t1)}))
    out = H6.problem_h06(K, h01, S, llm, DC._sirali, SIZ)
    return jd({"id": pid, "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out, "cot_eslesik_dogru": True})


def ekle(rol, kaynak, R, yeni=(7, 7, 7), S=0, critic=CR):
    llm = SH.SahteLLM(yanit({(R, j): v for j, v in enumerate(yeni)}, critic))
    out = Z.tur_ekle(rol, SH.SORU, SH.GOLD, S, kaynak, R, llm, SIZ)
    return satir(out, S, kaynak["id"]), llm


# ───────────────────────────── sahte LLM testleri ─────────────────────────────
def test_kopya_esitligi_ve_denetim_temiz():
    for rol, kaynak, R in (("h01", h01_kayit(), 3), ("h04", h04_kayit(), 2), ("h06", h06_kayit(), 2)):
        sat, llm = ekle(rol, kaynak, R)
        for u in range(R):
            assert T.jdump(sat["turlar"][u]) == T.jdump(kaynak["turlar"][u]), (rol, u)
        assert len(sat["turlar"]) == R + 1 and sat["R"] == R and sat["karar"] == sat[f"karar_cogunluk_t{R}"]
        assert Z.denetle(rol, SH.SORU, sat, kaynak) == [], Z.denetle(rol, SH.SORU, sat, kaynak)
        assert len(llm.kayit) == (4 if rol == "h04" else 3)                    # yalnız yeni tur çağrıları


def test_h04_R3_critic_kopyasi_zinciri():
    k1 = h04_kayit()
    r2, _ = ekle("h04", k1, 2, yeni=(7, 8, 7))
    r3, llm = ekle("h04", r2, 3)
    assert len(r3["critic"]) == 4 and r3["critic"][0] is None
    assert T.jdump(r3["critic"][1]) == T.jdump(k1["critic"]) and T.jdump(r3["critic"][2]) == T.jdump(r2["critic"][2])
    assert Z.denetle("h04", SH.SORU, r3, r2) == []
    bozuk = jd(r3); bozuk["critic"][1]["content_maskeli"] += " x"  # noqa: E702
    assert any("Critic^1" in x for x in Z.denetle("h04", SH.SORU, bozuk, r2))


def test_idx_2t_eksi_1_ve_kendi_cevabi_haric():
    kaynak = h01_kayit()
    sat, llm = ekle("h01", kaynak, 3)
    for (t, r, j, seed, mesajlar) in llm.kayit:
        son = mesajlar[-1]["content"]
        for k in range(3):
            c2, c1 = kaynak["turlar"][2]["ajanlar"][k]["content"], kaynak["turlar"][1]["ajanlar"][k]["content"]
            if k == j:
                assert ("One agent solution: ```" + c2 + "```") not in son          # kendi cevabı yok
            else:
                assert ("One agent solution: ```" + c2 + "```") in son              # yalnız S^{t−1} (idx 5)
            assert c1 not in son                                                    # S^{t−2} yok
        dig = [kaynak["turlar"][2]["ajanlar"][k]["content"] for k in range(3) if k != j]
        assert son == P.du_tartisma_mesaji(SH.SORU, dig)["content"]
        assert son.index(dig[0]) < son.index(dig[1])                                # artan k
        assert len(mesajlar) == 7 and [m["role"] for m in mesajlar] == ["user", "assistant"] * 3 + ["user"]
        for u in (1, 2):                                                            # geçmiş = kayıttaki m^u, S^u
            assert mesajlar[2 * u]["content"] == kaynak["turlar"][u]["ajanlar"][j]["du_mesaji"]
            assert mesajlar[2 * u + 1]["content"] == kaynak["turlar"][u]["ajanlar"][j]["content"]


def test_rol_blogu_bir_kez_konum_ve_cikarilinca_du():
    son = P.DU_SONEK.replace("{}", SH.SORU, 1)
    k6 = h06_kayit()
    r2, _ = ekle("h06", k6, 2)
    r3, llm = ekle("h06", r2, 3)
    for j, a in enumerate(r3["turlar"][3]["ajanlar"]):
        dig = [r3["turlar"][2]["ajanlar"][k]["content"] for k in range(3) if k != j]
        assert a["du_mesaji"].count(P.INATCILIK_DU) == 1 and a["du_mesaji"].endswith(P.INATCILIK_DU + son)
        assert a["du_mesaji"].replace(P.INATCILIK_DU, "", 1) == P.du_tartisma_mesaji(SH.SORU, dig)["content"]
    for (t, r, j, seed, mesajlar) in llm.kayit:                     # t=3 geçmişinde paragraf R = 3 kez (beyan edilen)
        assert sum(m["content"].count(P.INATCILIK_DU) for m in mesajlar if m["role"] == "user") == 3
    k4 = h04_kayit()
    r4, _ = ekle("h04", k4, 2)
    cm = r4["critic"][2]["content_maskeli"]
    for j, a in enumerate(r4["turlar"][2]["ajanlar"]):
        x, y = [k for k in range(3) if k != j]
        blok = P.critic_blok_du(j + 1, x + 1, y + 1, cm)
        dig = [r4["turlar"][1]["ajanlar"][k]["content"] for k in (x, y)]
        assert a["du_mesaji"].count(blok) == 1 and a["du_mesaji"].endswith(blok + son)
        assert a["du_mesaji"].startswith(P.DU_ONEK + "".join(P.DU_AJAN_BLOGU.replace("{}", c, 1) for c in dig) + blok)
        assert a["du_mesaji"].replace(blok, "", 1) == P.du_tartisma_mesaji(SH.SORU, dig)["content"]
        assert a["rol_blogu_cikarilinca_du_sha1"] == DC.mesaj_sha1(
            Z.gecmis_kur(SH.SORU, r4["turlar"], j, 2) + [P.du_tartisma_mesaji(SH.SORU, dig)])


def test_h04_critic_girdisi_onceki_tur_ve_maske_D():
    for S in (0, 2):
        k4 = h04_kayit(S=S)
        r2, llm = ekle("h04", k4, 2, S=S)
        cr = [x for x in llm.kayit if x[1] == 1]
        assert len(cr) == 1 and cr[0][3] == 100210 + 1000 * S and len(cr[0][4]) == 1            # bağlamsız tek çağrı
        s1 = [a["content"] for a in k4["turlar"][1]["ajanlar"]]
        assert cr[0][4] == H4.critic_mesajlari(SH.SORU, s1)                                      # S^{t−1}, S^{t−2} değil
        assert all(a["content"] not in cr[0][4][0]["content"] for a in k4["turlar"][0]["ajanlar"])
        # D = soru ∪ S^1: S^0'da geçen seed sayısı (100000+1000S) maskelenir; S^1'deki (100101+1000S) korunur; 999 maskelenir
        crit = CR.replace("100000", str(100000 + 1000 * S)).replace("100101", str(100101 + 1000 * S))
        r2b, _ = ekle("h04", k4, 2, S=S, critic=crit)
        mk = r2b["critic"][2]["content_maskeli"]
        assert str(100000 + 1000 * S) not in mk and str(100101 + 1000 * S) in mk and "999" not in mk and "[N]" in mk
        assert r2b["critic"][2]["maskelenen_sayilar"] == [100000.0 + 1000 * S, 999.0]
        assert all(not a["solver_mesaj_dayanaksiz"] for a in r2b["turlar"][2]["ajanlar"])
        assert all(crit not in a["du_mesaji"] for a in r2b["turlar"][2]["ajanlar"])               # ham metin gitmez


def test_seed_formulu():
    for S in (0, 1, 2):
        r3, llm = ekle("h01", h01_kayit(S=S), 3, S=S)
        assert sorted(x[3] for x in llm.kayit) == [100300 + 1000 * S + j for j in range(3)]
        r2, llm = ekle("h04", h04_kayit(S=S), 2, S=S)
        assert sorted(x[3] for x in llm.kayit) == sorted([100200 + 1000 * S + j for j in range(3)] + [100210 + 1000 * S])
        r3b, llm = ekle("h04", r2, 3, S=S)
        assert sorted(x[3] for x in llm.kayit) == sorted([100300 + 1000 * S + j for j in range(3)] + [100310 + 1000 * S])
        tum = [a["seed"] for tur in r3b["turlar"] for a in tur["ajanlar"]] + [c["seed"] for c in r3b["critic"] if c]
        assert len(tum) == len(set(tum)) == 15
    # ad alanı: t ≤ 3, r ≤ 1, j ≤ 2 → 100·t + 10·r + j < 1000; ToT 200000+, ReAct 300000+ ile kesişim yok
    ns = {T.seed_rol(S, t, r, j) for S in range(3) for t in range(4) for r in (0, 1) for j in range(3)}
    assert max(ns) < 200000 and min(ns) >= 100000 and len(ns) == 3 * 4 * 2 * 3
    assert not ns & ({0, 1, 2} | {200000 + 1000 * S for S in range(3)} | {300000 + 1000 * S + i for S in range(3) for i in range(7)})


def test_genelleme_h01_t2_h04_t1_h06_t1_ozdes():
    # H01: DC.problem_kos(R=2)'nin t=2'si = tur_ekle(h01, R=2) (kaynak t ≤ 1)
    for S in (0, 1):
        h = h01_kayit(S=S, t0=(7, 8, None), t1=(8, 7, 7), t2=(7, 8, 7))
        tablo = {(2, j): v for j, v in enumerate((7, 8, 7))}
        llm = SH.SahteLLM(yanit(tablo))
        out = Z.tur_ekle("h01", SH.SORU, SH.GOLD, S, {"turlar": h["turlar"][:2]}, 2, llm, SIZ)
        a, b = jd(out["turlar"][2]), h["turlar"][2]
        for x, y in zip(a["ajanlar"], b["ajanlar"]):
            for f in ("content", "pred", "seed", "prompt_sha1", "du_mesaji", "mesaj_sayisi"):
                assert x[f] == y[f], f
        assert out["karar_cogunluk_t2"] == h["karar_cogunluk_t2"]
    # H04/H06: kendi t=1 akışı = tur_ekle(rol, R=1) (kaynak t = 0)
    h = h01_kayit(t0=(7, 8, 8))
    t1 = {(1, j): v for j, v in enumerate((7, 7, 8))}
    o4 = H4.problem_h04(K, h, 0, SH.SahteLLM(yanit(t1)), DC._sirali, SIZ)
    z4 = Z.tur_ekle("h04", SH.SORU, SH.GOLD, 0, h, 1, SH.SahteLLM(yanit(t1)), SIZ)
    for f in ("content_ham", "content_maskeli", "verdict", "seed", "prompt_sha1", "maskelenen_sayilar"):
        assert jd(z4["critic"][1][f]) == jd(o4["critic"][f]), f
    for x, y in zip(z4["turlar"][1]["ajanlar"], o4["turlar"][1]["ajanlar"]):
        for f in ("content", "pred", "seed", "prompt_sha1", "du_mesaji"):
            assert x[f] == y[f], f
        assert x["rol_blogu_cikarilinca_du_sha1"] == y["tur1_du_mesaji_critic_cikarilmis_sha1"]
    o6 = H6.problem_h06(K, h, 0, SH.SahteLLM(yanit(t1)), DC._sirali, SIZ)
    z6 = Z.tur_ekle("h06", SH.SORU, SH.GOLD, 0, h, 1, SH.SahteLLM(yanit(t1)), SIZ)
    for x, y in zip(z6["turlar"][1]["ajanlar"], o6["turlar"][1]["ajanlar"]):
        for f in ("content", "pred", "seed", "prompt_sha1", "du_mesaji", "cevap_korundu"):
            assert x[f] == y[f], f


def test_denetim_bozuk_kayitlari_yakalar():
    k = h01_kayit()
    sat, _ = ekle("h01", k, 3)
    v = jd(sat); v["turlar"][1]["ajanlar"][0]["content"] += "!"  # noqa: E702
    assert any("kopya" in x for x in Z.denetle("h01", SH.SORU, v, k))
    v = jd(sat); v["turlar"][3]["ajanlar"][1]["du_mesaji"] += " "  # noqa: E702
    assert any("Du mesajı" in x for x in Z.denetle("h01", SH.SORU, v, k))
    v = jd(sat); v["turlar"][3]["ajanlar"][2]["seed"] += 1  # noqa: E702
    assert any("seed" in x for x in Z.denetle("h01", SH.SORU, v, k))
    k4 = h04_kayit()
    r2, _ = ekle("h04", k4, 2)
    v = jd(r2); v["turlar"][2]["ajanlar"][0]["du_mesaji"] = v["turlar"][2]["ajanlar"][0]["du_mesaji"].replace("[N]", "999", 1)  # noqa: E702
    assert Z.denetle("h04", SH.SORU, v, k4)


def test_metrikler_ve_test_anahtari_yok():
    satirlar, kay, sor = [], {}, {}
    # p0: t1 doğru → t2 yanlış (C→W, t1 oybirliği değil) ; p1: t1 yanlış → t2 doğru ; p2: hep doğru (oybirliği)
    vak = [((7, 7, 7), (7, 7, 8), (8, 8, 7)), ((8, 8, 7), (8, 8, 7), (7, 7, 8)), ((7, 7, 7), (7, 7, 7), (7, 7, 7))]
    for i, (t0, t1, t2) in enumerate(vak):
        k = h06_kayit(t0=t0, t1=t1, pid=f"p{i}")
        sat, _ = ekle("h06", k, 2, yeni=t2)
        satirlar.append(sat); kay[f"p{i}"] = k; sor[f"p{i}"] = SH.SORU  # noqa: E702
    m = Z.metrikler_h10(satirlar, kay, sor, "h06", 2)
    assert m["val_accuracy"] == round(2 / 3, 4) and m["val_accuracy_R1"] == round(2 / 3, 4)
    assert m["delta_vs_R1"] == 0.0 and m["mcnemar_b_vs_R1"] == 1 and m["mcnemar_c_vs_R1"] == 1
    assert m["cagri_per_problem"] == 9.0 and m["yeni_cagri_kayit_per_problem"] == 3.0
    assert m["kopya_bayt_esit_degil_n"] == 0 and m["tek_degisken_orani"] == 1.0 and m["seed_hata_n"] == 0
    assert m["rol_blogu_hatali_n"] == 0 and m["yeni_tur_onceki_ayni_icerik_orani"] == 0.0
    # ajan t1→t2, dilim = tur-1: bölünmüş = p0, p1 (6 ajan); p0: doğru 2 → yanlış 2 ; p1: doğru 1 (j2) → yanlış
    assert (m["cw_ajan_t1_t2_bolunmus_n"], m["cw_ajan_t1_t2_bolunmus_payda"]) == (3, 3)
    assert (m["wc_ajan_t1_t2_bolunmus_n"], m["wc_ajan_t1_t2_bolunmus_payda"]) == (3, 3)
    assert m["cw_ajan_t1_t2_oybirligi_n"] == 0 and m["cw_ajan_t1_t2_oybirligi_payda"] == 3
    assert "cw_ajan_t1_t2_bolunmus_n_t0dilim" in m and "cw_ajan_t0_t1_tum_n" in m
    assert not any(k.startswith("test_") for k in m)
    # H04 metrikleri (tur başına)
    k4 = h04_kayit()
    r2, _ = ekle("h04", k4, 2)
    m4 = Z.metrikler_h10([r2], {"p0": k4}, {"p0": SH.SORU}, "h04", 2)
    assert m4["cagri_per_problem"] == 11.0 and m4["critic_verdict_none_orani_t2"] == 0.0 and m4["maske_kacak_n"] == 0
    assert "critic_yanlis_alarm_t1" in m4 and "critic_yanlis_alarm_t2" in m4 and m4["kopya_bayt_esit_degil_n"] == 0


def test_test_split_reddi():
    py = WS / "env/.venv/bin/python"
    for arg in (["--split", "test1319"], ["--split", "val300", "--test-kilidi-ac"], ["--split=test1319"]):
        r = subprocess.run([str(py), "-I", str(BURASI / "izgara_kos.py"), "--rol", "h01", "--hedef-R", "3", *arg,
                            "--seed", "0", "--out", "/nonexistent-dir-h10/x"], capture_output=True, text=True)
        assert r.returncode == 2 and "RED" in r.stderr, (arg, r.returncode, r.stderr)
    assert not Path("/nonexistent-dir-h10").exists()
    # mevcut hücre (h01-R2) koşulamaz
    r = subprocess.run([str(py), "-I", str(BURASI / "izgara_kos.py"), "--rol", "h01", "--hedef-R", "2", "--split", "smoke20",
                        "--seed", "0", "--out", "/nonexistent-dir-h10/x"], capture_output=True, text=True)
    assert r.returncode == 2


# ───────────────────────────── gerçek kayıt regresyonları ─────────────────────────────
def _split(ad):
    return {json.loads(s)["id"]: json.loads(s) for s in (WS / f"data/splits/{ad}.jsonl").read_text().splitlines() if s.strip()}


def _oku(rel):
    return [json.loads(s) for s in (WS / rel / "predictions.jsonl").read_text(encoding="utf-8").splitlines() if s.strip()]


class Yeniden:
    """Kayıttaki içerikleri seed'e göre geri veren sahte LLM (r=1 → kayıtlı Critic ham metni)."""

    def __init__(self, ajanlar: dict, critic: str | None = None):
        self.a, self.c, self.kayit = ajanlar, critic, []

    def __call__(self, mesajlar, seed):
        from types import SimpleNamespace
        self.kayit.append((seed, mesajlar))
        if (seed % 100) // 10 == 1:
            return SimpleNamespace(content=self.c, prompt_eval_count=1, eval_count=1, done_reason="stop", hata=None)
        x = self.a[seed]
        return SimpleNamespace(content=x["content"], prompt_eval_count=x["prompt_tokens"], eval_count=x["completion_tokens"],
                               done_reason=x["finish_reason"], hata=None)


def h01_t2_yeniden_uretim() -> dict:
    """Kart §1.4: H01 kaydının t ≤ 1'ine t = 2 eklenir → kayıtlı 2 700 t=2 çağrısının Du mesajı, prompt_sha1, seed'i."""
    val = _split("val300")
    say = {"cagri": 0, "du_mesaji_farkli": 0, "prompt_sha1_farkli": 0, "seed_farkli": 0, "pred_farkli": 0}
    for S in (0, 1, 2):
        for r in _oku(Z.KAYNAK["h01"][("val300", S)]):
            k = val[r["id"]]
            llm = Yeniden({a["seed"]: a for a in r["turlar"][2]["ajanlar"]})
            out = Z.tur_ekle("h01", k["question"], k["gold"], S, {"turlar": r["turlar"][:2]}, 2, llm,
                             DC.sizinti_denetleyici(k["answer"]))
            for x, y in zip(out["turlar"][2]["ajanlar"], r["turlar"][2]["ajanlar"]):
                say["cagri"] += 1
                say["du_mesaji_farkli"] += int(x["du_mesaji"] != y["du_mesaji"])
                say["prompt_sha1_farkli"] += int(x["prompt_sha1"] != y["prompt_sha1"])
                say["seed_farkli"] += int(x["seed"] != y["seed"])
                say["pred_farkli"] += int(DC._r6(x["pred"]) != DC._r6(y["pred"]))
            assert out["karar_cogunluk_t2"] == r["karar_cogunluk_t2"] or (out["karar_cogunluk_t2"] is None) == (r["karar_cogunluk_t2"] is None)
    return say


def test_gercek_h01_t2_2700_mesaj_yeniden_uretilir():
    say = h01_t2_yeniden_uretim()
    print(f"       H01 t=2 yeniden üretim: {say}")
    assert say["cagri"] == 2700 and say["du_mesaji_farkli"] == 0 and say["prompt_sha1_farkli"] == 0
    assert say["seed_farkli"] == 0 and say["pred_farkli"] == 0


def test_gercek_h04_h06_t1_genellemesi_yeniden_uretilir():
    val = _split("val300")
    for rol in ("h04", "h06"):
        n = fark = 0
        for S in (0, 1, 2):
            h01 = {r["id"]: r for r in _oku(Z.KAYNAK["h01"][("val300", S)])}
            for r in _oku(Z.KAYNAK[rol][("val300", S)]):
                k = val[r["id"]]
                llm = Yeniden({a["seed"]: a for a in r["turlar"][1]["ajanlar"]},
                              r["critic"]["content_ham"] if rol == "h04" else None)
                out = Z.tur_ekle(rol, k["question"], k["gold"], S, {"turlar": h01[r["id"]]["turlar"][:1]}, 1, llm,
                                 DC.sizinti_denetleyici(k["answer"]))
                for x, y in zip(out["turlar"][1]["ajanlar"], r["turlar"][1]["ajanlar"]):
                    n += 1
                    fark += int(x["du_mesaji"] != y["du_mesaji"] or x["prompt_sha1"] != y["prompt_sha1"] or x["seed"] != y["seed"])
                if rol == "h04":
                    c, d = out["critic"][1], r["critic"]
                    fark += int(c["prompt_sha1"] != d["prompt_sha1"] or c["content_maskeli"] != d["content_maskeli"]
                                or c["seed"] != d["seed"] or c["verdict"] != d["verdict"])
        print(f"       {rol} t=1 genellemesi: {n} çağrı, fark {fark}")
        assert n == 2700 and fark == 0


def test_kilitli_dosyalar_onceki_kosumlarla_ayni():
    for rel in ("runs/20261020-202502_h04_s0", "runs/20261020-200905_h06_s0", "runs/20261024-031001_h04-test_s2"):
        cfg = json.loads((WS / rel / "debate_config.json").read_text(encoding="utf-8"))
        for p, h in cfg["betik_sha256"].items():
            if p == "scripts/promptlar.py" and "h04-test" not in rel:
                continue                                   # promptlar.py yalnız EKLEME aldı (H07); test_ortak önekle denetler
            assert hashlib.sha256((WS / p).read_bytes()).hexdigest() == h, (rel, p)
    T.sabit_sha1_denetle()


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
