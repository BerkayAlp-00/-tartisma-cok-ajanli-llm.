# K5 Test Analizi — test1319 × 3 seed (on-kayit-K5 v1.0)

*2026-10-21T03:41:49* · GERÇEK (test1319, bir kez) · `k5_analiz.py` sha256 `719dd4afa74c…` · on-kayıt sha256 `ba238b428bb3…` · split `test1319` (n=1319, sha256 `4088c51b6548…`) · süre 237.9 s

## 0. MEKANİK KARAR (§5): **B (ANLAŞILDI-GEÇEMEDİ)**

| koşul | sonuç |
|---|---|
| A1_her_P_icin_>=2/3_seed_lehte_anlamli_Holm | ✗ |
| A2_delta_D_CoT_>=+2 | ✗ |
| A3_delta_D_SCkc_kt_kanonik_ve_beklenen_>=+2 | ✗ |
| A4_bayrak_yok | ✓ |
| A5_C_kosulu_yok | ✓ |
| C koşulu (bant YEŞİL) | yok |
| bayraklar | yok |
| mekanizma tablosu M1–M8 tam | ✓ |
| aleyhte anlamlı (≥2/3 seed) | False |

Birincil debate kolu D = **H01**; k_c/k_t = [6, 13] (val300 kaydından).

## 1. Doğruluk (seed başına, ort ± std)

| kol | s0 | s1 | s2 | ort ± std |
|---|---|---|---|---|
| CoT | 0.9409 | 0.9492 | 0.9439 | 0.9447 ± 0.0042 |
| H01 | 0.9545 | 0.9530 | 0.9515 | 0.9530 ± 0.0015 |
| H01_t0_SC3 | 0.9560 | 0.9530 | 0.9530 | 0.9540 ± 0.0017 |
| H02 | 0.9545 | 0.9538 | 0.9522 | 0.9535 ± 0.0012 |
| SC-6 | 0.9522 | 0.9538 | 0.9530 | 0.9530 ± 0.0008 |
| SC-13 | 0.9560 | 0.9560 | 0.9568 | 0.9563 ± 0.0005 |
| SC-3 | 0.9530 | 0.9515 | 0.9500 | 0.9515 ± 0.0015 |
| SC-4 | 0.9530 | 0.9522 | 0.9538 | 0.9530 ± 0.0008 |

## 2. Birincil aile (§3.2; Holm m=3 seed içinde; 'lehte anlamlı' = b>c ∧ p_Holm<0.05)

| P | karşılaştırma | Δ s0/s1/s2 (puan) | Δ ort | b/c (seed) | p_χ²cc (seed) | p_Holm (seed) | p_binom (seed) | lehte anlamlı | GA %95 problem | GA iki-düzey |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | H01 − CoT | +1.36 / +0.38 / +0.76 | **+0.83** | 28/10 · 16/11 · 21/11 | 0.006 · 0.441 · 0.112 | 0.017 · 1.000 · 0.335 | 0.005 · 0.442 · 0.110 | 1/3 | [+0.28, +1.42] | [+0.10, +1.72] |
| P2 | H01 − SC-6 kanonik (çağrı) | +0.23 / -0.08 / -0.15 | **+0.00** | 15/12 · 11/12 · 9/11 | 0.700 · 1.000 · 0.823 | 1.000 · 1.000 · 0.823 | 0.701 · 1.000 · 0.824 | 0/3 | [-0.48, +0.45] | [-0.56, +0.58] |
| P3 | H01 − SC-13 kanonik (token) | -0.15 / -0.30 / -0.53 | **-0.33** | 8/10 · 8/12 · 6/13 | 0.814 · 0.502 · 0.169 | 1.000 · 1.000 · 0.337 | 0.815 · 0.503 · 0.167 | 0/3 | [-0.78, +0.10] | [-0.86, +0.18] |

## 3. İkincil satırlar (düzeltmesiz, keşifsel; karar vermez)

