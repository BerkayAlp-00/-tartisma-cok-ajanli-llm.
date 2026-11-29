# h01-du-debate — H01: Du ve ark. çok-ajanlı tartışması (3 Solver, tam geçmiş, tur-1 çoğunluk; Critic/Judge yok)

**Ebeveynden farkı (tek cümle):** tek cot-v1 çağrısının yerine aynı model, örnekleme ve bütçeyle 3 bağımsız cot-v1 Solver (tur-0) ve Du `construct_message` ile (yalnız diğer iki ajanın önceki tur cevabı, ajan başına tam sohbet geçmişi) tartışma turları koşulur; ana karar tur-1'deki 3 cevabın çoğunluk oyudur (`hipotezler/H01.md`).

## Dosyalar
| Dosya | Görev |
|---|---|
| `du_cekirdek.py` | Saf akış: seed `100000+1000S+100t+j`, tam geçmiş, Du mesajı, tur kararları (çoğunluk; None oy değil, eşitlikte ilk görülen = en küçük j, 3 None → yanlış), sızıntı assert'i, kayıt denetimi (`kayit_denetle`), özet metrikler. LLM dışarıdan verilir. |
| `varyant_kos.py` | Koşucu: test kilidi (dizin kurulmadan red), cot sha1 + pinli gen_gsm.py sha1 assert'i, ön kontrol, problemler arası paralel (çağrı havuzu = `PARALEL` 12, hız sınırı istemcide 170/dk), `progress.json` (her çağrı), `predictions.jsonl`, `metrics.json`, `debate_config.json`, koşum sonu kayıt denetimi. |
| `test_du.py` | 14 birim testi (sahte LLM). Du'nun pinli `construct_message`'ı AST ile çıkarılıp bizim mesajla birebir karşılaştırılıyor; Du ana döngüsünün simülasyonu ile tam akış özdeşliği; kendi cevabı hariç, artan j, tam geçmiş, seed, çoğunluk/None, kırpık/boş içerik, kayıt denetimi, sızıntı, metrikler, test kilidi. |
| `../../scripts/promptlar.py` | YALNIZ EKLEME: `du_tartisma` şablonu (`du-construct-message-9846749`, sha1 `7966fb3d…c7f2`) + `du_tartisma_mesaji`. `cot` (sha1 `73476251…6520`) ve `BICIM_TALIMATI` değişmedi. |

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h01-du-debate/test_du.py          # rc=0 ⇔ 14/14
# duman (foreground, ~1 dk):
python3 ../../.claude/skills/konudan-makale/scripts/kosum.py --kok $PWD --varyant h01-duman --seed 0 --asama 1 \
  --hipotez H01 --ebeveyn 20261020-155536_baseline_s0 --zaman-siniri-dk 5 -- \
  $PWD/env/.venv/bin/python -I $PWD/varyantlar/h01-du-debate/varyant_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
