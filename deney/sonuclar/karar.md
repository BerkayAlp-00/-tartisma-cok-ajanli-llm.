# K5 Karar Taslağı — 11.1 Debate · ministral-8b-2512 · GSM8K (deney-tahlilci, mod: karar)

*2026-10-21. Girdi: `sonuclar/k5-analiz.md` ve `k5-analiz.json` (= `k5-test-sayilar.json`, bayt-bayt aynı), `test-leaderboard.md/csv`,
`replikasyon.md`, `ablasyon.csv`, `tahlil-tur1.md`, `tahlil-tur2.md`, `hata-analizi.md`, `altin-ikinci-okuma.md`,
`basarisiz-denemeler.md`, `hipotezler/H01–H06.md`, `notlar/on-kayit-K5.md` v1.0 (sha256 `ba238b42…`), `on-kayit-metrikler.md` v1.0, `konu.md`.*

*Test kilidi bir kez açıldı (2026-10-20 20:54:47) ve kapandı (2026-10-21 03:46:04, `sonuclar/K5_TEST_KILIDI_KAPANDI`). `k5_analiz.py`
(sha256 `719dd4af…`) bir kez koştu (03:41:49). Bu taslak test'e dayalı yeni bir arama, eşik ya da kart değişikliği içermez.
Bu taslakta yeni test hesabı yok. Aşağıdaki "Δ" değerlerinin hepsi k5-analiz'den birebir alındı. Yalnız iki oran (H02 maliyet azalması)
k5-analiz maliyet tablosundan aritmetikle türetildi. Bunlar **"test görüldükten sonra (keşifsel türetim)"** diye işaretlendi.*

*Birim: "puan" = doğrulukta yüzde puan. Δ = 3-seed ortalaması, problem düzeyinde eşleşmiş (seed S ↔ S). GA = problem-bootstrap %95 (B=10 000).*

---

## 0. Seçilen çıkış: **B — ANLAŞILDI, GEÇEMEDİ**

- **Dayanak (mekanik, on-kayit-K5 §5):** A1 ✗ (P1 lehte anlamlı 1/3 seed, P2 0/3, P3 0/3), A2 ✗ (Δ(D−CoT) = +0.83 < +2), A3 ✗ (Δ vs SC-6 = 0.00, vs SC-13 = −0.33), A4 ✓ (F1–F6 bayrağı yok), A5 ✓ (C koşulu yok, CoT test bandı YEŞİL). M1–M8 tablosu eksiksiz → **B**.
- **Seçim yetkisi:** pipeline K5 adım 4 normalde kullanıcıya sorar. `konu.md` "OTONOMİ YETKİSİ" (kullanıcı 2026-10-20, bağlayıcı) bu noktada şefin ön-kayıtlı mekanik kuralı uygulamasını öngörür. Çıkışı **kullanıcı değil, kural + şef** seçti. Makalede de böyle beyan edilmeli. Durup sormayı gerektiren durumların (teşhisli A adayı, ikinci test açılışı, bütçe tavanı, görülmemiş-iyi bayrağı) hiçbiri oluşmadı.
- **Aleyhte anlamlılık:** yok. D, ne CoT'a ne SC'ye karşı ≥2/3 seed'de Holm-aleyhte anlamlı. Bu nedenle §5'in "akran kaynaklı bozulma" kolu zorunlu değil, ama M2–M4 yine de raporlanıyor.

## 1. TEZ cümlesi (B)

> **Ministral-8B'de (ministral-8b-2512, 0-shot CoT, T=0.7) GSM8K test kümesinde Du tartışmasının (3 Solver, 1 tartışma turu, çoğunluk oyu)
> tek-ajan CoT'a karşı küçük kazancı (+0.83 puan; Holm düzeltmeli McNemar'da 3 seed'in yalnız 1'inde anlamlı) tamamen tur-0'daki çok-örnekleme
> ve çoğunluk oyundan gelir (+0.94 puan, GA [+0.40, +1.47]). Tartışma turunun kendi payı ≈ 0'dır (−0.10 puan, GA [−0.48, +0.30]),
> çünkü tartışma doğru ve yanlış kararları yaklaşık eşit oranda yer değiştirir (W→C 22 / C→W 26). Eşit çağrı bütçesinde self-consistency'den
> ayırt edilemez (SC-6'ya karşı 0.00 puan). Eşit token bütçesinde sayısal olarak altında kalır, ama fark anlamlı değil (SC-13'e karşı −0.33 puan,
> GA [−0.78, +0.10], 0/3 seed). Validation'da eklenen rol manipülasyonları (Critic, Judge, inatçılık talimatı) tartışmadan ayırt edilemedi
> (Δ vs H01 ∈ [−0.11, +0.22] puan) ya da öldürüldü. Seçici tartışma (tur-0 oybirliğinde atla) aynı doğruluğu token'ı ≈ %67, çağrıyı ≈ %48 azaltarak verir.
> Ama bu, eşit-token SC'ye karşı bir üstünlük değildir (SC-4'e karşı +0.05 puan).**

