# Tahlil — EK KOLLAR test1319 (ikinci açılış; H07 ToT, H04-test, H08, H09 ReAct)

*deney-tahlilci, KARAR/ANALİZ modu · 2026-10-24 · LLM çağrısı yok. Bağlayıcı: `notlar/on-kayit-ek.md` v1.1 (§0–§11).
Kaynaklar: `sonuclar/ek-analiz-test.{md,json}` (= `ek-analiz.{md,json}`; `ek_analiz.py`, 2026-10-24T08:07:13, BİR KEZ), `sonuclar/ek-analiz-h09-test.{md,json}` (= `ek-analiz-h09.{md,json}`; `ek_analiz_h09.py`, 08:12:32, BİR KEZ), `sonuclar/kurgusal-hata-tablosu.md`, `sonuclar/kurgusal-hata.{md,csv,json}`, `sonuclar/ek-test-leaderboard.{md,csv}`.*

> **K5 kararı (B, ANLAŞILDI-GEÇEMEDİ) DEĞİŞMEZ.** Ek kollar test görüldükten sonra, koşumdan önce yazılmış kartlarla eklendi. Test kümesi yalnız bu kollar için ikinci kez açıldı (2026-10-24T02:48:49 → 08:20:31). Aşağıdaki sınıfların hiçbiri K5 çıkışını, K5 eşiklerini ya da K5 tez cümlesini değiştirmez (on-kayit-ek §3, §4, §11.3).

## 0. Süreç ve mekanik doğrulama

1. **Kilit sha256 doğrulaması (analizden önce).** `sha256` alanının 21 girdisinden 20'si birebir eşit. `notlar/on-kayit-ek.md` tam dosya olarak v1.1'dir. Bu yüzden kilitteki v1.0 değeriyle (`46535743…f2bee7`) `| v1.1 |` satırından önceki bayt öneki karşılaştırıldı ve **eşit** bulundu (§11.0). Tam v1.1 değeri `sha256_ek` alanındaki `972a6e0d…` ile **eşit**. `sha256_ek` alanının 19 girdisinin 19'u eşit. Betikler değişmemiş.
2. **Birleştirme.** Her kol × seed için id kümesi 1319, tekrar yok, çakışma 0.
   - ToT, H04-test ve H08 için `scripts/ek_birlestir.py`, H09 için `varyantlar/h09-react/birlestir_h09.py` kullanıldı. S0 = [0:40] + offset 40 parçaları; S1 ve S2 tek parça.
   - Birleşik kayıtlar: `runs/20261024-0806{55,56,57,58,59}_*_birlesik`, `runs/20261024-080700_*_birlesik`.
   - H09 çağrı/problem: 2.632 / 2.605 / 2.586.
3. **Analizler birer kez koştu**: önce `ek_analiz.py`, aynı oturumda `ek_analiz_h09.py`.
   - Komut ön-kayıtlı argümanlarla çalıştı. E1/E2 için `--tot-kt 2 --h08-kt 21`, E3 için `--kc 3 --kt 5` (kilitteki `k_t` ve `k_t_ek` değerleri).
   - K5 regresyonu iki betikte de **338/338 eşit**. K5 mekanik kararı yeniden üretildi: B.
4. **Kurgusal hata raporu** `kurgusal_hata.py` ile üretildi.
   - Kol tanımları `sonuclar/kol-ek-test.json`'dan geldi; ToT, H04-test, H08 ve H09 test kolları eklendi.
   - Önceki val satırları ve K5 test satırları (CoT, SC, H01, H02) **bayt düzeyinde aynı** kaldı. Çapraz denetim 70/70.
   - Bu dosyadaki ToT, H08 ve H09 H-1 değerleri `ek_analiz` tablosuyla aynı: 4.14 / 0.10 / 1.52.
