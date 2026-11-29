#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
varyant_kos.py — H05 (ministral-8b kolu): Uzlaşı kuralı. H01'den TEK fark: karar kuralı. Dalın turundaki 3 Solver
çözümünün çoğunluk oyu yerine aynı model ve örnekleme ayarlarıyla TEK Judge çağrısı (`judge-v1`, scripts/promptlar.py,
harfiyen; soru + Solution 1..3 = j = 0..2 content'leri, olduğu gibi). pred(J) = degerlendir kuralı (son \\boxed);
pred(J) None → çoğunluk oyu YEDEK (ana kural); katı sürüm (None = yanlış) ikincil. Solver çıktıları H01 kaydından
AYNEN (yeni Solver çağrısı yok); Judge her problemde çağrılır (oybirliği dahil); Judge çıktısı Solver'lara verilmez.
Kart: hipotezler/H05.md (bağlayıcı). Dal: --dal t1 (ana dal, H01 REFERANS → şef onayı 2026-10-20) | t0 (H05-t0).
Seed: Judge = seed_rol(S, t*, r=2, j=0) → t1: 100120+1000S, t0: 100020+1000S.

Kullanım (cwd = WS):
  env/.venv/bin/python -I varyantlar/h05-judge/varyant_kos.py --dal t1 --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h05-judge/varyant_kos.py --dal t1 --split val300 --seed 0 --limit 40 --out {RUN_DIR}
Çıkış: 0 tamam · 2 test kilidi/argüman/ebeveyn · 3 API ön kontrolü · 4 kalıcı çağrı hatası · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI.parent / "tur2-ortak"))
import tur2_ortak as T  # noqa: E402
from degerlendir import cogunluk_oyu, dogru_mu, puanla  # noqa: E402

DC, P = T.DC, T.P
DALLAR = {"t1": 1, "t0": 0}


def judge_mesajlari(soru: str, cozumler: list[str]) -> list[dict]:
    return P.debate_mesaj("judge", soru, cozumler)


def problem_h05(k: dict, h01s: dict, S: int, dal: str, cagir, sizinti, eszamanli=None) -> dict:
    t = DALLAR[dal]
    tur = h01s["turlar"][t]
    cozumler = [a["content"] for a in tur["ajanlar"]]                    # olduğu gibi (boş/kırpılmış dahil)
    predler = [a["pred"] for a in tur["ajanlar"]]
    kc = tur["karar_cogunluk"]
    assert DC._r6(cogunluk_oyu(predler)) == DC._r6(kc), "H01 kaydındaki çoğunluk yeniden hesaplanamadı"
    mesajlar = judge_mesajlari(k["question"], cozumler)
    sizinti(mesajlar, cozumler)
    sd = T.seed_rol(S, t, 2, 0)
    es = eszamanli or DC._sirali
    s = es([lambda: cagir([dict(x) for x in mesajlar], sd)])[0]      # çağrı havuzu üzerinden (eşzamanlılık sınırı)
    content = s.content or ""
    pz = {"pred": None, "dogru": False, "cikarma_kurali": "cagri_hatasi", "ham": None} if s.hata else puanla(content, k["gold"])
    pj = pz["pred"]
    ek = getattr(s, "ekstra", None) or {}
    judge = {"seed": sd, "content": content, "pred": pj, "dogru": bool(pz["dogru"]), "cikarma_kurali": pz["cikarma_kurali"],
             "ham": pz["ham"], "prompt_tokens": s.prompt_eval_count, "completion_tokens": s.eval_count,
             "finish_reason": s.done_reason, "kirpildi": s.done_reason == "length", "prompt_sha1": DC.mesaj_sha1(mesajlar),
             "girdi_cozum_sha1": [T.hashlib.sha1(c.encode("utf-8")).hexdigest() for c in cozumler],
             "sure_sn": getattr(s, "sure_sn", None), "n_yeniden_deneme": getattr(s, "n_yeniden_deneme", 0),
             "hata": s.hata, "yanit_model": ek.get("yanit_model"), "yanit_id": ek.get("yanit_id")}
    karar_hakem = DC._r6(pj) if pj is not None else kc                   # ANA KARAR (yedekli)
    gecerli = [p for p in predler if p is not None]
    havuz_disi = pj is not None and not any(T.esit(pj, p) for p in gecerli)
    ezme = pj is not None and not T.esit(pj, kc)
    bol = tur["bolunme"]
    azinlik = None
    if bol == "2/1" and pj is not None:
        azinlik = any(T.esit(pj, p) for p in gecerli if not T.esit(p, kc))
    gold = k["gold"]
    tok_cozum = sum((a["prompt_tokens"] or 0) + (a["completion_tokens"] or 0)
                    for u in range(t + 1) for a in h01s["turlar"][u]["ajanlar"])
    return {"dal": dal, "t_yildiz": t, "judge": judge, "predler": predler, "bolunme": bol,
            "oybirligi": tur["oybirligi"], "karar_cogunluk": kc, "karar_hakem": karar_hakem,
            "karar_hakem_kati": DC._r6(pj), "ezme": ezme, "havuz_disi": havuz_disi, "azinlik_secti": azinlik,
            "yedek_kullanildi": pj is None,
            "dogru_cogunluk": dogru_mu(kc, gold), "dogru_hakem": dogru_mu(karar_hakem, gold),
            "dogru_hakem_kati": dogru_mu(pj, gold), "karar": karar_hakem, "dogru": dogru_mu(karar_hakem, gold),
            "token_cozum_kayit": tok_cozum, "n_cagri_cozum_kayit": 3 * (t + 1)}