**Brief'teki taslağa göre düzeltmeler (k5-analiz'e karşı doğrulandı):**

| Taslak ifade | Doğrulanan değer | Düzeltme |
|---|---|---|
| "kazanç tamamen çok-örnekleme/oy bileşeninden" | L1−L0 = +0.94 ≥ P1 = +0.83; L2−L1 = −0.10 | **Doğru.** Oy bileşeni toplam kazancın %100'ünden fazlası, tartışma turu küçük ve negatif |
| "tartışma turunun kendi payı ≈0/negatif" | −0.10, GA 0'ı içeriyor; val −0.22 | Doğru. "≈ 0 (nokta tahmini negatif, anlamlı değil)" yazılmalı |
| "eşit çağrı bütçesinde SC'ye eşit" | P2 = 0.00 (kanonik), −0.09 (beklenen) | Doğru. "Ayırt edilemez" denmeli (eşitlik kanıtlanmadı, GA [−0.48, +0.45]) |
| "eşit token bütçesinde altında" | P3 = −0.33, GA [−0.78, +0.10], 0/3 seed | **Yumuşatılmalı:** "sayısal olarak altında, anlamlı değil" |
| "rol eklemeleri val'de ayırt edilemedi/öldü" | H04 AYIRT EDİLEMEDİ (+0.22); H05 ÖLDÜR (−0.11); H06 ÖLDÜR(b) (0.00) | Doğru. Bu kartlar **test'e girmedi** (on-kayit §1.3, T4/T5 açılmadı), iddia val'e dayanıyor |
| "seçici debate maliyeti ~%70 düşürür" | Token: test 5172.1 → 1721.6 = **−%66.7**, val −%69.1. Çağrı: 6 → 3.15 = **−%47.5** | **Düzeltilmeli:** "token ≈ %67 (val %69), çağrı ≈ %48". "~%70" yalnız val token'ı için doğru. Test oranları keşifsel türetimdir (maliyet tablosundan aritmetik) |

## 2. Destekleyen kanıtlar (val300 ve test1319)

