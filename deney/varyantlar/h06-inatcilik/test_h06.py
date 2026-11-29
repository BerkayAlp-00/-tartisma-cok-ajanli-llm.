#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_h06.py — H06 birim testleri (sahte LLM; API'ye istek ATMAZ). Kart "Uygulama notu": tur-0 kopya eşitliği; paragraf
çıkarılınca H01 Du mesajına bayt eşitliği; paragraf tam bir kez ve doğru konumda; kendi cevabı "diğer" bloklarında yok.
Ek: paragraf metni kartla harfiyen; seed; tur-0'da çağrı yok; kayıt denetimi temiz/bozuk; metrikler; test kilidi.
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h06-inatcilik/test_h06.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import ast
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
import importlib.util  # noqa: E402
_sp = importlib.util.spec_from_file_location("h06_varyant_kos", BURASI / "varyant_kos.py")
V = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(V)  # benzersiz ad: H01 varyant_kos.py ile çakışmaz

DC, P, WS = T.DC, T.P, T.WS


def kos(t0, t1_h01, t1_h06, S=0, ozel=None):
    h01, _ = SH.h01_kaydi_yap(t0, t1_h01, S=S)
    llm = SH.SahteLLM(SH.tablo_yanit({(1, j): v for j, v in enumerate(t1_h06)}, ozel))
    k = {"question": SH.SORU, "gold": SH.GOLD, "answer": SH.ALTIN}
    out = V.problem_h06(k, h01, S, llm, DC._sirali, DC.sizinti_denetleyici(SH.ALTIN))
    sat = json.loads(json.dumps({"id": "p0", "gold": SH.GOLD, "n_steps": 3, "split": "val300", "seed_S": S, **out,
                                 "cot_eslesik_dogru": True}))
    return sat, h01, llm


def test_paragraf_kartla_harfiyen():
    satir = (WS / "hipotezler/H06.md").read_text(encoding="utf-8").splitlines()
    i = next(n for n, s in enumerate(satir) if s.startswith("**INATCILIK (bağlayıcı metin"))
    assert ast.literal_eval(satir[i + 1].strip()[1:-1]) == P.INATCILIK_DU
    assert P.prompt_kimligi("inatcilik_du")["surum"] == "inatcilik-du-v1"


def test_tur0_kopya_ve_tur0da_cagri_yok():
    sat, h01, llm = kos([7, 8, 8], [8, 8, 8], [7, 8, 8])
    assert T.jdump(sat["turlar"][0]) == T.jdump(h01["turlar"][0])
    assert len(llm.kayit) == 3 and all(x[0] == 1 and x[1] == 0 for x in llm.kayit)


def test_paragraf_cikarilinca_h01_mesajina_bayt_esit():
    for S in (0, 1, 2):
        sat, h01, llm = kos([7, 8, None], [8, 8, 8], [7, 7, 8], S=S)
        for j, (a, b) in enumerate(zip(sat["turlar"][1]["ajanlar"], h01["turlar"][1]["ajanlar"])):
            assert a["du_mesaji"].replace(P.INATCILIK_DU, "", 1) == b["du_mesaji"]
            assert a["tur1_du_mesaji_paragraf_cikarilmis_sha1"] == b["prompt_sha1"]
            assert a["prompt_sha1"] != b["prompt_sha1"]                              # değişiklik devrede


def test_paragraf_tam_bir_kez_dogru_konumda():
    sat, _, llm = kos([1, 2, 3], [4, 5, 6], [4, 5, 6])
    for j, a in enumerate(sat["turlar"][1]["ajanlar"]):
        m = a["du_mesaji"]
        assert m.count(P.INATCILIK_DU) == 1
        assert m.endswith(P.INATCILIK_DU + P.DU_SONEK.replace("{}", SH.SORU, 1))
        son_blok = P.DU_AJAN_BLOGU.replace("{}", sat["turlar"][0]["ajanlar"][max(x for x in range(3) if x != j)]["content"], 1)
        assert (son_blok + P.INATCILIK_DU) in m
    # LLM'e giden son mesaj kayıttaki du_mesaji ile aynı; geçmiş = [cot, S_j^0, m_j]
    for t, r, j, sd, ms in llm.kayit:
        assert [x["role"] for x in ms] == ["user", "assistant", "user"]
        assert ms[0] == P.cot_mesajlari(SH.SORU)[0]
        assert ms[1]["content"] == sat["turlar"][0]["ajanlar"][j]["content"]
        assert ms[2]["content"] == sat["turlar"][1]["ajanlar"][j]["du_mesaji"]


