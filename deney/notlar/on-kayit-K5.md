# Ön-Kayıt — K5 Test Protokolü (test1319 × 3 seed, bir kez) — v1.0

*Statü: **BAĞLAYICI**. Yazıldı: **2026-10-20 20:05** (deney-tahlilci, karar modu hazırlığı).*

*Yazım koşulları:*
- *Test kilidi kapalıyken yazıldı. `sonuclar/K5_TEST_KILIDI_ACIK` dosyası yok.*
- *Tur 2 (H04/H05/H06) koşarken yazıldı. `runs/*h04*`, `*h05*`, `*h06*` ve Tur 2 tahlili **okunmadı**.*
- *Test kümesinin içeriğine ve hiçbir test sayısına bakılmadı.*
- *M1 kanıtı: bu dosyanın mtime'ı < kilit dosyasının mtime'ı < ilk `*-test` koşumunun `config.baslangic` alanı.*

*Bu dosyadan sonra değişiklik yalnız yeni sürümle yapılır (v1.1 …). Değişiklik gerekçesiyle ve **test açılmadan önce** yazılır. Test açıldıktan sonraki her değişiklik makalede "test görüldükten sonra" diye beyan edilir (D1).*

*Bağlayıcı üst belgeler (çelişkide üstteki geçerlidir):*
1. `konu.md` OTONOMİ yetkisi ve bütçe.
2. `notlar/on-kayit-metrikler.md` v1.0: tanımlar, §3.4 SC, §4 testler, Holm.
3. `sonuclar/replikasyon.md`: ön-kayıtlı K5 koşulu.
4. `hipotezler/H01–H06.md` ve `SIRALAMA.md` (Tur 1 ve Tur 2).
5. Skill: `dongu-pipeline.md` §K5, `deney-sozlesmesi.md` §K5 (D1–D5) ve M4/M5/M8.

Bu dosya bu tanımların hiçbirini değiştirmez. Yalnız K5'e özgü boşlukları doldurur: kollar, havuz, bütçe, sıra, kesinti ve gizlilik.

---

## 0. Sabitler (tüm test kollarında aynı)
- **Model ve örnekleme:**
  - Model `ministral-8b-2512`, pinli.
  - T=0.7, top_p=0.95, max_tokens=4096. Thinking yok, sistem prompt'u yok.
  - Tek kaynak `scripts/llm_istemci.py`. sha256 değeri kilit dosyasına yazılır.
- **Prompt ve değerlendirme:**
  - Tur-0 prompt'u `cot-v1` (sha1 73476251…6520).
  - Çıkarıcı ve doğruluk: `degerlendir.py`; |pred − gold| < 1e-6. Ayrıştırılamayan cevap yanlış sayılır.
- **Veri:** `data/splits/test1319.jsonl` (sha256 `4088c51b…c210c`, 0444). Tüm 1319 problem kullanılır, alt küme seçilmez.
- **Seed'ler:**
  - CoT: {0, 1, 2}.
  - SC havuzu: --seed {9, 10, 11}, n_ornek 10, API seed'i S·1000+i.
  - Debate: `100000 + 1000·S + 100·t + 10·r + j`.
  - Tur-2 rolleri kartlarında tanımlıdır. Hepsi val ile aynı etiketlerdir ve problemler farklıdır.
  - API belirlenimliliği doğrulanamadı (SIRALAMA §6). Seed değerleri yalnız etiket olarak kullanılır.
- **Eşleştirme:** problem düzeyinde, seed S ↔ seed S. CoT_S ↔ debate_S ↔ SC kanonik_S.
- **Maliyet eşleşmesi k değerleri** test'ten değil, **val300 kaydından** gelir. on-kayit §3.4 "val300 ortalaması" der; böylece test'e bağlı seçim olmaz.
  - H01: k_c = 6, k_t = 13 (tahlil-tur1 §1.5).
  - H02: k_c = 3, k_t = 4.
  - Tur-2 kolu: val kaydından aynı formülle bulunur, k_t = round(token/problem ÷ 371.5) ∈ [1, 30]. Değer kilit açılmadan önce §9'daki ek satıra yazılır.

## 1. Test kolları

| # | Kol | Statü | Koşum | Yeni çağrı/problem | Gerekçe |
|---|---|---|---|---|---|
| T0 | **CoT** (otoriter rakip) | zorunlu | `rakip_kos.py --split test1319 --seed S` × S∈{0,1,2} | 1 | Rakip ve replikasyon koşulu |
| T1 | **SC havuzu** (eşit bütçe kontrolü) | zorunlu | `rakip_kos.py --split test1319 --n-ornek 10 --seed P` × P∈{9,10,11} | 10 (havuz başına) | konu.md ZORUNLU kontrolü. SC-k_c ve SC-k_t bu havuzdan türetilir, ek çağrı gerekmez |
| T2 | **H01** Du tartışması, **R=1** | zorunlu | `varyant_kos.py --split test1319 --R 1 --seed S` | 6 | Debate kolu (REFERANS). H02 ve Tur-2 kolunun kayıt kaynağı |
| T3 | **H02** seçici tartışma | ek çağrısız | H01 test kaydından (`varyantlar/h02-h03-hesap`, aynı kural) | 0 | PARETO-TUT satırı (on-kayit §7) |
| T4 | **Tur-2 İLERLEME kolu** | koşullu | `tur2_ortak` kart betiği, `--split test1319 --h01-run <T2 seed S birleşik kaydı>` | H05: 1 · H06: 3 · H04: 4 | Yalnız Tur 2'de İLERLEME alan kart (§1.3) |
| T5 | Tur-2 DESTEK/ONARIM kolu | isteğe bağlı, ikincil | T4 ile aynı | 1/3/4 | Yalnız bütçe §2'ye sığarsa, en fazla 1 kart |

