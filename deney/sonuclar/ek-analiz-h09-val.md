# EK analiz — H09 ReAct (araçlı), Aile E3 — VAL ek tahlili H09 (keşifsel; Holm uygulanır ama karar vermez)

*ek-analiz-h09-v1 · 2026-10-24T03:25:53 · split `val300` · betik `560356ab66ecc2b0…` · ek_analiz `c706b40716bf7f23…`*

**Araç asimetrisi:** H09 diğer kolların hiçbirinde olmayan bir hesap makinesi aracına erişir; karşılaştırma eşit koşullu değildir ve debate hakkında karar vermez.

## 1. Regresyon: **513/513 eşit** (`sonuclar/_kuru-kosu/k5-analiz.json`)
- Doğrulama (H07 kolu → E3 makinesi, tahlil-ek-val-h07.json): **97/97 eşit** (p_Holm karşılaştırılmaz: aile farklı) · birim test: **GEÇTİ**

## 2. Doğruluk (3 seed; n = 300)

| kol | seed | ort ± std |
|---|---|---|
| CoT | 98.00, 96.67, 97.33 | 97.33 ± 0.67 |
| H01 | 97.33, 97.33, 97.00 | 97.22 ± 0.19 |
| H02 | 97.67, 97.33, 97.00 | 97.33 ± 0.34 |
| H09 | 94.33, 96.33, 95.33 | 95.33 ± 1.00 |
| SC-1 | 96.33, 97.67, 98.00 | 97.33 ± 0.88 |
| SC-3 | 96.67, 97.33, 97.33 | 97.11 ± 0.38 |
| SC-5 | 96.67, 97.33, 98.00 | 97.33 ± 0.67 |
| H07 ToT | 96.00, 94.67, 95.67 | 95.45 ± 0.69 |
| H08 | 97.67, 97.33, 97.00 | 97.33 ± 0.34 |

k eşleşmesi: **k_c = 3, k_t = 5** (bu val kaydından: k_c = round(çağrı/problem), k_t = round(token/problem ÷ 371.5)); çağrı/problem 2.74 (seed [2.7233, 2.6933, 2.8033]), token/problem 1780.1 (seed [1762.5, 1676.4, 1901.5]).

## 3. Aile E3 (m = 3, Holm seed içinde)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| H09 − CoT [araçlı] | 95.33 | -2.00 | -3.67, -0.33, -2.00 | 2/13 / 6/7 / 2/8 | 0.0295 / 1 / 0.228 | [-3.78, -0.33] | 0/1 |
| H09 − SC-3 kanonik (eşit çağrı) [araçlı] | 95.33 | -1.78 | -2.33, -1.00, -2.00 | 3/10 / 3/6 / 3/9 | 0.192 / 1 / 0.228 | [-3.56, -0.22] | 0/0 |
| H09 − SC-5 kanonik (eşit token) [araçlı] | 95.33 | -2.00 | -2.33, -1.00, -2.67 | 3/10 / 3/6 / 2/10 | 0.192 / 1 / 0.13 | [-3.67, -0.44] | 0/0 |

## 4. İkincil satırlar (düzeltmesiz, keşifsel)

| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|---|
| H01 − H09 [araçlı] | 97.22 | +1.89 | +3.00, +1.00, +1.67 | 11/2 / 5/2 / 7/2 | 0.0265 / 0.45 / 0.182 | [+0.33, +3.56] | —/— |
| H02 − H09 [araçlı] | 97.33 | +2.00 | +3.33, +1.00, +1.67 | 11/1 / 5/2 / 7/2 | 0.00937 / 0.45 / 0.182 | [+0.56, +3.67] | —/— |
| H09 − SC-1 kanonik [araçlı] | 95.33 | -2.00 | -2.00, -1.33, -2.67 | 4/10 / 3/7 / 1/9 | 0.181 / 0.343 / 0.0269 | [-3.67, -0.44] | —/— |
| H09 − beklenen SC-3 [araçlı] | 95.33 | -2.08 | -3.08, -1.08, -2.08 | — | — | [-3.68, -0.66] | —/— |
| H09 − beklenen SC-5 [araçlı] | 95.33 | -2.20 | -3.20, -1.20, -2.20 | — | — | [-3.83, -0.77] | —/— |
| H07 ToT − H09 [araçlı] | 95.45 | +0.11 | +1.67, -1.67, +0.33 | 11/6 / 5/10 / 8/7 | 0.332 / 0.302 / 1 | [-1.78, +2.00] | —/— |
| H08 − H09 [araçlı] | 97.33 | +2.00 | +3.33, +1.00, +1.67 | 11/1 / 6/3 / 8/3 | 0.00937 / 0.505 / 0.228 | [+0.44, +3.67] | —/— |

## 5. Sınıf (tanımlayıcı): **ayırt edilemez [araçlı; K5 kararını değiştirmez]**

## 6. Görülmemiş-iyi / mekanik: bayrak yok · F1 {'H09 − SC-3 kanonik (eşit çağrı) [araçlı]': -0.0178, 'H09 − SC-5 kanonik (eşit token) [araçlı]': -0.02, 'H09 − beklenen SC-3 [araçlı]': -0.0208, 'H09 − beklenen SC-5 [araçlı]': -0.022} · F2 -2.00 · F5 0 (eşik 3) · F6 temiz · kart {'H09_CoT_>+3.5': False, 'val_H09_CoT_>+2.34': False}

## 7. Mekanizma (seed başına)

| seed | çağrı/problem ort (medyan, p90, maks) | token/problem | araç kullanım | geçerli gözlem | araç hata | ayrıştırma hatası | adım sınırı (acc) | çıkış yolu | boxed | gözlem=gold ∧ yanlış | fiilen araçsız n (acc) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2.7233 (2.0, 5, 7) | 1762.5 | 0.8833 | 0.88 | 0.004 | 0.0208 | 0.0167 (0.6) | {'parse_finish': 295, 'generate_finish': 2, 'generate_ham': 3, 'api_hatasi': 0} | 0.9933 | 2/230 | 36 (0.8889) |
| 1 | 2.6933 (2.0, 4, 7) | 1676.4 | 0.88 | 0.8733 | 0.008 | 0.0087 | 0.0167 (0.8) | {'parse_finish': 295, 'generate_finish': 4, 'generate_ham': 1, 'api_hatasi': 0} | 0.9967 | 0/230 | 38 (0.9737) |
| 2 | 2.8033 (2.0, 5, 7) | 1901.5 | 0.9 | 0.8967 | 0.0057 | 0.0178 | 0.0267 (0.75) | {'parse_finish': 292, 'generate_finish': 6, 'generate_ham': 2, 'api_hatasi': 0} | 0.9967 | 1/243 | 31 (0.871) |

## 8. Kurgusal hata (§11.6): H09 H-1 1.78 (16/900), H-1b 0.56; CoT tabanı H-1 1.56. *§11.6 yorum kuralı (v): H09'un H-1 değeri araç gözlemleri baglam (dayanak) sayıldığı için baglam=None tabanıyla (CoT, ToT) DOĞRUDAN KARŞILAŞTIRILAMAZ; H-1b de aracın sonucunu kopyalayan çözümlerde tanım gereği düşer. 'ReAct/araç kurgusal hatayı azalttı' diye yazılmaz.*

## 9. Bütçe kapısı 2: P = 137251 (tavan 160000) → **GEÇTİ (P ≤ tavan)**; c̄ = 2.740, kalan 3977, bekleyen ek-test 477. (d) tur × rol ızgarası H09 testinden önce koşulacaksa çağrıları 'bekleyen'e eklenmeli (şef).

*Süre 71.2 s. Hiçbir H09 sonucu K5 kararını, tez cümlesini ya da E1/E2 sınıflarını değiştirmez.*
