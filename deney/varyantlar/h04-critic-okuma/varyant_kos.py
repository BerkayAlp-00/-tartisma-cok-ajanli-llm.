#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
varyant_kos.py — H04 (ministral-8b kolu): Okuma/kurulum odaklı Critic. H01'den TEK fark: tur-0 ile tur-1 arasında tek
Critic çağrısı (`critic-okuma-v2`, scripts/promptlar.py, harfiyen; Solution 1..3 = j = 0..2 tur-0 content'leri, olduğu
gibi). Critic metnindeki dayanaksız sayılar `[N]` ile maskelenir (maske.py, H04 §2) ve sonuç her Solver'ın Du tartışma
mesajına, son ajan bloğu ile DU_SONEK arasına CRITIC_BLOK_DU (`critic-blok-du-v1`; k = j+1, a < b diğer ikisi) olarak
eklenir. Tur-0 H01 kaydından AYNEN; geçmiş, model, örnekleme, çıkarıcı, karar (karar_cogunluk^1), tur-1 seed'leri H01
ile aynı. Critic seed'i seed_rol(S,1,1,0) = 100110+1000S. Critic her problemde çağrılır; Critic metni hiçbir zaman oy
ya da pred kaynağı değildir; ham Critic metni yalnız kayda yazılır (sayaçlar), Solver'a MASKELİ metin gider.
Kart: hipotezler/H04.md (bağlayıcı). Ebeveyn: H01 kaydı.

Kullanım (cwd = WS):
  env/.venv/bin/python -I varyantlar/h04-critic-okuma/varyant_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h04-critic-okuma/varyant_kos.py --split val300 --seed 0 --limit 40 --out {RUN_DIR}
Çıkış: 0 tamam · 2 test kilidi/argüman/ebeveyn · 3 API ön kontrolü · 4 kalıcı çağrı hatası · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI.parent / "tur2-ortak"))
sys.path.insert(0, str(BURASI))
import tur2_ortak as T  # noqa: E402
import maske as MK  # noqa: E402
import critic_kanal_h04 as CKH  # noqa: E402
from degerlendir import _sayilar, puanla  # noqa: E402

DC, P = T.DC, T.P
# H04 §3: son "VERDICT k:" satırı; CORRECT/INCORRECT dışı ya da eksik → None (markdown süsleri tolere edilir)
_VERDICT = re.compile(r"^[\s*_#>\-]*VERDICT\s*([123])\s*[*_]*\s*:\s*[*_`\s]*([A-Za-z]*)", re.I | re.M)


def verdict_ayristir(content: str) -> list:
    v = [None, None, None]
    for m in _VERDICT.finditer(content or ""):
        w = m.group(2).upper()
        v[int(m.group(1)) - 1] = w if w in ("CORRECT", "INCORRECT") else None
    return v


def digerleri(j: int) -> tuple[int, int]:
    a, b = [x for x in range(T.N_AJAN) if x != j]
    return a, b


def critic_bloklari(c_m: str) -> list[str]:
    return [P.critic_blok_du(j + 1, digerleri(j)[0] + 1, digerleri(j)[1] + 1, c_m) for j in range(T.N_AJAN)]


def critic_mesajlari(soru: str, cozumler: list[str]) -> list[dict]:
    return P.debate_mesaj("critic_okuma_v2", soru, cozumler)


def solver_mesaj_kacak(du_mesaji: str, D) -> list[float]:
    """Solver'a giden Du mesajında (template + diğer iki content + Critic bloğu + soru) D ∪ {1,2,3} dışı sayı."""
    return [x for x in _sayilar(du_mesaji) if not (MK.icinde(x, D) or MK.icinde(x, [1.0, 2.0, 3.0]))]


