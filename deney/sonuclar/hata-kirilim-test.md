# Test hata kırılımı — CoT (önce) vs H01 Du tartışması (sonra), test1319 × 3 seed

*Üretici: `scripts/hata_kirilim_test.py` (sha256 `5e2e91858c7b…`). K5 §3.3 ön-kayıtlı adım; test kilidi kapandıktan sonra birleşik kayıtlardan, API'siz. Yeni arama/eşik yok. Elle tür etiketi YOK (test'te ön-kayıtlı değil); yalnız otomatik türler. "KEŞİFSEL" işaretli satırlar test görüldükten sonra eklenmiştir ve karar etkilemez.*

Seed doğrulukları: CoT [0.9409, 0.9492, 0.9439] · H01 [0.9545, 0.953, 0.9515] (k5-analiz ile aynı olmalı). Toplam yanlış yanıt (3 seed): CoT 219, H01 186. Eşleşmiş geçiş (aynı seed): W→C 65, C→W 32.

## 1. n_steps (altın çözüm adım sayısı; 6+ birleşik)

| grup | problem | CoT doğ. [GA] | H01 doğ. [GA] | Δ (puan) | W→C / C→W | McNemar p (havuz) |
|---|---|---|---|---|---|---|
| 2 | 326 | 0.9775 (0.9662, 0.9851) | 0.9796 (0.9686, 0.9867) | +0.20 | 6 / 4 | 0.7539 |
| 3 | 371 | 0.9290 (0.9124, 0.9427) | 0.9425 (0.9272, 0.9547) | +1.35 | 21 / 6 | 0.0059 |
| 4 | 297 | 0.9349 (0.9168, 0.9493) | 0.9461 (0.9293, 0.9591) | +1.12 | 20 / 10 | 0.0987 |
| 5 | 175 | 0.9390 (0.9152, 0.9565) | 0.9390 (0.9152, 0.9565) | +0.00 | 7 / 7 | 1.0 |
| 6+ | 150 | 0.9378 (0.9115, 0.9566) | 0.9511 (0.9271, 0.9675) | +1.33 | 11 / 5 | 0.2101 |

## 2. Soru uzunluğu (kelime; test1319 çeyrekleri [33.0, 43.0, 55.0])

| grup | problem | CoT doğ. [GA] | H01 doğ. [GA] | Δ (puan) | W→C / C→W | McNemar p (havuz) |
|---|---|---|---|---|---|---|
| Q1 (≤33 kel.) | 350 | 0.9486 (0.9335, 0.9604) | 0.9581 (0.9442, 0.9686) | +0.95 | 13 / 3 | 0.0213 |
| Q2 (34–43) | 330 | 0.9556 (0.9409, 0.9667) | 0.9535 (0.9386, 0.965) | -0.20 | 7 / 9 | 0.8036 |
| Q3 (44–55) | 316 | 0.9494 (0.9335, 0.9616) | 0.9631 (0.9491, 0.9733) | +1.37 | 20 / 7 | 0.0192 |
| Q4 (>55) | 323 | 0.9247 (0.9063, 0.9397) | 0.9370 (0.92, 0.9507) | +1.24 | 25 / 13 | 0.073 |

## 3. KEŞİFSEL — CoT problem-ortalama çıktı uzunluğu üçte-birlikleri (eşik [210.8, 281.0])

| grup | problem | CoT doğ. [GA] | H01 doğ. [GA] | Δ (puan) | W→C / C→W | McNemar p (havuz) |
|---|---|---|---|---|---|---|
| T1 (≤210 tok) | 440 | 0.9811 (0.9722, 0.9871) | 0.9803 (0.9713, 0.9865) | -0.08 | 4 / 5 | 1.0 |
| T2 (211–281) | 441 | 0.9705 (0.96, 0.9784) | 0.9720 (0.9617, 0.9796) | +0.15 | 8 / 6 | 0.7905 |
| T3 (>281) | 438 | 0.8820 (0.8635, 0.8984) | 0.9064 (0.8894, 0.921) | +2.44 | 53 / 21 | 0.0003 |

Uyarı: tabakalama değişkeni CoT'un KENDİ çıktısından türetildi (içsel). CoT'un uzun ve yanlış olduğu problemler T3'te toplandığından, bağımsız yeniden örnekleme yapan her kol (SC dahil) burada ortalamaya dönüşle kazanır; T3'teki Δ tartışmaya özgü bir etki olarak okunmaz.

McNemar p seed-havuzlu (3×n yanıt) ve tanımlayıcıdır; ön-kayıtlı çıkarım seed başına Holm'dur (k5-analiz). Kırılım grupları için anlamlılık iddia edilmez.

## 4. Spearman (problem başına yanlış sayısı ~ zorluk)

- CoT: n_steps ρ=[0.0702, 0.0107], kelime ρ=[0.0786, 0.0043]
- H01: n_steps ρ=[0.0809, 0.0033], kelime ρ=[0.0783, 0.0044]

## 5. Çıktı uzunluğu ve kırpılma

- CoT eval_count medyan doğru/yanlış: [238.0, 362.0]; AUROC(hata) 0.7627; MW p (yanlış>doğru) 1.89e-39
- CoT >500 tok: {'n_cikti': 225, 'n_yanlis': 83, 'hata_orani': 0.3689, 'yanlislarin_payi': 0.379}; >1000 tok: {'n_cikti': 106, 'n_yanlis': 60, 'hata_orani': 0.566, 'yanlislarin_payi': 0.274}
- H01 t1 ajan-ort. token medyan doğru/yanlış: [136.0, 262.0]; AUROC(hata) 0.8097
- H01 >500: {'n_karar': 56, 'n_yanlis': 28, 'hata_orani': 0.5, 'yanlislarin_payi': 0.1505}; >1000: {'n_karar': 6, 'n_yanlis': 3, 'hata_orani': 0.5, 'yanlislarin_payi': 0.0161}
- Kırpılma: {'CoT_yanit_kirpildi': 13, 'H01_ajan_kirpildi_t0': 32, 'H01_ajan_kirpildi_t1': 2}

## 6. Otomatik hata türü (yanlış yanıt / yanlış karar)

| tür | CoT (3 seed) | H01 (3 seed) |
|---|---|---|
| kirpilma | 10 | 0 |
| cikarma | 1 | 0 |
| etiketsiz | 208 | 186 |

KEŞİFSEL: Platinum'un çıkardığı/yeniden etiketlediği 120 problemdeki yanlışlar — CoT 132 (%60.3), H01 124 (%66.7).

## 7. Seed tutarlılığı (k/3 seed doğru)

- CoT {0: 48, 1: 20, 2: 35, 3: 1216} · H01 {0: 46, 1: 12, 2: 24, 3: 1237}
- Çapraz (satır CoT k, sütun H01 k): [[37, 5, 3, 3], [6, 5, 2, 7], [3, 2, 8, 22], [0, 0, 11, 1205]]
- 3/3 yanlış: CoT 48, H01 46, ikisi de 37
