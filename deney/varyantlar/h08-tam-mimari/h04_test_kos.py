#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
h04_test_kos.py — H08 test dalının 1. adımı (E2a, `h04-test`): H04 akışı (varyantlar/h04-critic-okuma/varyant_kos.py,
DEĞİŞTİRİLMEZ) H01 test kaydının tur-0'ı üzerinde. Kart: hipotezler/H08-tam-mimari.md "Test dalı (1)".

Bu dosya yalnız İNCE BİR SARMALDIR; H04 davranışı birebir aynıdır:
  * KartH04'ün problem/denetle/metrikler kancaları AYNEN kullanılır (alt sınıf yalnız betik listesine bu dosyayı ekler ve
    metrics.json'a MEKANİK takma adlar ekler: none_orani_karar_h04, kirpildi_orani_critic, none_orani_critic_verdict —
    aynı değerler, k5_test_sarmal.py'nin mekanik desenine uyan adlarla; test kipinde kapı bunları okur).
  * Tek fark yükleyicide: tur2_ortak.h01_kaydi birleşik dizin (k5_birlestir çıktısı; `.done`/debate_config.json yok) okuyamaz.
    Bu süreçte `T.h01_kaydi` adı kayit_kaynak.h01_kaydi_birlesik_farkinda'ya bağlanır (normal dizinde aynı denetimler).
    on-kayit-K5 §1 T4 komut biçimi (`--split test1319 --h01-run <H01 test birleşik s{S}>`) böylece koşabilir.
  * metrikler_h04, H01 yan-yana (`h01_*`) satırları için ozet_metrikler(h01, 2) çağırır; H01 test kaydı R=1 → çağrı
    süresince R kayıttaki tur sayısına kısıtlanır (kayit_kaynak.h01_R_kisitli; val'de birebir aynı).
  * debate_config.json: betik = varyantlar/h04-critic-okuma/varyant_kos.py (kart betiği), ek alan giris_betigi = bu dosya.

Kullanım (cwd = WS; test kipinde her zaman scripts/k5_test_sarmal.py içinden):
  env/.venv/bin/python -I varyantlar/h08-tam-mimari/h04_test_kos.py --split smoke20 --seed 0 \\
      --h01-run runs/20261020-205602_h01-test-duman_s0 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h08-tam-mimari/h04_test_kos.py --split test1319 --seed 0 \\
      --limit 40 --h01-run runs/20261021-034141_h01-test_s0_birlesik --test-kilidi-ac --out {RUN_DIR}
Çıkış kodları: H04 ile aynı (0 · 2 · 3 · 4 · 5).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "varyantlar" / "tur2-ortak"))
sys.path.insert(0, str(WS / "varyantlar" / "h04-critic-okuma"))
sys.path.insert(0, str(BURASI))
import tur2_ortak as T  # noqa: E402
import kayit_kaynak as KK  # noqa: E402

_sp = importlib.util.spec_from_file_location("h04_varyant_kos", WS / "varyantlar/h04-critic-okuma/varyant_kos.py")
V4 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(V4)  # noqa: E702

SARMAL_SURUM = "h04-test-kos-v1"


class KartH04Test(V4.KartH04):
    betikler = V4.KartH04.betikler + ("varyantlar/h08-tam-mimari/h04_test_kos.py", "varyantlar/h08-tam-mimari/kayit_kaynak.py")

    def metrikler(self, satirlar, h01, sorular):
        with KK.h01_R_kisitli(T.DC):          # H01 test kaydı R=1 (metrikler_h04 yan-yana satırları R=2 varsayar)
            m = super().metrikler(satirlar, h01, sorular)
        n = len(satirlar)
        m["none_orani_karar_h04"] = T.oran(sum(s["karar"] is None for s in satirlar), n)
        m["kirpildi_orani_critic"] = m.get("critic_kirpildi_orani")
        m["none_orani_critic_verdict"] = m.get("critic_verdict_none_orani")
        return m

    def denetle(self, soru, sat, h01s):
        """H04 denetimi AYNEN + H08 kartı mekanik kuralı "Solver mesajında maskelenmemiş dayanaksız sayı > 0" kayıt
        denetimine (n_kayit_denetim_hata, mekanik) yansıtılır (metrics'teki maske_kacak_n test kipinde kilitli dosyaya gider)."""
        h = super().denetle(soru, sat, h01s)
        h += [f"t1 j{a['j']}: Solver mesajında maskelenmemiş dayanaksız sayı {a['solver_mesaj_dayanaksiz']}"
              for a in sat["turlar"][1]["ajanlar"] if a.get("solver_mesaj_dayanaksiz")]
        return h

    def ekstra_cfg(self, a):
        return {**super().ekstra_cfg(a), "giris_betigi": "varyantlar/h08-tam-mimari/h04_test_kos.py",
                "giris_surum": SARMAL_SURUM, "kart_test_dali": "hipotezler/H08-tam-mimari.md (E2a h04-test)",
                "ebeveyn_kayit_turu": KK.kayit_meta(a.h01_rel)["tur"] if getattr(a, "h01_rel", None) else None,
                "yukleyici": KK.SURUM}


def main() -> int:
    T.h01_kaydi = KK.h01_kaydi_birlesik_farkinda       # yalnız bu süreçte; tur2_ortak.py dosyası değişmez
    return T.kos_ana(KartH04Test())


if __name__ == "__main__":
    sys.exit(main())