# ön-uçuş / tam: kuyruk tur1 (beklenti kuyruk/tur1.beklenti.json). ŞEF başlatır: kuyruk.py --kok WS kos tur1 --kademeli
```
Test (`test1319`): yalnız `--test-kilidi-ac` ve `sonuclar/K5_TEST_KILIDI_ACIK` birlikteyken; o kipte doğruluk anahtarları `test_` önekli yazılır ve `val_` anahtarı olmaz, ilerlemeye doğruluk yazılmaz. Varyant adı K5'te `h01-test` olmalı.

## Kayıt (`predictions.jsonl`, problem başına)
`id, gold, n_steps, split, seed_S, R, karar_cogunluk_t{0,1,2}, dogru_t{0,1,2}, karar (= t1), dogru (= t1), cot_eslesik_dogru (baseline seed S), sure_sn, turlar[t]`.
Tur: `t, predler, karar_cogunluk, dogru_karar, oybirligi, oybirligi_cevap, bolunme (3/3 · 2/1 · 1/1/1 · None'lu), ajanlar[j]`.
Ajan: `j, t, seed, content, pred, dogru, cikarma_kurali, ham, prompt_tokens, completion_tokens, finish_reason, kirpildi, mesaj_sayisi (1/3/5), prompt_sha1 (gönderilen tam mesaj dizisi), du_mesaji (t ≥ 1), sure_sn, n_yeniden_deneme, hata, yanit_model, yanit_id`.

## metrics.json (seçme)
`val_accuracy` (= karar_cogunluk^1), `val_acc_t{0,1,2}` = `val_accuracy_tur{t}`, `val_accuracy_ajan_ort_tur{t}`, `val_oracle`, `none_orani` (ana karar), `none_orani_tur{t}`, `none_orani_ajan`, `kirpildi_orani_t{t}`, `abs_fark_t1_t0`, `n_bolunme_t0_*`, `cw/wc_karar_t0_t1`, `cw/wc_ajan_t0_t1_{tum,oybirligi,bolunmus}_{n,payda}`, `uyum_orani_t1`, `azinlik_uyum_orani_t1`, `cagri_per_problem` (9), `cagri_per_problem_ana` (6), `token_per_problem`, `token_per_problem_ana` (t ≤ 1), `token_per_problem_t{t}`, `val_cot_eslesik_accuracy`, `val_delta_vs_cot_eslesik`, `mcnemar_b_wc_vs_cot`, `mcnemar_c_cw_vs_cot`, `n_kayit_denetim_hata`, `n_hata`, `n_model_uyumsuz`, `n_429`, `egitim_sure_sn`, `param_sayisi` (nominal 8B), `cihaz`, şablon sha1'leri, `alt_grup` (n_steps kovaları + tur-0 bölünme dilimleri).

## Tasarım notları (kartın işlemsel okuması)
- Tur-0 prompt'u cot-v1 (Du'nun kendi ilk prompt'u değil; kartta beyan edilen bilinçli sapma). Tartışma mesajı pinli `gen_gsm.py` metni; Du'nun `.format`'ı yerine birleştirme kullanılıyor (aynı çıktı; testte doğrulandı), böylece içerikteki süslü parantezler bozulmuyor.
- Diğer ajanın content'i olduğu gibi verilir (boş ya da `length` olsa da). Du'nun `idx = 2t−1` seçimi = yalnız bir önceki turun cevabı.
- Aynı turdaki 3 ajan paralel çağrılır; Du'daki sıralı döngüyle mesajlar özdeştir, çünkü Du da `idx` ile yalnız önceki turun cevabını okur.
- Sızıntı assert'i: şablon + soru iskeletinde `####` aranır (geçmişteki TÜM model içerikleri çıkarılarak); tam mesaj dizisinde altın çözüm metni aranır.
- Gözlem (duman): T=0.7'de iki ajan farklı seed'lerle birebir aynı metni üretebiliyor (smoke20'de 5/20 problemde tur-0'da en az bir çift). Kayıt denetimi "kendi cevabı" kuralını özdeş içerikte sınanamaz sayar.

## K5 test koşumu (2026-10-20, deney-yürütücü; `varyant_kos.py` DEĞİŞTİRİLMEDİ)
- Test kipinde bu betik `test_accuracy` ve diğer doğruluk türevlerini (C→W/W→C, oracle, alt_grup) `metrics.json`'a yazar; kosum.py bunu `.done`'a, BİLDİRİM.log'a, `kuyruk.py izle` BİTTİ satırına (ilk anahtar `test_accuracy`) ve leaderboard.py'ye taşırdı → koşum sırasında test doğruluğu sızardı (on-kayit-K5 §6.2).
- Çözüm betiğe dokunmadan: K5 satırları `scripts/k5_test_sarmal.py varyantlar/h01-du-debate/varyant_kos.py …` biçimindedir. Sarmal betiği AYNI SÜREÇTE (runpy) koşar ve bitişte, kosum.py okumadan önce, mekanik olmayan her anahtarı `test_kilitli.json`'a taşır (rakip_kos.py ile aynı davranış). Gerekçe: `varyant_kos.py`'yi değiştirmek sha256'sını val koşumlarındakinden ayırırdı → `tur2-ortak/test_ortak.py::test_h01_dosyalari_degismedi` ve K5 F6 tek-değişken bayt denetimi bozulurdu. Val davranışı bit-bit aynıdır (dosya aynı; `scripts/test_k5_sarmal_birlestir.py::test_h01_betigi_degismedi_val_davranisi_bit_bit_ayni`).
- K5 varyant adları: `h01-test-duman` (smoke20), `h01-test` (test1319, `--R 1`; [0:40] + `--offset 40` parçaları `scripts/k5_birlestir.py --kol h01` ile birleştirilir). Kuyruk: `kuyruk/k5-test.jsonl`.