5. **Kilit kapandı.** `sonuclar/K5_TEST_KILIDI_ACIK` dosyası `sonuclar/K5_TEST_KILIDI_KAPANDI_2` adını aldı (2026-10-24T08:20:31). Dosyaya şunlar eklendi: kapanış zamanı, analiz zaman damgaları, birleşik kayıtların `predictions.jsonl` sha256'ları ve 20 analiz dosyası ile betiğin sha256'sı. İlk kapanış dosyası `K5_TEST_KILIDI_KAPANDI`'ye dokunulmadı. Ardından kilit testleri yeniden koşuldu:
   - Kilit-red testleri yeşil: `tur2-ortak/test_ortak.py` 9/9, `h07-tot/test_tot.py` 9/9, `h08-tam-mimari/test_h08.py` 13/13 (`test_test_kilidi_reddeder` dahil), `scripts/test_k5_sarmal_birlestir.py` 15/15 (`kilitsiz_test_reddi` dahil), `scripts/test_ek_birlestir.py` 3/3.
   - `h09-react/test_react.py` 16/17 geçti. Kalan tek hata `kilitli_betikler_degismedi`: test, sha256'ları sabit kodlu `K5_TEST_KILIDI_ACIK` adından okuyor ve kilit kapanınca dosyayı bulamıyor (FileNotFoundError). Bu bir **kilit-red testi değil**. Test dosyası sha256 kilitli olduğu için değiştirilmedi. Aynı denetim elle `K5_TEST_KILIDI_KAPANDI_2`'ye karşı yapıldı: uyuşmayan dosya 0. `test_kilidi` alt testi (kilit-red) **geçti**.

## 1. Test doğruluğu (test1319 × 3 seed; yüzde, ort ± std)

| kol | seed 0 / 1 / 2 | ort ± std | Δ vs CoT [%95 GA] | Δ vs eşit-çağrı SC (kanonik) | Δ vs eşit-token SC (kanonik) | çağrı / token per problem (× CoT token) |
|---|---|---|---|---|---|---|
| CoT (K5) | 94.09 / 94.92 / 94.39 | 94.47 ± 0.42 | — | — | — | 1 / 412 |
| SC-6 / SC-13 (K5) | — | 95.30 / 95.63 | +0.83 / +1.16 | — | — | 6 / 13 |
| H01 (K5) | 95.45 / 95.30 / 95.15 | 95.30 ± 0.15 | +0.83 [+0.28, +1.42] | 0.00 (SC-6) | −0.33 (SC-13) | 6 / 5 172 (12.5×) |
| **H07 ToT** | 91.74 / 91.89 / 92.80 | **92.14 ± 0.57** | **−2.32 [−3.26, −1.39]** | −2.78 (SC-1) | −2.78 (SC-2) | 1 / 680 (1.65×) |
| **H04-test** (H08 ara ürünü) | 95.38 / 94.92 / 95.38 | **95.23 ± 0.27** | +0.76 [+0.20, +1.31] (ikincil) | — | — | 7 / 7 515 (18.2×) |
| **H08** | 95.38 / 94.77 / 95.15 | **95.10 ± 0.31** | **+0.63 [+0.08, +1.21]** | −0.33 [−0.83, +0.13] (SC-8) | −0.53 [−1.04, −0.05] (SC-21) | 8 / 8 463 (20.5×) |
| **H09 ReAct [araçlı]** | 94.16 / 94.69 / 94.24 | **94.36 ± 0.29** | **−0.10 [−0.96, +0.78]** | −0.78 [−1.67, +0.10] (SC-3) | −0.99 [−1.84, −0.13] (SC-5) | 2.61 / 1 861 (4.5×) |

Eşit-bütçe SC değerleri (kanonik): SC-1 = SC-2 94.92, SC-3 95.15, SC-5 95.35, SC-8 95.43, SC-21 95.63.

Test token'ı val'e oranla: ToT 1.09×, H08 1.08×. İkisi de kartın %25 sınırı içinde, SC-k′ satırı gerekmedi. H09 test token'ı val'e oranla 1.05× (1 861 / 1 780).

## 2. Ön-kayıtlı aileler (seed başına McNemar χ²cc, aile içinde Holm)

