# EK analiz — GERÇEK (test1319, bir kez)

*ek-analiz-v1 · 2026-10-24T08:07:13 · split `test1319` · on-kayit-ek sha256 `972a6e0d053f80a0…` · betik `c706b40716bf7f23…`*

## 1. Regresyon (K5 çekirdeği yeniden üretimi)

Referans `sonuclar/k5-analiz.json`: **338/338 eşit**. P1–P3 Δ (yeniden): P1 +0.83, P2 +0.00, P3 -0.33; K5 mekanik karar (yeniden): B (ANLAŞILDI-GEÇEMEDİ).

## 2. Doğruluk (3 seed; n = 1319)

| kol | seed | ort ± std |
|---|---|---|
| CoT | 94.09, 94.92, 94.39 | 94.47 ± 0.42 |
| H01 | 95.45, 95.30, 95.15 | 95.30 ± 0.15 |
| H02 | 95.45, 95.38, 95.22 | 95.35 ± 0.12 |
| ToT | 91.74, 91.89, 92.80 | 92.14 ± 0.57 |
| H04-test | 95.38, 94.92, 95.38 | 95.23 ± 0.27 |
| H08 | 95.38, 94.77, 95.15 | 95.10 ± 0.31 |
| SC-1 | 95.07, 94.92, 94.77 | 94.92 ± 0.15 |
| SC-2 | 95.07, 94.92, 94.77 | 94.92 ± 0.15 |
| SC-8 | 95.38, 95.45, 95.45 | 95.43 ± 0.04 |
| SC-21 | 95.53, 95.60, 95.75 | 95.63 ± 0.11 |

k eşleşmesi: k_c ToT 1, H08 8; k_t ToT 2, H08 21 (§10 ek satırı (val kaydından; CLI)); token/problem ToT 680.2, H04-test 7515.3, H08 8462.5.

## 3. Aile E1 (H07 ToT; m = 3, Holm seed içinde)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| ToT − CoT | 92.14 | -2.32 | -2.35, -3.03, -1.59 | 31/62 / 19/59 / 28/49 | 0.00186 / 2e-05 / 0.0227 | [-3.26, -1.39] | 0/3 |
| H01 − ToT | 95.30 | +3.16 | +3.71, +3.41, +2.35 | 66/17 / 63/18 / 51/20 | 0 / 3e-06 / 0.00111 | [+2.25, +4.09] | 3/0 |
| ToT − SC-2 kanonik (eşit token) | 92.14 | -2.78 | -3.34, -3.03, -1.97 | 23/67 / 23/63 / 26/52 | 1.2e-05 / 2.6e-05 / 0.00929 | [-3.74, -1.84] | 0/3 |

## 4. Aile E2 (H08; m = 4)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| H08 − CoT | 95.10 | +0.63 | +1.29, -0.15, +0.76 | 30/13 / 14/16 / 21/11 | 0.0588 / 0.855 / 0.446 | [+0.08, +1.21] | 0/0 |
| H08 − SC-8 kanonik (eşit çağrı) | 95.10 | -0.33 | +0.00, -0.68, -0.30 | 13/13 / 6/15 / 8/12 | 1 / 0.243 / 1 | [-0.83, +0.13] | 0/0 |
| H08 − SC-21 kanonik (eşit token) | 95.10 | -0.53 | -0.15, -0.83, -0.61 | 10/12 / 7/18 / 6/14 | 1 / 0.182 / 0.446 | [-1.04, -0.05] | 0/0 |
| H08 − H01 (rollerin katkısı) | 95.10 | -0.20 | -0.08, -0.53, +0.00 | 5/6 / 6/13 / 4/4 | 1 / 0.337 / 1 | [-0.53, +0.13] | 0/0 |

