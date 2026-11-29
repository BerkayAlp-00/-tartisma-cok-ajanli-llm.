#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
varyant_kos.py — H06 (ministral-8b kolu): İnatçılık talimatı. H01'den TEK fark: tur-1'de her Solver'ın Du tartışma
mesajına, son ajan bloğu ile DU_SONEK arasına sabit INATCILIK_DU paragrafı (scripts/promptlar.py, `inatcilik-du-v1`)
eklenir. Tur-0 H01 kaydından AYNEN (yeni çağrı yok); geçmiş, model, örnekleme, max_tokens, çıkarıcı, karar kuralı
(karar_cogunluk^1) ve tur-1 seed'leri (100000+1000S+100+j) H01 ile aynı. Tur-2 koşulmaz/kaydedilmez.
Kart: hipotezler/H06.md (bağlayıcı). Ebeveyn: H01 kaydı (varyantlar/tur2-ortak/tur2_ortak.py H01_KAYIT).

Kullanım (cwd = WS):
  env/.venv/bin/python -I varyantlar/h06-inatcilik/varyant_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h06-inatcilik/varyant_kos.py --split val300 --seed 0 --offset 0 --limit 40 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h06-inatcilik/varyant_kos.py --split val300 --seed 1 --out {RUN_DIR}
Çıkış: 0 tamam · 2 test kilidi/argüman/ebeveyn · 3 API ön kontrolü · 4 kalıcı çağrı hatası · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI.parent / "tur2-ortak"))
import tur2_ortak as T  # noqa: E402

DC, P = T.DC, T.P
INATCILIK_SURUM = "inatcilik-du-v1"


def problem_h06(k: dict, h01s: dict, S: int, cagir, eszamanli, sizinti) -> dict:
    """Tek problem: tur-0 = H01 kaydı (aynen), tur-1 = Du + INATCILIK_DU."""
    out = T.tur1_kos(k["question"], k["gold"], S, h01s["turlar"][0], cagir, sizinti,
                     ekler=[P.INATCILIK_DU] * T.N_AJAN, eszamanli=eszamanli)
    out["R"] = 1
    for a in out["turlar"][1]["ajanlar"]:
        a["tur1_du_mesaji_paragraf_cikarilmis_sha1"] = a.pop("du_mesaji_ek_cikarilmis_sha1")
    return out


def denetle_h06(soru: str, sat: dict, h01s: dict) -> list[str]:
    # kayıt alanı adı kart sürümüne göre; ortak denetleyici 'du_mesaji_ek_cikarilmis_sha1' bekler
    kopya = {**sat, "turlar": [sat["turlar"][0], {**sat["turlar"][1], "ajanlar": [
        {**a, "du_mesaji_ek_cikarilmis_sha1": a.get("tur1_du_mesaji_paragraf_cikarilmis_sha1")}
        for a in sat["turlar"][1]["ajanlar"]]}]}
    return T.tur1_denetle(soru, kopya, h01s, [P.INATCILIK_DU] * T.N_AJAN)


