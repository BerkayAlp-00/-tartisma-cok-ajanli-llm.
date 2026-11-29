# h08-tam-mimari — H08: Solver × 3 (Du, R=1) + okuma-Critic + Judge (konu kartının 3'lü mimarisi), EK BİRLEŞİM KOLU

**Ebeveynden farkı (tek cümle):** H04 kaydı (tur-0 H01'den, Critic + tur-1 H04'ten, kayıttan aynen) üzerinde tur-1'in çoğunluk oyu (`karar_cogunluk^1`) yerine H05'in Judge kararı (`judge-v1`, seed 100120+1000S, None → çoğunluk yedeği) kullanılır; H01'e göre iki değişiklik (Critic + Judge), diff-ebeveyn H04'e göre tek değişiklik (karar kuralı) (`hipotezler/H08-tam-mimari.md`; M2 sapması kartta beyanlı).

| Dosya | Görev |
|---|---|
| `varyant_kos.py` | `tur2_ortak.kos_ana` + H05 `problem_h05/denetle_h05/metrikler_h05` + H04 `denetle_h04/metrikler_h04` **import**, değiştirmez. Kaynak H04 kaydı: `--kaynak-run` (koşum ya da birleşik dizin) veya `--kaynak-varyant` (birleşik varsa o; yoksa istenen id'lerin hepsini kapsayan TEK koşum dizini). Kaynak dizini + predictions sha256'sı ve gerçek H01 kaydı + sha256'sı `debate_config.json`'a. Kayıt: H04 alanları (turlar, critic; bayt eşit kopya) + H05 alanları + `h01_dogru/h04_dogru`. |
| `h04_test_kos.py` | Test dalı adım 1 (`h04-test`, E2a): `KartH04` aynen, yalnız yükleyici birleşik-farkında (H01 test birleşik kaydında `.done`/`debate_config.json` yok → `tur2_ortak.h01_kaydi` okuyamaz) ve metrics'e mekanik takma adlar. `debate_config.betik` = H04 kart betiği; `giris_betigi` = bu dosya. |
| `kayit_kaynak.py` | Birleşik-farkında kayıt yükleyici (manifest kol/seed/split/sha256/rc denetimi), `kaynak_coz`. |
| `test_h08.py` | 12 test (sahte LLM + gerçek val H04/H05 kayıtlarında regresyon ve H08 yeniden oynatma; API yok). |

- Bu süreçte iki ad bağı değişir (dosyalar değişmez): `T.h01_kaydi` → birleşik-farkında; `T.kiyas_metrikleri` → sarmal (kaynak H04'e karşı `*_vs_h04`, gerçek H01'e karşı `*_vs_h01`).
- Maliyet: `cagri_per_problem` = 8 (3 tur-0 + 1 Critic + 3 tur-1 kayıttan + 1 Judge); token = H04 t ≤ 1 (Critic dahil) + Judge. Yeni çağrı: val 1/problem; test 1 (bu betik) + 4 (`h04-test`) = 5 → `cagri_per_problem_yeni`.
- Kayıt denetimi (`n_kayit_denetim_hata`): H05 denetimi (Judge girdisi = H04 tur-1 content'leri, seed, çoğunluk) + turlar/critic bayt eşit kopya + kaynak H04 zincirinin H04 denetimi (tur-0 = H01, CRITIC_BLOK çıkarılınca H01 Du mesajı, maske kaçağı yok) + yedek = H04 `karar_cogunluk^1`.
- Mekanik takma adlar: `none_orani_karar_h08`, `none_orani_judge`, `kirpildi_orani_judge`, `kirpildi_orani_critic`, `none_orani_critic_verdict`, `kirpildi_orani_t1`.
- **Kart sapması (uygulama ayrıntısı, beyan):** kart test dalında `h04-critic-okuma/varyant_kos.py --h01-run <birleşik>` (K5 T4 biçimi) diyor; birleşik dizin `.done` taşımadığından bu komut mevcut kodla koşamaz → `h04_test_kos.py` sarmalı (H04 davranışı aynı). Kart test aşama 2'de kaynak olarak "h04-test birleşik" diyor; [0:40] aşamasında birleşik yoktur → `--kaynak-varyant h04-test` aynı seed'in kapsayan parçasını kullanır (birleşik = parçaların birleşimi; içerik aynı).

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h08-tam-mimari/test_h08.py               # rc=0 ⇔ 12/12
env/.venv/bin/python -I varyantlar/h08-tam-mimari/varyant_kos.py --split smoke20 --seed 0 \
    --kaynak-run runs/20261020-200151_h04-duman_s0 --out {RUN_DIR}                          # duman (20 Judge çağrısı)
# val: kuyruk ek-val (--kaynak-run runs/*_h04_s{S}); test: kuyruk ek-test (h04_test_kos → h08 --kaynak-varyant h04-test)
# test parçaları: scripts/ek_birlestir.py --kol h04 / --kol h08
```