| aile | satır | Δ ort | b/c (s0; s1; s2) | p_Holm (s0 / s1 / s2) | lehte / aleyhte anlamlı seed |
|---|---|---|---|---|---|
| E1 (m=3) | Q1 ToT − CoT | −2.32 | 31/62; 19/59; 28/49 | 0.0019 / 2e-5 / 0.023 | **0 / 3** |
| | Q2 H01 − ToT | +3.16 | 66/17; 63/18; 51/20 | <1e-6 / 3e-6 / 0.0011 | **3 / 0** |
| | Q3 ToT − SC-2 (eşit token) | −2.78 | 23/67; 23/63; 26/52 | 1e-5 / 3e-5 / 0.0093 | **0 / 3** |
| E2 (m=4) | R1 H08 − CoT | +0.63 | 30/13; 14/16; 21/11 | 0.059 / 0.855 / 0.446 | 0 / 0 |
| | R2 H08 − SC-8 | −0.33 | 13/13; 6/15; 8/12 | 1 / 0.243 / 1 | 0 / 0 |
| | R3 H08 − SC-21 | −0.53 | 10/12; 7/18; 6/14 | 1 / 0.182 / 0.446 | 0 / 0 |
| | R4 H08 − H01 | −0.20 | 5/6; 6/13; 4/4 | 1 / 0.337 / 1 | 0 / 0 |
| E3 (m=3) | S1 H09 − CoT | −0.10 | 35/34; 27/30; 37/39 | 1 / 0.976 / 0.909 | 0 / 0 |
| | S2 H09 − SC-3 | −0.78 | 21/36; 23/29; 32/42 | 0.163 / 0.976 / 0.591 | 0 / 0 |
| | S3 H09 − SC-5 | −0.99 | 19/34; 20/30; 27/41 | 0.163 / 0.609 / 0.345 | 0 / 0 |

**İkincil satırlar (düzeltmesiz):**

| satır | Δ [%95 GA] |
|---|---|
| H04-test − H01 (Critic payı) | −0.08 [−0.35, +0.20] |
| H08 − H04-test (Judge payı) | −0.13 [−0.35, +0.08] |
| H08 − ToT | +2.96 [+2.05, +3.89] |
| H02 − ToT | +3.21 |
| H01 − H09 | +0.94 [+0.10, +1.79] |
| H08 − H09 | +0.73 [−0.13, +1.59] |
| H07 − H09 | −2.22 [−3.08, −1.36] |
| H09 − SC-1 | −0.56 |

## 3. Kart sınıfları (tanımlayıcı)

| kol | sınıf (test) | val sınıfı | not |
|---|---|---|---|
| H07 ToT | **ToT CoT'tan ZAYIF** (Q1 3/3 seed Holm-aleyhte) | ayırt edilemez (yön 3/3 aleyhte) | Yön val ile aynı, büyüklük arttı (−1.89 → −2.32). Platinum'da da 3/3 aleyhte. |
| H08 (R1–R3) | **üstünlük koşulları sağlanmadı** ("TAM MİMARİ ÜSTÜN" değil; şefin kullanıcıya bildirmesi gerekmez) | aynı | R1'in bootstrap GA'sı sıfırı dışlıyor ama 0/3 seed Holm. Bu, K5'teki H01 − CoT örüntüsünün aynısı. |
| H08 (R4) | **ROLLER KATKI VERMEZ** | aynı | R4 −0.20. Critic payı −0.08, Judge payı −0.13; ikisi de GA içinde 0. |
| H09 ReAct [araçlı] | **ayırt edilemez (teşhisli: F5, F6)** | ayırt edilemez | Val'deki −2.00 açığı test'te −0.10'a kapandı. |

## 4. Görülmemiş-iyi ve mekanik bayraklar (§7, §11.7)