def metrikler_h06(satirlar: list[dict], h01: dict) -> dict:
    m = DC.ozet_metrikler(satirlar, 1)          # H01 ile aynı anahtarlar (val_accuracy = t1 çoğunluk; R = 1)
    # cevap koruma oranı (doğru / yanlış tur-0 ajanları ayrı) — kartın "inatçılığın iki yüzü"
    for ad, kosul in (("dogru", True), ("yanlis", False)):
        pay = payda = 0
        for s in satirlar:
            for x, y in zip(s["turlar"][0]["ajanlar"], s["turlar"][1]["ajanlar"]):
                if bool(x["dogru"]) == kosul:
                    payda += 1
                    pay += int(y["cevap_korundu"])
        m[f"cevap_koruma_{ad}"], m[f"cevap_koruma_{ad}_payda"] = T.oran(pay, payda), payda
    # Aynı problemlerde H01'in mekanizma sayaçları (yan yana; kart birincil mekanizma metriği)
    h01_alt = [h01[s["id"]] for s in satirlar]
    hm = DC.ozet_metrikler(h01_alt, 2)
    for x in ("cw_ajan_t0_t1_bolunmus_n", "cw_ajan_t0_t1_bolunmus_payda", "wc_ajan_t0_t1_bolunmus_n",
              "wc_ajan_t0_t1_bolunmus_payda", "cw_ajan_t0_t1_oybirligi_n", "wc_ajan_t0_t1_tum_n", "cw_ajan_t0_t1_tum_n",
              "cw_karar_t0_t1", "wc_karar_t0_t1", "uyum_orani_t1", "azinlik_uyum_orani_t1", "val_accuracy"):
        m[f"h01_{x}"] = hm.get(x)
    m["h06_uyum_orani_t1"] = m.get("uyum_orani_t1")
    # tur-1 çıktı uzunluğu (medyan) ve H01 ile oran
    import statistics as st
    c1 = [a["completion_tokens"] or 0 for s in satirlar for a in s["turlar"][1]["ajanlar"]]
    h1 = [a["completion_tokens"] or 0 for s in h01_alt for a in s["turlar"][1]["ajanlar"]]
    m["medyan_cikti_token_t1"] = st.median(c1) if c1 else None
    m["h01_medyan_cikti_token_t1"] = st.median(h1) if h1 else None
    # plasebo yakalayıcı: tur-1 content'i H01 tur-1 ile karakter karakter aynı olan ajan çağrısı oranı
    ayni = sum(a["content"] == b["content"] for s in satirlar
               for a, b in zip(s["turlar"][1]["ajanlar"], h01[s["id"]]["turlar"][1]["ajanlar"]))
    m["tur1_h01_ayni_icerik_orani"] = T.oran(ayni, 3 * len(satirlar))
    m["tur0_bayt_esit_degil_n"] = sum(T.jdump(s["turlar"][0]) != T.jdump(h01[s["id"]]["turlar"][0]) for s in satirlar)
    m["paragraf_hatali_n"] = sum(a["du_mesaji"].count(P.INATCILIK_DU) != 1 for s in satirlar
                                 for a in s["turlar"][1]["ajanlar"])
    m["paragraf_cikarilinca_h01_esit_degil_n"] = sum(
        a["du_mesaji"].replace(P.INATCILIK_DU, "", 1) != b["du_mesaji"]
        or a["tur1_du_mesaji_paragraf_cikarilmis_sha1"] != b["prompt_sha1"]
        for s in satirlar for a, b in zip(s["turlar"][1]["ajanlar"], h01[s["id"]]["turlar"][1]["ajanlar"]))
    m["paragraf_sha1"] = T.hashlib.sha1(P.INATCILIK_DU.encode("utf-8")).hexdigest()
    m["yeni_cagri_kart"] = 3
    return m


class KartH06(T.Kart):
    ad, varyant, kart, onek = "h06", "h06-inatcilik", "hipotezler/H06.md", "h06"
    yeni_cagri, kart_cagri = 3, 6
    betikler = ("varyantlar/h06-inatcilik/varyant_kos.py",)
    sablonlar = ("cot", "du_tartisma", "inatcilik_du")

    def problem(self, k, h01s, a, cagir, eszamanli, sizinti):
        out = problem_h06(k, h01s, a.seed, cagir, eszamanli, sizinti)
        out["tur0_kaynak_run"] = Path(a.h01_rel).name
        return out

    def denetle(self, soru, sat, h01s):
        return denetle_h06(soru, sat, h01s)

    def metrikler(self, satirlar, h01, sorular):
        return metrikler_h06(satirlar, h01)

    def ekstra_cfg(self, a):
        return {"degisen_tek_sey": "tur-1 Du mesajına INATCILIK_DU paragrafı (son ajan bloğundan sonra, DU_SONEK'ten önce)",
                "tur0": "H01 kaydından AYNEN", "R": 1, "ana_karar": "karar_cogunluk^1",
                "paragraf_surum": INATCILIK_SURUM}


if __name__ == "__main__":
    sys.exit(T.kos_ana(KartH06()))
