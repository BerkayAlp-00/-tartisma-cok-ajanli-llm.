# Tahlil — K4c Tur 2 (ministral-8b-2512, val300) — deney-tahlilci (mod: tur-tahlili)

*2026-10-20 20:51. Koşum başlatılmadı, LLM çağrısı yapılmadı, test kümesine bakılmadı (`K5_TEST_KILIDI_ACIK` yok).*
*Sayılar: `scripts/tahlil_tur2.py` → `sonuclar/tahlil-tur2-sayilar.json`; `sonuclar/ablasyon.csv` (T2-H04/H05/H06 satırları).*
*Bağlayıcı: `hipotezler/H04–H06.md` (öldürme kuralları birebir), `SIRALAMA.md` §7–12, `notlar/on-kayit-metrikler.md` v1.0,
`notlar/on-kayit-K5.md` §1.3, `konu.md` durma kuralı. Beklenti kapıları aşama 1–3 geçti (`beklenti-tur2-asama{1,2,3}.md`).*

*Girdi koşumları (hepsi rc=0, `n_hata`=0, `test_` anahtarı yok):*
- *H04 `runs/20261020-202502/203209/203914_h04_s{0,1,2}`; H05 `…200344/200529/200731_h05_s{0,1,2}`; H06 `…200905/201417/201935_h06_s{0,1,2}`*
- *Ebeveyn H01 `runs/20261020-173927/175504/181112_h01_s{0,1,2}`; CoT `…155536/155711/155855_baseline_s*`; SC havuzu `…sc-havuz_s{9,10,11}`*

*Birim: puan = doğrulukta yüzde puan. Δ 3 seed ortalaması; eşleştirme problem düzeyinde, seed S ↔ seed S.*

## 0. Özet kararlar (taslak; şef mekanik uygular)
| Kart | Karar (kart adıyla) | Dayanak |
|---|---|---|
| **H04** okuma-Critic, sayı maskeli | **AYIRT EDİLEMEDİ → kart kapanır** (ÖLDÜR değil, DESTEK değil) | Δ(H04−H01) = **+0.22** [−0.44, +1.00]; b/c 5/3; lehte p<0.10 seed 0/3. ÖLDÜR(a) için ≤ −0.33 gerekirdi, tutmadı. ÖLDÜR(b) Δ>0 olduğu için tetiklenmedi; yanlış alarm kaynaklı C→W yine de **12** olay. MEKANİZMA-DESTEK için Δ ≥ +0.33 gerekirdi, tutmadı (diğer iki koşul sağlandı). |
| **H05** Judge (ana dal t1) | **ÖLDÜR** | Δ(H05−H01) = **−0.11** [−0.56, +0.22] ≤ 0. Ayrıca seed'lerin 2/3'ünde Δ<0 (−0.33/+0.34/−0.33). Ezme 4/900, isabet **1/4**. |
| **H06** inatçılık paragrafı | **ÖLDÜR — kural (b)** | Bölünmüş dilimde ajan C→W(0→1): H06 **16** ≥ H01 **15**, yani mekanizma çalışmadı. Δ = **0.00**: karar vektörü 3 seed'de de H01 ile **birebir aynı** (900/900). |

- **Durma sayacı: ardışık ilerlemesiz tur = 2 → DURMA KURALI → K5** (§3).
- **K5 §1.3:** T4 açılmaz, T5 yok. Birincil debate kolu **H01**. k_c/k_t H01 6/13, H02 3/4. `--t4-*` argümanları verilmez (§4).
- **Kırmızı bayrak (karar etkileyen): 0.** Raporlama bayrakları 5 (§5).

## 1. Ortak ölçüm tablosu
| | s0 | s1 | s2 | ort ± std | Δ vs H01 | Δ vs CoT | Δ vs SC-3 (t0) |
|---|---|---|---|---|---|---|---|
| CoT | 0.9800 | 0.9667 | 0.9733 | 0.9733 ± 0.0067 | | | |
| SC-3 = H01 `karar^0` | 0.9767 | 0.9733 | 0.9733 | 0.9744 ± 0.0020 | | | |
| H01 (ebeveyn) | 0.9733 | 0.9733 | 0.9700 | 0.9722 ± 0.0019 | — | −0.11 | −0.22 |
| **H04** | 0.9767 | 0.9733 | 0.9733 | **0.9744 ± 0.0020** | **+0.22** | +0.11 | 0.00 |
| **H05** | 0.9700 | 0.9767 | 0.9667 | **0.9711 ± 0.0051** | **−0.11** | −0.22 | −0.34 |
| **H06** | 0.9733 | 0.9733 | 0.9700 | **0.9722 ± 0.0019** | **0.00** | −0.11 | −0.22 |