- **ToT:** bayrak yok. F1 −2.78, F2 −2.32, F4 net W→C −92, F5 2/27 (eşik 5). F6 temiz: None 0, kırpılma azami 0.99% ≤ %1. Kart eşikleri tetiklenmedi.
- **H08:** bayrak yok. F1 −0.53 / −0.33, F2 +0.63. F4 net W→C +25 (Platinum payı 5/25 = %20 < %50). F5 0. F6 temiz: Judge None 0, Judge kırpılma azami %0.08, t1 kırpılma %0.05, seed/kopya/bayt denetimleri 0. Kart eşikleri tetiklenmedi: Judge payı > +1.5 değil, havuz dışı doğru 2 < 5.
- **H09 — iki bayrak; teşhis edildi, arıza bulunmadı:**
  - **F6 (çağrı düzeyi `length` > %1):** kırpılma oranı s0 1.21%, s1 0.73%, s2 1.14%. Bu durum günlük arıza tablosunda (2026-10-24 08:10) **zaten teşhis edildi, koşumlar GEÇERLİ**. Neden bir tasarım sonucu: kart gereği istemciye `stop` verilmiyor, model sahte `Observation` üretip 4096 token'a kadar devam ediyor. Kullanılan kısım kesme noktasına kadar tam; kesilen çıktı yalnız token israfı. Düzeltme protokol değişikliği olurdu, yapılmadı. Son karar None azami %0.08 ≤ %5.
  - **F5 (havuz dışı doğru = 5, eşik ≥ 5, tam sınırda).** Problemler: test-182, -306, -494, -590, -781. Analizden sonraki teşhis "ek test görüldükten sonra" etiketlidir.
    - (i) **Sızıntı yok.** Üç seed'de `####` geçen 3 kayıt var; hepsi markdown başlığı ve hiçbiri F5 problemi değil.
    - (ii) **Mekanizma araç değil.** Doğru çözümlerin 7 problem-seed'inden 4'ünde araç hiç kullanılmadı (182 ×3, 494, 590).
    - (iii) **Problem tipi.** Beşi de *yorum belirsizliği* tipi: yaş/isim karışıklığı, "kalan yarısı öğleden sonra ve akşama eşit", piramit yüksekliği, ev sahibinin kendini sayması, "diğer ikisi". Dördü Platinum'da etiketi değişmeden duruyor. test-306 Platinum'dan çıkarılmış, yani belirsiz ya da hatalı etiketli olabilir.
    - (iv) **Seed tutarlılığı.** Yalnız 182 ve 306 üç seed'de de doğru, diğerleri 1/3.
    - Sonuç: F5 **gerçek ama eşik sınırında ve zararsız**. ReAct şablonunun çerçevesi bazı belirsiz problemlerde başka bir yorumu seçtiriyor. Bayrak sınıfı değiştirmiyor (S1 −0.10); sınıf "teşhisli" etiketiyle verildi.
- **Test protokol olayı** (günlük 08:12): şef kayıt yapısını incelerken H09 test s0'da tek bir problemin pred/dogru alanı ekrana düştü. Karar etkisi yok, çünkü analiz ön-kayıtlı kurallarla ve bir kez koştu. Makalede beyan edilecek.

## 5. Kırpılma beyanları (makale; düzeltme yapılmadı)

| kol | kırpılma (s0 / s1 / s2) | ön-kayıtlı eşik | durum |
|---|---|---|---|
| H07 ToT | 0.99% / 0.53% / 0.91% (problem düzeyi; birleşik) | ≤ %1 | Geçti. Aşama-3'teki İHLAL yalnız offset-40 parçasının paydasından kaynaklanıyordu (13/1279). Birleşik oran 13/1319 = %0.99. Teşhis: çok-uzmanlı müzakere belirsiz sorularda uzuyor, bazen "Final Answer" tekrar döngüsüne giriyor. Kırpılanlar yanlış sayıldı. |
| H09 ReAct | 1.21% / 0.73% / 1.14% (çağrı düzeyi) | ≤ %1 | F6 bayrağı teşhis edildi, tasarım sonucu (stop yok). Kırpılan çağrılar faturalandı ve token sayılarına dahil. |
| H08 / H04-test | Judge ≤ %0.08, t1 ≤ %0.05, Critic 0 | ≤ %1 | Temiz. |

## 6. Mekanizma (özet)

