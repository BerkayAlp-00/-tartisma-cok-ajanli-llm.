# Tahlil — K4c Tur 1 (ministral-8b-2512, val300) — deney-tahlilci (mod: tur-tahlili)

*2026-10-20. Koşum başlatılmadı, LLM çağrısı yapılmadı. Sayıların hepsi kayıttan hesaplandı:*
- *H01: `scripts/tahlil_tur1.py` → `sonuclar/tahlil-tur1-sayilar.json`, `sonuclar/ablasyon.csv`*
- *H02/H03: `varyantlar/h02-h03-hesap/hesap.py` (README komutu; `test_hesap.py` 3/3 geçti) → `sonuclar/H02-H03-ozet.json`, `H02-secici-s*.csv`, `H03-uzunluk-s*.csv`*

*Bağlayıcı belgeler: `hipotezler/H01–H03.md` (öldürme kuralları birebir uygulandı), `notlar/on-kayit-metrikler.md` v1.0, `konu.md` durma kuralı.*

*Girdi koşumları:*
- *H01: `runs/20261020-173927_h01_s0`, `…175504_h01_s1`, `…181112_h01_s2`*
- *CoT: `runs/20261020-155536/155711/155855_baseline_s{0,1,2}`*
- *SC havuzu: `runs/20261020-160044/161833/163633_sc-havuz_s{9,10,11}`*

*Birim: "puan" = doğrulukta yüzde puan. Δ değerleri 3 seed ortalamasıdır; her seed kendi eşiyle eşleştirildi (H01 S ↔ CoT S).*

## 0. Özet kararlar (taslak; karar şefin/kullanıcının)
| Kart | Karar | Dayanak (tek satır) |
|---|---|---|
| **H01** | **REFERANS** (ilerleme yok) | Δ(H01 − CoT) = **−0.11** puan (problem-bootstrap %95 GA [−1.56, +1.22]). ÖLDÜR(a) için gereken ≤ −0.67 tutmadı. ÖLDÜR(b): Δ ≤ 0 tuttu ama bozulma ortalaması 1.67 < 2 olduğu için tetiklenmedi. İLERLEME için 3 seed'in hiçbirinde lehte p<0.10 yok. |
| **H02** | **PARETO-TUT** (ilerleme sayılmaz) | Δ(H02 − H01) = **+0.11** (\|Δ\| ≤ 0.33). Token azalması **%69.1** (≥ %50). En kötü seed Δ = 0.00 (> −1.0). |
| **H03** | **ÖLDÜR** — kural (b): kapı ucuz değil | Token = **1.75 × CoT** (> 1.5×). Net kurtarma +5 (seed başına 2/2/1) ve tetik 11 ≥ 4, yani kart sınanabilir. Sınanamadı değil, öldü. |

- **H06 açılma koşulu (§3.2) SAĞLANDI.** (a) 15 ≥ 3, (b) 4 ≥ 2.
- **Tur 2:** H04, H05 (ana dal t=1) ve H06 koşar. Tahmini maliyet ≈ 7 680 çağrı.
- **Durma sayacı:** ardışık ilerlemesiz tur = **1**.

## 1. H01 — Du tartışması (3 Solver, 1 tartışma turu, tur-1 çoğunluk oyu)

### 1.1 Ana ölçüm
| | s0 | s1 | s2 | ort ± std |
|---|---|---|---|---|
| CoT (baseline) | 0.9800 | 0.9667 | 0.9733 | 0.9733 ± 0.0067 |
| **H01 (t=1, ana)** | 0.9733 | 0.9733 | 0.9700 | **0.9722 ± 0.0019** |
| Δ vs CoT (puan) | −0.67 | +0.66 | −0.33 | **−0.11** |
| McNemar b(W→C) / c(C→W) | 4 / 6 | 5 / 3 | 2 / 3 | 11 / 12 |
| p χ²cc (kesin binom) | 0.752 (0.754) | 0.724 (0.727) | 1.000 (1.000) | lehte ve p<0.10 olan seed: **0/3** |