Kapsam dışı kollar:
- **H03** (ÖLDÜR) test'e girmez. Yalnız başarısız denemeler tablosunda yer alır (D4).
- **H03-sc** keşifsel bir ablasyondur ve kartı yoktur. Test'e girmez.

### 1.1 SC havuz tasarımı (T1)
Seçilen tasarım: **3 ayrı havuz, her biri problem başına 10 örnek**. Toplam 30 örnek/problem ve 39 570 çağrıdır. Bu tasarım on-kayit §3.4 tanımının birebir test karşılığıdır.

- **Kanonik SC-k (seed S):** şu dizinin ilk k örneğinin çoğunluk oyu.
  `[havuz_{9+S}(0..9), havuz_{9+(S+1) mod 3}(0..9), havuz_{9+(S+2) mod 3}(0..9)]`
  McNemar bu kola karşı yapılır.
- **Beklenen SC-k:** 30'luk havuzdan rastgele 400 k-alt küme alınır (rng 20261020). Problem başına ortalaması nokta tahmini ve bootstrap için kullanılır.

Gerekçe:
1. **≥3 seed istatistiği:** k ≤ 10 olduğunda (SC-6, SC-3, SC-4) her seed'in kendi bağımsız havuzu vardır ve seed'ler arasında örnek paylaşımı olmaz.
   - k_t = 13'te seed S, kendi 10 örneğini ve komşu havuzun ilk 3 örneğini kullanır.
   - k > 10'daki bu örtüşme val'deki gibi beyan edilir: SC std'si olduğundan küçük çıkar.
2. **Daha ucuz tanım yok:**
   - k_t = 13 için kanonik dizinin "kendi havuzundan ilk 10" kuralını korumak gerekir. Bu kural her havuzda 10 örnek ister.
   - 5 veya 7 örneklik havuzlar tanımı değiştirir (on-kayit v1.1 gerekir) ve SC-k eğrisini 15–21 ile sınırlar.
   - Seed başına örtüşmesiz 13 örnek (39/problem) 51 441 çağrı tutar. Bu tasarımdan **+11.9k** pahalıdır.
3. **Maliyet-doğruluk düzlemi:** aynı havuz k = 1..30 SC eğrisini test'te verir. Tur-2 kolunun k_t değeri (≈ 15–21 beklenir, ≤ 30) ek çağrı istemeden karşılanır.
4. **Ret edilen alternatif:** SC'yi H01'in tur-0 örnekleriyle (3/seed) ve CoT örnekleriyle doldurmak bedava olurdu. Ama debate kolu ile kontrolü örnek düzeyinde ortaklaştırır ve §3.4 tanımından sapar. Bu yüzden ana kontrol olarak **kullanılmaz**. Yalnız L1 (tur-0 SC-3) ablasyon basamağı olarak raporlanır, çünkü kayıt içinde zaten vardır.

### 1.2 H01 için R=1 yeterli mi? (T2)
**Evet. Ana karar t=1'dir** (H01.md, on-kayit §3.5). t=2 "ana sonuca girmez", keşifsel bir basamaktır (val'de L3, +0.11, GA [−0.22, +0.56]).

- **t=2 test kaydının maliyeti:**
  - +3 çağrı/problem → **+11 871 çağrı**.
  - Token ≈ +5.2k/problem → ≈ +20.6 M.
  - Toplamda T2'nin 1.5 katı.
- **Karar:** t=2 test'te **koşulmaz**. Tur eğrisi val300'den raporlanır (L0–L3).
- Tur-2 kartlarının hiçbiri t=2 kullanmaz: H04 ve H06 tur-0'ı, H05 tur-1 Solver'larını kullanır. Bu yüzden R=1 kaydı T3, T4 ve T5'in hepsini besler.
- **Tek-değişken notu:** `--R 1`, val'deki R=2 kaydının t ≤ 1 kısmıyla aynı akıştır. tur2-ortak testi `DC.problem_kos(R=1)` eşitliğini zaten sınıyor. Ana karar alanı `karar_cogunluk^1`'dir.

### 1.3 Koşullu Tur-2 kolu (T4/T5): mekanik seçim (Tur 2 sonucu görülmeden sabitlendi)
- **T4 açılır ⇔** Tur 2 tahlilinde en az bir kart kendi kartındaki **İLERLEME (TUT)** kuralını sağlar. Yani H01'e karşı Δ ≥ +2.0, ≥2/3 seed'de lehte McNemar p<0.10 ve görülmemiş-iyi denetimi temiz olmalıdır.
  - Birden fazla kart İLERLEME alırsa: val Δ(kart − H01) en büyük olan seçilir. Eşitlikte ucuz olan kazanır (H05 < H06 < H04).
  - Diğer İLERLEME kartları test'e girmez.
  - **Bu durumda birincil debate kolu T4'tür.** H01 (T2) onun ebeveyni ve ablasyon satırı olur.