| satır | Δ s0/s1/s2 | Δ ort | b/c toplam | GA %95 problem |
|---|---|---|---|---|
| H01 − beklenen SC-6 | +0.07 / -0.09 / -0.24 | -0.09 | (beklenen) | [-0.50, +0.31] |
| H01 − beklenen SC-13 | -0.09 / -0.24 / -0.39 | -0.24 | (beklenen) | [-0.67, +0.18] |
| L1 (H01 tur-0 SC-3) − L0 (CoT) | +1.52 / +0.38 / +0.91 | +0.94 | 67/30 | [+0.40, +1.47] |
| L2 (H01 t=1) − L1 (tur-0 SC-3): tartışmanın kendi payı | -0.15 / +0.00 / -0.15 | -0.10 | 22/26 | [-0.48, +0.30] |
| H02 − H01 | +0.00 / +0.08 / +0.08 | +0.05 | 3/1 | [-0.05, +0.15] |
| H02 − SC-3 kanonik | +0.15 / +0.23 / +0.23 | +0.20 | 35/27 | [-0.25, +0.63] |
| H02 − SC-4 kanonik | +0.15 / +0.15 / -0.15 | +0.05 | 33/31 | [-0.40, +0.51] |
| H02 − beklenen SC-3 | +0.32 / +0.25 / +0.10 | +0.22 | (beklenen) | [-0.18, +0.60] |
| H02 − beklenen SC-4 | +0.26 / +0.19 / +0.04 | +0.16 | (beklenen) | [-0.23, +0.54] |
| H02 − CoT | +1.36 / +0.45 / +0.83 | +0.88 | 66/31 | [+0.35, +1.44] |

Token eşleşmesi: test 5172.1 vs val 4717.0 token/problem (oran 1.0965) → ≤ %25, SC-k′ satırı yok.

### SC-k eğrisi (k = 1..30)

| k | kanonik ort (s0/s1/s2) | beklenen | CoT − beklenen |
|---|---|---|---|
| 1 | 0.9492 (0.9507 / 0.9492 / 0.9477) | 0.9465 | -0.18 |
| 2 | 0.9492 (0.9507 / 0.9492 / 0.9477) | 0.9464 | -0.18 |
| 3 | 0.9515 (0.9530 / 0.9515 / 0.9500) | 0.9513 | -0.66 |
| 4 | 0.9530 (0.9530 / 0.9522 / 0.9538) | 0.9519 | -0.72 |
| 5 | 0.9535 (0.9530 / 0.9545 / 0.9530) | 0.9531 | -0.85 |
| 6 | 0.9530 (0.9522 / 0.9538 / 0.9530) | 0.9538 | -0.92 |
| 7 | 0.9545 (0.9545 / 0.9545 / 0.9545) | 0.9542 | -0.96 |
| 8 | 0.9543 (0.9538 / 0.9545 / 0.9545) | 0.9546 | -0.99 |
| 9 | 0.9553 (0.9545 / 0.9560 / 0.9553) | 0.9549 | -1.02 |
| 10 | 0.9545 (0.9553 / 0.9538 / 0.9545) | 0.9549 | -1.03 |
| 11 | 0.9558 (0.9553 / 0.9560 / 0.9560) | 0.9553 | -1.06 |
| 12 | 0.9555 (0.9553 / 0.9545 / 0.9568) | 0.9552 | -1.05 |
| 13 | 0.9563 (0.9560 / 0.9560 / 0.9568) | 0.9554 | -1.07 |
| 14 | 0.9555 (0.9560 / 0.9553 / 0.9553) | 0.9555 | -1.09 |
| 15 | 0.9560 (0.9568 / 0.9560 / 0.9553) | 0.9556 | -1.09 |
| 16 | 0.9565 (0.9568 / 0.9560 / 0.9568) | 0.9555 | -1.08 |
| 17 | 0.9563 (0.9560 / 0.9553 / 0.9575) | 0.9557 | -1.10 |
| 18 | 0.9563 (0.9560 / 0.9568 / 0.9560) | 0.9557 | -1.10 |
| 19 | 0.9563 (0.9553 / 0.9560 / 0.9575) | 0.9558 | -1.12 |
| 20 | 0.9560 (0.9545 / 0.9568 / 0.9568) | 0.9558 | -1.12 |
| 21 | 0.9563 (0.9553 / 0.9560 / 0.9575) | 0.9559 | -1.12 |
| 22 | 0.9555 (0.9545 / 0.9553 / 0.9568) | 0.9558 | -1.11 |
| 23 | 0.9558 (0.9553 / 0.9560 / 0.9560) | 0.9559 | -1.13 |
| 24 | 0.9560 (0.9553 / 0.9553 / 0.9575) | 0.9559 | -1.12 |
| 25 | 0.9553 (0.9538 / 0.9553 / 0.9568) | 0.9559 | -1.12 |
| 26 | 0.9553 (0.9545 / 0.9553 / 0.9560) | 0.9559 | -1.12 |
| 27 | 0.9553 (0.9538 / 0.9553 / 0.9568) | 0.9558 | -1.12 |
| 28 | 0.9555 (0.9560 / 0.9545 / 0.9560) | 0.9556 | -1.09 |
| 29 | 0.9558 (0.9553 / 0.9553 / 0.9568) | 0.9556 | -1.09 |
| 30 | 0.9553 (0.9553 / 0.9553 / 0.9553) | 0.9553 | -1.06 |