def problem_h04(k: dict, h01s: dict, S: int, cagir, eszamanli, sizinti) -> dict:
    soru, gold = k["question"], k["gold"]
    tur0 = h01s["turlar"][0]
    cozumler = [a["content"] for a in tur0["ajanlar"]]
    cm = critic_mesajlari(soru, cozumler)
    sizinti(cm, cozumler)
    sd = T.seed_rol(S, 1, 1, 0)
    s = eszamanli([lambda: cagir([dict(x) for x in cm], sd)])[0]
    ham = s.content or ""
    mk = MK.maskele(ham, soru, cozumler)
    ek = getattr(s, "ekstra", None) or {}
    critic = {"seed": sd, "content_ham": ham, "content_maskeli": mk["metin"], "verdict": verdict_ayristir(ham),
              "n_maske": mk["n_maske"], "maskelenen_sayilar": mk["maskelenen"], "maske_yedek": mk["yedek"],
              "maske_surum": mk["surum"], "prompt_tokens": s.prompt_eval_count, "completion_tokens": s.eval_count,
              "finish_reason": s.done_reason, "kirpildi": s.done_reason == "length", "prompt_sha1": DC.mesaj_sha1(cm),
              "sure_sn": getattr(s, "sure_sn", None), "n_yeniden_deneme": getattr(s, "n_yeniden_deneme", 0),
              "hata": s.hata, "yanit_model": ek.get("yanit_model"), "yanit_id": ek.get("yanit_id"),
              "boxed_iceriyor": "\\boxed" in ham}
    ekler = critic_bloklari(mk["metin"])
    out = T.tur1_kos(soru, gold, S, tur0, cagir, sizinti, ekler=ekler, ek_model_parcalari=[mk["metin"]],
                     eszamanli=eszamanli)
    D = MK.dayanak_kumesi(soru, cozumler)
    for a in out["turlar"][1]["ajanlar"]:
        a["tur1_du_mesaji_critic_cikarilmis_sha1"] = a.pop("du_mesaji_ek_cikarilmis_sha1")
        a["solver_mesaj_dayanaksiz"] = solver_mesaj_kacak(a["du_mesaji"], D)
    out["critic"] = critic
    out["R"] = 1
    return out


def denetle_h04(soru: str, sat: dict, h01s: dict) -> list[str]:
    h = []
    cozumler = [a["content"] for a in h01s["turlar"][0]["ajanlar"]]
    cr = sat["critic"]
    if DC.mesaj_sha1(critic_mesajlari(soru, cozumler)) != cr["prompt_sha1"]:
        h.append("critic girdisi H01 tur-0 content'lerinden yeniden kurulamadı (sha1)")
    if cr["seed"] != T.seed_rol(sat["seed_S"], 1, 1, 0):
        h.append("critic seed formülü")
    mk = MK.maskele(cr["content_ham"], soru, cozumler)
    if mk["metin"] != cr["content_maskeli"]:
        h.append("maske deterministik değil / kayıttaki maskeli metin yeniden üretilemedi")
    if cr["verdict"] != verdict_ayristir(cr["content_ham"]):
        h.append("verdict yeniden ayrıştırılamadı")
    if cr["content_maskeli"] and MK.dayanaksizlar(cr["content_maskeli"], MK.dayanak_kumesi(soru, cozumler)):
        h.append("MASKE KAÇAĞI (maskeli Critic metninde dayanaksız sayı)")
    ekler = critic_bloklari(cr["content_maskeli"])
    kopya = {**sat, "turlar": [sat["turlar"][0], {**sat["turlar"][1], "ajanlar": [
        {**a, "du_mesaji_ek_cikarilmis_sha1": a.get("tur1_du_mesaji_critic_cikarilmis_sha1")}
        for a in sat["turlar"][1]["ajanlar"]]}]}
    h += T.tur1_denetle(soru, kopya, h01s, ekler)
    for a in sat["turlar"][1]["ajanlar"]:
        if cr["content_ham"] and cr["content_ham"] in a["du_mesaji"] and cr["content_ham"] != cr["content_maskeli"]:
            h.append(f"t1 j{a['j']}: HAM Critic metni Solver mesajında")
        pz = puanla(a["content"], sat["gold"])
        if DC._r6(pz["pred"]) != DC._r6(a["pred"]):
            h.append(f"t1 j{a['j']}: pred Solver content'inden yeniden üretilemedi")
    return h