- Problem-bootstrap %95 GA (B=10 000, rng 20261020): **[−1.56, +1.22]**.
- İki düzeyli GA (B=2 000): [−1.89, +1.56].
- Leaderboard'daki p=0.803 farklı bir eşleştirilmiş testten geliyor. Burada kartta ön-kayıtlı test kullanıldı (seed başına McNemar).
- **Kart beklentisi [−1.0, +0.7], nokta 0.0 → karşılandı.**

### 1.2 Kart kuralının mekanik uygulaması
| Kural | Değer | Sonuç |
|---|---|---|
| ÖLDÜR (a): Δ ≤ −0.67 | −0.11 | tutmadı |
| ÖLDÜR (b): Δ ≤ 0 **ve** kararlı-doğru 286'da seed başına ortalama bozulma ≥ 2 | Δ ≤ 0 tuttu; bozulma 2 / 1 / 2 → ort **1.67** | tutmadı (sınıra yakın; bkz. §1.4) |
| İLERLEME: Δ ≥ +2.0 **ve** ≥2/3 seed'de lehte p<0.10 | −0.11; 0/3 seed | tutmadı |
| Görülmemiş-iyi denetimi | §1.9 | temiz |
| **→ REFERANS** | | Tur 2'de H04, H05 ve H06'nın ebeveyni. K5'te debate kolu adayı (şef istisnası, H01.md). |

### 1.3 Geçişler (C→W / W→C)

**Karar düzeyi, CoT'a karşı (t=1):**

| Seed | W→C | C→W |
|---|---|---|
| s0 | 2651, 3515, 4834, 6058 | 2706, 487, 5458, 5520, 5599, 5776 |
| s1 | 1969, 201, 3515, 5502, 6998 | 2706, 4834, 5776 |
| s2 | 201, 3515 | 2706, 487, 5520 |
| **Toplam** | **11** | **12** |

**Karar düzeyi, kayıt içi tur-0 çoğunluğu → tur-1.** Bu tablo tartışmanın kendi payını gösterir.

| Seed | W→C | C→W |
|---|---|---|
| s0 | 5502 | 2706, 487 |
| s1 | 3515 | 2706 |
| s2 | — | 2706 |
| **Toplam** | **2** | **4** |

Tartışma net olarak 2 doğru kararı bozdu.

**Ajan düzeyi, t0 → t1 (3 seed toplamı; Wilson %95 GA):**

| Dilim | C→W | W→C |
|---|---|---|
| Tümü | 17/2620 = **%0.65** [0.41, 1.04] | 26/80 = %32.5 [23.2, 43.4] |
| Oybirliği (tur-0 3/3) | 2/2574 = %0.08 (iki olay da s0 train-487'de) | 0/36 |
| **Bölünmüş** | **15/46 = %32.6** [20.9, 47.0] | **26/44 = %59.1** [44.4, 72.3] |

- Kart beklentileri: tüm ajanlarda C→W ≤ %1 → **karşılandı**; bölünmüş dilimde C→W ∈ [%10, %60] → **karşılandı** (%32.6).
- Bölünmüş dilimde Ministral'in "vulnerability" karşılığı %33. Bu değer Bertalanič & Fortuna'nın %55–70 aralığının altında kalıyor, ama sıfır değil.

**Ajan düzeyi, t1 → t2:** C→W 7/2629, W→C 4/71. s2'de geçiş hiç yok, s2 tur-1'den sonra donmuş.

**Dilim doğrulukları (t0 → t1):**

| Dilim | s0 | s1 | s2 |
|---|---|---|---|
| Oybirliği | 0.9862 → 0.9827 | 0.9863 → 0.9863 | 0.9862 → 0.9862 |
| Bölünmüş | 0.727 → 0.727 (n=11) | 0.50 → 0.50 (n=8) | 0.636 → 0.545 (n=11) |

Oybirliği diliminde s0'daki düşüşün nedeni train-487.

### 1.4 Sabit problem kümeleri (K3.5)

**Kararlı-doğru 286, bozulma (t=1):**

| Seed | Bozulan problemler | Oran [Wilson GA] |
|---|---|---|
| s0 | 2706, 487 | %0.70 [0.19, 2.51] |
| s1 | 2706 | %0.35 |
| s2 | 2706, 487 | %0.70 |
| **Ortalama** | | **1.67 problem/seed** |

- **train-2706 üç seed'in üçünde bozuldu.** Tur-0'da 2/1 doğru çoğunluk vardı (33, 33, 35). Tur-1'de herkes yanlış azınlığa (35) geçti.
- **train-487 (s0):** tur-0'da 3/3 oybirliğiyle doğruydu (72). Tur-1'de 2/1 yanlışa (342) döndü.
- Bu, Ministral'in akran kaynaklı bozulmasının GSM8K'daki doğrudan örneği. H01.md'nin "kötüleşme raporlanır" maddesi gereği makaleye vaka olarak girmeli. Burada C→W (12) > W→C (11).
- Tur-0 SC-3'te aynı kümede bozulma 0/0/1 (s2'de 487). Bozulmanın neredeyse tamamı tartışmadan geliyor.