## 4. Geçişler ve mekanizma (§3.3)

**Karar düzeyi (D):**

| kıyas | seed | W→C | C→W | W→C id | C→W id |
|---|---|---|---|---|---|
| vs_CoT | s0 | 28 | 10 | test-1012, test-1050, test-1070, test-1088, test-1147, test-1174, test-1176, test-12, test-209, test-21, test-236, test-293 … | test-1071, test-1119, test-1227, test-1312, test-162, test-242, test-428, test-835, test-951, test-989 |
| vs_CoT | s1 | 16 | 11 | test-1012, test-1046, test-1070, test-1075, test-1147, test-1176, test-1183, test-205, test-242, test-293, test-539, test-62 … | test-1190, test-1192, test-184, test-340, test-353, test-580, test-610, test-777, test-894, test-953, test-968 |
| vs_CoT | s2 | 21 | 11 | test-1012, test-1046, test-1146, test-1176, test-1187, test-12, test-162, test-235, test-236, test-301, test-330, test-423 … | test-1003, test-1035, test-1057, test-1088, test-1192, test-1312, test-184, test-267, test-652, test-901, test-997 |
| vs_CoT | **toplam** | **65** | **32** | | |
| vs_SC6_kanonik | s0 | 15 | 12 | test-1046, test-1050, test-1088, test-1147, test-1176, test-12, test-21, test-235, test-236, test-293, test-75, test-796 … | test-1001, test-1028, test-1071, test-1227, test-242, test-330, test-428, test-547, test-610, test-711, test-87, test-951 |
| vs_SC6_kanonik | s1 | 11 | 12 | test-1012, test-1088, test-1147, test-267, test-330, test-611, test-62, test-780, test-790, test-833, test-926 | test-1035, test-1190, test-1227, test-235, test-236, test-580, test-610, test-711, test-777, test-894, test-953, test-968 |
| vs_SC6_kanonik | s2 | 9 | 11 | test-1147, test-1185, test-12, test-162, test-330, test-515, test-539, test-687, test-989 | test-1003, test-1057, test-1088, test-267, test-371, test-610, test-652, test-711, test-754, test-87, test-901 |
| vs_SC6_kanonik | **toplam** | **35** | **35** | | |
| vs_SC13_kanonik | s0 | 8 | 10 | test-1050, test-1088, test-12, test-235, test-75, test-833, test-894, test-997 | test-1001, test-1028, test-1071, test-1227, test-242, test-330, test-428, test-711, test-87, test-951 |
| vs_SC13_kanonik | s1 | 8 | 12 | test-1088, test-1147, test-330, test-611, test-62, test-790, test-833, test-926 | test-1035, test-1190, test-1227, test-235, test-236, test-547, test-580, test-711, test-777, test-87, test-953, test-968 |
| vs_SC13_kanonik | s2 | 6 | 13 | test-12, test-162, test-515, test-539, test-894, test-989 | test-1003, test-1057, test-267, test-293, test-371, test-610, test-652, test-711, test-754, test-87, test-901, test-926 … |
| vs_SC13_kanonik | **toplam** | **22** | **35** | | |
| kayıt içi t0→t1 | s0 | 8 | 10 | test-1088, test-12, test-539, test-725, test-754, test-796, test-833, test-997 | test-1001, test-1028, test-1035, test-1071, test-1192, test-1227, test-184, test-242, test-428, test-711 |
| kayıt içi t0→t1 | s1 | 10 | 10 | test-1012, test-1147, test-267, test-539, test-611, test-62, test-7, test-754, test-780, test-833 | test-1035, test-1190, test-1227, test-235, test-515, test-580, test-777, test-894, test-953, test-968 |
| kayıt içi t0→t1 | s2 | 4 | 6 | test-1000, test-12, test-162, test-725 | test-1003, test-1057, test-371, test-652, test-75, test-87 |
| kayıt içi t0→t1 | **toplam** | **22** | **26** | | |