- **T4 açılmaz ⇔** hiçbir kart İLERLEME almadı (ön-kayıtlı beklenti budur). **Birincil debate kolu H01'dir** (REFERANS). H02 aynı kayıttan hesaplanır.
- **T5 (ikincil):** İLERLEME almamış ama DESTEK (H04/H05) ya da C→W-ONARIM (H06) almış kartlardan biridir.
  - Seçim, val Δ(kart − H01) en büyük olana göre yapılır; eşitlikte ucuz olan kazanır.
  - Yalnız §2'deki K5 bütçesi ≤ 85k kalırsa koşulur. Birincil karara girmez.
  - ÖLDÜR alan kart test'e girmez.
- **Tur 3 durumu:** Tur 2'de İLERLEME varsa durma kuralı K5'i tetiklemez ve K4 sürer. O zaman T4, TUT zincirinin ucundaki kart olur. Bu dosya **test açılmadan önce v1.1'e** güncellenir (kol, k_c/k_t, bütçe). Test hâlâ görülmemiş olur.
- **Tur-2 test kolunun ön koşulu:** aynı seed S'nin H01 test kaydı tamamlanmış ve birleştirilmiş olmalıdır (§6). `--h01-run` bu birleşik dizine işaret eder. Betik ebeveyn predictions sha256 değerini config'e yazar.

## 2. Çağrı ve token bütçesi
**Mevcut sayaç (orkestrasyon_durumu, yaklaşık):**
- K1–Tur 1 ≈ 20 900–21 000 çağrı ve ≈ 13.5 M token.
- Tur 2 ≈ 7 680 çağrı ve ≈ 11.3 M token.
- **K5 öncesi toplam ≈ 28.7k çağrı ve ≈ 25 M token.**
- Tavan 120k çağrı / 300 M token. %80 uyarısı 96k'da.
- **K5 için kalan:** ≈ 91.3k çağrı.

| Kalem | Çağrı | Token (tahmin) | Not |
|---|---|---|---|
| Aşama 1 duman (smoke20, test dışı) | ≈ 420 | ≈ 0.4 M | CoT 20, havuz s9 × 10 = 200, H01 R=1 120, Tur-2 kolu ≤ 80 |
| T0 CoT | 3 957 | ≈ 1.5 M | 3 × 1319 |
| T1 SC havuzu | 39 570 | ≈ 14.7 M | 3 × 10 × 1319 |
| T2 H01 R=1 | 23 742 | ≈ 18.7 M | 3 × 6 × 1319 (4 717 tok/problem) |
| T3 H02 | 0 | 0 | kayıttan |
| **Zorunlu alt toplam** | **67 689** | **≈ 35 M** | |
| Yeniden deneme/429 payı %2 | ≈ 1 360 | | |
| **K5, T4 yok** | **≈ 69.5k** | **≈ 36 M** | proje ≈ 98k, %80 uyarısı **günlüğe yazılır** |
| T4 = H05 | +3 957 | +≈ 5 M | K5 ≈ 73.5k |
| T4 = H06 | +11 871 | +≈ 16 M | K5 ≈ 81.6k |
| T4 = H04 | +15 828 | +≈ 26 M | **K5 ≈ 85.6k**, proje ≈ 114.3k |
| T5 (varsa) | +3 957 / 11 871 / 15 828 | | yalnız K5 ≤ 85k kalıyorsa |

Token toplamı her durumda ≤ ≈ 65 M (proje ≤ ≈ 90 M) kalır. Test problemleri val'den uzun çıkarsa ×1.3 pay alınır, o zaman bile tavanın çok altında kalır. Duvar süresi 170 istek/dk ile ≈ 7–8.5 saattir.

**Aşım kuralı (öncelik sırası; üstteki önce düşer):**
1. t=2 test kaydı. Zaten koşulmuyor (§1.2).
2. T5 (ikincil Tur-2 kolu).
3. Yalnız T4 ∈ {H04, H06} olduğunda: H01'in tur-1'i oybirliği olan problemlerde koşulmaz.
   - Bölünmüş problemlerde (H02 kümesi) tur-1 koşulur. T2 satırı yerine H02 satırı raporlanır.
   - T4'ün test'te H01'e karşı ablasyon satırı kaybolur; val ablasyonu kullanılır.
   - Tasarruf ≈ 11k.
   - H05 bu durumda T4 olamaz, çünkü tur-1'in tamamını ister.
4. **Hiç düşmeyen kollar:** T0 (CoT), T1 (havuz 3 × 10) ve birincil debate kolu.
5. Bu adımlardan sonra da proje projeksiyonu 120k'yı aşıyorsa veya token 300 M'yi aşıyorsa **dur ve kullanıcıya sor** (konu.md). K5 ≤ 85k yumuşak hedeftir. T4 = H04 durumunda +%1 aşım (85.6k) günlüğe yazılır ve kabul edilir, çünkü proje tavanı aşılmıyor.