## 5. İkincil satırlar (düzeltmesiz, keşifsel)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| ToT − SC-1 kanonik (eşit çağrı) | 92.14 | -2.78 | -3.34, -3.03, -1.97 | 23/67 / 23/63 / 26/52 | 6e-06 / 2.6e-05 / 0.00464 | [-3.74, -1.84] | —/— |
| ToT − beklenen SC-2 | 92.14 | -2.50 | -2.91, -2.76, -1.85 | — | — | [-3.40, -1.62] | —/— |
| ToT − beklenen SC-1 | 92.14 | -2.51 | -2.91, -2.76, -1.85 | — | — | [-3.40, -1.62] | —/— |
| H02 − ToT | 95.35 | +3.21 | +3.71, +3.49, +2.43 | 66/17 / 63/17 / 52/20 | 0 / 0 / 0.000259 | [+2.30, +4.14] | —/— |
| H08 − ToT | 95.10 | +2.96 | +3.64, +2.88, +2.35 | 66/18 / 62/24 / 48/17 | 0 / 6.6e-05 / 0.000198 | [+2.05, +3.89] | —/— |
| H04-test − H01 (Critic payı, L2c − L2) | 95.23 | -0.08 | -0.08, -0.38, +0.23 | 3/4 / 5/10 / 4/1 | 1 / 0.302 / 0.371 | [-0.35, +0.20] | —/— |
| H08 − H04-test (Judge payı, L2cj − L2c) | 95.10 | -0.13 | +0.00, -0.15, -0.23 | 3/3 / 1/3 / 2/5 | 0.683 / 0.617 / 0.45 | [-0.35, +0.08] | —/— |
| H04-test − CoT | 95.23 | +0.76 | +1.29, +0.00, +0.99 | 28/11 / 14/14 / 23/10 | 0.0104 / 0.85 / 0.0367 | [+0.20, +1.31] | —/— |
| H08 − beklenen SC-8 | 95.10 | -0.36 | -0.08, -0.69, -0.31 | — | — | [-0.82, +0.08] | —/— |
| H08 − beklenen SC-21 | 95.10 | -0.49 | -0.21, -0.82, -0.44 | — | — | [-0.99, -0.03] | —/— |

## 6. Sınıflar (tanımlayıcı)

- H07: **ToT CoT'tan zayıf**
- H08 (R1–R3): **üstünlük koşulları sağlanmadı**
- H08 (R4): **ROLLER KATKI VERMEZ**
- Sınıflar yalnız tanımlayıcıdır; K5 kararı (B) değişmez (on-kayit-ek §4). 'TAM MİMARİ ÜSTÜN' çıkarsa şef kullanıcıya bildirir.

## 7. Görülmemiş-iyi / mekanik bayraklar

- ToT: bayrak yok · F1 {'ToT − SC-1 kanonik (eşit çağrı)': -0.0278, 'ToT − SC-2 kanonik (eşit token)': -0.0278, 'ToT − beklenen SC-1': -0.0251, 'ToT − beklenen SC-2': -0.025} · F2 -2.32 · F5 2 (eşik 5) · F6 temiz · kart {'ToT_CoT_>+4': False, 'test_ToT_ort_>0.960': False}
- H08: bayrak yok · F1 {'H08 − SC-8 kanonik (eşit çağrı)': -0.0033, 'H08 − SC-21 kanonik (eşit token)': -0.0053, 'H08 − beklenen SC-8': -0.0036, 'H08 − beklenen SC-21': -0.0049} · F2 +0.63 · F5 0 (eşik 5) · F6 temiz · kart {'judge_payi_>+1.5': False, 'havuz_disi_dogru_esik': False, 'havuz_disi_dogru_n_3seed': 2}

## 8. Mekanizma

| seed | ToT uzman uyumu | acc uyumlu/uyumsuz | boxed | çıktı medyan / CoT | H04-test Critic yanlış alarm | H08 zincir L1→L2→L2c→L2cj | ezme (isabet) | havuz dışı (doğru) | Judge yanlış onay |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 95.9 | 91.94 / 87.04 | 99.1 | 1.6805 | 46/3760 | 95.60 → 95.45 → 95.38 → 95.38 | 7 (3/7) | 3 (1) | 57/61 |
| 1 | 96.5 | 92.22 / 82.61 | 99.6 | 1.7012 | 56/3741 | 95.30 → 95.30 → 94.92 → 94.77 | 6 (1/6) | 2 (0) | 64/67 |
| 2 | 97.2 | 92.90 / 89.19 | 99.2 | 1.7261 | 37/3743 | 95.30 → 95.15 → 95.38 → 95.15 | 7 (2/7) | 3 (1) | 59/61 |

Kurgusal hata tablosu: `kurgusal-hata-tablosu.md`.

## 9. val → test

| satır | val Δ | test Δ | fark |
|---|---|---|---|
| Q1 | -1.89 | -2.32 | -0.43 |
| Q2 | +1.78 | +3.16 | +1.38 |
| Q3 | -1.89 | -2.78 | -0.89 |
| R1 | +0.00 | +0.63 | +0.63 |
| R2 | -0.22 | -0.33 | -0.11 |
| R3 | -0.33 | -0.53 | -0.20 |
| R4 | +0.11 | -0.20 | -0.31 |
| H04t_vs_H01 | +0.22 | -0.08 | -0.30 |
| H08_vs_H04t | -0.11 | -0.13 | -0.02 |
| ToT_vs_SC1 | -1.89 | -2.78 | -0.89 |
| H08_vs_ToT | +1.89 | +2.96 | +1.07 |

*Süre 311.2 s. Analizden sonra test'e dayalı istem/eşik/kart/kol değişikliği yasaktır (on-kayit-ek §8).*