**Ajan düzeyi t0→t1 (3 seed toplamı; Wilson %95):**

| dilim | C→W | W→C |
|---|---|---|
| tum | 102/11244 = 0.91% [0.0075, 0.011] | 167/627 = 26.63% [0.2332, 0.3023] |
| oybirligi | 9/10965 = 0.08% [0.0004, 0.0016] | 4/315 = 1.27% [0.0049, 0.0322] |
| bolunmus | 93/279 = 33.33% [0.2806, 0.3906] | 163/312 = 52.24% [0.4671, 0.5773] |

Uyum (t1, modal benimseme): [0.9841, 0.9818, 0.9871]; azınlık uyumu toplam 173/218 = 0.7936.
Oracle (tüm turlar) / gap: s0 0.9674 / +1.29; s1 0.9674 / +1.44; s2 0.9651 / +1.36 · oracle@30 (havuz) 0.978 → oracle@30 − CoT = +3.33.
CoT 3/3 doğru kümesi n=1216; D bozulması s0 2 [0.0005, 0.006]; s1 4 [0.0013, 0.0084]; s2 5 [0.0018, 0.0096].

**H-1 / H-1b (D ajanları; tanım metrikler.py v2.1):**

| seed | tur | H-1 | H-1b |
|---|---|---|---|
| s0 | t0 | 1.64% | 1.87% |
| s0 | t1 | 0.08% | 0.88% |
| s1 | t0 | 1.62% | 1.82% |
| s1 | t1 | 0.08% | 0.83% |
| s2 | t0 | 1.67% | 1.77% |
| s2 | t1 | 0.03% | 0.73% |
CoT tabanı: H-1 1.64%, H-1b 1.79%.

## 5. Maliyet ekseni ve maliyet-doğruluk düzlemi (§3.3, M5)

| kol | çağrı/problem | token/problem (girdi + çıktı) | token / CoT | duvar (s, 3 seed) |
|---|---|---|---|---|
| CoT | 1.0 | 412.3 (98.3 + 314.0) | 1.0 | 1396.8 |
| SC-havuz(10) | 10.0 | 4046.9 (983.1 + 3063.8) | 9.8154 | 14439.3 |
| H01 (t≤1, ana) | 6.0 | 5172.1 (3778.2 + 1393.9) | 12.5445 | 8467.9 |
| H01_t0 (SC-3 iç) | 3.0 | 1217.7 (294.9 + 922.8) | 2.9534 | 0 |
| H02 | 3.1494 | 1721.6 (None + None) | 4.1756 | 0 |