- **ToT:** Uzman uyumu %95.9–97.2. Uyumlu yanıtların doğruluğu %91.9–92.9, uyumsuzların %82.6–89.2. Çıktı medyanı CoT'un 1.68–1.73 katı.
  - Açığın kaynağı yeni C→W: CoT doğrularında %4.55 (170/3738). W→C %35.6 (78/219); bu oran H01'den yüksek ama yetmiyor.
  - Val bulgusu ("uzmanlar ilk kurulumu onaylayan bir yankı") test'te de geçerli.
- **H08 zinciri (L1 → L2 → L2c → L2cj):** üç seed'de de düz (ör. s0 95.60 → 95.45 → 95.38 → 95.38).
  - Judge 20/3957 kararı ezdi, isabet 6/20. Havuz dışı cevap 8, bunların 2'si doğru.
  - **Yanlış onay 180/189 (%95.2)**: Judge, yanlış çoğunluğu neredeyse hiç düzeltmiyor (val'de 22/23).
  - Oracle gap +1.29 / +1.90 / +1.36: doğru cevap havuzda var ama karar mekanizması onu seçemiyor.
- **H04-test:** Critic yanlış alarmı %1.0–1.5 (46/3760, 56/3741, 37/3743), duyarlılık ≈ %27. Bölünmüş dilimde ajan t0→t1 geçişi C→W 28/85, W→C 40/92 (s0). Critic payı ≈ 0.
- **H09:**
  - Araç kullanımı %83–84, geçerli gözlem %83, araç hatası ≤ %1.1, ayrıştırma hatası ≤ %2.2. Adım sınırına takılan problem oranı ≤ %1, bunlarda doğruluk %77–82. None ≈ 0.
  - "Gözlemde gold var ama karar yanlış" 17/2826 durumda görüldü.
  - Fiilen araçsız çözülen problemler (n ≈ 220/seed) %87–91 doğrulukta. Araç, kurulum ya da okuma hatasını düzeltmiyor.

## 7. Kurgusal hata (§6, §11.6; tanım değişmedi)

| kol | baglam | H-1 (test, 3 seed havuzlu) | H-1b |
|---|---|---|---|
| CoT | None | 1.64% (65/3957) | 1.79% |
| **ToT** | None (karşılaştırılabilir) | **4.14% (164/3957)** [3.57, 4.81] | 1.97% |
| H01 t1 / H04-test t1 | debate kuralı (tanımdan düşer) | ≤ 0.08% / 0.00% | ≈ 0.8–0.9% / ≈ 0.9–1.0% |
| H08 Judge | üç tur-1 çözümü (tanımdan düşer) | 0.10% (4/3957) | 0.33% |
| H09 [araçlı] | gözlemler (CoT ile karşılaştırılamaz) | 1.52% (60/3957) | 0.91% |

- Karşılaştırılabilir taban yalnız baglam = None olan satırlardır. Bu tabanda ToT'nin dayanaksız sayısal öncül oranı CoT'un **2.5 katı**; val'de 2.8 kattı. ToT'de ayrılan uzmanların ifadeleri de sayılıyor (yorum kuralı ii).
- Ön-kayıtlı yorum kuralları gereği "tartışma, Judge ya da araç kurgusal hatayı azalttı" denmez.
- Karar düzeyinde C→W, CoT'a karşı: ToT 4.55%, H09 2.76%, H08 1.07%, H04-test 0.94%.

## 8. Platinum (n = 1209; ikincil, karar vermez)

| kol | doğruluk | sonuç |
|---|---|---|
| ToT | 95.15 | Q1 −2.26 (3/3 aleyhte), Q2 +3.01 (3/3 lehte) |
| H08 | 97.96 | R1 +0.55 (1/3 lehte), R2–R4 0/0 |
| H09 | 97.13 | S1 −0.28, S3 −1.08 (1/3 aleyhte) |
| CoT | 97.41 | — |
| H01 | 98.15 | — |

Tüm satırların yönü tam kümeyle aynı.

## 9. val → test (aşırı ayar işareti)

| satır | val Δ | test Δ | yorum |
|---|---|---|---|
| Q1 ToT − CoT | −1.89 | −2.32 | aynı yön, büyüdü |
| Q2 H01 − ToT | +1.78 | +3.16 | aynı yön, büyüdü |
| R1 H08 − CoT | 0.00 | +0.63 | — |
| R4 H08 − H01 | +0.11 | −0.20 | ≈ 0 |
| Critic payı | +0.22 | −0.08 | ≈ 0 |
| Judge payı | −0.11 | −0.13 | ≈ 0 |
| S1 H09 − CoT | −2.00 | −0.10 | Val açığı kapandı; val300'ün küçük n'i (GA genişliği ≈ 3.4 puan) |
| S3 H09 − SC-5 | −2.00 | −0.99 | — |

Seçim yapılmadı (seçimsiz kural), dolayısıyla val → test düşüşü aşırı ayar işareti sayılmaz.

## 10. H10 ızgara özeti (val300, keşifsel; `sonuclar/izgara-*`, test'e girmedi)

- 3 rol (H01, H04, H06) × R ∈ {1, 2, 3} tur. Tüm satır sınıfları **DÜZ**: R=2 Δ −0.11..+0.11, R=3 Δ −0.22..0.00 (vs R1). Hiçbir seed'de anlamlı fark yok, Holm hepsi 1.
- Görülmemiş-iyi bayrağı yok.
- Ek turlar karar geçişi üretmiyor:
  - Oybirliği t1'den sonra %99–100.
  - 1→2 ve 2→3 geçişlerinde karar C→W / W→C 0–2 arasında.
  - Yanlış cevabını koruma oranı tur ilerledikçe artıyor (51/80 → 66/71 → 72/74).
- Ek tur başına k_t 27–30 SC eşdeğerine çıkıyor; eşit-token SC'ye göre −0.22..−0.33.
- Makale için anlamı: tartışma payı tur sayısıyla açılmıyor. K5 B tezinin "tur ekseni" desteği bu.

## 11. Makale için yeni bulgular (öneri; ek test görüldükten sonra, ön-kayıtlı analizle)

1. **Tek-istem ToT, 8B modelde CoT'un altında kalıyor.** Test1319'da −2.32 puan [−3.26, −1.39], üç seed'de de Holm-anlamlı aleyhte. Token maliyeti 1.65×; açığın tamamı yeni C→W'den (%4.55) geliyor. Dayanaksız sayısal öncül oranı CoT'un 2.5 katı (4.14% vs 1.64%). Du tipi tartışma (H01) bu rakibi üç seed'de de +3.16 puan geçiyor.
2. **Tam Solver + Critic + Judge mimarisi rollerden katkı almıyor.** H08 − H01 −0.20 (ROLLER KATKI VERMEZ). Critic payı −0.08, Judge payı −0.13. Judge yanlış çoğunluğu 189 vakanın 180'inde onaylıyor; ezdiği 20 kararın yalnız 6'sında haklı. Yaklaşık 20× CoT token harcayarak eşit-token SC-21'in 0.53 puan altında kalıyor (GA sıfırı dışlıyor).
3. **Araçlı ReAct (hesap makinesi), araç %84 oranında kullanılsa da CoT'tan ayırt edilemiyor** (−0.10 [−0.96, +0.78]). Eşit-token SC-5'in 0.99 altında. Bu, 8B modelin GSM8K hatalarının aritmetik değil kurulum/okuma hatası olduğunu gösteriyor. *(Araç asimetrisi beyanlı; debate hakkında karar vermez.)*
4. **Hiçbir ek kol eşit-bütçe SC'yi geçmedi.** ToT, H04-test, H08 ve H09 dahil bütün kollar maliyet-doğruluk düzleminde SC-k eğrisinin altında ya da üzerinde kalıyor. Bu, K5 (B) tezini ("kazanç örnekleme + oydan geliyor, tartışma ya da rol yapısından değil") rakip yelpazesinin tamamında doğruluyor.
5. **Tur sayısı ve roller ızgarası val'de düz** (H10: 3 rol × R ≤ 3, 9 hücre, hepsi DÜZ). Ek turlar oybirliğini %99+'ya kilitliyor, kararları değiştirmiyor.
6. **Dürüstlük notları (beyan maddesi).**
   - ToT ve ReAct'te ≈ %1 kırpılma var (ReAct'te stop olmamasından kaynaklanan token israfı).
   - H09 F5 bayrağı eşik sınırında; teşhis edildi, sızıntı yok.
   - Test kaydı incelenirken tek bir problemin doğruluğu görüldü.
   - Test kümesi ikinci kez açıldı ve kapandı. Üçüncü açılış yok.