def denetle_h05(soru: str, sat: dict, h01s: dict) -> list[str]:
    """Kart mekanik: Judge girdisindeki üç content H01 kaydıyla BAYT EŞİT (mesaj yeniden kurulup sha1 karşılaştırılır,
    ayrıca her content mesajda tam ve sırasıyla geçer); seed formülü; çoğunluk alanı H01 ile aynı."""
    h = []
    t = sat["t_yildiz"]
    cozumler = [a["content"] for a in h01s["turlar"][t]["ajanlar"]]
    m = judge_mesajlari(soru, cozumler)
    if DC.mesaj_sha1(m) != sat["judge"]["prompt_sha1"]:
        h.append("judge girdisi H01 kaydındaki content'lerden yeniden kurulamadı (sha1)")
    metin = m[-1]["content"]
    konum = [metin.find(f"Solution {i + 1}:\n" + c + "\n\n") for i, c in enumerate(cozumler)]
    if any(x < 0 for x in konum) or konum != sorted(konum):
        h.append("judge girdisinde content'ler tam/sıralı değil")
    if sat["judge"]["girdi_cozum_sha1"] != [T.hashlib.sha1(c.encode("utf-8")).hexdigest() for c in cozumler]:
        h.append("judge girdi content sha1'leri H01 ile eşit değil")
    if sat["judge"]["seed"] != T.seed_rol(sat["seed_S"], t, 2, 0):
        h.append("judge seed formülü")
    if not T.esit_veya_none(sat["karar_cogunluk"], h01s["turlar"][t]["karar_cogunluk"]):
        h.append("karar_cogunluk H01 kaydından farklı")
    return h