| kol | acc | SC aynı çağrı k → Δ (beklenen) | SC aynı token k (test ölçümü) → Δ | eşdeğer SC-k |
|---|---|---|---|---|
| H01 | 0.9530 | k=6 → -0.08 | k=13 → -0.24 | 5 |
| H02 | 0.9535 | k=3 → +0.22 | k=4 → +0.16 | 6 |

## 6. Kırpılma ve None (rol × tur)

```
{"CoT": {"0": {"none_orani": 0.0, "kirpildi_orani": 0.003, "kalici_hata": 0}, "1": {"none_orani": 0.0, "kirpildi_orani": 0.0045, "kalici_hata": 0}, "2": {"none_orani": 0.0, "kirpildi_orani": 0.0023, "kalici_hata": 0}}, "SC": {"9": {"none_orani_ornek": 0.0, "kirpildi_orani_ornek": 0.0039, "kalici_hata": 0}, "10": {"none_orani_ornek": 0.0, "kirpildi_orani_ornek": 0.0031, "kalici_hata": 0}, "11": {"none_orani_ornek": 0.0, "kirpildi_orani_ornek": 0.003, "kalici_hata": 0}}, "H01": {"0": {"t0_none_ajan": 0.0, "t0_kirpildi_ajan": 0.0023, "t0_karar_none": 0.0, "t1_none_ajan": 0.0, "t1_kirpildi_ajan": 0.0, "t1_karar_none": 0.0, "kalici_hata": 0}, "1": {"t0_none_ajan": 0.0, "t0_kirpildi_ajan": 0.003, "t0_karar_none": 0.0, "t1_none_ajan": 0.0, "t1_kirpildi_ajan": 0.0003, "t1_karar_none": 0.0, "kalici_hata": 0}, "2": {"t0_none_ajan": 0.0, "t0_kirpildi_ajan": 0.0028, "t0_karar_none": 0.0, "t1_none_ajan": 0.0, "t1_kirpildi_ajan": 0.0003, "t1_karar_none": 0.0, "kalici_hata": 0}}}
```

## 7. Platinum (§3.4; ikincil, karar vermez)

Küme: Platinum alt kümesi + Platinum etiketleri · n=1209 · çıkarılan 110 · yeniden etiket 10

| satır | Δ s0/s1/s2 | Δ ort | lehte anlamlı | GA %95 |
|---|---|---|---|---|
| P1 H01 − CoT | +1.49 / +0.08 / +0.66 | +0.74 | 1/3 | [+0.30, +1.21] |
| P2 H01 − SC-6 kanonik (çağrı) | +0.25 / -0.08 / -0.17 | +0.00 | 0/3 | [-0.39, +0.39] |
| P3 H01 − SC-13 kanonik (token) | +0.17 / -0.25 / -0.41 | -0.17 | 0/3 | [-0.50, +0.17] |
| H01 − beklenen SC-6 | +0.23 / -0.27 / -0.11 | -0.05 | — | [-0.35, +0.25] |
| H01 − beklenen SC-13 | +0.07 / -0.42 / -0.26 | -0.20 | — | [-0.52, +0.10] |
| L1 (H01 tur-0 SC-3) − L0 (CoT) | +1.16 / +0.08 / +0.74 | +0.66 | — | [+0.25, +1.10] |
| L2 (H01 t=1) − L1 (tur-0 SC-3): tartışmanın kendi payı | +0.33 / +0.00 / -0.08 | +0.08 | — | [-0.22, +0.41] |
| H02 − H01 | +0.00 / +0.08 / +0.00 | +0.03 | — | [-0.06, +0.11] |
| H02 − SC-3 kanonik | +0.33 / +0.25 / +0.41 | +0.33 | — | [+0.00, +0.69] |
| H02 − SC-4 kanonik | +0.25 / +0.25 / +0.17 | +0.22 | — | [-0.11, +0.58] |
| H02 − beklenen SC-3 | +0.44 / +0.03 / +0.11 | +0.20 | — | [-0.09, +0.48] |
| H02 − beklenen SC-4 | +0.36 / -0.05 / +0.03 | +0.12 | — | [-0.17, +0.40] |
| H02 − CoT | +1.49 / +0.17 / +0.66 | +0.77 | — | [+0.36, +1.21] |
| CoT ort (Platinum etiketleri) | | 0.9741 | | |