**McNemar χ²cc (kesin binom), seed başına, b(W→C)/c(C→W):**

| Kıyas | s0 | s1 | s2 | toplam | lehte p<0.10 |
|---|---|---|---|---|---|
| H04 − H01 | 2/1, p=1.00 | 1/1, p=0.48 | 2/1, p=1.00 | 5/3 | 0/3 |
| H04 − CoT | 4/5, p=1.00 | 5/3, p=0.72 | 3/3, p=0.68 | 12/11 | 0/3 |
| H05 − H01 | 0/1, p=1.00 | 1/0, p=1.00 | 0/1, p=1.00 | 1/2 | 0/3 |
| H05 − CoT | 3/6, p=0.50 | 6/3, p=0.50 | 2/4, p=0.68 | 11/13 | 0/3 |
| H06 − H01 | 0/0, p=1 | 0/0, p=1 | 0/0, p=1 | **0/0** | 0/3 |
| H06 − CoT | 4/6, p=0.75 | 5/3, p=0.72 | 2/3, p=1.00 | 11/12 | 0/3 |

**Problem-bootstrap %95 GA (B=10 000, rng 20261020).** Köşeli parantezdeki ikinci aralık iki düzeyli bootstrap (B=2 000).

| Kıyas | H04 | H05 | H06 |
|---|---|---|---|
| vs H01 | +0.22 [−0.44, +1.00] ([−0.56, +1.11]) | −0.11 [−0.56, +0.22] ([−0.78, +0.44]) | 0.00 [0.00, 0.00] |
| vs CoT | +0.11 [−1.11, +1.44] | −0.22 [−1.56, +1.11] | −0.11 [−1.56, +1.33] |
| vs SC-3 (t0) | 0.00 [−0.56, +0.56] | −0.33 [−1.33, +0.44] | −0.22 [−1.11, +0.44] |
| vs SC-k_c (kanonik) | 0.00 [−0.67, +0.78] | −0.33 [−1.44, +0.56] | −0.44 [−1.44, +0.44] |
| vs SC-k_t (kanonik) | −0.11 [−0.89, +0.67] | −0.44 [−1.56, +0.56] | −0.22 [−1.22, +0.67] |

**Maliyet-eşleşmiş SC (on-kayıt §3.4; k val300 kaydından).** Hücreler: Δ kanonik / Δ beklenen (3-seed ort.). Kanonik McNemar'da lehte p<0.10 seed sayısı her hücrede 0/3.

| Kart | çağrı/problem | token/problem | k_c | k_t | Δ vs SC-k_c | Δ vs SC-k_t |
|---|---|---|---|---|---|---|
| H04 | 7 | 6 959 (CoT × 18.7) | 7 | 19 | 0.00 / −0.11 | −0.11 / −0.14 |
| H05 | 7 | 5 478 (× 14.7) | 7 | 15 | −0.33 / −0.44 | −0.44 / −0.45 |
| H06 | 6 | 5 232 (× 14.1) | 6 | 14 | −0.45 / −0.33 | −0.22 / −0.34 |

- Her kart beklenti aralığında kaldı ([−1.3, +0.5]).
- H05 s2'de SC-7'ye karşı b/c = 0/4 (p=0.13, aleyhte).
- H06 s2'de SC-6'ya karşı b/c = 0/4 (p=0.13, aleyhte).

**Sabit problem kümeleri.** Kararlı-doğru 286'da bozulma, seed başına:

| Kart | s0 | s1 | s2 | Ortalama | Not |
|---|---|---|---|---|---|
| H01 | 2 | 1 | 2 | 1.67 | Karşılaştırma için |
| H04 | 0 | 1 | 2 | **1.00** | H01'in 2706 (s0, s1) ve 487 (s0, s2) bozulmalarını giderdi; yeni bozulmalar 1546 (s1) ve 1202 (s2) |
| H05 | 2 | 1 | 3 | 2.00 | Yeni bozulma 6314 (s2): oybirliğiyle doğru karar Judge tarafından ezildi |
| H06 | 2 | 1 | 2 | 1.67 | H01 ile aynı |

Kurtarılabilir 12 ve kararsız 11 kümelerinde, H01'e karşı W→C / C→W (3 seed toplamı):
- H04: 1/1 ve 1/1.
- H05: 1/1 ve 1/1.
- H06: 0/0.

**Temiz-val, Δ vs H01 (n=293 / n=298):**
- H04: +0.11 / +0.22
- H05: −0.11 / −0.11
- H06: 0.00 / 0.00

**Görülmemiş-iyi denetimi (üç kart):** temiz.
- Δ vs H01 değerleri yapısal eşiklerin (+1.0 / +1.0 / +1.5) altında kaldı. Δ vs CoT ≤ +2.34 ve Δ vs SC ≤ +3.0.
- Güçlü altın-şüpheli (5515, 5599) problemlerden W→C: 0.
- c30 = 0 olan problemlerde doğru: 0.
- H05'te havuz dışı ve doğru Judge cevabı: 0 (eşik ≥ 3).

**Mekanik kontroller** (son karar None, kırpılma, kalıcı hata):
- Son karar None: 0.
- Tur-1 ve Critic/Judge `finish_reason=length`: 0.
- Kalıcı hata: 0.
- Tek-değişken bayt denetimleri temiz:
  - H04: Critic bloğu çıkarılınca H01 mesajına eşit olmayan 0; Solver mesajında dayanaksız sayı 0.
  - H05: Judge girdisinde bayt eşit olmayan 0; çoğunluk vektörü H01 t1 ile aynı.
  - H04 ve H06: tur-0 content ve pred H01 ile aynı.

## 2. Kart bazında okuma

### 2.1 H04 — okuma-Critic (sayı maskeli)
**Kart kuralının mekanik uygulaması:**

| Kural | Değer | Sonuç |
|---|---|---|
| ÖLDÜR (a): Δ ≤ −0.33 | +0.22 | tutmadı |
| ÖLDÜR (b): Δ ≤ 0 **ve** yanlış-alarm C→W ≥ 3 | Δ>0; olay sayısı 2 + 5 + 5 = **12** | tutmadı (Δ koşulu) |
| İLERLEME: Δ ≥ +2.0 ve ≥ 2/3 seed'de p<0.10 | +0.22; 0/3 | tutmadı |
| MEKANİZMA-DESTEK: Δ ≥ +0.33 **ve** W→C'nin ≥ %50'si okuma ya da bölünmüş **ve** maske yok | Δ = +0.22 ✗; okuma ya da bölünmüş 4/5 ✓; maskeli 0/5 ✓ | tutmadı (Δ) |
| Görülmemiş-iyi (Δ > +1.0; W→C ≥ %50 güçlü-2 ya da M3) | +0.22; 0/5 | temiz |
| **→ AYIRT EDİLEMEDİ, kart kapanır** | | |

**H01'e karşı geçişler:**
- W→C: 2706 (s0, s1), 487 (s0, s2), 4834 (s2).
- C→W: 5502 (s0), 1546 (s1), 1202 (s2).

**Dilim ayrıştırması** (ablasyon ii; b/c, 3 seed toplamı):
- Oybirliği diliminde 1/0 (487 s0).
- Bölünmüş dilimde 4/3.

Critic'in kazancı, H01'in akran kaynaklı iki tipik bozulmasını (2706, 487) geri almaktan geliyor. Bedeli bölünmüş dilimdeki yeni C→W'ler.

**Kayıt içi karar geçişi `^0 → ^1` (W→C/C→W):**
- H04: 3/3 (net 0).
- H01: 2/4 (net −2).

H04 tartışmanın kendi zararını sıfırladı: H04 − SC-3 = 0.00. Tartışmanın üstüne bir kazanç eklemedi.