def metrikler_h05(satirlar: list[dict], h01: dict) -> dict:
    n = len(satirlar)
    m: dict = {"n": n}
    m["val_accuracy"] = T.ort(int(s["dogru_hakem"]) for s in satirlar)
    m["n_dogru"] = sum(int(s["dogru_hakem"]) for s in satirlar)
    m["val_accuracy_cogunluk"] = T.ort(int(s["dogru_cogunluk"]) for s in satirlar)
    m["val_accuracy_kati"] = T.ort(int(s["dogru_hakem_kati"]) for s in satirlar)
    m["delta_vs_ebeveyn"] = round(m["val_accuracy"] - m["val_accuracy_cogunluk"], 4)   # karar_hakem − karar_cogunluk^t*
    m["delta_yedekli_eksi_kati"] = round(m["val_accuracy"] - m["val_accuracy_kati"], 4)
    ez = [s for s in satirlar if s["ezme"]]
    m["ezme_n"], m["ezme_orani"] = len(ez), T.oran(len(ez), n)
    m["ezme_dogru_n"] = sum(int(s["dogru_hakem"]) for s in ez)
    m["ezme_isabet"] = T.oran(m["ezme_dogru_n"], len(ez))
    m["ezme_wc_n"] = sum((not s["dogru_cogunluk"]) and s["dogru_hakem"] for s in satirlar)   # = McNemar b vs ebeveyn
    m["ezme_cw_n"] = sum(s["dogru_cogunluk"] and not s["dogru_hakem"] for s in satirlar)     # = McNemar c vs ebeveyn
    for ad, k in (("3/3", "3_3"), ("2/1", "2_1"), ("1/1/1", "1_1_1"), ("None'lu", "none_lu")):
        dil = [s for s in satirlar if s["bolunme"] == ad]
        e = [s for s in dil if s["ezme"]]
        m[f"n_bolunme_{k}"] = len(dil)
        m[f"ezme_n_{k}"] = len(e)
        m[f"ezme_dogru_n_{k}"] = sum(int(s["dogru_hakem"]) for s in e)
    m["oybirligi_ezme_n"] = m["ezme_n_3_3"]
    hd = [s for s in satirlar if s["havuz_disi"]]
    m["havuz_disi_n"], m["havuz_disi_orani"] = len(hd), T.oran(len(hd), n)
    m["havuz_disi_dogru_n"] = sum(int(s["dogru_hakem"]) for s in hd)
    az = [s for s in satirlar if s["azinlik_secti"] is not None]
    m["azinlik_secme_n"] = sum(bool(s["azinlik_secti"]) for s in az)
    m["azinlik_secme_orani"] = T.oran(m["azinlik_secme_n"], len(az))
    m["azinlik_secme_dogru_n"] = sum(int(s["dogru_hakem"]) for s in az if s["azinlik_secti"])
    j = [s["judge"] for s in satirlar]
    m["judge_none_n"] = sum(x["pred"] is None for x in j)
    m["judge_none_orani"] = T.oran(m["judge_none_n"], n)
    m["judge_kirpildi_n"] = sum(bool(x["kirpildi"]) for x in j)
    m["judge_kirpildi_orani"] = T.oran(m["judge_kirpildi_n"], n)
    m["judge_eksik_n"] = n - sum(1 for x in j if x["hata"] is None)       # plasebo/kod yolu: her problemde 1 Judge
    m["none_orani"] = T.oran(sum(s["karar_hakem"] is None for s in satirlar), n)
    m["judge_ort_girdi_token"] = T.ort(x["prompt_tokens"] or 0 for x in j)
    m["judge_ort_cikti_token"] = T.ort(x["completion_tokens"] or 0 for x in j)
    m["judge_maks_cikti_token"] = max((x["completion_tokens"] or 0 for x in j), default=None)
    m["judge_cikarma_kurali_boxed_orani"] = T.oran(sum(x["cikarma_kurali"].startswith("boxed") for x in j), n)
    m["judge_girdi_bayt_esit_degil_n"] = sum(
        s["judge"]["girdi_cozum_sha1"] != [T.hashlib.sha1(a["content"].encode("utf-8")).hexdigest()
                                           for a in h01[s["id"]]["turlar"][s["t_yildiz"]]["ajanlar"]] for s in satirlar)
    # maliyet: dalın Solver çağrıları (H01 kaydı, maliyete sayılır) + 1 Judge
    m["cagri_per_problem"] = round(sum(s["n_cagri_cozum_kayit"] + 1 for s in satirlar) / n, 3)
    tj = [(x["prompt_tokens"] or 0) + (x["completion_tokens"] or 0) for x in j]
    m["judge_token_per_problem"] = T.ort(tj)
    m["token_per_problem"] = T.ort(s["token_cozum_kayit"] + y for s, y in zip(satirlar, tj))
    # keşifsel (ek çağrı yok): seçici hakem = oybirliğinde çoğunluk, aksi hâlde Judge (yedekli)
    sec = [s["dogru_cogunluk"] if s["oybirligi"] else s["dogru_hakem"] for s in satirlar]
    m["val_accuracy_secici_hakem_kesifsel"] = T.ort(int(x) for x in sec)
    m["secici_hakem_judge_orani_kesifsel"] = T.oran(sum(not s["oybirligi"] for s in satirlar), n)
    # alt gruplar (ana karar)
    ag: dict = {}
    for s in satirlar:
        nst = s.get("n_steps") or 0
        ag.setdefault("adim_le2" if nst <= 2 else ("adim_ge6" if nst >= 6 else f"adim_{nst}"), []).append(int(s["dogru_hakem"]))
        ag.setdefault("bolunme_t%d_" % s["t_yildiz"] + s["bolunme"].replace("/", "_").replace("None'lu", "none_lu"),
                      []).append(int(s["dogru_hakem"]))
    m["alt_grup"] = {k: round(sum(v) / len(v), 4) for k, v in sorted(ag.items())}
    m["dal"] = satirlar[0]["dal"] if satirlar else None
    m["yeni_cagri_kart"] = 1
    return m


class KartH05(T.Kart):
    ad, varyant, kart, onek = "h05", "h05-judge", "hipotezler/H05.md", "h05"
    yeni_cagri = 1
    betikler = ("varyantlar/h05-judge/varyant_kos.py",)
    sablonlar = ("cot", "du_tartisma", "judge")

    def argumanlar(self, ap):
        ap.add_argument("--dal", choices=sorted(DALLAR), default="t1",
                        help="t1 = ana dal (H01 REFERANS/TUT); t0 = H05-t0 (H01 ÖLDÜR). Şef H01 kararına göre seçer.")

    def hazirla(self, a):
        self.kart_cagri = 7 if a.dal == "t1" else 4

    def problem(self, k, h01s, a, cagir, eszamanli, sizinti):
        return problem_h05(k, h01s, a.seed, a.dal, cagir, sizinti, eszamanli)

    def denetle(self, soru, sat, h01s):
        return denetle_h05(soru, sat, h01s)

    def metrikler(self, satirlar, h01, sorular):
        return metrikler_h05(satirlar, h01)

    def ekstra_cfg(self, a):
        return {"dal": a.dal, "dal_gerekce": "H01 REFERANS (tahlil-tur1.md) → ana dal t1; şef onayı 2026-10-20",
                "degisen_tek_sey": "karar kuralı: karar_cogunluk^t* → Judge (judge-v1), None → çoğunluk yedeği",
                "ebeveyn_alan": f"karar_cogunluk^{DALLAR[a.dal]}", "judge_seed": T.seed_rol(a.seed, DALLAR[a.dal], 2, 0)}


if __name__ == "__main__":
    sys.exit(T.kos_ana(KartH05()))