## 3. İstatistik (on-kayit §4'ün test1319'a uygulanması)
### 3.1 Testler
- **McNemar χ²_cc (birincil):** seed başına eşleştirilmiş 2×2 tablo.
  - b = W→C (rakip yanlış ∧ kol doğru), c = C→W.
  - χ²_cc = (|b−c|−1)²/(b+c), df = 1. b+c = 0 ise p = 1.
  - Yalnız b > c olduğunda "lehte" sayılır.
  - İkincil olarak kesin iki yönlü binom p raporlanır.
- **Problem-bootstrap %95 GA:**
  - B = 10 000, rng 20261020, 1319 problem yerine koyarak örneklenir.
  - Δ* = ort_S[acc_kol(S) − acc_rakip(S)]. Persentil [2.5, 97.5] alınır.
  - İkincil olarak iki düzeyli (seed × problem) bootstrap yapılır (B = 2 000).
- **Oranlar:** Wilson %95 GA.
- **Raporlanan her satır için:** ort ± std (n = 3 seed), seed değerleri, Δ, b/c, p_χ²cc, p_binom ve GA.

### 3.2 Karşılaştırma aileleri
**Birincil aile (K5-A kararı):** yalnız **birincil debate kolu D** (H01 ya da T4) için üç karşılaştırma vardır.
- (P1) D − CoT
- (P2) D − SC-k_c (çağrı eşleşmiş, kanonik)
- (P3) D − SC-k_t (token eşleşmiş, kanonik)

**Çoklu karşılaştırma:**
- on-kayit §4.5 bağlayıcıdır: Holm uygulanır. Her seed içinde m = 3 (P1–P3); eşikler sıralı p için 0.0167 / 0.025 / 0.05'tir.
- Not: A ölçütü üç hipotezin **hepsinin** reddini istiyor. Bu bir kesişim-birleşim testidir ve düzeltme gerektirmez; Holm burada muhafazakârdır.
- Ön-kayıt gereği Holm sonucu karar verir. Ham p ayrıca raporlanır.
- Seed'ler birleştirilmez. Tek seed seçmek yasaktır.

**İkincil satırlar (düzeltmesiz, keşifsel etiketli; karar vermez):**
- D − beklenen SC-k_c / SC-k_t (nokta tahmini ve GA).
- H01 için t=1 − tur-0 SC-3 (L2 − L1, tartışmanın kendi payı) ve L1 − L0.
- H02 − H01, H02 − SC-3, H02 − SC-4 ve H02 − CoT. Bunlara token azalması eklenir (PARETO satırı).
- T4 varsa T4 − H01 (ablasyon). T5 varsa T5 − H01, T5 − CoT, T5 − SC-k.
- SC-k eğrisi (k = 1..30) ve CoT − SC-k.
- **val → test düşüşü:** her kol için Δ_val ve Δ_test yan yana raporlanır (aşırı ayar işareti).

### 3.3 Geçişler ve mekanizma ölçümleri (on-kayit §3.1–3.7; tanımlar değişmez)
- **Karar düzeyinde C→W / W→C:**
  - CoT_S'ye karşı ve SC kanonik_S'ye karşı.
  - Kayıt içinde tur-0 çoğunluğu → t=1.
  - Seed başına ve toplam için vaka listesiyle.
- **Ajan düzeyi (t0 → t1):** oybirliği ve bölünmüş dilimler ayrı raporlanır. Pay ve payda ayrı yazılır.
- **Uyum ve azınlık uyumu**, oracle gap, H-1 ve H-1b.
- **Kırpılma ve None oranı:** rol ve tur başına.
- **Maliyet ekseni:**
  - Problem başına çağrı ve token (girdi/çıktı/toplam). Kaynak test kaydı `usage` alanıdır.
  - Duvar süresi.
  - CoT, SC-k (k = 1..30), D, H02 ve T4/T5 için maliyet-doğruluk düzlemi.
  - Test'te ölçülen token, k eşleşmesini **değiştirmez**. Yalnız raporlanır. Test token'ı val'den belirgin farklıysa (> %25), "test token'ıyla eşleşmiş SC-k′" satırı **keşifsel** olarak eklenir.
- **Hata kırılımı:** `scripts/hata_kirilim.py` test kayıtlarında koşulur (CoT ve D, önce/sonra).
- **Sabit problem kümeleri:**
  - val'deki kararlı-doğru 286 vb. test'e taşınmaz. Test'te bunların karşılığı **CoT 3/3 doğru** kümesidir; analiz anında CoT kaydından mekanik olarak tanımlanır.
  - Bozulma = D'nin bu kümede yanlış olduğu problemler, seed başına ve Wilson GA ile.

