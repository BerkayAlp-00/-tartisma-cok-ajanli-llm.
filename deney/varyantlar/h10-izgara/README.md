# h10-izgara — H10: tur × rol-prompt ızgarası (keşifsel; YALNIZ val300; test split'i reddedilir)

**Ebeveynden farkı (tek cümle):** kaynak kayda (aynı rolün R−1 hücresi) aynı rol tanımıyla bir tartışma turu (t = R) eklenir; t ≤ R−1 bayt düzeyinde aynen kopyalanır (`hipotezler/H10-izgara.md` §1).

| Dosya | Görev |
|---|---|
| `izgara_kos.py` | Tur ekleme çekirdeği `tur_ekle` (H01 Du mesajı idx = 2t−1; H06 `INATCILIK_DU` her turda; H04 Critic^R ← S^{R−1}, maske D = soru ∪ S^{R−1}, `CRITIC_BLOK_DU`), kayıt denetimi `denetle` (kart §1.4), metrikler `metrikler_h10`, bütçe projeksiyonu `butce_projeksiyonu` (kart §6; `--butce`), kaynak çözümü. Koşucu iskeleti `tur2_ortak.kos_ana` (import; değiştirilmedi). H01 `du_cekirdek.py`, H04 `varyant_kos.py`/`maske.py`/`critic_kanal_h04.py` import edilir, değiştirilmez. |
| `test_izgara.py` | 13 test: sahte LLM ile kopya eşitliği, rol bloğu çıkarılınca Du mesajına bayt eşitlik, idx = 2t−1, kendi cevabı hariç, rol bloğu tam bir kez ve doğru konumda, H04 Critic^t girdisi = S^{t−1}, maske D kümesi, seed formülü, test split reddi, denetim, metrikler, genelleme (= H01 t2 / H04 t1 / H06 t1 akışları). **Gerçek kayıt:** H01 t ≤ 1 + yeni t = 2 → val300 × 3 seed'in **2 700** Du mesajı, `prompt_sha1`, seed, pred birebir; H04/H06 t = 1 genellemesi 2 700'er çağrı birebir; kilitli dosyaların sha256'sı önceki koşum kayıtlarıyla aynı. |
| `kaynak_kilit.json` | Koşumdan ÖNCE: kaynak kayıtların `predictions.jsonl` sha256'ları, betik sha256'ları (bu dizin + `scripts/izgara_analiz.py` + kilitli paylaşılan betikler), yeniden üretim sonucu, Kapı 0 bütçe projeksiyonu. |
| `../../scripts/izgara_analiz.py` | Tek analiz (kart §3–§5). `--dogrula`: (i) mevcut 4 hücrenin sayıları (acc, geçişler, yanlış alarm, b/c, GA) yeniden üretilir; (ii) sahte hücre birim testi. Gerçek kip bir kez koşar → `sonuclar/izgara-*`. |

## Hücreler, varyant adları, kaynaklar
| hücre | varyant (duman / ön-uçuş / tam) | kaynak (R−1 kaydı) | yeni çağrı/problem | kart çağrı/problem |
|---|---|---|---|---|
| H01 R3 | `h10-h01-R3-duman` / `h10-h01-R3-onucus` / `h10-h01-R3` | H01 kaydı (t ≤ 2) `h01-duman_s0` / `h01_s{S}` | 3 | 12 |
| H04 R2 | `h10-h04-R2-duman` / `-onucus` / `h10-h04-R2` | H04 kaydı `h04-duman_s0` / `h04_s{S}` | 4 (Critic + 3) | 11 |
| H06 R2 | `h10-h06-R2-duman` / `-onucus` / `h10-h06-R2` | H06 kaydı `h06-duman_s0` / `h06_s{S}` | 3 | 9 |
| H04 R3 | `h10-h04-R3-duman` / `-onucus` / `h10-h04-R3` | aynı seed'in `h10-h04-R2[-duman|-onucus]` koşumu (aynı kuyruk, rc=0) | 4 | 15 |
| H06 R3 | `h10-h06-R3-duman` / `-onucus` / `h10-h06-R3` | aynı seed'in `h10-h06-R2[...]` koşumu | 3 | 12 |