## 12. Sapma ve beyanlar (bu oturum)

- **Kilit dosyası adı:** on-kayit-ek §3 kapanış adı olarak `sonuclar/EK_TEST_KILIDI_KAPANDI` der. Şef talimatıyla `K5_TEST_KILIDI_KAPANDI_2` kullanıldı (içerik aynı). Fark kilit dosyasının `kapanis.ad_notu` alanında yazılı.
- **Çıktı adları:** betikler ön-kayıtlı adlarla yazdı (`ek-analiz.*`, `ek-analiz-h09.*`); bunlar "bir kez" korumasının dayandığı dosyalardır. Şef talimatındaki `ek-analiz-test.*` ve `ek-analiz-h09-test.*` adları bunların bayt-eş kopyalarıdır.
- **Kurgusal hata adaptörü** (`scripts/kurgusal_hata_ek_test.py`) **ek test görüldükten sonra** yazıldı. Tanım değişikliği yok. Test H08 kayıtları parçalı H04-test koşumlarına dayandığı için `ad_judge`'ın tek-dizin iddiası birleşik kayıtta tutmuyordu. Yeni adaptör `ad_judge`'ın birebir aynısı; tek fark iddianın parça kümesine ve manifestlere karşı yapılması. Kilitli `kurgusal_hata.py` ve `kurgusal_hata_h09.py` değişmedi. Sonuç `ek_analiz` H08 Judge H-1 değeriyle (4/3957) aynı.
- **`test_react.kilitli_betikler_degismedi` kırmızı** (§0.5). Bu kilit-red testi değil; eşdeğer denetim elle yapıldı.
- **Kart Sonuç eklemeleri:** H07, H08 ve H09 kartlarına test satırları **yalnız eklendi**. Eklemeden önceki bayt öneki, kilitteki kart sha256'larıyla **eşit** (doğrulandı). Kartların üst bölümü değişmedi.
- **E2-ab (H05-test)** koşulmadı. §11.8(1) gereği ilk düşen kalemdir; eksik olarak raporlanır.

