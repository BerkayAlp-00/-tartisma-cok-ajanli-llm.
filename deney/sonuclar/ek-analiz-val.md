# EK analiz — VAL ek tahlili (keşifsel; Holm uygulanır ama karar vermez)

*ek-analiz-v1 · 2026-10-24T02:36:44 · split `val300` · on-kayit-ek sha256 `141e0bc3222a05b5…` · betik `c706b40716bf7f23…`*

## 1. Regresyon (K5 çekirdeği yeniden üretimi)

Referans `sonuclar/_kuru-kosu/k5-analiz.json`: **513/513 eşit**. P1–P3 Δ (yeniden): P1 -0.11, P2 -0.44, P3 -0.22; K5 mekanik karar (yeniden): B (ANLAŞILDI-GEÇEMEDİ) · bayrak teşhisi gerekli: F3 (§4.1).

## 2. Doğruluk (3 seed; n = 300)

| kol | seed | ort ± std |
|---|---|---|
| CoT | 98.00, 96.67, 97.33 | 97.33 ± 0.67 |
| H01 | 97.33, 97.33, 97.00 | 97.22 ± 0.19 |
| H02 | 97.67, 97.33, 97.00 | 97.33 ± 0.34 |
| ToT | 96.00, 94.67, 95.67 | 95.45 ± 0.69 |
| H04-test | 97.67, 97.33, 97.33 | 97.44 ± 0.20 |
| H08 | 97.67, 97.33, 97.00 | 97.33 ± 0.34 |
| SC-1 | 96.33, 97.67, 98.00 | 97.33 ± 0.88 |
| SC-2 | 96.33, 97.67, 98.00 | 97.33 ± 0.88 |
| SC-8 | 97.00, 97.67, 98.00 | 97.56 ± 0.51 |
| SC-21 | 97.67, 97.67, 97.67 | 97.67 ± 0.00 |

k eşleşmesi: k_c ToT 1, H08 8; k_t ToT 2, H08 21 (bu val kaydından: round(token/problem ÷ 371.5)); token/problem ToT 621.5, H04-test 6959.4, H08 7870.0.

## 3. Aile E1 (H07 ToT; m = 3, Holm seed içinde)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| ToT − CoT | 95.45 | -1.89 | -2.00, -2.00, -1.67 | 3/9 / 5/11 / 4/9 | 0.447 / 0.211 / 0.535 | [-3.44, -0.44] | 0/0 |
| H01 − ToT | 97.22 | +1.78 | +1.33, +2.67, +1.33 | 6/2 / 11/3 / 8/4 | 0.578 / 0.123 / 0.535 | [+0.22, +3.33] | 0/0 |
| ToT − SC-2 kanonik (eşit token) | 95.45 | -1.89 | -0.33, -3.00, -2.33 | 5/6 / 2/11 / 2/9 | 1 / 0.0795 / 0.211 | [-3.56, -0.33] | 0/0 |

## 4. Aile E2 (H08; m = 4)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| H08 − CoT | 97.33 | +0.00 | -0.33, +0.67, -0.33 | 4/5 / 6/4 / 3/4 | 1 / 1 / 1 | [-1.22, +1.33] | 0/0 |
| H08 − SC-8 kanonik (eşit çağrı) | 97.33 | -0.22 | +0.67, -0.33, -1.00 | 2/0 / 1/2 / 1/4 | 1 / 1 / 1 | [-1.00, +0.56] | 0/0 |
| H08 − SC-21 kanonik (eşit token) | 97.33 | -0.33 | +0.00, -0.33, -0.67 | 1/1 / 2/3 / 1/3 | 1 / 1 / 1 | [-1.11, +0.44] | 0/0 |
| H08 − H01 (rollerin katkısı) | 97.33 | +0.11 | +0.33, +0.00, +0.00 | 2/1 / 1/1 / 1/1 | 1 / 1 / 1 | [-0.44, +0.67] | 0/0 |