## 8. CoT replikasyon bandı (§4.2) ve kırmızı bayraklar (§4.1)

CoT ort **0.9447** → bant **YEŞİL** (ikincil bant [0.832, 0.941] içinde: False; None maks 0.0, kırpılma maks 0.0045).

| bayrak | var mı | ayrıntı |
|---|---|---|
| F1 | yok | `{"deger": {"kanonik_kc": 0.0, "kanonik_kt": -0.0033, "beklenen_kc": -0.0009, "beklenen_kt": -0.0024}, "esik": 0.03}` |
| F2 | yok | `{"deger": 0.0083, "esik": 0.08}` |
| F3 | yok | `{"deger": 0.9447, "esik": 0.96}` |
| F4 | yok | `{"net_wc_toplam": 33, "net_wc_f4_kumesi": 8, "pay": 0.2424, "f4_kume_n": 120, "esik": 0.5}` |
| F5 | yok | `{"n_problem": 0, "esik": 5, "n_havuz_ve_cot_disi": 27, "seed_basina": {"0": 0, "1": 0, "2": 0}}` |
| F6 | yok | `{"son_karar_none_maks": 0.0, "son_karar_none_ihlal": false, "t1_kirpildi_maks": 0.0003, "t1_kirpildi_ihlal": false, "kalici_api_hatasi": 0, "kalici_ihlal": false, "sizinti_ihlal": false, "seed_ihlal": false, "betik_ihlal": false, "val_metrics_ihlal": false}` |

F6 ayrıntı — sızıntı: `{"du_mesaji_kare_isareti_bilgi": 15, "du_mesaji_altin_cozum_metni": 0, "du_mesaji_gsm8k_hesap_notu": 0}`; seed: `{"kesisim": 0, "debate_tekil_seed": 18, "debate_beklenen_tekil": 18, "rol_tekil": 0, "tamam": true}`; betik: `{"cot": {"referans": "runs/20261020-155536_baseline_s0", "sorun": []}, "sc": {"referans": "runs/20261020-160044_sc-havuz_s9", "sorun": []}, "h01": {"referans": "runs/20261020-173927_h01_s0", "sorun": []}}`; val metrics test_ anahtarı: `{"bulunan": [], "atlanan_tur2_dizin": 0}`.

## 9. Mekanizma tablosu M1–M8 (§5)