## 13. Bütçe (runs `metrics.json` toplamı; `*_birlesik` hariç)

| kalem | çağrı | token |
|---|---|---|
| K5 sonuna kadar (56 koşum) | 94 875 | 62.33 M |
| EK val (H07 1 000; H08 1 360, 402 GEÇERSİZ dahil; H04 sonda 12) | 2 372 | 1.76 M |
| EK test (H07 3 977; H04-test 16 068; H08 4 017) | 24 062 | 31.74 M |
| H09 val 2 690 + test 10 370 | 13 060 | 9.16 M |
| H10 ızgara (val) | 15 640 | 39.17 M |
| **runs toplamı (129 koşum)** | **150 009** | **144.16 M** |
| runs dışı (K1 sonda, sıcaklık teşhisi, kirlilik sondası) | ≈ 1 660 | ≈ 0.6 M |
| **PROJE TOPLAMI** | **≈ 151 669** | **≈ 144.8 M** |

- Tavan 160 000 çağrı (`konu.md` (d)); kullanım **%94.8**. %80 uyarısı (128k) aşıldı ve günlükte kayıtlı.
- Bütçe kapısı 2 projeksiyonu 152 724'tü; gerçekleşen ≈ 151.7k.
- Token %48 (300 M tavan).
- `scripts/butce_toplam.py` hâlâ `ValueError` veriyor (`h07-tot-duman-fg` faz eşlemesi yok); toplam elle hesaplandı.
- Yeni koşum planı yok.