## 5. İkincil satırlar (düzeltmesiz, keşifsel)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| ToT − SC-1 kanonik (eşit çağrı) | 95.45 | -1.89 | -0.33, -3.00, -2.33 | 5/6 / 2/11 / 2/9 | 1 / 0.0265 / 0.0704 | [-3.56, -0.33] | —/— |
| ToT − beklenen SC-2 | 95.45 | -1.78 | -1.22, -2.55, -1.55 | — | — | [-3.23, -0.45] | —/— |
| ToT − beklenen SC-1 | 95.45 | -1.77 | -1.22, -2.55, -1.55 | — | — | [-3.23, -0.44] | —/— |
| H02 − ToT | 97.33 | +1.89 | +1.67, +2.67, +1.33 | 7/2 / 11/3 / 8/4 | 0.182 / 0.0614 / 0.386 | [+0.33, +3.44] | —/— |
| H08 − ToT | 97.33 | +1.89 | +1.67, +2.67, +1.33 | 7/2 / 12/4 / 9/5 | 0.182 / 0.0801 / 0.423 | [+0.33, +3.56] | —/— |
| H04-test − H01 (Critic payı, L2c − L2) | 97.44 | +0.22 | +0.33, +0.00, +0.33 | 2/1 / 1/1 / 2/1 | 1 / 0.479 / 1 | [-0.44, +1.00] | —/— |
| H08 − H04-test (Judge payı, L2cj − L2c) | 97.33 | -0.11 | +0.00, +0.00, -0.33 | 0/0 / 1/1 / 0/1 | 1 / 0.479 / 1 | [-0.56, +0.22] | —/— |
| H04-test − CoT | 97.44 | +0.11 | -0.33, +0.67, +0.00 | 4/5 / 5/3 / 3/3 | 1 / 0.724 / 0.683 | [-1.11, +1.33] | —/— |
| H08 − beklenen SC-8 | 97.33 | -0.22 | +0.11, -0.22, -0.55 | — | — | [-1.10, +0.63] | —/— |
| H08 − beklenen SC-21 | 97.33 | -0.26 | +0.08, -0.26, -0.59 | — | — | [-1.11, +0.57] | —/— |

## 6. Sınıflar (tanımlayıcı)

- H07: **ayırt edilemez**
- H08 (R1–R3): **üstünlük koşulları sağlanmadı**
- H08 (R4): **ROLLER KATKI VERMEZ**
- Sınıflar yalnız tanımlayıcıdır; K5 kararı (B) değişmez (on-kayit-ek §4). 'TAM MİMARİ ÜSTÜN' çıkarsa şef kullanıcıya bildirir.

## 7. Görülmemiş-iyi / mekanik bayraklar

- ToT: bayrak yok · F1 {'ToT − SC-1 kanonik (eşit çağrı)': -0.0189, 'ToT − SC-2 kanonik (eşit token)': -0.0189, 'ToT − beklenen SC-1': -0.0177, 'ToT − beklenen SC-2': -0.0178} · F2 -1.89 · F5 0 (eşik 3) · F6 temiz · kart {'ToT_CoT_>+4': False, 'val_ToT_CoT_>+2.34': False}
- H08: bayrak yok · F1 {'H08 − SC-8 kanonik (eşit çağrı)': -0.0022, 'H08 − SC-21 kanonik (eşit token)': -0.0033, 'H08 − beklenen SC-8': -0.0022, 'H08 − beklenen SC-21': -0.0026} · F2 +0.00 · F5 0 (eşik 5) · F6 temiz · kart {'judge_payi_>+1.5': False, 'havuz_disi_dogru_esik': False, 'havuz_disi_dogru_n_3seed': 0, 'val_H08_H01_>+1.0': False, 'val_H08_CoT_>+2.34': False, 'val_WC_>=50%_altin_suphe_veya_M3': False}

## 8. Mekanizma

| seed | ToT uzman uyumu | acc uyumlu/uyumsuz | boxed | çıktı medyan / CoT | H04-test Critic yanlış alarm | H08 zincir L1→L2→L2c→L2cj | ezme (isabet) | havuz dışı (doğru) | Judge yanlış onay |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 97.7 | 96.25 / 85.71 | 100.0 | 1.8359 | 7/872 | 97.67 → 97.33 → 97.67 → 97.67 | 0 (0/0) | 0 (0) | 7/7 |
| 1 | 97.0 | 94.50 / 100.00 | 99.0 | 1.7795 | 6/875 | 97.33 → 97.33 → 97.33 → 97.33 | 2 (1/2) | 0 (0) | 7/8 |
| 2 | 98.3 | 95.59 / 100.00 | 100.0 | 1.7566 | 8/873 | 97.33 → 97.00 → 97.33 → 97.00 | 1 (0/1) | 0 (0) | 8/8 |

Kurgusal hata tablosu: `kurgusal-hata-tablosu.md`.

*Süre 117.9 s. Analizden sonra test'e dayalı istem/eşik/kart/kol değişikliği yasaktır (on-kayit-ek §8).*