| # | tam | özet |
|---|---|---|
| M1 | ✓ | `{"L1_eksi_L0": {"nokta": 0.0094, "ci95_problem": [0.004, 0.0147], "ci95_iki_duzey_B2000": [0.0013, 0.0179]}, "L2_eksi_L1": {"nokta": -0.001, "ci95_problem": [-0.0048, 0.003], "ci95_iki_duzey_B2000": [-0.0056, 0.0038]}, "T4_eksi_H01": "T4 yok"}` |
| M2 | ✓ | `{"karar_vs_CoT_ve_SC": {"vs_CoT": {"W→C": 65, "C→W": 32}, "vs_SC6_kanonik": {"W→C": 35, "C→W": 35}, "vs_SC13_kanonik": {"W→C": 22, "C→W": 35}}, "kayit_ici": {"wc": 22, "cw": 26}}` |
| M3 | ✓ | `{"bolunmus": {"cw_n": 93, "cw_payda": 279, "cw_wilson": [0.2806, 0.3906], "wc_n": 163, "wc_payda": 312, "wc_wilson": [0.4671, 0.5773]}, "oybirligi_cw": [9, 10965, [0.0004, 0.0016]]}` |
| M4 | ✓ | `{"modal_benimseme": [0.9841, 0.9818, 0.9871], "azinlik_uyumu": {"pay_payda": [173, 218], "oran": 0.7936}}` |
| M5 | ✓ | `{"konum": {"H01": {"acc": 0.953, "cagri": 6.0, "token": 5172.1, "SC_ayni_cagri_k": 6, "delta_vs_SC_ayni_cagri_beklenen": -0.0008, "SC_ayni_token_k_test_olcumu": 13, "delta_vs_SC_ayni_token_beklenen": -0.0024, "esdeger_SC_k_beklenen": 5}, "H02": {"acc": 0.9535, "cagri": 3.1494, "token": 1721.6, "SC_ayni_cagri_k": 3, "delta_vs_SC_ayni_cagri_beklenen": 0.0022, "SC_ayni_token_k_test_olcumu": 4, "delta_vs_SC_ayni_token_beklenen": 0.0016, "esdeger_SC_k_beklenen": 6}}, "token_orani_vs_cot": {"CoT": 1.0, "SC-havuz(10)": 9.8154, "H01 (t≤1, ana)": 12.5445, "H01_t0 (SC-3 iç)": 2.9534, "H02": 4.1756}, "du` |
| M6 | ✓ | `{"oracle30_eksi_cot": 0.0333, "oracle_gap": {"0": 0.0129, "1": 0.0144, "2": 0.0136}, "cot_3_3_bozulma_ort": 3.6667}` |
| M7 | ✓ | `{"P1": {"delta_ort": 0.0074, "n_seed_lehte_anlamli": 1, "ci": [0.003, 0.0121]}, "P2": {"delta_ort": 0.0, "n_seed_lehte_anlamli": 0, "ci": [-0.0039, 0.0039]}, "P3": {"delta_ort": -0.0017, "n_seed_lehte_anlamli": 0, "ci": [-0.005, 0.0017]}}` |
| M8 | ✓ | `{"P1": {"val": -0.0011, "test": 0.0083, "isaret_ayni": false, "fark_test_eksi_val": 0.0094}, "P2": {"val": -0.0045, "test": 0.0, "isaret_ayni": true, "fark_test_eksi_val": 0.0045}, "P3": {"val": -0.0022, "test": -0.0033, "isaret_ayni": true, "fark_test_eksi_val": -0.0011}, "P2_beklenen": {"val": -0.0033, "test": -0.0009, "isaret_ayni": true, "fark_test_eksi_val": 0.0024}, "P3_beklenen": {"val": -0.0034, "test": -0.0024, "isaret_ayni": true, "fark_test_eksi_val": 0.001}, "H02_vs_H01": {"val": 0.0011, "test": 0.0005, "isaret_ayni": true, "fark_test_eksi_val": -0.0006}, "H02_vs_SC3": {"val": 0.00` |

M8 (val → test Δ, puan):

| satır | val | test | işaret aynı | test − val |
|---|---|---|---|---|
| P1 | -0.11 | +0.83 | False | +0.94 |
| P2 | -0.45 | +0.00 | True | +0.45 |
| P3 | -0.22 | -0.33 | True | -0.11 |
| P2_beklenen | -0.33 | -0.09 | True | +0.24 |
| P3_beklenen | -0.34 | -0.24 | True | +0.10 |
| H02_vs_H01 | +0.11 | +0.05 | True | -0.06 |
| H02_vs_SC3 | +0.22 | +0.20 | True | -0.02 |
| H02_vs_SC4 | -0.22 | +0.05 | False | +0.27 |
| H02_vs_CoT | +0.00 | +0.88 | True | +0.88 |
| L1_vs_L0 | +0.11 | +0.94 | True | +0.83 |
| L2_vs_L1 | -0.22 | -0.10 | True | +0.12 |

*Ayrı adım (§7.6): `scripts/hata_kirilim.py` test kayıtlarında (CoT ve D, önce/sonra).*