### 3.4 Temiz-test: GSM8K-Platinum (ikincil; çıpa §6.8)
- **Kaynak:** `madrylab/gsm8k-platinum`. Programatik indirilir ve HF revizyonu pinlenir (veri-hazirlayici). Kartta 110 soru çıkarılmış, 10 soru yeniden etiketlenmiş, 1209 soru kalmış.
- **Eşleme:** betik tabanlıdır ve **kilit açılmadan önce** yapılır.
  - Soru metni normalize edilir (boşluk/Unicode NFC), sonra birebir eşleşme aranır.
  - Çıktı yalnız iki dosyadır: `data/splits/test_platinum_ids.json` (kalan id'ler) ve `data/splits/test_platinum_gold.json` (yeniden etiketlenen 10 problemin yeni altın değeri).
  - İnsan test içeriğini okumaz. Hiçbir doğruluk hesaplanmaz.
  - Eşleşme sayısı 1209 değilse fark olduğu gibi raporlanır. Eşleme kuralı değiştirilmez.
- **Kullanım:** P1–P3 ve ikincil satırların hepsi ayrıca Platinum alt kümesinde ve Platinum etiketleriyle raporlanır.
  - Bu sonuçlar **ikincildir, K5 kararını vermez.**
  - İstisna: §4'teki kırmızı bayrak denetimi Platinum'u kullanır.
- **Platinum indirilemezse:** satır "yapılamadı" olarak raporlanır. K5 bundan etkilenmez.

## 4. Görülmemiş-iyi denetimi ve CoT replikasyon koşulu
### 4.1 Kırmızı bayraklar (herhangi biri varsa A verilmez → İNCELE/teşhis)
Literatür eşikleri (çıpa §3.1):
- (F1) D − eşit bütçe SC (k_c ya da k_t, kanonik ya da beklenen) **> +3.0** puan.
- (F2) D − CoT **> +8.0** puan.
- (F3) **CoT test ortalaması > 0.960** (baseline görülmemiş-iyi eşiği; çıpa §2, Platinum gerekçesi).

Yapısal ve sızıntı denetimleri:
- (F4) D'nin CoT'a karşı net W→C kazancının **≥ %50'si** Platinum'un çıkardığı ya da yeniden etiketlediği 120 problemden geliyor. Bu, val'deki altın-şüpheli kuralının test karşılığıdır.
- (F5) Hiçbir SC havuz örneğinde ve hiçbir CoT seed'inde doğru cevabı görülmemiş problemlerde D doğru çıkıyor ve bu durum **≥ 5 problemde** görülüyor (4. çözücü veya sızıntı şüphesi).
  - Tur-2 kartlarının kendi havuz-dışı kuralları (H05: ≥ 3) ayrıca uygulanır.
- (F6) Mekanik ihlaller:
  - Son karar None > %2.
  - Tur-1 `finish_reason=length` > %1.
  - Kalıcı API hatası > 0 (§6'dan sonra kalan).
  - Prompt'ta `####` veya altın metni görülmesi.
  - Seed çakışması.
  - Kart betiklerinin tek-değişken bayt denetimi başarısız.
  - Herhangi bir val `metrics.json` dosyasında `test_` anahtarı bulunması.

**İNCELE sonucu:**
- Teşhis, ölçülebilir testlerle yapılır: vaka okuma, `####` taraması, Platinum alt kümesi, çıkarıcı denetimi.
- Bayrak **arıza değil gerçek** çıkarsa:
  - F1/F2/F4/F5 için A yine verilmez. Sonuç "teşhisli A adayı" olarak kullanıcıya sorulur (konu.md: "görülmemiş-iyi bayrağı teşhisle açıklanamazsa dur ve sor").
  - F3 için §4.2 uygulanır.
- Bayrak **arıza** çıkarsa: düzeltme yeniden test koşumu gerektirir. Bu **ikinci test açılışıdır**. Dur ve kullanıcıya sor; makalede beyan zorunludur.

### 4.2 CoT replikasyon koşulu (replikasyon.md, bağlayıcı)

| Bant | CoT test1319 3-seed ort. | Sonuç |
|---|---|---|
| **YEŞİL** | [0.813, 0.960] | Koşul sağlandı. İkincil bant [0.832, 0.941] ayrıca raporlanır, karar vermez |
| **SARI-üst** | (0.960, 0.996] | F3 bayrağı. Teşhis yapılır (aşağıda). Protokol farkının **yönü tutarlıdır** (0-shot CoT, beklenen yön +; replikasyon.md tablosu), bu yüzden teşhis temizse **C değildir**. "Replikasyon SARI kaldı" beyanı yazılır |
| **SARI-alt** | [0.777, 0.813) | Belgelenen protokol farklarının hepsi yukarı ya da ≈0 yönlü. Aşağı sapmayı açıklayan ön-kayıtlı bir fark yok → **C koşulu sağlanır** |
| **KIRMIZI** | < 0.777 veya > 0.996 | **C koşulu sağlanır** |
| **ARIZA** | < 0.70, veya CoT None > %2, veya `length` > %1 | Boru hattı arızası şüphesi. Diğer kolların aşama 2/3'ü **başlamaz**. Teşhis yapılır. Yeniden CoT test koşumu gerekirse ikinci açılış sayılır → dur ve sor |

SARI-üst teşhisi (ölçülebilir):
- (i) Prompt'larda `####` ve altın metin sayımı = 0 olmalı.
- (ii) Platinum alt kümesinde CoT doğruluğu ölçülür. Platinum etiketleriyle değer > 0.960 kalıyorsa "etiket gürültüsü açıklamaz" notu düşülür.
- (iii) None ve kırpılma oranları raporlanır.
- Teşhis bir sızıntı bulursa → ARIZA satırı uygulanır.

YEŞİL, SARI ve KIRMIZI bantlarının hepsinde diğer kollar **koşmaya devam eder**: B ve C çıkışları da D − CoT ve D − SC ölçümlerine dayanır. Test açılışı tek olduğu için kollar ertelenmez. Yalnız ARIZA durdurur.

## 5. MEKANİK K5 çıkış kuralı (konu.md OTONOMİ + bu ön-kayıt)
D = birincil debate kolu (§1.3). Seed başına P1, P2 ve P3 sınanır. "Lehte anlamlı" şu demektir: b > c ve Holm düzeltmeli p_χ²cc < 0.05.

**A (GEÇTİ) ⇔ aşağıdakilerin hepsi:**
1. P1, P2 ve P3'ün **her biri** için 3 seed'in **≥ 2'sinde** lehte anlamlı. Üç karşılaştırmanın seed kümeleri farklı olabilir.
2. 3-seed ortalaması Δ(D − CoT) ≥ +2.0 puan.
3. Δ(D − SC-k_c) ≥ +2.0 ve Δ(D − SC-k_t) ≥ +2.0. Hem **kanonik** hem **beklenen** SC'de sağlanmalıdır. İkisinden biri < +2 ise A verilmez.
4. §4.1'deki F1–F6 bayraklarının hiçbiri yok.
5. C koşulu (aşağıda) sağlanmıyor.

**C (TEKRARLANAMADI) ⇔** §4.2 tablosu SARI-alt veya KIRMIZI veriyor, ya da ARIZA teşhis edildi ve kullanıcı ikinci açılışı reddetti. C, A'dan önce gelir: C koşulu varsa A verilmez. Karar taslağı yine de D − CoT ve D − SC ölçümlerini raporlar ("protokol farkının ölçülmüş etkisi").

**B (ANLAŞILDI-GEÇEMEDİ) ⇔** A da C de değil, **ve** aşağıdaki mekanizma tablosu eksiksiz dolduruldu. Tablonun tek eksiği bile karar taslağını İNCELE'ye düşürür, B verilmez.

| # | Mekanizma ölçümü | Kaynak | Cevapladığı soru |
|---|---|---|---|
| M1 | **Kazanç ayrıştırması:** L1 − L0 (örnekleme + oy), **L2 − L1 (tartışmanın kendi payı)**, GA ile. T4 varsa T4 − H01 | T2 kaydı içi, T0 | Kazanç ya da kayıp oydan mı, tartışmadan mı geliyor |
| M2 | **C→W / W→C:** CoT'a ve SC'ye karşı karar düzeyinde ve kayıt içinde (tur-0 → t1), vaka listesiyle | §3.3 | Net etki ≈ 0 mı, yoksa iki yönün birbirini götürmesi mi |
| M3 | **Ajan düzeyinde bölünmüş dilim C→W / W→C** (Wilson GA) ve oybirliği diliminde C→W | §3.3 | Ministral'in "vulnerability" ve "recovery" değerleri |
| M4 | **Uyumculuk:** modal benimseme ve azınlık uyumu (t1) | §3.3 | Tartışma bilgi mi aktarıyor, çoğunluğa mı yapışıyor |
| M5 | **Maliyet ekseni:** D, H02 ve T4/T5'in SC-k eğrisine göre konumu (çağrı ve token); token oranı/CoT; duvar süresi | §3.3 | Eşit bütçeyle tartışma SC'ye göre nerede duruyor |
| M6 | **Tavan ve doygunluk:** test'te oracle@30 − CoT, oracle gap ve CoT 3/3 doğru kümesinde bozulma | T1, T0 | Ulaşılabilir kazanç neden < +2 |
| M7 | **Etiket gürültüsü:** Platinum alt kümesinde P1–P3 | §3.4 | Sonuç gürültülü etiketlere duyarlı mı |
| M8 | **val → test tutarlılığı:** Δ_val ile Δ_test arasında işaret ve büyüklük | §3.2 | Bulgu seçim kümesine mi özgü |

B'nin tez cümlesi M1–M8'den seçilir. Örnek çatılar:
- "eşit bütçede tartışma SC'den ayırt edilemez; tartışmanın kendi payı ≈ 0 çünkü W→C ≈ C→W"
- "uyumculuk %x"
- "seçici tartışma aynı doğruluğu SC-3 maliyetinde verir"

D, CoT'a veya SC'ye karşı **lehte değil, aleyhte** anlamlıysa (b < c, Holm p < 0.05) yine B verilir. Bu durumda M2–M4 "akran kaynaklı bozulma" mekanizmasını göstermek zorundadır. Gösteremezse İNCELE.

**Karar yetkisi:** tahlilci taslağı yazar (`sonuclar/karar.md`). Şef bu kuralı mekanik olarak uygular (OTONOMİ). Yalnız §4.1 "teşhisli A adayı" durumu ve ikinci açılış durumu kullanıcıya sorulur.

## 6. Kesinti kuralı ve gizlilik
### 6.1 Kesinti / yarım koşum
- **Kapsam:** API hatası (rc=4, `n_hata` > 0), süreç çökmesi, 429 fırtınası veya makine kesintisi.
- **Kurtarma adımları:**
  1. **Aynı seed** ve aynı betikle, yalnız eksik ya da hatalı id'ler için yeni bir koşum yapılır: `--ids <eksik>`.
     - Koşum dizinine `-ek<n>` son eki verilir. config'e `ebeveyn_kosum` alanı eklenir.
  2. Debate kollarında problem kaydı atomiktir. Ajanları tamamlanmamış bir problem baştan koşulur, aynı seed etiketleriyle.
  3. **Tamamlanmış hiçbir id yeniden koşulmaz.** "Yeniden zar atma" yasaktır. Bir id için iki tamamlanmış kayıt varsa **ilk** kayıt geçerlidir; ikincisi silinmez, `yedek/` altına taşınır ve beyan edilir.
  4. **Birleştirme:** `scripts/k5_birlestir.py` kullanılır (kilit açılmadan önce yazılır ve val kayıtlarında birim testinden geçer).
     - Parçaları id ile birleştirir.
     - Şu iddiaları doğrular: id kümesi = test1319'un 1319 id'si, tekrar yok, her satırın seed'i beklenen değer.
     - Birleşik kayıt `runs/<...>_<kol>-test_s<S>_birlesik/` altına yazılır. Parça koşum id'leri ve sha256 değerleri listelenir.
  5. Kalıcı hata: bir id, ≥ 60 dk arayla 3 denemeden sonra hâlâ başarısızsa **yanlış (None)** sayılır ve raporlanır. Bu tür id'ler bir kolda > %0.5 (≥ 7) ise dur ve kullanıcıya sor.
- Aşama 2 parçası (§7) ve `--ids` tamamlama parçaları **ikinci test açılışı sayılmaz**: aynı protokol, aynı seed, ayrık id'ler. Günlüğe parça listesi yazılır.

### 6.2 Test-protokolü gizliliği
- **Kilit dosyası:** şef `sonuclar/K5_TEST_KILIDI_ACIK` dosyasını oluşturur. İçeriği:
  - Zaman damgası.
  - Bu dosyanın (v1.0 veya v1.1) sha256 değeri.
  - `llm_istemci.py`, `promptlar.py`, `degerlendir.py`, kart betikleri, `k5_birlestir.py` ve `k5_analiz.py` sha256 değerleri.
  - T4/T5 seçimi.
- **Koşum sırasında yalnız şunlar okunur:** `progress.json` içindeki `adim/toplam`, `n_hata`, 429 sayısı, `None` ve `kirpildi` oranları (mekanik kapı) ve maliyet sayaçları.
  - **Test doğruluğu okunmaz.** rakip_kos `test_kilitli.json` yazar. H01 ve tur2 betikleri `metrics.json` içine `test_accuracy` yazar; bu dosyalar analiz anına kadar açılmaz.
  - `predictions.jsonl` içindeki `dogru` alanı ve leaderboard ile dashboard'daki `*-test` satırları da analiz anına kadar açılmaz.
- **Araç ayarı:** `leaderboard.py` ve `dashboard_guncelle.py`, analiz anına kadar `-test` varyantlarını **dışlayacak** biçimde çağrılır. Kuyruk beklenti kapıları test'te **doğruluk alanı içermez**; yalnız mekanik alanları içerir.
- **Tek istisna:** §4.2 CoT replikasyon kapısı. T0 tamamlanınca `replikasyon_kapisi.py`, yalnız CoT test ortalamasını ve bandını `sonuclar/replikasyon.md`'ye ek satır olarak yazar. Hiçbir kolun protokolü bu değere bağlı değildir; yalnız ARIZA bandı durdurur.
- **Analiz anı:** tüm kollar (T0–T4/T5) birleşik ve kapıdan geçmiş olduğunda gelir. `scripts/k5_analiz.py` **bir kez** koşar.
  - Betik kilit açılmadan önce yazılır, val300 kayıtlarında tahlil-tur1 sayılarını yeniden üreterek doğrulanır ve sha256 değeri kilit dosyasına yazılır.
  - Çıktıları: `sonuclar/test-leaderboard.md/csv`, `sonuclar/k5-test-sayilar.json`.
- Analizden sonra test'e dayalı arama, kart veya eşik değişikliği **yasaktır** (D1). Keşifsel ek analizler "test görüldükten sonra" etiketiyle yapılır.

## 7. Koşum sırası ve kademeli aşamalar
**Aşama 0 (kilit açılmadan önce, test dışı):**
- Tur 2 tahlili ve T4/T5 seçimi.
- Gerekirse bu dosyanın v1.1'i.
- Platinum eşlemesi (§3.4).
- `k5_birlestir.py` ve `k5_analiz.py` yazılır ve val'de doğrulanır.
- Kuyruk `kuyruk/k5-test.jsonl` ve `k5-test.beklenti.json` yazılır. Beklenti dosyası yalnız mekanik alanları içerir ve bu dosyadan sonra yazılır.
- Kilit dosyası oluşturulur.

**Aşama 1: duman, smoke20 (test DIŞI):**
- Kapsam: her kol, test komutunun birebir aynısıyla ama `--split smoke20` ile.
  - CoT S0.
  - Havuz P9 (n_ornek 10).
  - H01 `--R 1` S0.
  - T4/T5 `--h01-run <H01 R=1 smoke kaydı>`.
- Kapı: mekanik.
  - rc=0, None ≤ %2, kırpılma kartta yazılı sınır içinde.
  - Çağrı/problem değerleri: 1 / 10 / 6 / kart.
  - Seed formülü, ebeveyn sha256 ve tek-değişken bayt denetimi.
- Duman bütün kod yollarını sınar. Yalnız test dalı kod yolunu sınayamaz: `--test-kilidi-ac`, test1319 yolu, `metrics.json`'daki `test_` önekleri ve `--h01-run` test eşlemesi bunun dışında kalır.

**Aşama 2: test1319[0:40], seed 0, her kolun tam koşumundan hemen önce:**
- Kapı yalnız mekaniktir, **doğruluk okunmaz**. Denetlenenler:
  - rc=0 ve `n_hata` = 0.
  - None ve kırpılma sınırları.
  - Çağrı/problem değeri.
  - `progress.json`'da doğruluk alanı olmaması.
  - CoT/havuz için `test_kilitli.json`'ın yazılmış olması.
  - Debate kolları için `metrics.json`'da `val_` anahtarı olmaması.
- **Gerekçe:**
  - Test kilidi bir kez açılır. Doğrudan tam koşum, aşama 1'in sınayamadığı test dalındaki bir hatayı ≈ 24–40k çağrı harcandıktan sonra gösterir. Bu hatanın düzeltilmesi ikinci açılış olur.
  - 40 problemlik parça bu riski ≈ 1.6k çağrıya indirir.
  - Doğruluk okunmadığı için seçim etkisi yoktur.
- **Kayıt nihai kaydın parçasıdır.** Atılmaz, yeniden koşulmaz. Seed 0 tam koşumu `--offset 40` ile devam eder ve §6.1 ile birleştirilir. Böylece 40 problem iki kez koşulmaz ve çatallanan kayıt oluşmaz.

**Aşama 3: tam koşum sırası:**
1. **T0 CoT:** önce [0:40] S0, sonra S0 [40:], sonra S1 ve S2. Birleştirilir.
2. **Replikasyon kapısı (§4.2):** YEŞİL/SARI/KIRMIZI ise devam edilir. ARIZA ise durulur.
3. **T1 havuzu ∥ T2 H01:** her biri önce [0:40] parçasını koşar, sonra tamamını. Hız sınırı paylaşılır; havuz P9/P10/P11, H01 S0/S1/S2.
4. **T4 (varsa) S:** H01 S birleşik kaydı hazır olunca başlar. Önce [0:40], sonra tamamı. **T5** (bütçe izin verirse) T4'ten sonra koşar.
5. Tüm parçalar birleştirilir. Mekanik kapılar ve §4.1-F6 denetlenir.
6. **Analiz anı:** `k5_analiz.py` (T3 H02 dahil) çalıştırılır. Ardından `hata_kirilim.py` test, sonra tahlilci karar taslağı (`sonuclar/karar.md`) gelir.
7. Kilit kapatılır: `K5_TEST_KILIDI_ACIK` dosyası `K5_TEST_KILIDI_KAPANDI` olarak yeniden adlandırılır ve analiz zaman damgası yazılır. Günlüğe yazılır.

## 8. Sınırlılıklar (karar.md'ye taşınacak, ön-kayıtlı)
- Test bir kez, 3 seed. API seed belirlenimliliği doğrulanamadı.
- k > 10 SC örtüşmesi seed std'sini küçültür.
- k eşleşmesi val token'ından gelir.
- t=2 test'te koşulmadı.
- Platinum ikincildir.
- Tek model (ministral-8b-2512) ve tek veri seti.
- Test'in literatür değeri 5-shot ve CoT'suz bir protokolle ölçülmüştür. Bizim protokolümüz 0-shot CoT, bu yüzden replikasyon bandı yön/akıl sağlığı kapısıdır.

## 9. Sürüm kaydı
| Sürüm | Tarih-saat | Değişiklik | Durum |
|---|---|---|---|
| v1.0 | 2026-10-20 20:05 | İlk sürüm. Tur 2 sonucu görülmeden, koşullu T4/T5 kuralıyla yazıldı | BAĞLAYICI |
| (ek satır) | kilit öncesi | T4/T5 seçimi ve k_c/k_t değerleri (Tur 2 tahlilinden mekanik) — **yalnız §1.3 kuralının uygulanması, kural değişikliği değil** | **UYGULANDI 2026-10-20 20:51 (deney-tahlilci, `sonuclar/tahlil-tur2.md` §4; test görülmeden).** **T4 AÇILMAZ:** hiçbir Tur-2 kartı İLERLEME almadı (Δ vs H01: H04 +0.22, H05 −0.11, H06 0.00 puan; lehte p<0.10 seed 0/3, 0/3, 0/3). **T5 YOK:** DESTEK/C→W-ONARIM alan kart yok (H04 "ayırt edilemedi", H05 ÖLDÜR, H06 ÖLDÜR(b)). **Birincil debate kolu D = H01 (T2)**; k_c/k_t §0'daki gibi: H01 6/13, H02 3/4 (Tur-2 kolu k'si yok; bilgi: H04 7/19, H05 7/15, H06 6/14). `k5_analiz.py`'ye `--t4`, `--t4-*`, `--t5*` **verilmez** (varsayılan K_SABIT H01 (6,13), VAL_TOKEN 4717). Bütçe: §2 "K5, T4 yok" satırı (≈ 69.5k). |