def test_kendi_cevabi_digerlerinde_yok_ve_sira():
    sat, _, llm = kos([1, 2, 3], [4, 5, 6], [4, 5, 6])
    for j, a in enumerate(sat["turlar"][1]["ajanlar"]):
        kendi = sat["turlar"][0]["ajanlar"][j]["content"]
        dig = [sat["turlar"][0]["ajanlar"][k]["content"] for k in range(3) if k != j]
        assert kendi not in a["du_mesaji"]
        assert a["du_mesaji"].index(dig[0]) < a["du_mesaji"].index(dig[1])


def test_seed_ve_karar():
    sat, _, llm = kos([7, 8, 8], [8, 8, 8], [7, 7, 8], S=2)
    assert sorted(x[3] for x in llm.kayit) == [102100, 102101, 102102]
    assert sat["karar_cogunluk_t1"] == 7.0 and sat["dogru"] is True and sat["karar"] == 7.0
    assert [a["cevap_korundu"] for a in sat["turlar"][1]["ajanlar"]] == [True, False, True]


def test_denetim_temiz_ve_bozuk():
    sat, h01, _ = kos([7, 8, 8], [8, 8, 8], [7, 7, 8])
    assert V.denetle_h06(SH.SORU, sat, h01) == []
    b = json.loads(json.dumps(sat)); b["turlar"][0]["ajanlar"][0]["content"] += "x"
    assert any("tur-0" in x for x in V.denetle_h06(SH.SORU, b, h01))
    b = json.loads(json.dumps(sat))
    a = b["turlar"][1]["ajanlar"][1]
    a["du_mesaji"] = P.DU_ONEK + P.INATCILIK_DU + a["du_mesaji"][len(P.DU_ONEK):].replace(P.INATCILIK_DU, "")
    assert V.denetle_h06(SH.SORU, b, h01)
    b = json.loads(json.dumps(sat))
    a = b["turlar"][1]["ajanlar"][2]
    a["du_mesaji"] = a["du_mesaji"].replace(P.INATCILIK_DU, P.INATCILIK_DU + P.INATCILIK_DU)
    assert any("kez" in x for x in V.denetle_h06(SH.SORU, b, h01))
    # H01'de farklı bir Du mesajı (tur-0 farklı) → paragraf çıkarılınca eşitlik bozulur
    h01b = json.loads(json.dumps(h01)); h01b["turlar"][1]["ajanlar"][0]["du_mesaji"] += " "
    assert any("H01 Du mesajına" in x for x in V.denetle_h06(SH.SORU, sat, h01b))


def test_metrikler():
    satirlar, h01 = [], {}
    for i, (t0, t1h, t1v) in enumerate([([7, 7, 7], [7, 7, 7], [7, 7, 7]),     # oybirliği
                                        ([7, 8, 8], [8, 8, 8], [7, 8, 8]),     # bölünmüş: H01 C→W (j0), H06 korur
                                        ([8, 8, 7], [8, 8, 8], [8, 8, 7])]):   # bölünmüş: H01 C→W (j2), H06 korur
        sat, h, _ = kos(t0, t1h, t1v)
        sat["id"] = h["id"] = f"p{i}"
        satirlar.append(sat); h01[f"p{i}"] = h
    m = V.metrikler_h06(satirlar, h01)
    assert m["val_accuracy"] == round(1 / 3, 4) and m["h01_val_accuracy"] == round(1 / 3, 4)
    assert m["cw_ajan_t0_t1_bolunmus_n"] == 0 and m["h01_cw_ajan_t0_t1_bolunmus_n"] == 2
    assert m["cevap_koruma_dogru"] == 1.0 and m["cevap_koruma_yanlis"] == 1.0
    assert m["cagri_per_problem"] == 6.0 and m["tur0_bayt_esit_degil_n"] == 0
    assert m["paragraf_hatali_n"] == 0 and m["paragraf_cikarilinca_h01_esit_degil_n"] == 0
    assert 0 <= m["tur1_h01_ayni_icerik_orani"] <= 1 and not any(k.startswith("test_") for k in m)
    m.update(T.kiyas_metrikleri(satirlar, h01, "h06"))
    assert m["h06_delta_vs_h01"] == 0.0


def test_test_kilidi_reddeder():
    py = WS / "env/.venv/bin/python"
    for ek in ([], ["--test-kilidi-ac"]):
        r = subprocess.run([str(py), "-I", str(BURASI / "varyant_kos.py"), "--split", "test1319", "--seed", "0",
                            *ek, "--out", "/nonexistent-dir-h06/x"], capture_output=True, text=True)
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