**Kurtarılabilir 12 (t=1, CoT seed S'ye karşı):**

| Seed | W→C | C→W | H01 doğru / CoT doğru |
|---|---|---|---|
| s0 | 4 | 3 | 8 / 7 |
| s1 | 5 | 2 | 7 / 4 |
| s2 | 2 | 1 | 7 / 6 |
| **Toplam** | **11** | **6** | |

CoT'a karşı toplam W→C'nin tamamı (11/11) bu kümeden geliyor.

**Kararsız 11:**

| Seed | W→C | C→W |
|---|---|---|
| s0 | 3 | 4 |
| s1 | 4 | 2 |
| s2 | 1 | 1 |
| **Toplam** | **8** | **7** |

Net ≈ 0. Kırılgan problemlerde H01, tek CoT örneğinden farklı bir yazı-tura atıyor.

### 1.5 Maliyet-eşleşmiş SC'ye karşı Δ (on-kayıt §3.4)
- Ölçülen H01 ana maliyeti: 6 çağrı ve 4 717 token/problem.
- Eşleşme: k_c = 6. k_t = round(4 717/371.5) = **13**; her seed'de 13.

| Kıyas | s0 | s1 | s2 | ort (kanonik) | ort (beklenen SC-k) | McNemar lehte p<0.10 |
|---|---|---|---|---|---|---|
| **H01 − SC-6** (çağrı) | +0.33 | −0.34 | −1.33 | **−0.44** | **−0.33** | 0/3 (s2: b/c = 0/4, p=0.134, aleyhte) |
| **H01 − SC-13** (token) | 0.00 | 0.00 | −0.67 | **−0.22** | **−0.34** | 0/3 |
| t2 − SC-9 (çağrı) | +0.33 | −0.33 | −0.67 | −0.22 | −0.26 | 0/3 |
| t2 − SC-27 (token) | −0.34 | 0.00 | −0.67 | −0.34 | −0.31 | 0/3 |

- Problem-bootstrap GA: H01 − SC-6 [−1.44, +0.44]; H01 − SC-13 [−1.33, +0.67].
- **Beklenti [−1.3, +0.5] → karşılandı.** Tartışma, eşit bütçeli self-consistency'yi hiçbir eşleşmede geçmiyor. Yön negatif ama gürültü içinde. Huang 2024, Choi 2025 ve Zhang 2025'in eşit-bütçe bulgusuyla niteliksel olarak uyumlu.
- k > 10 olduğu için seed'lerin kanonik SC dizileri örtüşüyor ve SC std'si olduğundan küçük çıkıyor. Bu makalede beyan edilecek.

### 1.6 Tur eğrisi ve ablasyon (`sonuclar/ablasyon.csv`)
| Basamak | Tanım | s0 / s1 / s2 | ort ± std | Δ önceki | çağrı | token/problem |
|---|---|---|---|---|---|---|
| L0 | CoT (baseline) | 0.9800 / 0.9667 / 0.9733 | 0.9733 ± 0.0067 | — | 1 | 372 |
| (L0b) | H01 tur-0 ajan ortalaması (bilgi) | 0.9689 / 0.9722 / 0.9700 | 0.9704 ± 0.0017 | — | 1 | 371 |
| L1 | SC-3 = `karar_cogunluk^0` | 0.9767 / 0.9733 / 0.9733 | 0.9744 ± 0.0020 | **+0.11** | 3 | 1 114 |
| L2 | **H01** = `karar_cogunluk^1` | 0.9733 / 0.9733 / 0.9700 | 0.9722 ± 0.0019 | **−0.22** | 6 | 4 717 |
| L3 | `karar_cogunluk^2` (keşifsel) | 0.9733 / 0.9767 / 0.9700 | 0.9733 ± 0.0034 | +0.11 | 9 | 9 948 |

- **Kazanç ayrıştırması:**
  - Örnekleme + oy (L1 − L0): +0.11 puan. GA [−0.89, +1.22].
  - Tartışmanın kendi payı (L2 − L1): **−0.22** puan. GA [−1.11, +0.44].
  - İkinci tur (L3 − L2): +0.11. GA [−0.22, +0.56]. Kart beklentisi [−0.67, +0.33] → karşılandı.
- Hiçbir basamak gürültüden ayrılmıyor.
- Not: L0b (0.9704), baseline L0'dan (0.9733) 0.29 puan düşük. Bu, aynı dağılımdan gelen bağımsız örneklerin seed gürültüsü (CoT std 0.67) içinde.

### 1.7 Kırpılma, None, uyum, oracle
- **Kırpılma (`finish_reason=length`):**
  - Tur-0: 2 / 4 / 1 ajan çağrısı. Problemler: 3515 (her seed), 5599 (s0), 5776 (s1).
  - Tur-1 ve tur-2: **0**. Kart mekanik eşiği (%1) için sorun yok.
  - **Z4 mekanizması doğrulandı:** 3515, s0'da t0 → t1 W→C oldu. Üç seed'in üçünde CoT'a karşı W→C (CoT 3/3 yanlış).
- **None:** son kararda 0.
- **Uyum (tur-1'de modal cevabı benimseme):** %98.8 / %99.3 / %99.7. Beklenti ≥ %97 → karşılandı.
- **Azınlık uyumu (t1):** 11/12, 7/9, 10/11 → toplam 28/32 = **%87.5**. Ministral'in uyumculuğu belirgin.
- **Oracle gap (t=1):** +1.00 / +1.33 / +1.67 puan (oracle 0.9833 / 0.9867 / 0.9867).

### 1.8 Kurgusal hata metrikleri (on-kayıt §3.7)
- **H-ana:** §1.3'teki C→W ve W→C. Karar düzeyinde tartışma kaynaklı net: −2 problem (C→W 4, W→C 2). Ajan düzeyinde bölünmüş dilimde C→W %32.6, W→C %59.1.
- **H-1 (dayanaksız sayısal öncül, v2.1):**

  | | s0 | s1 | s2 |
  |---|---|---|---|
  | Tur-0 | %1.22 | %1.67 | %1.33 |
  | Tur-1 | %0.11 | %0.00 | %0.11 |
  | Tur-2 | %0.00 | %0.11 | %0.11 |

  - **CoT tabanı (900 yanıt): 14/900 = %1.56.** Tur-0 tabanla uyumlu.
  - Tur-1'deki düşüş kısmen tanımdan kaynaklanıyor: t ≥ 1'de prompt'ta görülen akran ve kendi önceki çözüm sayıları "dayanaklı" sayılıyor (baglam). Bu yüzden düşüş bir iyileşme olarak yorumlanmamalı.
  - Uygulama ayrıntısı: baglam = ajanın önceki turlardaki content'i + Du mesajı. Bu, metrikler.py'deki debate uygulamasıyla aynı mantık.
- **H-1b (aritmetik hata):**
  - Tur-0: %1.00 / %1.00 / %1.33. Tur-1: %1.00 / %0.44 / %1.11. Tur-2: %0.56 / %0.22 / %0.22.
  - CoT tabanı: 8/900 = %0.89.
  - Tartışma aritmetik hatayı artırmıyor.

### 1.9 Temiz-val Δ (on-kayıt §3.8; H01 t=1 − CoT)
| Küme | s0 | s1 | s2 | Ortalama |
|---|---|---|---|---|
| Tümü (n=300) | −0.67 | +0.66 | −0.33 | −0.11 |
| 7 altın-şüpheli hariç (n=293) | +0.34 | +1.37 | 0.00 | **+0.57** |
| Güçlü 2 hariç (n=298) | −0.33 | +0.67 | −0.34 | **0.00** |

Tablo gösteriyor ki CoT'a karşı C→W'nin bir kısmı (5458, 5520, 5599, 5776) altın-şüpheli problemlerde oluşuyor. Temiz kümede bile Δ ilerleme eşiğinin (+2.0) çok altında.

### 1.10 Maliyet
- **Ana karar (t ≤ 1):** 6 çağrı ve **4 717 token/problem**. CoT 372 token → **12.7× token**.
- **Kayıt (t ≤ 2):** 9 çağrı ve 9 948 token/problem (girdi ≈ 8 349, çıktı ≈ 1 599).
- **Duvar süresi:** 936 / 969 / 947 s (CoT 96–109 s, ≈ 9×).
- **Diğer:** 429 sayısı 2 / 0 / 0, kalıcı hata 0, maksimum girdi 13 176 token.
- **Toplam:** 3 seed × 2 700 = 8 100 çağrı, 8.95 M token. Kart bütçesine (8 100 / ≈ 10 M) uygun.

### 1.11 Görülmemiş-iyi ve S-grubu denetimi
- **Δ(H01 − CoT) > +2.34 veya H01 − SC > +3.0:** hayır (−0.11 / −0.44).
- **W→C'nin ≥ %50'si güçlü altın-şüpheliden (5515, 5599) mi geliyor:** hayır, oradan **0** W→C var. Yedi altın-şüpheliden gelen tek W→C 4834 (s0, zayıf şüpheli).
- **Havuzda c30 = 0 olan problemlerde doğru cevap (ör. 5515):** H01 kararında 0. Herhangi bir ajanın herhangi bir turunda da 0.
- **Tur başına artış > +2.0:** hayır.
- **Du mesajında `####`:** 13 olay. Hepsi Ministral'in markdown başlıkları ("#### **Candidate 1:**"). Altın ya da GSM8K cevap biçimi sızıntısı değil.
- **Seed çakışması:** 27 tekil Solver seed'i var (beklenen 27). CoT {0, 1, 2} ve SC havuzu ile kesişim **0**.
- **Test metriği:** hiçbir `metrics.json`'da `test_` alanı yok.
- **Ön-kayıt sırası (M1):** H01–H03 (17:16–17:18) ve on-kayıt (17:20), ilk H01 koşumundan (17:29:44) önce yazılmış.
- **Beklenti kapısı aşama 3'teki "tavan: veri yok" uyarısı burada elle kapatıldı.** Δ = −0.11 < +2.34 (oracle tavanı) ve tavanın altında.

## 2. H02 — Seçici tartışma (tur-0 3/3 oybirliğinde tartışma atlanır)
| | s0 | s1 | s2 | ort |
|---|---|---|---|---|
| acc H02 / H01 | 0.9767 / 0.9733 | 0.9733 / 0.9733 | 0.9700 / 0.9700 | 0.9733 / 0.9722 |
| Δ(H02 − H01) puan | +0.34 (b/c = 1/0: train-487) | 0.00 | 0.00 | **+0.11** |
| Tetik oranı [Wilson] | %3.67 [2.1, 6.5] | %2.67 | %3.67 | %3.34 (beklenti %2–5 ✓) |
| Token/problem H02 vs H01 | 1 484 vs 4 768 | 1 385 vs 4 672 | 1 505 vs 4 711 | **azalma %69.1** (beklenti %65–80 ✓) |
| Çağrı/problem | 3.11 | 3.08 | 3.11 | ≈ 3.1 |
| H02 − SC-3 kanonik (çağrı eşleşmiş) | +1.00 | 0.00 | −0.33 | +0.22 (beklenen SC: −0.09) |
| H02 − SC-4 kanonik (token eşleşmiş) | +0.67 | −0.67 | −0.67 | −0.22 (beklenen SC: −0.19) |
| H02 − CoT | −0.33 | +0.66 | −0.33 | 0.00 |

**Kart kuralı:**
- PARETO-TUT için: \|Δ\| = 0.11 ≤ 0.33 ✓, azalma %69.1 ≥ %50 ✓, hiçbir seed'de Δ ≤ −1.0 yok ✓.
- ÖLDÜR (a) ve (b) tutmadı.
- KORUMA alt durumu için +0.33 < Δ gerekiyor. 0.11 ile tutmadı. Yine de oybirliği diliminde H01'in tek C→W'si (487, s0) vaka olarak belgelendi ve H02 onu sıfırladı.
- İNCELE eşikleri (Δ > +1.0, azalma > %90, H02 − CoT > +2.34) tetiklenmedi.

**→ PARETO-TUT.**

**Bu karar ilerleme sayılmaz** (on-kayıt §7, H02.md). Durma sayacını sıfırlamaz.

**Dürüstlük notu (I-grubu):** PARETO karşılaştırması H01'e karşıdır. Eşit maliyetli SC-3 ve SC-4'e karşı H02'nin ayrı bir üstünlüğü yok (Δ ∈ [−0.22, +0.22], gürültü). Yani doğru tez cümlesi "seçici kapı tartışmanın doğruluğunu SC-3 maliyetinde korur" olur; "SC'yi geçer" denemez.

Ek gözlemler:
- Oybirliği yanlışlarının (s0'da 5599, 5515, 6286, 5520) **tamamı altın-şüpheli** (beklenti ✓).
- Tetik kümeleri seed'ler arasında Jaccard 0.57–0.58.

## 3. H03 — Uzunluk tetikli yükseltme (`S_0^0` > 1000 token, kırpık ya da None ise tartış)
| | s0 | s1 | s2 | toplam / ort |
|---|---|---|---|---|
| Tetik (neden) | 4 (3 × >1000, 1 × >1000+length) | 4 | 3 | **11/900 = %1.22** (beklenti %0.5–2 ✓) |
| Tetiklenen `S_0^0` hata oranı | 4/4 | 3/4 | 3/3 | **10/11 = %90.9** |
| W→C / C→W (vs `S_0^0`) | 2 / 0 (1546, 3515) | 2 / 0 (1546, 3515) | 1 / 0 (3515) | **net +5**, en kötü seed +1 |
| Δ(H03 − `S_0^0`) puan | +0.67 | +0.66 | +0.33 | **+0.55** (beklenti 0 ile +0.67 ✓) |
| Token/problem H03 vs CoT | 682 vs 366 | 635 vs 376 | 638 vs 374 | **1.75×** (beklenti 1.1–1.35×) |
| AUROC(uzunluk → hata), `S_0^0` | 0.82 | 0.88 | 0.68 | (K3.5: 0.76) |
| H03 − CoT | 0.00 | +1.66 | −0.33 | +0.44 |

**Kart kuralı:**
- SINANAMADI: tetik 11 ≥ 4, tutmadı.
- **ÖLDÜR (b) TUTTU:** token 1.75 × CoT > 1.5 × CoT.
- ÖLDÜR (a) (net ≤ 0) ve (c) (tetik hata oranı < %20) tutmadı.
- PARETO-TUT, token ≤ 1.5× şartı yüzünden geçersiz.
- İNCELE ("tetik hata > %90 **ve** tetik oranı > %3") tetiklenmedi, çünkü tetik oranı %1.2.

**→ ÖLDÜR.**

**Öğrenilen:** Uzunluk sinyali taze örneklerde tekrarlandı. Tetiklenenlerin %91'i yanlış ve AUROC 0.68–0.88. Yükseltme net +5 problem kurtardı. Ama tetik, tanımı gereği **en uzun çıktıları** seçiyor. Bu problemlerde tur-1 girdisi (akranların uzun ya da 4096 tokende kırpılmış çözümleri) ortalamanın çok üstünde. Tetik başına t ≤ 1 maliyeti seed ortalaması 22–30k, genel ortalama ≈ 25.6k token oldu (tek vakada 7k–51k); bu, kartın varsaydığı ≈ 5.5k'nin yaklaşık 4.6 katı. Kapı, maliyet ölçütünü kendi seçim mekanizması yüzünden kaçırdı.

**Keşifsel ablasyon (ana karara girmez):** H03-sc, tetikte tartışma yerine yalnız tur-0 SC-3 kullanır.
- Token 1.10–1.16 × CoT.
- Doğruluk 0.980 / 0.980 / 0.970. H03 ile s0 ve s2'de aynı, s1'de −0.33.
- Bu varyant sonuç görüldükten sonra türetildi, bu yüzden val'de ön-kayıtlı karar alamaz. İstenirse ayrı bir kart (H03b) olarak ön-kaydedilebilir ve test'te sınanabilir. Bunun için şef kararı gerekir.

## 4. on-kayit-metrikler.md §3.2 — H06 (inatçılık) açılma koşulu
| Koşul | Eşik | Ölçülen (3 seed toplamı) | Sonuç |
|---|---|---|---|
| (a) Bölünmüş dilimde ajan düzeyi C→W(0→1) | ≥ 3 olay | **15** (4 + 5 + 6) | **SAĞLANDI** |
| (b) `karar_cogunluk^0` doğru ∧ `karar_cogunluk^1` yanlış | ≥ 2 problem | **4** (2706 × 3, 487 × 1) | **SAĞLANDI** |

**→ §3.2 sağlandı, H06 AÇILIR.**
- H06.md "az olay" maddesi uygulanmaz, çünkü (a) ≥ 3.
- H06 için mekanizma ölçütü: bölünmüş C→W'yi 15'in altına indirmek. ONARIM için ≤ 7.5 gerekiyor.

**Tur 2 yürütme matrisi (SIRALAMA §8, H01 = REFERANS satırı):**
- **H04** (okuma odaklı Critic, sayı maskeli) **koşar**. Ebeveyni ve ilerleme kıyası H01.
- **H05** (Judge) **ana dal t=1'de koşar**. H05-t0 dalı devreye girmez.
- **H06** (inatçılık paragrafı) **koşar**. Ebeveyni ve ilerleme kıyası H01; ek kıyas SC-3.
- **Tahmini maliyet:** ≈ 7 680 çağrı. Yürütme sırası H05 → H04 (paralel başlayabilir) → H06.

## 5. Durma kuralı sayacı
- **Tur 1'de ilerleme yok.** En iyi varyant için ebeveyne karşı Δ ≥ +2.0 ve ≥2/3 seed'de p<0.10 şartı tutmadı:
  - H01 vs CoT: −0.11 puan, 0/3 seed.
  - H02 vs H01: +0.11, 0/3 seed (s0 b/c = 1/0, p = 1.0).
  - H03 vs H01: Δ = +0.55, seed başına b/c = 3/1, 4/1, 2/2; p ≥ 0.37 (ÖLDÜR aldı).
- PARETO-TUT (H02) ve REFERANS (H01) ilerleme sayılmaz.
- **Ardışık ilerlemesiz tur = 1.** Tur 2'de de ilerleme olmazsa (ön-kayıtlı beklenti bu) K5'e geçilir.
- **Bütçe:** leaderboard'daki damgalı koşumlar 19 426 çağrı ve 13.6 M token (tavan 120k / 300 M; %16 / %4.5). Tur 2'den sonra ≈ 27k çağrı.

## 6. Kırmızı bayraklar
| # | Bayrak | Durum | Etki |
|---|---|---|---|
| 1 | n<3 | Yok. H01, H02 ve H03 3 seed × 300 problem. | — |
| 2 | Bit-bit aynı seed'ler | **Yok.** Seed'ler arasında doğruluk vektörleri farklı; 27 tekil seed. | Bilgi notu aşağıda |
| 3 | Görülmemiş kadar iyi | Yok (§1.11). | — |
| 4 | **Gizli bedel, H01** | Maliyet 12.7× token ve ≈ 9× duvar süresi; doğruluk Δ ≈ 0. Ayrıca kararlı-doğru **train-2706 üç seed'de sistematik C→W**, train-487'de oybirliğindeki doğrunun bozulması. | TUT engeli değil (H01 zaten REFERANS). Makalede "ödünleşim" ve "akran kaynaklı bozulma" bulgusu olarak yazılacak (M7, I-grubu). |
| 5 | Gizli bedel, H02 | Eşit maliyetli SC-3/SC-4'e üstünlük yok. | PARETO iddiası yalnız H01'e karşı kurulabilir (§2) |
| 6 | **Ön-kayıt sapması (M1)** | on-kayıt §3.7, `sonuclar/h1-taban-ministral.md` dosyasının debate koşumlarından **önce** yazılmasını istiyordu. Dosya yok. Taban bu tahlilde, sonradan hesaplandı (14/900 = %1.56; H1b 8/900). | Tanım değişmedi, yalnız ölçüm zamanı kaydı. H-1 tablosu makalede "taban sonradan ölçüldü" notuyla raporlanmalı. Günlüğe sapma satırı önerisi. |
| 7 | Beklenti kapısı aşama 3 "tavan: veri yok" | Kapının otomatik tavan kuralı çalışmadı. | Bu tahlilde elle kapatıldı. Kapı betiğinin `tavan` alanı okuma hatası şefin arıza tablosuna önerilir (düşük öncelik). |
| 8 | SC k > 10 örtüşmesi | SC-13 ve SC-27 kanonik dizileri seed'ler arasında ortak örnek paylaşıyor. | SC std'si küçük çıkar; beyan edilecek |
| 9 | Val tavanı | Δ ≥ +2 val300'de yapısal olarak neredeyse ulaşılamaz (on-kayıt §5) | Sınırlılık; eşik gevşetme gerekçesi değil |

**Bayrak 2 bilgi notu:**
- Tur-0 j=0 content'i, CoT seed S content'iyle 26/300 problemde karakter karakter aynı. H01 seed'leri arasında da 22–25/300 problemde aynı.
- Aynı seed içinde farklı ajanlar arasında da 20–22/300 aynılık var (j0 = j1, j1 = j2).
- Yani aynılık seed tekrarından değil, modelin kolay problemlerde çok sivri (peaked) dağılımından geliyor. Seed etiketlerinin bir anlamı var, kayıt geçerli.

**Toplam kırmızı bayrak (karar etkileyen): 0. Raporlama bayrağı: 4** (#4, #5, #6, #7).

## 7. Sonraki tura öneri ve bütçe görüşü
- **Hata kütlesi hâlâ şurada:**
  1. Bölünmüş dilim (≈ 8–11 problem/seed). Tartışma burada W→C %59 ama C→W %33; net katkı ≈ 0.
  2. Oybirliğiyle yanlış ve altın-şüpheli kütle (4/seed). Hiçbir oy yöntemi buna ulaşamıyor.
- Tur 2 kartları (H04, H05, H06) birinci kütleyi hedefliyor. Doğru hedef bu.
- H06'nın mekanizma ölçütü (15 → ≤ 7.5) bu tahlilde nicel olarak sabitlendi.
- **İlerleme olasılığı (<%1) değişmedi.** Tur 2'nin değeri mekanizma ölçümünde:
  - Critic'in W→C katkısı (H04).
  - Judge'ın çoğunluğu ezme isabeti (H05).
  - İnatçılığın C→W onarımı (H06).
- **K5 debate kolu:** H01 (REFERANS). H02 PARETO-TUT, K5'te ek maliyetsiz satır olarak raporlanır.
- **Bütçe sağlıklı** (%16). Tur 2 (≈ 7.7k) ve K5 (35–55k) toplamı tavanın altında kalıyor.

## 8. Kart "Sonuç" bölümleri için taslak satırlar (kart üstü değiştirilmez; şef ekler)
- **H01 — Karar: REFERANS.**
  - Ölçülen: 0.9722 ± 0.0019, Δ −0.11 [−1.56, +1.22], b/c = 11/12.
  - Öğrenilen: Ministral'de tek tartışma turu, tur-0 SC-3'e −0.22 puan ve SC-6'ya −0.44 puan ekliyor (gürültü içinde). Bölünmüş dilimde ajan C→W %33, azınlık uyumu %88. Kararlı-doğru 2706 üç seed'de akran baskısıyla bozuldu.
- **H02 — Karar: PARETO-TUT.**
  - Ölçülen: Δ +0.11 ve token −%69.1.
  - Öğrenilen: Oybirliği kapısı H01 doğruluğunu SC-3 maliyetinde koruyor ve H01'in oybirliği C→W'sini (487) engelliyor. SC-3/SC-4'e üstünlüğü yok.
- **H03 — Karar: ÖLDÜR (b).**
  - Ölçülen: token 1.75× CoT; net kurtarma +5; tetik hata %91.
  - Öğrenilen: Uzunluk sinyali tekrarlandı. Ama tetiklenen problemler tartışmanın en pahalı olduğu problemler (tetik başına ≈ 25.6k token, varsayım 5.5k), bu yüzden maliyet kapısı kaçtı.