| Ölçüm | val300 (3 seed) | test1319 (3 seed, bir kez) | Kaynak |
|---|---|---|---|
| CoT (otoriter rakip) | 0.9733 ± 0.0067 | 0.9447 ± 0.0042 | ablasyon L0 / TEST-L0 |
| SC-3 = H01 tur-0 çoğunluğu (L1) | 0.9744 ± 0.0020 | 0.9540 ± 0.0017 | ablasyon L1 / TEST-L1 |
| **H01** Du tartışması, t=1 (L2, D) | 0.9722 ± 0.0019 | **0.9530 ± 0.0015** | L2 / TEST-L2 |
| H02 seçici | 0.9733 (H01 + 0.11) | 0.9535 ± 0.0012 | tahlil-tur1 / TEST-H02 |
| SC-6 / SC-13 kanonik (H01'in k_c / k_t) | Δ(H01−) −0.45 / −0.22 | 0.9530 ± 0.0008 / 0.9563 ± 0.0005 | k5-analiz M8 / §1 |
| **P1** H01 − CoT | −0.11 [−1.56, +1.22], b/c 11/12 | **+0.83** [+0.28, +1.42], b/c 65/32; Holm lehte **1/3** (p_Holm 0.017 / 1.000 / 0.335) | tahlil-tur1 §1.1 / k5 §2 |
| **P2** H01 − SC-6 (eşit çağrı) | −0.45 | **+0.00** [−0.48, +0.45], 35/35, 0/3 | M8 / §2 |
| **P3** H01 − SC-13 (eşit token) | −0.22 | **−0.33** [−0.78, +0.10], 22/35, 0/3 | M8 / §2 |
| L1 − L0 (örnekleme + oy) | +0.11 | **+0.94** [+0.40, +1.47], 67/30 | ablasyon / k5 §3 |
| L2 − L1 (tartışmanın kendi payı) | −0.22 (W→C 2 / C→W 4) | **−0.10** [−0.48, +0.30], 22/26 | ablasyon / k5 §3 |
| H02 − H01 | +0.11 | +0.05 [−0.05, +0.15], 3/1 | k5 §3 |
| H02 − SC-4 (eşit token) | −0.22 | +0.05 [−0.40, +0.51] | M8 |
| H02 − SC-3 (eşit çağrı) | +0.22 | +0.20 [−0.25, +0.63] | M8 |
| Tur 2 (H04 / H05 / H06 − H01) | +0.22 / −0.11 / 0.00; lehte p<0.10 0/3 her biri | test'e girmedi | tahlil-tur2 §1 |
| Maliyet (çağrı ; token/problem) | H01 6 ; 4717 · H02 — ; −%69.1 | CoT 1 ; 412 · H01 6 ; 5172 (12.5×) · H02 3.15 ; 1722 (4.2×) · SC-13 13 ; 5261 | k5 §5 |
| Kırmızı bayrak F1–F6 | — | yok (F1 maks −0.33 < +3; F2 +0.83 < +8; F3 0.9447 < 0.960; F4 pay %24 < %50; F5 0 < 5; F6 temiz) | k5 §8 |

**İstatistik (D2):** P1'de problem-bootstrap GA sıfırı dışlıyor ([+0.28, +1.42]). Ama ön-kayıtlı ölçüt seed başına Holm düzeltmeli McNemar'dır ve yalnız s0'da anlamlı. Ayrıca +2 puanlık pratik eşiğin çok altında. D2 gereği bu kazanç **"anlamlı" diye yazılmaz**. "Küçük, tutarlı yönlü (3/3 seed Δ > 0), ön-kayıtlı ölçütle anlamlı değil" diye yazılır.

## 3. Mekanizma tablosu M1–M8 (özet; tam sayılar k5-analiz §9)

| # | Soru | Test bulgusu | Yorum |
|---|---|---|---|
| M1 | Kazanç oydan mı, tartışmadan mı? | L1−L0 **+0.94** [+0.40, +1.47]; L2−L1 **−0.10** [−0.48, +0.30]; T4 yok | Kazancın tamamı örnekleme + oy. Tartışma turu ≈ 0 |
| M2 | Net ≈ 0 mı, iki yön birbirini mi götürüyor? | Karar düzeyinde CoT'a karşı W→C 65 / C→W 32. SC-6'ya karşı **35 / 35**. SC-13'e karşı 22 / 35. Kayıt içi t0→t1 **22 / 26** | Tartışma kararları yeniden dağıtıyor. Net katkı yok |
| M3 | Ministral vulnerability / recovery | Bölünmüş dilim ajan C→W **%33.3** [28.1, 39.1] (93/279), W→C **%52.2** [46.7, 57.7] (163/312). Oybirliğinde C→W %0.08 (9/10 965) | Etki yalnız bölünmüş dilimde. Orada iki yön de büyük. Oybirliği pratikte dokunulmaz (H02'nin gerekçesi) |
| M4 | Bilgi aktarımı mı, çoğunluğa yapışma mı? | t1 modal benimseme %98.2–98.7. Azınlık uyumu **%79.4** (173/218; val %88) | Güçlü uyumculuk. Tartışma çoğunlukla t0 çoğunluğunu pekiştiriyor |
| M5 | Eşit bütçede SC eğrisine göre konum | H01: eşdeğer SC-k (beklenen) = **5**, 6 çağrı ve 12.5× CoT token'ında. H02: eşdeğer SC-6, 3.15 çağrı ve 4.2× token'da. SC-k eğrisi k≈13'ten sonra düz (0.955–0.957) | Tartışma SC eğrisinin üstüne çıkmıyor. H01 token ekseninde eğrinin altında |
| M6 | Ulaşılabilir kazanç neden < +2? | oracle@30 − CoT = **+3.33** (val +2.34). Oracle gap +1.29…+1.44. CoT 3/3 doğru kümesinde (n=1216) D bozulması 2 / 4 / 5 | Teorik pay var, ama çoğunluk oyu onun ≈ üçte birini topluyor (SC-13 − CoT = +1.16 / +3.33). Tartışma kalan payı açmıyor |
| M7 | Etiket gürültüsüne duyarlılık (Platinum) | P1 +0.74 [+0.30, +1.21] (1/3), P2 0.00, P3 −0.17. L2−L1 +0.08 [−0.22, +0.41] | Sonuç temiz etiketlerde de aynı |
| M8 | val → test tutarlılığı | §4 | İşaret P2, P3, L1−L0, L2−L1 ve H02 satırlarında aynı. P1'de işaret değişiyor (açıklama §4) |

**Kurgusal hata (konu.md ek metriği; ikincil):** D ajanlarında H-1 t0 %1.62–1.67 → t1 %0.03–0.08, H-1b %1.77–1.87 → %0.73–0.88 (CoT tabanı H-1 %1.64, H-1b %1.79).
Tahlil-tur1 §1.8 uyarısı geçerli: t ≥ 1'de akran sayıları "dayanaklı" sayıldığı için H-1 düşüşünün bir kısmı tanımdan geliyor. Bu bir **iyileşme bulgusu olarak yazılmaz**. Ayrıca H-1 tabanı debate'ten önce dosyaya yazılmadı (ön-kayıt sapması, tahlil-tur1 §9 #6).

## 4. Val → test tutarlılığı (M8, aşırı-ayar denetimi)

| Satır | val | test | İşaret | Yorum |
|---|---|---|---|---|
| P1 H01−CoT | −0.11 | +0.83 | **farklı** | Test'te CoT 2.9 puan daha düşük (val ⊂ train kolaylığı). Örnekleme + oyun payı büyüyor (L1−L0 +0.11 → +0.94). Tartışmanın payı iki kümede de ≈ 0 ya da negatif (−0.22 → −0.10). İşaret değişimi **oy bileşeninden** geliyor, tartışmadan değil |
| P2 H01−SC-6 | −0.45 | 0.00 | aynı | |
| P3 H01−SC-13 | −0.22 | −0.33 | aynı | |
| L2−L1 tartışma payı | −0.22 | −0.10 | aynı | Ana mekanizma bulgusu iki kümede de tekrar ediyor |
| H02−H01 | +0.11 | +0.05 | aynı | |
| H02−SC-4 | −0.22 | +0.05 | farklı | İki değer de gürültü içinde (GA 0'ı içeriyor) |

- **Aşırı ayar işareti yok.** Val'de seçilen kol (H01) test'te val'den daha **iyi** göreli sonuç verdi. Seçim yanlılığının beklenen yönü (val'de iyi, test'te düşüş) gözlenmedi.
- k_c/k_t değerleri val'den sabitlendi. Test token'ı val'den %9.7 fazla, bu ≤ %25 olduğu için SC-k′ satırı gerekmedi.

## 5. Platinum ikincil analizi (§3.4; karar vermez)

- **Küme:** `madrylab/gsm8k-platinum` eşlemesi kilitten önce yapıldı. n = 1209; 110 problem çıkarıldı, 10 problem yeniden etiketlendi. CoT Platinum'da 0.9741.
- **Sonuçlar:**
  - P1 +0.74 [+0.30, +1.21], lehte anlamlı 1/3 seed.
  - P2 0.00 [−0.39, +0.39].
  - P3 −0.17 [−0.50, +0.17].
  - L1−L0 +0.66 [+0.25, +1.10].
  - L2−L1 +0.08 [−0.22, +0.41].
  - H02−SC-3 +0.33 [+0.00, +0.69]. Alt sınır sıfıra dayanıyor, düzeltmesiz ve keşifsel. Tek başına iddia edilmez.
- **F4:** D'nin CoT'a karşı net W→C kazancının (33) yalnız 8'i (%24) Platinum'un çıkardığı ya da yeniden etiketlediği 120 problemden geliyor. Eşik %50.
- **Sonuç:** tez etiket gürültüsüne duyarlı değil. Gürültülü etiketler kazancı şişirmiyor, tartışma payının işareti Platinum'da da ≈ 0.

## 6. Üç çıkış için kanıt tablosu (rol gereği; seçilen B)

| Çıkış | Koşul | Durum | Tez taslağı | Katkı özeti |
|---|---|---|---|---|
| A GEÇTİ | P1–P3 ≥2/3 seed Holm-lehte, Δ ≥ +2 (CoT ve SC), bayrak yok | ✗ (A1, A2, A3 tutmadı) | — (uygulanamaz) | — |
| **B ANLAŞILDI-GEÇEMEDİ** ◀ | A değil, C değil, M1–M8 tam | **✓** | §1 | §8 |
| C TEKRARLANAMADI | CoT test bandı SARI-alt / KIRMIZI / ARIZA | ✗ (CoT 0.9447, YEŞİL [0.813, 0.960]) | "Ministral'in tek-ajan CoT'u literatür bandında tekrarlandı. Val'deki SARI (0.9733) val ⊂ train kolaylığıyla açıklanıyor." Bu cümle **makalenin replikasyon bölümüne** girer, çıkış değildir | — |

## 7. Sınırlılıklar (taslak; on-kayit-K5 §8 + bu taslağın ekleri)

1. **Test bir kez açıldı, 3 seed.** Seed başına McNemar düşük güçlü (P1'de b+c ≈ 27–38). +0.5–1 puanlık etkiler bu tasarımda Holm'dan geçmez.
2. **Tek model** (ministral-8b-2512, pinli API) ve **tek veri seti** (GSM8K). qwen3:8b kolu ayrı workspace'te duraklatıldı, burada kanıt değil. Başka modele genelleme yok.
3. **API belirlenimsizliği:** `random_seed` bit-bit tekrarı doğrulanamadı. Seed'ler bağımsız örnek etiketi olarak kullanıldı. Aynı seed'le yeniden koşum aynı çıktıyı garanti etmez.
4. **val300 ⊂ GSM8K train** (val replikasyonu SARI, şef onaylı; otonomi). Val tavanı (oracle@30 − CoT +2.34) val'deki tüm kart kararlarını sıkıştırdı. Kirlilik sondası birebir ezber bulmadı (ROUGE-L val − train_rest 0.0066, p = 0.46).
5. **Kapsam dışı rakipler:** katalogdaki ReAct ve sıfır-örnekli ToT koşulmadı. Otoriter rakip 0-shot CoT, ek kontrol SC. Greedy (T=0) CoT ana kol değil (yalnız train teşhisinde T0 0.945 ≈ T0.7). Literatür değeri 5-shot ve CoT'suz protokolden geliyor, bu yüzden replikasyon bandı yön ve akıl sağlığı kapısıdır.
6. **Araç kullanımı ve ince ayar yok.** Çok turlu tartışma test'te koşulmadı: t=2 yalnız val'de var (L3 +0.11, keşifsel).
7. **H04 maskesi pratikte devreye girmedi:** sayı maskeleme oranı %0.22 (beklenti %5–40). H04 "sızıntısız Critic"i değil, fiilen "okuma-Critic"i sınadı.
8. **H06 karar düzeyinde H01'in aynısı:** 900/900 karar özdeş, Δ = 0.00. Talimat yalnız ajan düzeyini değiştirdi. Kart, karar düzeyinde bilgi taşımıyor.
9. **Altın etiket şüphesi:** val'de iki okuyucunun ortak "güçlü-şüpheli" bulduğu 2 problem var (5515, 5599). Birincil ikili tanımda κ = 0.29, orta+güçlü düzeyde 0.65. Zayıf katman tek okuyucuya dayanıyor. Test'te Platinum bu riski kısmen kapatıyor (§5).
10. **Ön-kayıt sapmaları (beyan):** H-1 tabanı debate'ten önce dosyalanmadı. H05-t0 dalı sonuç görülmeden beyan edildi (SIRALAMA §7). İlk Tur 1 kart onayı otonomi yetkisiyle verildi.
11. **k > 10'da SC havuz örtüşmesi** (SC-13 seed std'si küçük çıkar). k eşleşmesi val token'ından geldi (test token'ı +%9.7).
12. **Test hata kırılımı (`hata_kirilim.py`) önce/sonra koşulmadı.** Betik val300'e sabit kodlu. K6 öncesi açık iş (§9). → **2026-10-21 kapandı:** `scripts/hata_kirilim_test.py` (val betiğine dokunulmadı) → `sonuclar/hata-kirilim-test.{csv,md}`; elle tür etiketi yok, keşifsel kısımlar etiketli.

## 8. Makale için kapsam cümlesi önerisi ve katkı adayları (≤ 4)

**Kapsam cümlesi:**
> "Bu çalışma, tek bir açık-ağırlıklı 8B modelde (ministral-8b-2512; 0-shot CoT, T=0.7, araçsız) GSM8K test kümesinde, üç çözücülü tek turlu
> Du tartışmasının tek-ajan CoT'a karşı kazancını örnekleme-ve-oy ile tartışma-turu bileşenlerine ayrıştırır. Tartışmayı eşit çağrı ve eşit token
> bütçeli self-consistency'ye karşı, test kümesinin ön-kayıtlı tek açılışı ve 3 seed ile konumlandırır. Başka modellere, veri setlerine, çok turlu
> ya da araç destekli tartışmaya ve ReAct/ToT tarzı rakiplere genelleme iddia edilmez."

**Katkı adayları:**
1. **Ön-kayıtlı, bütçe eşleşmiş ayrıştırma.** Test'te tartışmanın CoT'a karşı +0.83 puanlık kazancının tamamı tur-0 örnekleme + oy basamağından gelir (+0.94). Tartışma turunun payı −0.10 [−0.48, +0.30]. Eşit çağrılı SC'ye karşı Δ 0.00.
2. **Akran etkisinin iki yönlü mekanizma ölçümü.** Bölünmüş dilimde ajan W→C %52 ve C→W %33. Oybirliğinde C→W %0.08. Azınlık uyumu %79. Kayıt içi karar geçişleri 22 / 26. Tartışma, oyla zaten kazanılmış kararları yeniden dağıtır.
3. **Rol manipülasyonlarının negatif sonuçları ve başarısızlık mekanizmaları** (val, ön-kayıtlı öldürme kuralları):
   - Okuma-Critic: +0.22, yanlış alarmla 12 yeni C→W.
   - Judge: −0.11, 4/900 ezme, isabet 1/4.
   - İnatçılık talimatı: kararlar özdeş, azınlık uyumu %88 → %66.
   - Hiçbiri tartışmanın W→C / C→W dengesini bozmadı.
4. **Seçici tartışma bir maliyet Pareto noktası, ama SC'ye üstünlük değil.** H01 doğruluğunu token ≈ %67, çağrı ≈ %48 daha azla verir (test, Δ +0.05). Eşit-token SC-4'e karşı +0.05 [−0.40, +0.51]. Maliyet indirimi tartışmaya özgü bir avantaj olarak sunulmamalı.

## 9. Deney kanıt paketi kontrolü (D5) ve K6 öncesi açık işler

| Öğe | Durum | Eksik / K6 öncesi kim |
|---|---|---|
| (1) Deney günlüğü | ✓ (K5 satırı ve bütçe sayacı bu adımda eklendi) | Arıza tablosuna k3 ihlali taşındı (önce tur tablosuna yanlış yazılmıştı) |
| (2) Replikasyon tablosu (literatür ↔ bizim) | ✓ val SARI + test YEŞİL | — |
| (3) Ablasyon | ✓ val L0–L3 + Tur-2 + TEST satırları | — |
| (4) ≥3 seed istatistik | ✓ (val + test, McNemar/Holm/bootstrap) | — |
| (5) Başarısız denemeler | ✓ taslak | **Δ_test sütunu (H01, H02) eklenmedi** → tahlilci/şef. H03–H06 "test'e girmedi" diye işaretlenecek |
| Test hata kırılımı (önce/sonra) | ✓ (2026-10-21, `hata_kirilim_test.py`) | `hata_kirilim.py`'ye test1319 desteği eklenmeli (şu an val300'e sabit kodlu, API'siz). Bu ön-kayıtlı §3.3 adımıdır, keşifsel değildir → deney-yurutucu |
| H01/H02 kartlarına test sonucu satırı | ✗ | deney-yurutucu (kart üstü değişmez, yalnız Sonuç'a ek satır) |

**Kırmızı bayrak sayısı:** 0 (karar etkileyen). Önerilen çıkış **B**, mekanik kurala göre zaten B.