def metrikler_h04(satirlar: list[dict], h01: dict, sorular: dict) -> dict:
    m = DC.ozet_metrikler(satirlar, 1)            # H01 anahtarları (Solver çağrıları; R = 1)
    n = len(satirlar)
    cr = [s["critic"] for s in satirlar]
    # maliyet: 3 tur-0 (H01 kaydı, maliyete sayılır) + 1 Critic + 3 tur-1
    m["cagri_per_problem_solver"] = m["cagri_per_problem"]
    m["cagri_per_problem"] = round(m["cagri_per_problem"] + 1, 3)
    m["token_per_problem_solver"] = m["token_per_problem"]
    ct = [(c["prompt_tokens"] or 0) + (c["completion_tokens"] or 0) for c in cr]
    m["critic_token_per_problem"] = T.ort(ct)
    m["token_per_problem"] = round(m["token_per_problem"] + (T.ort(ct) or 0), 4)
    m["critic_ort_girdi_token"] = T.ort(c["prompt_tokens"] or 0 for c in cr)
    m["critic_ort_cikti_token"] = T.ort(c["completion_tokens"] or 0 for c in cr)
    m["critic_kirpildi_n"] = sum(bool(c["kirpildi"]) for c in cr)
    m["critic_kirpildi_orani"] = T.oran(m["critic_kirpildi_n"], n)
    m["critic_verdict_none_n"] = sum(any(v is None for v in c["verdict"]) for c in cr)
    m["critic_verdict_none_orani"] = T.oran(m["critic_verdict_none_n"], n)
    m["critic_boxed_n"] = sum(bool(c["boxed_iceriyor"]) for c in cr)
    # yanlış alarm / duyarlılık (çözüm düzeyi; dilimler tur-0 oybirliğine göre)
    for dilim in ("tum", "oybirligi", "bolunmus"):
        ya = yd = du = dd = 0
        for s in satirlar:
            ob = bool(s["turlar"][0]["oybirligi"])
            if (dilim == "oybirligi" and not ob) or (dilim == "bolunmus" and ob):
                continue
            for a0, v in zip(s["turlar"][0]["ajanlar"], s["critic"]["verdict"]):
                if a0["dogru"]:
                    yd += 1; ya += int(v == "INCORRECT")
                else:
                    dd += 1; du += int(v == "INCORRECT")
        suf = "" if dilim == "tum" else f"_{dilim}"
        m[f"critic_yanlis_alarm{suf}"], m[f"critic_yanlis_alarm{suf}_pay"], m[f"critic_yanlis_alarm{suf}_payda"] = \
            T.oran(ya, yd), ya, yd
        m[f"critic_duyarlilik{suf}"], m[f"critic_duyarlilik{suf}_pay"], m[f"critic_duyarlilik{suf}_payda"] = \
            T.oran(du, dd), du, dd
    for vv in ("CORRECT", "INCORRECT", None):
        m[f"verdict_{str(vv).lower()}_n"] = sum(v == vv for c in cr for v in c["verdict"])
    # Critic-uyumu: P(pred1 ≠ pred0 | VERDICT j+1 = INCORRECT / CORRECT); yanlış-alarm kaynaklı C→W
    deg = {"INCORRECT": [0, 0], "CORRECT": [0, 0]}
    cw_ya = 0
    for s in satirlar:
        for a0, a1, v in zip(s["turlar"][0]["ajanlar"], s["turlar"][1]["ajanlar"], s["critic"]["verdict"]):
            if v in deg:
                deg[v][1] += 1
                deg[v][0] += int(DC._r6(a1["pred"]) != DC._r6(a0["pred"]))
            cw_ya += int(v == "INCORRECT" and a0["dogru"] and not a1["dogru"])
    m["critic_uyum_incorrect"], m["critic_uyum_incorrect_payda"] = T.oran(*deg["INCORRECT"]), deg["INCORRECT"][1]
    m["critic_uyum_correct"], m["critic_uyum_correct_payda"] = T.oran(*deg["CORRECT"]), deg["CORRECT"][1]
    m["cw_yanlis_alarm_n"] = cw_ya
    # maskeleme sayaçları M1–M3 (M3 yalnız analizde: altın hiçbir prompt'a girmez)
    m["M1"] = T.oran(sum(c["n_maske"] > 0 for c in cr), n)
    m["M1_n"] = sum(c["n_maske"] > 0 for c in cr)
    m["M2"] = sum(any(MK.esit(x, s["turlar"][1]["karar_cogunluk"]) for x in s["critic"]["maskelenen_sayilar"])
                  for s in satirlar if s["turlar"][1]["karar_cogunluk"] is not None)
    m["M3"] = sum(any(MK.esit(x, float(s["gold"])) for x in s["critic"]["maskelenen_sayilar"]) for s in satirlar)
    m["maske_ort_n"] = T.ort(c["n_maske"] for c in cr)
    m["maske_yedek_n"] = sum(bool(c["maske_yedek"]) for c in cr)
    m["maske_kacak_n"] = sum(bool(a["solver_mesaj_dayanaksiz"]) for s in satirlar for a in s["turlar"][1]["ajanlar"])
    # ham-metin sızıntı sayaçları K1–K3 (critic_kanal tanımları, ham content)
    ko = CKH.ozet(satirlar, sorular)
    m.update({k: v for k, v in ko.items() if k != "_olaylar"})
    m["K1"], m["K2"], m["K3"] = ko["K1_olay_n"], ko["K2_olay_n"], ko["K3_olay_n"]
    # tek-değişken / plasebo
    m["tur0_bayt_esit_degil_n"] = sum(T.jdump(s["turlar"][0]) != T.jdump(h01[s["id"]]["turlar"][0]) for s in satirlar)
    ayni = sum(a["content"] == b["content"] for s in satirlar
               for a, b in zip(s["turlar"][1]["ajanlar"], h01[s["id"]]["turlar"][1]["ajanlar"]))
    m["tur1_h01_ayni_icerik_orani"] = T.oran(ayni, 3 * n)
    blok_hata = 0
    for s in satirlar:
        ek = critic_bloklari(s["critic"]["content_maskeli"])
        for j, (a, b) in enumerate(zip(s["turlar"][1]["ajanlar"], h01[s["id"]]["turlar"][1]["ajanlar"])):
            blok_hata += int(a["du_mesaji"].count(ek[j]) != 1 or a["du_mesaji"].replace(ek[j], "", 1) != b["du_mesaji"]
                             or a["tur1_du_mesaji_critic_cikarilmis_sha1"] != b["prompt_sha1"])
    m["critic_blok_cikarilinca_h01_esit_degil_n"] = blok_hata
    # H01 aynı problemlerde (yan yana)
    hm = DC.ozet_metrikler([h01[s["id"]] for s in satirlar], 2)
    for x in ("cw_ajan_t0_t1_bolunmus_n", "wc_ajan_t0_t1_bolunmus_n", "cw_ajan_t0_t1_oybirligi_n", "cw_karar_t0_t1",
              "wc_karar_t0_t1", "uyum_orani_t1", "azinlik_uyum_orani_t1", "val_accuracy"):
        m[f"h01_{x}"] = hm.get(x)
    m["h04_critic_yanlis_alarm"] = m["critic_yanlis_alarm"]
    m["yeni_cagri_kart"] = 4
    return m