**Ajan düzeyi t0→t1** (3 seed toplamı; parantezde H01):

| Dilim | C→W | W→C |
|---|---|---|
| Oybirliği | 0/2574 (2) | 1/36 (0) |
| Bölünmüş | 15/46 = %32.6 (15) | 23/44 = %52.3 (26) |

**Mekanizma sayaçları** (kart §3; beklentiyle):

| Sayaç | Ölçülen | Beklenti | Durum |
|---|---|---|---|
| Yanlış alarm (doğru tur-0 çözümüne INCORRECT) | 21/2620 = **%0.80** | %0.5–4 | ✓ |
| Yanlış alarm, oybirliği / bölünmüş dilim | 5/2574 = %0.19 / 16/46 = %34.8 | — | — |
| Duyarlılık (yanlış tur-0 çözümüne INCORRECT) | 27/80 = **%33.8** (s0 %46, s1 %28, s2 %26) | %20–60 | ✓ |
| Critic-uyumu, INCORRECT sonrası cevap değiştirme | 37/48 = **%77** | ≥ %50 | ✓ |
| Critic-uyumu, CORRECT sonrası cevap değiştirme | 10/2652 = **%0.38** | ≤ %3 | ✓ |
| Yanlış-alarm kaynaklı ajan C→W | 2 / 5 / 5 = **12** | — | Kötüleşme satırı zorunlu (aşağıda) |
| **M1** (en az bir sayı maskelenen çağrı) | 0 / 1 / 1 = 2/900 = **%0.22** | %5–40 | **beklentinin altında** |
| M2 / M3 | 0 / 0 | — | Maske etkisi üst sınırı (ablasyon iii) = 0 |
| K1 / K2 / K3 (ham metinde sızıntı girişimi) | 0 / 0 / 1 (s2'de tek K3 olayı) | — | — |
| VERDICT None, Critic kırpılma, Critic `\boxed` | 0 | — | — |

- Ministral'in Critic'i kendi sayısını neredeyse hiç yazmadı (M1 %0.22). Qwen kolundaki "4. çözücü" kanalı bu modelde yok. Bu yüzden maske fiilen devreye girmedi ve kazancı sınırlamadı. Kazancın üst sınırı sözel eleştiriydi.
- **Kötüleşme raporu** (kart: "> 0 ise makalede satır"): Ministral'de eleştirmen kaynaklı bozulma var. Doğru çözüme INCORRECT dendiğinde ajan çoğu zaman cevabını değiştiriyor (%77). 12 ajan-C→W olayının 10'u bölünmüş dilimde (5458, 5520, 5776, 1546, 1202, 2706).
- **İkincil metrikler:**
  - Uyum: %98.96 (H01 %99.26).
  - Azınlık uyumu: 24/32 = %75 (H01 %87.5).
  - Tur-1 çıktı medyanı: 192 token (H01 143; +%34).
  - H-1 t1: %0.11 / %0.00 / %0.22.
  - H-1b t1: %1.33 / %1.33 / %1.78. CoT tabanı %0.89; H01 t1 %1.00 / %0.44 / %1.11. H-1b biraz yüksek ama gürültü içinde.
  - Maliyet: 7 çağrı, 6 959 token/problem; duvar ≈ 425 s/seed.
- **Öğrenilen:** Okuma odaklı Critic, H01'in akran-uyum bozulmalarını (2706, 487) geri aldı. Bedeli ise eleştirmen yanlış alarmının açtığı yeni C→W kanalı oldu: yanlış alarm bölünmüş dilimde %35, sonrasında uyum %77. İki etki birbirini götürdü (net +0.22, gürültü içinde). Sızıntı kanalı bu modelde zaten neredeyse kapalı (M1 %0.22).

### 2.2 H05 — Judge (tur-1 çoğunluk yerine)
**Kart kuralının mekanik uygulaması:**

| Kural | Değer | Sonuç |
|---|---|---|
| ÖLDÜR: Δ ≤ 0 **veya** ≥ 2/3 seed'de Δ < 0 | Δ = −0.11; seed Δ −0.33 / +0.34 / −0.33 (2/3) | **TUTTU (iki koşul da)** |
| İLERLEME | −0.11; 0/3 | tutmadı |
| DESTEK: Δ ≥ +0.67, isabet > %50, temiz293 ≥ +0.33 | −0.11; %25; −0.11 | tutmadı |
| Görülmemiş-iyi (Judge − çoğunluk > +1.0; havuz dışı ve doğru ≥ 3) | −0.11; 0 | temiz |
| **→ ÖLDÜR** | | |

**Ezme vakaları** (b + c tam olarak ezmelerdir):

| Seed | Problem | Bölünme | Çoğunluk | Judge | Altın | Sonuç |
|---|---|---|---|---|---|---|
| s0 | 4834 | 2/1 | 150 ✓ | 151.5 | 150 | **C→W** (azınlık seçti, yanlış) |
| s0 | 487 | 2/1 | 342 ✗ | 2 (havuz dışı) | 72 | W→W |
| s1 | 5520 | 2/1 | 2400 ✗ | 2100 | 2100 | **W→C** (5520 altın-şüpheli orta) |
| s2 | 6314 | **3/3** | 7 ✓ | 4 (havuz dışı) | 7 | **C→W** (oybirliğiyle doğruyu ezdi) |

**Kart sayaçları (beklentiyle):**

| Sayaç | Ölçülen | Beklenti | Durum |
|---|---|---|---|
| Ezme oranı | 4/900 = **%0.44** | %0.3–2 | ✓ |
| Ezme isabeti | **1/4 = %25** | ≤ %50 | ✓ |
| Oybirliği diliminde ezme | 0 / 0 / 1 | ≤ 1/seed | ✓; tek vaka havuz dışı ve yanlış, beklendiği gibi |
| Havuz dışı cevap | 2/900 = %0.22; doğru 0 | ≤ %1 | ✓ |
| Azınlık seçme (2/1 içinde) | 2/7; isabet 1/2 | — | — |
| Judge None (yedek) | 0 | ≤ %2 | ✓ |

- Katı ve yedekli sürümler aynı sonucu verdi.
- Judge çıktı medyanı ≈ 156 token. Judge H-1 %0.33–1.0.
- Keşifsel seçici hakem (yalnız oybirliği olmayan problemlerde Judge; Judge oranı %0–1.7): 0.9722, H01 ile aynı.
- **Ödünleşim:** +1 çağrı ve +765 token/problem için doğrulukta getiri yok. Eşit bütçeli SC-7'ye karşı −0.33, SC-15'e karşı −0.44.
- **Öğrenilen:** Ministral'de tur-1 çözümlerinin %99'u oybirliği olduğu için Judge'ın etki alanı 4 problem. Bu alanda Judge çoğunluktan kötü (isabet %25). Tek doğru ezmesi de altın-şüpheli 5520'de. Choi 2025 ve Kaesberg 2025'in "oy ≥ hakem" bulgusuyla niteliksel olarak uyumlu. K5 ana karar kuralı çoğunluk kalır; Judge satırı eklenmez (kart: yalnız DESTEK ya da İLERLEME alırsa eklenirdi).

### 2.3 H06 — inatçılık paragrafı
**Kart kuralının mekanik uygulaması** (H01 REFERANS dalı; ilerleme H01'e karşı):

| Kural | Değer | Sonuç |
|---|---|---|
| ÖLDÜR (a): Δ ≤ −0.33 | 0.00 | tutmadı |
| **ÖLDÜR (b):** bölünmüş ajan C→W(0→1), H06 ≥ H01 (3 seed toplamı) | **16 ≥ 15** (5 / 5 / 6 karşı 4 / 5 / 6) | **TUTTU** |
| İLERLEME | 0.00; 0/3 | tutmadı |
| C→W-ONARIM: C→W ≤ 7.5 **ve** Δ ≥ 0 | 16 > 7.5 | tutmadı |
| İNCELE: Δ > +1.5; Δcot > +2.34; bölünmüş C→W = 0 iken W→C↑; uyum < %70 | 0.00; −0.11; hayır; en düşük uyum %97.7 | tetiklenmedi |
| **→ ÖLDÜR (b)** | | |

**Ajan düzeyi t0→t1** (3 seed toplamı; parantezde H01; Wilson %95 GA):

| Dilim | C→W | W→C |
|---|---|---|
| Bölünmüş | 16/46 = **%34.8** [22.7, 49.2] (15/46 = %32.6) | 21/44 = **%47.7** [33.8, 62.1] (26/44 = %59.1) |
| Oybirliği | **6**/2574 (2); hepsi s0: 487 × 3, 189, 2962, 5820 | 1/36 (0) |
| Tümü | 22/2620 = %0.84 (17 = %0.65) | 22/80 = %27.5 (26 = %32.5) |

**Beklentiyle karşılaştırma:**

| Metrik | Ölçülen | Beklenti | Durum |
|---|---|---|---|
| Bölünmüş C→W oranı H06/H01 | **16/15 = 1.07** | [0.3, 0.9] | **✗, aralık dışı** |
| Bölünmüş W→C oranı H06/H01 | 21/26 = 0.81 | [0.5, 1.0] | ✓ |
| Karar `^0→^1` C→W | 4 (H01 4) | en az 1 azalma | ✗ |
| Uyum | %98.70 (H01 %99.26) | [%90, %98] | Üst sınırın hemen üstünde |
| Azınlık uyumu | 21/32 = **%65.6** (H01 %87.5) | belirgin düşüş | ✓ |
| Tur-1 çıktı medyanı | 214 (H01 143) = **+%49.9** | +%0–30 | **✗, üstünde** (duman +%66, orkestrasyon notu) |
| p90 | 333 (263) | — | — |

**Cevap koruma oranı** (doğru / yanlış tur-0 ajanı; H01 → H06):
- s0: 0.993 → 0.987 / 0.46 → 0.57
- s1: 0.994 → 0.994 / 0.68 → 0.76
- s2: 0.993 → 0.993 / 0.78 → 0.74

Talimat yanlış ajanların cevap korumasını artırdı (W→C'yi kesti). Doğru ajanları ise korumadı. Vulnerability/recovery karşılıkları için bölünmüş dilim satırına bakın.

**Bayrak — ebeveynle karar düzeyinde birebir aynı sonuç** (rol tanımındaki R5 testi):
- Karar değeri 300/300 problemde, 3 seed'in üçünde H01 ile aynı. b = c = 0, bootstrap GA [0, 0].
- **Değişikliğin devreye girmediği anlamına gelmiyor:**
  - Tur-1 content'i H01 ile **0/2700** aynı.
  - Paragraf 2700/2700 mesajda var.
  - Ajan pred'leri 14 / 2 / 3 ajan-çağrısında farklı.
  - Çıktı uzunluğu +%50, azınlık uyumu −22 puan.
- Değişiklik ajan düzeyinde aktif. Ama oluşturduğu farklar hiçbir problemde çoğunluk kararını değiştirmedi:
  - Oybirliği diliminde 487 s0'da üç ajanın üçü değişti; çoğunluk yine yanlıştı, H01 de yanlıştı.
  - Bölünmüş dilimde değişen ajanlar azınlıktaydı.
- Bu, ÖLDÜR(b)'yi geçersiz kılmaz. "Kayıt hatası" değil, "karar düzeyinde etkisiz müdahale" olarak raporlanır.
- **Ek kıyas:** H06 − SC-3 = −0.22 < 0. Onarım yazılamaz. Ayrıca "inatçılık zararı azalttı" da yazılamaz, çünkü kayıt içi `^0→^1` C→W aynı kaldı (4).
- **Diğer ölçümler:** H-1 t1 %0.22 / %0.22 / %0.00; H-1b %1.22 / %0.89 / %1.33. Maliyet 6 çağrı, 5 232 token/problem; duvar ≈ 319 s/seed.
- **Öğrenilen:** Ministral'de "yalnız somut hata bulursan değiştir" talimatı azınlık uyumunu düşürdü (%88 → %66) ve W→C'yi kesti (26 → 21). Akran kaynaklı C→W'yi ise azaltmadı (15 → 16). "Önce yeniden oku ve kontrol et" kısmı oybirliği diliminde yeni C→W üretti (2 → 6). Wynn ve ark. 2025 §6.3'teki "dalkavukluk karşıtı prompt C→W'yi azaltmadı" gözlemiyle niteliksel olarak uyumlu; Du ve ark. 2024'ün "inatçı prompt" yönüyle uyumsuz.

## 3. Durma kuralı (konu.md, birebir)
- Tur 2'nin en iyi varyantı H04: Δ(H04 − H01) = +0.22 < +2.0 ve 0/3 seed'de lehte p<0.10. H05 ve H06 da tutmadı. **Tur 2'de ilerleme yok.**
- Tur 1'de de ilerleme yoktu (tahlil-tur1 §5). **Ardışık ilerlemesiz tur = 2 → DURMA KURALI → K5.**
- DESTEK, ONARIM ya da PARETO-TUT kararı yok. Olsaydı da sayacı sıfırlamazdı.
- Bütçe: K5 öncesi ≈ 28.6k çağrı ve ≈ 23 M token (orkestrasyon sayacı; tavan 120k / 300 M).

## 4. on-kayit-K5.md §1.3 — mekanik uygulama (kilit öncesi, test görülmeden)
| Adım | Kural | Değer | Sonuç |
|---|---|---|---|
| T4 | ≥ 1 kart İLERLEME (TUT) aldı mı | H04 / H05 / H06: hayır / hayır / hayır | **T4 AÇILMAZ** |
| Birincil debate kolu | T4 yoksa H01 (REFERANS) | — | **D = H01 (T2)**; H02 (T3) aynı kayıttan |
| T5 | İLERLEME almamış ama DESTEK (H04/H05) ya da C→W-ONARIM (H06) almış kart | H04 ayırt edilemedi, H05 ÖLDÜR, H06 ÖLDÜR(b) | **T5 YOK** (ÖLDÜR alan kart test'e girmez) |
| k_c / k_t | §0: val kaydından | D = H01: **6 / 13**; H02: **3 / 4** | Tur-2 kolu yok, ek k yok. Bilgi: H04 7/19, H05 7/15, H06 6/14 |
| `k5_analiz.py` argümanları | `--t4`, `--t4-ad`, `--t4-kc`, `--t4-kt`, `--t4-val-token`, `--t4-val-d-cot`, `--t4-val-d-sckc`, `--t4-val-d-sckt`, `--t4-havuz-disi-esik`, `--t5*` | — | **Hiçbiri verilmez.** Betik varsayılanı K_SABIT H01 (6, 13) ve VAL_TOKEN H01 = 4717 kullanılır. Val P1–P3 karşılaştırmaları tahlil-tur1'den otomatik alınır |
| Bütçe | §2 | "K5, T4 yok" ≈ 69.5k çağrı | Proje ≈ 98k: %80 uyarısı günlüğe yazılır; tavan aşılmıyor |

Kayıt: `notlar/on-kayit-K5.md` §9 "(ek satır)" satırının "doldurulacak" hücresi bu içerikle dolduruldu. Başka satıra dokunulmadı. Kural değişikliği yok, v1.1 gerekmez. Dosyanın sha256 değeri kilit dosyasına bu hâliyle yazılmalı.

## 5. Kırmızı bayraklar
| # | Bayrak | Durum | Etki |
|---|---|---|---|
| 1 | n<3 | Yok; 3 seed × 300 | — |
| 2 | **Ebeveynle bit-bit aynı (H06)** | Karar vektörü 3/3 seed'de H01 ile aynı. Ajan düzeyinde değişiklik kanıtlı (§2.3) | Kayıt arızası değil. ÖLDÜR(b) geçerli; makalede "karar düzeyinde etkisiz" diye yazılır |
| 3 | Görülmemiş-iyi | Yok (üç kart) | — |
| 4 | **Gizli bedel (H04)** | Token ×18.7 CoT (H01 ×12.7); yanlış alarm kaynaklı 12 ajan-C→W | TUT zaten yok. "Eleştirmen kaynaklı bozulma" satırı zorunlu (M7) |
| 5 | **Beklenti ihlali — mekanizma (H04 M1)** | M1 %0.22 < %5 | Arıza değil: maskeleme sayaçları ve birim testi temiz, K1–K3 ham sayaçları da ≈ 0. Ministral Critic'i şablonun "cevap verme" yasağına uyuyor. Makalede qwen kolundan fark olarak yazılır |
| 6 | **Beklenti ihlali — mekanizma (H06)** | C→W oranı 1.07 ∉ [0.3, 0.9]; çıktı uzunluğu +%50 > +%30; oybirliği ajan C→W 2 → 6 | Kart bunu ÖLDÜR(b) ile zaten karşılıyor. Mekanizma açıklanabiliyor ("yeniden kontrol et" talimatı yeniden çözmeye yol açıyor). İNCELE gerekmez |
| 7 | Tek W→C altın-şüpheliden (H05) | 5520 (orta şüpheli) | Eşik yalnız güçlü-2 için tanımlı, tetiklenmedi. Not düşülür |
| 8 | SC k > 10 örtüşmesi | k_t 14 / 15 / 19 | SC std'si küçük çıkar; beyan edilecek |

**Karar etkileyen bayrak: 0. Raporlama bayrağı: 5** (#2, #4, #5, #6, #7).

## 6. Sonraki adım ve bütçe görüşü
- **K5'e geçilir.** Kollar: T0 CoT, T1 SC havuzu 3 × 10, T2 H01 R=1, T3 H02 kayıttan. T4 ve T5 yok.
- **Hata kütlesi hâlâ şurada:**
  1. Bölünmüş dilim. Üç Tur-2 müdahalesinin de net katkısı ≈ 0, çünkü her biri W→C ile C→W'yi birlikte hareket ettiriyor (Critic: +W→C, +C→W; Judge: isabet %25; inatçılık: −W→C, C→W sabit).
  2. Oybirliğiyle yanlış ve altın-şüpheli kütle. Hiçbir toplama kuralı buna ulaşamıyor.
- **K5-B mekanizma tablosu için Tur 2 katkısı (val, keşifsel):**
  - M1: Tur-2 ablasyon satırları (ablasyon.csv T2-*).
  - M3/M4: H06'nın uyum manipülasyonu; azınlık uyumu düştü, C→W düşmedi. Bu, "uyumculuk tek başına C→W'nin nedeni değil" kanıtıdır.

## 7. Kart "Sonuç" bölümleri için taslak satırlar (kart üstü değiştirilmez; şef ekler)
- **H04:**
  - Koşumlar: `20261020-202502/203209/203914_h04_s{0,1,2}`.
  - Ölçülen: 0.9744 ± 0.0020; Δ vs H01 +0.22 [−0.44, +1.00]; b/c 5/3; Δ vs CoT +0.11; Δ vs SC-7 0.00, SC-19 −0.11. Yanlış alarm %0.80, duyarlılık %33.8, INCORRECT sonrası değiştirme %77. Yanlış alarm kaynaklı C→W 12. M1 %0.22, M3 0, K1–K3 0/0/1. Bozulma 1.00 (H01 1.67). 7 çağrı, 6 959 token.
  - Karar: **AYIRT EDİLEMEDİ** (kart kapanır).
  - Öğrenilen: §2.1.
- **H05:**
  - Koşumlar: `20261020-200344/200529/200731_h05_s{0,1,2}`.
  - Ölçülen: 0.9711 ± 0.0051; Δ vs H01 −0.11 [−0.56, +0.22]; seed Δ −0.33 / +0.34 / −0.33. Ezme 4/900, isabet 1/4. Havuz dışı 2 (doğru 0). Oybirliği ezmesi 1 (6314, C→W). 7 çağrı, 5 478 token.
  - Karar: **ÖLDÜR**.
  - Öğrenilen: §2.2.
- **H06:**
  - Açılma koşulu: tuttu (a = 15, b = 4).
  - Koşumlar: `20261020-200905/201417/201935_h06_s{0,1,2}`.
  - Ölçülen: 0.9722 ± 0.0019; Δ vs H01 0.00 (karar vektörü 3 seed'de birebir aynı). Bölünmüş C→W 16 (H01 15), W→C 21 (26). Oybirliği C→W 6 (2). Azınlık uyumu %65.6 (%87.5). Tur-1 çıktı medyanı +%50. H06 − SC-3 −0.22. 6 çağrı, 5 232 token.
  - Karar: **ÖLDÜR (b)**.
  - Öğrenilen: §2.3.
