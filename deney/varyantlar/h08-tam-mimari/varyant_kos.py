#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
varyant_kos.py — H08 (EK KOL b): konu kartının 3'lü mimarisi = Solver × 3 (Du, R=1) + okuma-Critic (tur-0 → tur-1) + Judge
(tur-1 sonrası, çoğunluk yerine). Kart: hipotezler/H08-tam-mimari.md (bağlayıcı); ortak protokol notlar/on-kayit-ek.md v1.0.

Akış (kart §1; bileşenler BİREBİR, yeni şablon yok):
  tur-0, Critic, tur-1 ve karar_cogunluk^1  ← H04 KAYDINDAN AYNEN (val: runs/*_h04_s{S}; test: bu kartın `h04-test` kaydı)
  Judge                                     ← H05 çekirdeği AYNEN (varyantlar/h05-judge/varyant_kos.py:problem_h05, dal t1;
                                              judge-v1; seed 100120 + 1000S; None → karar_cogunluk^1 yedeği)
Diff-ebeveyn (H04 kaydı) ile tek fark: karar kuralı (karar_cogunluk^1 → karar_hakem^1). Yeni çağrı: 1/problem (Judge).
Maliyet (eşleşme için): 3 tur-0 + 1 Critic + 3 tur-1 + 1 Judge = 8 çağrı/problem (tur-0/Critic/tur-1 kayıttan, maliyete
sayılır); token = kaynak H04 kaydının t ≤ 1 token'ı (Critic dahil) + Judge token'ı.

Kod: tur2_ortak.kos_ana (koşucu iskeleti), H05 problem_h05/denetle_h05/metrikler_h05, H04 denetle_h04/metrikler_h04
IMPORT edilir, DEĞİŞTİRİLMEZ. Bu süreçte iki ad bağı değişir (dosyalar değişmez):
  * T.h01_kaydi → kayit_kaynak.h01_kaydi_birlesik_farkinda (kaynak H04 kaydı birleşik test dizini olabilir);
  * T.kiyas_metrikleri → sarmal: kos_ana'nın "ebeveyn" karşılaştırması (burada kaynak = H04) `*_vs_h04` adlarıyla, GERÇEK
    H01 kaydına karşı karşılaştırma `*_vs_h01` adlarıyla yazılır (H01 kaydı = kaynak H04 config'inin ebeveyn_h01_run'ı;
    sha256'sı H04 config'indeki ebeveyn_h01_predictions_sha256 ile doğrulanır).

Kaynak seçimi: --kaynak-run REL (koşum ya da birleşik dizin) | --kaynak-varyant V (kayit_kaynak.kaynak_coz: <V>_s<S>_birlesik
varsa o, yoksa istenen bütün id'leri kapsayan TEK koşum dizini; belirsizlikte rc=2). Kullanılan kaynak dizini ve
predictions sha256'sı debate_config.json'a (kaynak_h04) yazılır; --h01-run bu kartta KULLANILMAZ.

Kullanım (cwd = WS):
  env/.venv/bin/python -I varyantlar/h08-tam-mimari/varyant_kos.py --split smoke20 --seed 0 \\
      --kaynak-run runs/20261020-200151_h04-duman_s0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h08-tam-mimari/varyant_kos.py --split val300 --seed 0 --limit 40 \\
      --kaynak-run runs/20261020-202502_h04_s0 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h08-tam-mimari/varyant_kos.py --split test1319 --seed 0 \\
      --limit 40 --kaynak-varyant h04-test --test-kilidi-ac --out {RUN_DIR}
Çıkış: 0 tamam · 2 test kilidi/argüman/kaynak · 3 API ön kontrolü · 4 kalıcı çağrı hatası · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "varyantlar" / "tur2-ortak"))
sys.path.insert(0, str(WS / "varyantlar" / "h04-critic-okuma"))
sys.path.insert(0, str(BURASI))
import tur2_ortak as T  # noqa: E402
import kayit_kaynak as KK  # noqa: E402
from degerlendir import dogru_mu  # noqa: E402


def _modul(ad, yol):
    sp = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)  # noqa: E702
    return m


V5 = _modul("h05_varyant_kos", WS / "varyantlar/h05-judge/varyant_kos.py")
V4 = _modul("h04_varyant_kos", WS / "varyantlar/h04-critic-okuma/varyant_kos.py")
DC, P = T.DC, T.P
H08_SURUM = "h08-tam-mimari-v1"
H04_BETIK = "varyantlar/h04-critic-okuma/varyant_kos.py"
# kaynak H04 kaydından metrics.json'a KOPYALANAN Critic/maske/tek-değişken sayaçları (yeniden hesap, metrikler_h04 ile)
H04_ANAHTAR_ONEK = ("critic_", "verdict_", "maske_", "K1", "K2", "K3")
H04_ANAHTAR = ("cw_yanlis_alarm_n", "M1", "M1_n", "M2", "M3", "tur0_bayt_esit_degil_n", "critic_blok_cikarilinca_h01_esit_degil_n",
               "tur1_h01_ayni_icerik_orani", "kirpildi_orani_t1", "kirpildi_orani_t0", "cw_karar_t0_t1", "wc_karar_t0_t1",
               "uyum_orani_t1", "cw_ajan_t0_t1_bolunmus_n", "cw_ajan_t0_t1_bolunmus_payda", "wc_ajan_t0_t1_bolunmus_n",
               "wc_ajan_t0_t1_bolunmus_payda", "cw_ajan_t0_t1_oybirligi_n", "cw_ajan_t0_t1_oybirligi_payda")


def secili_ids(split: str, offset: int, limit, ids) -> list[str]:
    """kos_ana'nın problem seçimiyle AYNI kural (ids → offset → limit)."""
    kayitlar = [json.loads(s) for s in T.SPLITLER[split].read_text(encoding="utf-8").splitlines() if s.strip()]
    if ids:
        by = {k["id"]: k for k in kayitlar}
        kayitlar = [by[i.strip()] for i in ids.split(",") if i.strip() in by]
    kayitlar = kayitlar[offset:]
    if limit:
        kayitlar = kayitlar[:limit]
    return [k["id"] for k in kayitlar]


def problem_h08(k: dict, h04s: dict, h01s: dict, S: int, cagir, sizinti, eszamanli=None) -> dict:
    """Judge (H05 çekirdeği, dal t1) H04 kaydının tur-1'i üzerinde; H04 alanları kayıttan AYNEN kopyalanır."""
    out5 = V5.problem_h05(k, h04s, S, "t1", cagir, sizinti, eszamanli)
    cr = h04s["critic"]
    out5["n_cagri_cozum_kayit"] += 1                                   # Critic çağrısı (kayıttan; maliyete sayılır)
    out5["token_cozum_kayit"] += (cr.get("prompt_tokens") or 0) + (cr.get("completion_tokens") or 0)
    gold = k["gold"]
    return {"turlar": copy.deepcopy(h04s["turlar"]), "critic": copy.deepcopy(cr), "R": 1,
            "tur0_kaynak_run": h04s.get("tur0_kaynak_run"),
            "karar_cogunluk_t0": h04s["karar_cogunluk_t0"], "dogru_t0": h04s["dogru_t0"],
            "karar_cogunluk_t1": h04s["karar_cogunluk_t1"], "dogru_t1": h04s["dogru_t1"],
            **out5,
            "h04_karar": h04s["karar"], "h04_dogru": bool(dogru_mu(h04s["karar"], gold)),
            "h01_karar": h01s["karar_cogunluk_t1"], "h01_dogru": bool(dogru_mu(h01s["karar_cogunluk_t1"], gold)),
            "h01_karar_t0": h01s["karar_cogunluk_t0"]}


def denetle_h08(soru: str, sat: dict, h04s: dict, h01s: dict) -> list[str]:
    """Kart mekanik kuralları: (a) H05 denetimi (Judge girdisi = H04 tur-1 content'leri bayt eşit, seed, çoğunluk);
    (b) H04 alanları kayıttan bayt eşit kopya; (c) kaynak H04 zinciri H01'e karşı H04 denetiminden temiz geçer (tur-0 =
    H01, CRITIC_BLOK çıkarılınca tur-1 = H01 Du mesajı, maske kaçağı yok); (d) Judge None iken yedek = H04 karar_cogunluk^1;
    (e) Solver mesajında maskelenmemiş dayanaksız sayı yok (kart mekanik kuralı)."""
    h = V5.denetle_h05(soru, sat, h04s)
    if T.jdump(sat["turlar"]) != T.jdump(h04s["turlar"]):
        h.append("turlar kopyası kaynak H04 kaydıyla bayt eşit değil")
    if T.jdump(sat["critic"]) != T.jdump(h04s["critic"]):
        h.append("critic kopyası kaynak H04 kaydıyla bayt eşit değil")
    h += [f"H04 zinciri: {x}" for x in V4.denetle_h04(soru, h04s, h01s)]
    if sat["judge"]["pred"] is None and not T.esit_veya_none(sat["karar_hakem"], h04s["karar_cogunluk_t1"]):
        h.append("Judge None iken yedek karar H04 karar_cogunluk^1'e eşit değil")
    if not T.esit_veya_none(sat["karar"], sat["karar_hakem"]):
        h.append("ana karar karar_hakem değil")
    h += [f"t1 j{a['j']}: Solver mesajında maskelenmemiş dayanaksız sayı {a['solver_mesaj_dayanaksiz']}"
          for a in h04s["turlar"][1]["ajanlar"] if a.get("solver_mesaj_dayanaksiz")]
    return h


def metrikler_h08(satirlar: list[dict], h04: dict, h01: dict, sorular: dict, yeni_cagri: int) -> dict:
    m = V5.metrikler_h05(satirlar, h04)                     # val_accuracy = karar_hakem; ebeveyn = H04 karar_cogunluk^1
    n = len(satirlar)
    m["val_accuracy_h04_cogunluk"] = m["val_accuracy_cogunluk"]
    m["delta_vs_h04"] = m["delta_vs_ebeveyn"]
    m["val_accuracy_h01"] = T.ort(int(s["h01_dogru"]) for s in satirlar)
    # zincir L1 (SC-3 = karar^0) → L2 (H01^1) → L2c (H04^1) → L2cj (H08)
    m["val_accuracy_L1_tur0"] = T.ort(int(dogru_mu(s["karar_cogunluk_t0"], s["gold"])) for s in satirlar)
    m["val_critic_payi_L2c_eksi_L2"] = round(m["val_accuracy_h04_cogunluk"] - m["val_accuracy_h01"], 4)
    m["val_judge_payi_L2cj_eksi_L2c"] = m["delta_vs_h04"]
    m["judge_geri_aldi_critic_cw_n"] = sum(s["h01_dogru"] and not s["h04_dogru"] and s["dogru"] for s in satirlar)
    m["judge_bozdu_h04_dogru_n"] = sum(s["h04_dogru"] and not s["dogru"] for s in satirlar)
    m["yedek_h04_esit_degil_n"] = sum(s["judge"]["pred"] is None and not T.esit_veya_none(s["karar_hakem"], s["karar_cogunluk_t1"])
                                      for s in satirlar)
    # kaynak H04 Critic/maske sayaçları (kayıttan YENİDEN hesap; H04 metrikler fonksiyonu aynen)
    with KK.h01_R_kisitli(DC):                  # H01 test kaydı R=1 (metrikler_h04 yan-yana satırları R=2 varsayar)
        m4 = V4.metrikler_h04([h04[s["id"]] for s in satirlar], h01, sorular)
    for k_, v in m4.items():
        if k_.startswith(H04_ANAHTAR_ONEK) or k_ in H04_ANAHTAR:
            m[k_] = v
    m["h04_kaynak_val_accuracy"] = m4.get("val_accuracy")
    m["h04_kaynak_token_per_problem"] = m4.get("token_per_problem")
    # MEKANİK takma adlar (k5_test_sarmal mekanik desenine uyar; test kipinde kapı bunları okur)
    m["none_orani_karar_h08"] = T.oran(sum(s["karar"] is None for s in satirlar), n)
    m["none_orani_judge"] = m["judge_none_orani"]
    m["kirpildi_orani_judge"] = m["judge_kirpildi_orani"]
    m["kirpildi_orani_critic"] = m.get("critic_kirpildi_orani")
    m["none_orani_critic_verdict"] = m.get("critic_verdict_none_orani")
    m["cagri_per_problem_yeni"] = yeni_cagri
    m["yeni_cagri_kart"] = yeni_cagri
    return m


class KartH08(T.Kart):
    ad, varyant, kart, onek = "h08", "h08-tam-mimari", "hipotezler/H08-tam-mimari.md", "h08"
    yeni_cagri, kart_cagri = 1, 8
    betikler = ("varyantlar/h08-tam-mimari/varyant_kos.py", "varyantlar/h08-tam-mimari/kayit_kaynak.py",
                "varyantlar/h05-judge/varyant_kos.py", "varyantlar/h04-critic-okuma/varyant_kos.py",
                "varyantlar/h04-critic-okuma/maske.py", "varyantlar/h04-critic-okuma/critic_kanal_h04.py")
    sablonlar = ("cot", "du_tartisma", "critic_okuma_v2", "critic_blok_du", "judge")

    def __init__(self):
        self.h01_gercek: dict = {}
        self.kaynak_meta: dict = {}
        self.h01_meta: dict = {}
        self.yeni_cagri_toplam = 1

    def argumanlar(self, ap):
        g = ap.add_mutually_exclusive_group()
        g.add_argument("--kaynak-run", default=None, help="kaynak H04 kaydı (koşum ya da birleşik dizin; WS'ye göre)")
        g.add_argument("--kaynak-varyant", default=None, help="kaynak H04 varyant adı (ör. h04-test); kayit_kaynak.kaynak_coz")

    def hazirla(self, a):
        def red(msg):
            print(f"[h08] RED: {msg}", file=sys.stderr)
            raise SystemExit(2)
        if a.h01_run:
            red("--h01-run bu kartta kullanılmaz; kaynak H04 kaydı --kaynak-run/--kaynak-varyant ile verilir")
        if not (a.kaynak_run or a.kaynak_varyant):
            red("--kaynak-run ya da --kaynak-varyant zorunlu")
        try:
            rel = a.kaynak_run or KK.kaynak_coz(a.kaynak_varyant, a.split, a.seed, secili_ids(a.split, a.offset, a.limit, a.ids))
            meta = KK.kayit_meta(rel)
            if meta["betik"] != H04_BETIK:
                red(f"kaynak kayıt H04 değil (betik={meta['betik']})")
            if meta["split"] != a.split or meta["seed"] != a.seed:
                red(f"kaynak split/seed uyuşmuyor ({meta['split']}, S={meta['seed']})")
            h01_rel = meta["ebeveyn_h01_run"]
            if not h01_rel:
                red("kaynak H04 config'inde ebeveyn_h01_run yok")
            self.h01_gercek = KK.kayit_yukle(h01_rel, a.split, a.seed)
            self.h01_meta = KK.kayit_meta(h01_rel)
            if self.h01_meta["predictions_sha256"] != meta["ebeveyn_h01_predictions_sha256"]:
                red(f"H01 kaydı sha256'sı kaynak H04 config'indekiyle uyuşmuyor ({h01_rel})")
        except (ValueError, FileNotFoundError, KeyError, AssertionError) as e:
            red(str(e))
        self.kaynak_meta = meta
        test_dali = meta.get("giris_betigi") == "varyantlar/h08-tam-mimari/h04_test_kos.py"
        self.yeni_cagri_toplam = 5 if test_dali else 1
        a.h01_run = rel                     # kos_ana kaynak kaydı bu yoldan (birleşik-farkında yükleyiciyle) okur

    def problem(self, k, h04s, a, cagir, eszamanli, sizinti):
        return problem_h08(k, h04s, self.h01_gercek[k["id"]], a.seed, cagir, sizinti, eszamanli)

    def denetle(self, soru, sat, h04s):
        return denetle_h08(soru, sat, h04s, self.h01_gercek[sat["id"]])

    def metrikler(self, satirlar, h04, sorular):
        return metrikler_h08(satirlar, h04, self.h01_gercek, sorular, self.yeni_cagri_toplam)

    def ekstra_cfg(self, a):
        return {"degisen_tek_sey": "H04 kaydı üzerinde karar kuralı: karar_cogunluk^1 → Judge (judge-v1), None → çoğunluk yedeği",
                "birlesim": "H01 tur-0 (kayıt) + H04 Critic/tur-1 (kayıt ya da h04-test) + H05 Judge (yeni çağrı)",
                "surum": H08_SURUM, "yukleyici": KK.SURUM, "dal": "t1", "judge_seed": T.seed_rol(a.seed, 1, 2, 0),
                "kaynak_h04": {k_: v for k_, v in self.kaynak_meta.items()},
                "kaynak_h04_run": self.kaynak_meta.get("yol"),
                "kaynak_h04_predictions_sha256": self.kaynak_meta.get("predictions_sha256"),
                "gercek_h01_run": self.h01_meta.get("yol"),
                "gercek_h01_predictions_sha256": self.h01_meta.get("predictions_sha256"),
                "cagri_per_problem_kart": 8, "yeni_cagri_per_problem_bu_betik": 1,
                "yeni_cagri_per_problem_kol": self.yeni_cagri_toplam}


def kiyas_sarmali(kart: KartH08):
    """kos_ana'nın kiyas_metrikleri(satirlar, kaynak, onek) çağrısı: kaynak = H04 → *_vs_h04; ayrıca gerçek H01 → *_vs_h01."""
    orijinal = T.kiyas_metrikleri

    def kiyas(satirlar, kaynak, onek):
        m4 = orijinal(satirlar, kaynak, onek)
        out = {k_.replace("h01", "h04"): v for k_, v in m4.items()}
        m1 = orijinal(satirlar, kart.h01_gercek, onek)
        out.update({k_: v for k_, v in m1.items() if "h01" in k_})
        return out
    return kiyas


def main() -> int:
    kart = KartH08()
    T.h01_kaydi = KK.h01_kaydi_birlesik_farkinda       # yalnız bu süreçte; tur2_ortak.py dosyası değişmez
    T.kiyas_metrikleri = kiyas_sarmali(kart)
    return T.kos_ana(kart)


if __name__ == "__main__":
    sys.exit(main())
