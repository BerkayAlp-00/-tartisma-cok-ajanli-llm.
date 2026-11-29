# EK analiz — H09 ReAct (araçlı), Aile E3 — GERÇEK (test1319, bir kez)

*ek-analiz-h09-v1 · 2026-10-24T08:12:32 · split `test1319` · betik `560356ab66ecc2b0…` · ek_analiz `c706b40716bf7f23…`*

**Araç asimetrisi:** H09 diğer kolların hiçbirinde olmayan bir hesap makinesi aracına erişir; karşılaştırma eşit koşullu değildir ve debate hakkında karar vermez.

## 1. Regresyon: **338/338 eşit** (`sonuclar/k5-analiz.json`)

## 2. Doğruluk (3 seed; n = 1319)

| kol | seed | ort ± std |
|---|---|---|
| CoT | 94.09, 94.92, 94.39 | 94.47 ± 0.42 |
| H01 | 95.45, 95.30, 95.15 | 95.30 ± 0.15 |
| H02 | 95.45, 95.38, 95.22 | 95.35 ± 0.12 |
| H09 | 94.16, 94.69, 94.24 | 94.36 ± 0.29 |
| SC-1 | 95.07, 94.92, 94.77 | 94.92 ± 0.15 |
| SC-3 | 95.30, 95.15, 95.00 | 95.15 ± 0.15 |
| SC-5 | 95.30, 95.45, 95.30 | 95.35 ± 0.09 |
| H07 ToT | 91.74, 91.89, 92.80 | 92.14 ± 0.57 |
| H08 | 95.38, 94.77, 95.15 | 95.10 ± 0.31 |

k eşleşmesi: **k_c = 3, k_t = 5** (§10 '(H09 ek satırı)' (val kaydından; CLI)); çağrı/problem 2.6075 (seed [2.6315, 2.605, 2.5861]), token/problem 1860.9 (seed [1926.9, 1807.0, 1848.8]).

## 3. Aile E3 (m = 3, Holm seed içinde)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| H09 − CoT [araçlı] | 94.36 | -0.10 | +0.08, -0.23, -0.15 | 35/34 / 27/30 / 37/39 | 1 / 0.976 / 0.909 | [-0.96, +0.78] | 0/0 |
| H09 − SC-3 kanonik (eşit çağrı) [araçlı] | 94.36 | -0.78 | -1.14, -0.45, -0.76 | 21/36 / 23/29 / 32/42 | 0.163 / 0.976 / 0.591 | [-1.67, +0.10] | 0/0 |
| H09 − SC-5 kanonik (eşit token) [araçlı] | 94.36 | -0.99 | -1.14, -0.76, -1.06 | 19/34 / 20/30 / 27/41 | 0.163 / 0.609 / 0.345 | [-1.84, -0.13] | 0/0 |

## 4. İkincil satırlar (düzeltmesiz, keşifsel)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| H01 − H09 [araçlı] | 95.30 | +0.94 | +1.29, +0.61, +0.91 | 35/18 / 32/24 / 37/25 | 0.028 / 0.35 / 0.162 | [+0.10, +1.79] | —/— |
| H02 − H09 [araçlı] | 95.35 | +0.99 | +1.29, +0.68, +0.99 | 35/18 / 32/23 / 38/25 | 0.028 / 0.281 / 0.131 | [+0.13, +1.84] | —/— |
| H09 − SC-1 kanonik [araçlı] | 94.36 | -0.56 | -0.91, -0.23, -0.53 | 25/37 / 26/29 / 34/41 | 0.162 / 0.787 / 0.488 | [-1.44, +0.30] | —/— |
| H09 − beklenen SC-3 [araçlı] | 94.36 | -0.76 | -0.97, -0.43, -0.89 | — | — | [-1.58, +0.06] | —/— |
| H09 − beklenen SC-5 [araçlı] | 94.36 | -0.95 | -1.15, -0.62, -1.08 | — | — | [-1.79, -0.11] | —/— |
| H07 ToT − H09 [araçlı] | 92.14 | -2.22 | -2.43, -2.81, -1.44 | 25/57 / 24/61 / 35/54 | 0.000618 / 9.4e-05 / 0.0564 | [-3.08, -1.36] | —/— |
| H08 − H09 [araçlı] | 95.10 | +0.73 | +1.21, +0.08, +0.91 | 37/21 / 30/29 / 37/25 | 0.0489 / 1 / 0.162 | [-0.13, +1.59] | —/— |

## 5. Sınıf (tanımlayıcı): **ayırt edilemez (teşhisli: bayrak F5, F6) [araçlı; K5 kararını değiştirmez]**

## 6. Görülmemiş-iyi / mekanik: bayrak ['F5', 'F6'] · F1 {'H09 − SC-3 kanonik (eşit çağrı) [araçlı]': -0.0078, 'H09 − SC-5 kanonik (eşit token) [araçlı]': -0.0099, 'H09 − beklenen SC-3 [araçlı]': -0.0076, 'H09 − beklenen SC-5 [araçlı]': -0.0095} · F2 -0.10 · F5 5 (eşik 5) · F6 İHLAL · kart {'H09_CoT_>+3.5': False, 'test_H09_ort_>0.960': False}

## 7. Mekanizma (seed başına)

| seed | çağrı/problem ort (medyan, p90, maks) | token/problem | araç kullanım | geçerli gözlem | araç hata | ayrıştırma hatası | adım sınırı (acc) | çıkış yolu | boxed | gözlem=gold ∧ yanlış | fiilen araçsız n (acc) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2.6315 (2, 4, 7) | 1926.9 | 0.8362 | 0.8309 | 0.0097 | 0.0219 | 0.0083 (0.8182) | {'parse_finish': 1308, 'generate_finish': 8, 'generate_ham': 3, 'api_hatasi': 0} | 0.9985 | 5/956 | 223 (0.8744) |
| 1 | 2.605 (2, 4, 7) | 1807.0 | 0.8408 | 0.834 | 0.0113 | 0.0195 | 0.0099 (0.7692) | {'parse_finish': 1306, 'generate_finish': 10, 'generate_ham': 3, 'api_hatasi': 0} | 0.9985 | 5/935 | 219 (0.9132) |
| 2 | 2.5861 (2, 4, 7) | 1848.8 | 0.8332 | 0.8302 | 0.0065 | 0.0208 | 0.0068 (0.7778) | {'parse_finish': 1310, 'generate_finish': 7, 'generate_ham': 2, 'api_hatasi': 0} | 0.9977 | 7/935 | 224 (0.8884) |

## 8. Kurgusal hata (§11.6): H09 H-1 1.52 (60/3957), H-1b 0.91; CoT tabanı H-1 1.64. *§11.6 yorum kuralı (v): H09'un H-1 değeri araç gözlemleri baglam (dayanak) sayıldığı için baglam=None tabanıyla (CoT, ToT) DOĞRUDAN KARŞILAŞTIRILAMAZ; H-1b de aracın sonucunu kopyalayan çözümlerde tanım gereği düşer. 'ReAct/araç kurgusal hatayı azalttı' diye yazılmaz.*

## 10. val → test

| satır | val Δ | test Δ | fark |
|---|---|---|---|
| S1 | -2.00 | -0.10 | +1.90 |
| S2 | -1.78 | -0.78 | +1.00 |
| S3 | -2.00 | -0.99 | +1.01 |

*Süre 254.3 s. Hiçbir H09 sonucu K5 kararını, tez cümlesini ya da E1/E2 sınıflarını değiştirmez.*