class KartH04(T.Kart):
    ad, varyant, kart, onek = "h04", "h04-critic-okuma", "hipotezler/H04.md", "h04"
    yeni_cagri, kart_cagri = 4, 7
    betikler = ("varyantlar/h04-critic-okuma/varyant_kos.py", "varyantlar/h04-critic-okuma/maske.py",
                "varyantlar/h04-critic-okuma/critic_kanal_h04.py")
    sablonlar = ("cot", "du_tartisma", "critic_okuma_v2", "critic_blok_du")

    def problem(self, k, h01s, a, cagir, eszamanli, sizinti):
        out = problem_h04(k, h01s, a.seed, cagir, eszamanli, sizinti)
        out["tur0_kaynak_run"] = Path(a.h01_rel).name
        return out

    def denetle(self, soru, sat, h01s):
        return denetle_h04(soru, sat, h01s)

    def metrikler(self, satirlar, h01, sorular):
        return metrikler_h04(satirlar, h01, sorular)

    def ekstra_cfg(self, a):
        return {"degisen_tek_sey": "tur-0 → tur-1 arası tek Critic (critic-okuma-v2); maskeli metin CRITIC_BLOK_DU ile "
                                   "Du mesajına (son ajan bloğundan sonra, DU_SONEK'ten önce)",
                "tur0": "H01 kaydından AYNEN", "R": 1, "ana_karar": "karar_cogunluk^1", "maske": MK.MASKE_SURUM,
                "critic_seed": T.seed_rol(a.seed, 1, 1, 0)}


if __name__ == "__main__":
    sys.exit(T.kos_ana(KartH04()))