Ön-uçuş = S0'ın `val300[0:40]`'ı (nihai kaydın parçası); tam S0 `--offset 40` + S1, S2. Analiz S0 parçalarını birleştirir (ayrık, tam 300).
Seed: Solver `100000 + 1000S + 100R + j`; Critic `100000 + 1000S + 100R + 10` (on-kayıt §6; t ≤ 3 → çakışma yok).

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h10-izgara/test_izgara.py        # rc=0 ⇔ 13/13 (gerçek kayıt regresyonu dahil, ~1 dk)
env/.venv/bin/python -I scripts/izgara_analiz.py --dogrula          # regresyon + sahte birim testi
env/.venv/bin/python -I varyantlar/h10-izgara/izgara_kos.py --butce # kart §6 projeksiyonu (yalnız okur)
# duman (foreground, ~1 dk):
python3 ../../.claude/skills/konudan-makale/scripts/kosum.py --kok $PWD --kuyruk izgara-val --varyant h10-h04-R2-duman --seed 0 --asama 1 \
  --hipotez H10 --ebeveyn 20261020-200151_h04-duman_s0 --zaman-siniri-dk 10 -- \
  env MISTRAL_RPM=1200 DEBATE_PARALEL=32 $PWD/env/.venv/bin/python -I $PWD/varyantlar/h10-izgara/izgara_kos.py \
  --rol h04 --hedef-R 2 --split smoke20 --seed 0 --out {RUN_DIR}
# geri kalanı: kuyruk izgara-val (6 aşama; ŞEF başlatır: kuyruk.py --kok WS kos izgara-val --kademeli --paralel 1)
```

## Kayıt ve metrikler
- `predictions.jsonl` (problem başına): H01 şeması t ≤ R (`turlar[t].ajanlar[j]`), `karar_cogunluk_t{0..R}`, `dogru_t{0..R}`, `karar`/`dogru` (= t = R), `R`, `rol`, `kaynak_run`, `kaynak_sha256`; H04'te `critic` = liste `[None, Critic^1, …, Critic^R]` (H04 alanları + `t`). Yeni tur ajanlarında `rol_blogu_cikarilinca_du_sha1`, `cevap_korundu` (H04: `solver_mesaj_dayanaksiz`).
- `metrics.json`: `val_accuracy` (= `karar_cogunluk^R`), `val_accuracy_tur{0..R}`, `delta_vs_R1`, `mcnemar_b/c_vs_R1`, `delta_vs_ebeveyn` (R−1; E-kapısı), `mcnemar_b/c_vs_cot`, ajan geçişleri `cw/wc_ajan_t{t-1}_t{t}_{tum,oybirligi,bolunmus}_{n,payda}` (dilim = tur t−1) ve `…_t0dilim`, `uyum_orani_t{t}`, `azinlik_uyum_orani_t{t}`, `cagri_per_problem` (t ≤ R, Critic dahil), `token_per_problem`, `token_per_problem_yeni`, mekanik sayaçlar (`kopya_bayt_esit_degil_n`, `tek_degisken_orani`, `rol_blogu_hatali_n`, `seed_hata_n`, `girdi_token_32k_asan_n`, `kirpildi_orani_yeni`, `critic_kirpildi_orani_yeni`, `critic_verdict_none_orani_yeni`, `maske_kacak_n`, `yeni_tur_onceki_ayni_icerik_orani`), H04 tur başına Critic sayaçları (`_t{t}`), cevap koruma `_t{t}`, `butce_*` (Kapı 1). **Test metriği yazılmaz.**
- Not: `tur2_ortak.kos_ana`'nın eklediği `delta_vs_h01`, `val_accuracy_h01_eslesik`, `mcnemar_*_vs_h01`, `ebeveyn_h01_run` anahtarları burada **kaynak kaydın t = 1 kararına (= aynı rol R = 1)** karşıdır; birincil anahtar `delta_vs_R1`.

## Kısıtlar
- Test split'i (`test1319`) ve `--test-kilidi-ac` dosya açılmadan rc=2 ile reddedilir (kilit açıkken bile). Mevcut hücreler (H01 R1/R2, H04 R1, H06 R1) yeniden koşulmaz.
- Rakip/önceki varyant kodu ve kilitli betikler değiştirilmedi (sha256'lar `kaynak_kilit.json`'da).
- Regresyon notu (2026-10-24): `test_ortak.py` 8/9, `test_du.py` 13/14, `test_h04.py` 12/13, `test_h06.py` 8/9 — dördünde de tek başarısız test `test_test_kilidi_reddeder` (ve onu çağıran `test_h01_test_du_gecer`); bu testler `sonuclar/K5_TEST_KILIDI_ACIK` YOKKEN reddi sınar, kilit şu an (ikinci açılış) açık olduğu için öncülleri tutmuyor. Kod değişmedi (sha256 eşit).
