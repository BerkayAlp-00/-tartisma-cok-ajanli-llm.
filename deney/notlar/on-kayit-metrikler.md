# Ön-Kayıt: Debate Kayıt Biçimi, Metrikler, İstatistik Testleri (K4a, ministral-8b-2512) — v1.0

*Statü: **BAĞLAYICI**. 2026-10-20'de, hiçbir debate koşumundan ÖNCE yazıldı (M1: dosya mtime'ı < ilk H01 koşumu).
Tanımlar sonradan değişmez. Değişiklik = yeni sürüm (v1.1 …), gerekçe ve "keşifsel" etiketi. Sonuç görüldükten sonra
eklenen her metrik makalede **keşifsel** diye etiketlenir.*
*Kaynaklar: `notlar/literatur-cipa.md` (§1.3 çıkarıcı, §3 eşit bütçe, §5 kurgusal hata, §6 tuzaklar), `sonuclar/hata-analizi.md`
(K3.5), `konu.md` (durma kuralı, K5 çıkışları).*
*Miras: `../11-1-debate-enhanced-multi-agent-consensus-improving/notlar/on-kayit-metrikler.md` v1.0/v1.1 (qwen3 kolu).
Bu dosya ondan uyarlandı. Farklar: thinking/num_predict alanları yok; Critic/Judge alanları Tur 2 kartlarına ertelendi;
durma kuralı bu WS'nin konu.md'sinden **birebir** alındı (miras sürümün "veya" kuralı burada GEÇERSİZ); sabit problem
kümeleri bu WS'nin K3.5'inden geliyor.*

## 1. Kayıt biçimi (debate koşumları; `predictions.jsonl`, problem başına)
- `id`, `gold`, `n_steps`, `seed_S` (0/1/2).
- `turlar[t]` (t = 0..R; H01'de R = 2). Her turda `ajanlar[j]` (j = 0, 1, 2): `seed`, `content`, `pred` (degerlendir.py kuralı, CoT ile aynı), `dogru`, `prompt_tokens`, `completion_tokens`, `finish_reason`, `cikarma_kurali`. Tur düzeyinde: `karar_cogunluk`, `dogru_karar`, `oybirligi` (3 geçerli ve eşit pred), `bolunme` (3/3, 2/1, 1/1/1, None'lu).
- t = 0: Solver'ların bağımsız ilk çözümleri (prompt = cot-v1 birebir).
- `cot_eslesik_dogru`: aynı problemde baseline seed S'nin doğruluğu (eşleştirme alanı).
- Rol kartlarında (Tur 2) ek alanlar o kartın ön-kaydında tanımlanır. Bu dosyanın tanımları değişmez.
- metrics.json: `val_accuracy` (kartın ana kararı), `val_accuracy_tur{t}`, `n`, `none_orani`, `kirpildi_orani` (rol/tur başına), `cagri_per_problem`, `token_per_problem` (girdi, çıktı ve toplam), `sure_sn`, şablon sha1'leri, model. **Test metriği yazılmaz.**

## 2. Ana metrik
- **Accuracy** (val300'de seçim; test1319 × 3 seed K5'te bir kez). Doğru sayılma |pred − gold| < 1e-6 (degerlendir.py). Ayrıştırılamayan = yanlış.
- Çoğunluk oyu: `degerlendir.cogunluk_oyu`. None oy sayılmaz, eşitlikte ilk görülen kazanır (Du), tümü None ise karar None, yani yanlış.
- Seed başına raporlanır. Ana özet 3-seed ortalaması ± std (n=3).

## 3. Ön-kayıtlı ikincil metrikler
### 3.1 Geçişler: C→W (doğruyu bozma) ve W→C (kurtarma)
- **Karar düzeyi, rakibe karşı** (seed S): `W→C_S` = #{CoT_S yanlış ∧ varyant doğru} = McNemar b; `C→W_S` = #{CoT_S doğru ∧ varyant yanlış} = McNemar c. Her seed ve 3 seed toplamı için vaka listesiyle raporlanır.
- **Karar düzeyi, kayıt içi:** tur-0 çoğunluğu (`karar_cogunluk^0`) → ana karar. Tartışmanın kendi payını gösterir.
- **Ajan düzeyi, t → t+1:** `C→W` = P(ajan_{t+1} yanlış \| ajan_t doğru), `W→C` = P(ajan_{t+1} doğru \| ajan_t yanlış). Pay ve payda ayrı yazılır. İki dilim ayrı raporlanır: **oybirliği** (tur-0 3/3) ve **bölünmüş** (diğerleri). Bölünmüş dilim Bertalanič & Fortuna 2026 §3.5'teki *Vulnerability* ve *Recovery* tanımlarının bu kurulumdaki karşılığıdır.
- **Oracle gap:** (en az bir ajanın herhangi bir turda doğru cevap ürettiği problem oranı) − (ana karar doğruluğu).

### 3.2 Tur 2 koşma koşulu (inatçılık kartı için; yalnız C→W olaylarına bakar, doğruluğa bakmaz)
İnatçılık kartı ancak H01 kaydında (3 seed toplamı) şunlardan biri doğruysa açılır: (a) bölünmüş dilimde ajan düzeyi
C→W(0→1) ≥ 3 olay, ya da (b) karar düzeyinde `karar_cogunluk^0` doğru iken ana kararın yanlış olduğu ≥ 2 problem.

### 3.3 Sabit problem kümeleri (K3.5'te, debate koşulmadan önce sabitlendi; kaynak `sonuclar/hata-kirilim.csv` ve `hata-analizi-sayilar.json`)
- **Kararlı-doğru 286:** CoT'un 3/3 seed'de doğru olduğu problemler (`tutarlilik_dagilim["3"]`). Metrik: **bozulma** = #{bu 286'dan varyantın yanlış olduğu problem}, seed başına ve oran olarak (Wilson %95 GA). Hata-analizi §6.1-2'nin önerdiği ölçü budur.
- **Kararsız 11:** 1969, 201, 2651, 4834, 5458, 5502, 5520, 5599, 5776, 6058, 6998. **Hep-yanlış 3:** 3515, 5515, 6286.
- **Kurtarılabilir 12:** 14 hatalı problemden güçlü altın-şüpheli 5515 ve 5599 çıkarılınca kalanlar. Metrik: W→C, seed başına.
- **Altın-şüpheli 7:** güçlü {5515, 5599}, orta {5458, 5520}, zayıf {4834, 5776, 6286}.

### 3.4 Maliyet-eşleşmiş SC'ye karşı Δ (zorunlu kontrol; alan-protokolleri §11)
- **Maliyet ölçüsü:** problem başına çağrı sayısı ve problem başına toplam token (girdi + çıktı, API `usage`). Kayıttan hesaplanan val300 ortalaması kullanılır.
- **Eşleşme:** çağrı bazında k_c = round(çağrı/problem); token bazında k_t = round(token/problem ÷ 371.5). 371.5, K3 SC havuzunun örnek başına ortalama token'ıdır. k ∈ [1, 30] ile sınırlanır (havuz).
- **Kanonik SC-k (seed S):** [havuz_{9+S}(0..9), havuz_{9+(S+1) mod 3}(0..9), havuz_{9+(S+2) mod 3}(0..9)] dizisinin ilk k örneğinin çoğunluk oyu. Eşleştirilmiş test bu kola karşı yapılır.
- **Beklenen SC-k:** 30'luk havuzdan 400 rastgele k-alt küme (rng 20261020) üzerinden problem başına ortalama. Nokta tahmini ve bootstrap için kullanılır.
- Raporlanan: Δ(varyant − SC-k_c) ve Δ(varyant − SC-k_t), kanonik ve beklenen değerler, McNemar (kanonik) ve bootstrap CI. Maliyet-doğruluk düzlemi: CoT, SC-k (k = 1..30) ve tüm kart noktaları.
- k > 10'da seed'lerin kanonik SC dizileri örtüşür. SC seed std'si bu yüzden olduğundan küçük çıkar; makalede beyan edilir.

### 3.5 Tur bazlı doğruluk
`karar_cogunluk^t` doğruluğu (t = 0, 1, 2) ve ajan ortalaması tur başına. t = 0 çoğunluğu = kanonik iç SC-3 (L1). Ana karar kartta
ön-kayıtlı turdur (H01: t = 1). Diğer turlar ana sonuca girmez.

### 3.6 Mekanik metrikler (her koşum)
None oranı (son karar ve ajan düzeyi), `finish_reason=length` oranı (rol/tur başına; CoT tabanı 3/900 = %0.33), kalıcı API hatası,
yeniden deneme sayısı, 429 sayısı, girdi token maksimumu.

### 3.7 Kurgusal hata (hallucination) metrikleri (çıpa §5.2 tanımları)
- **H-ana (birincil):** tartışma kaynaklı C→W oranı (§3.1, karar ve ajan düzeyi) ve eşleniği W→C. Ek olarak oracle gap. Tamamen otomatik, altın cevapla hesaplanır. iMAD (C→W %14.0, W→C %19.1) ve Bertalanič ile doğrudan karşılaştırılabilir.
- **H-1 (ikincil, zemin):** dayanaksız sayısal öncül oranı = nihai content'te en az bir dayanaksız işleneni olan `a op b = c` ifadesi içeren çözümlerin oranı. Doğru ve yanlış cevaplarda ayrı raporlanır. Tanım `scripts/metrikler.py` H1 v2.1'dir ve **değiştirilmez**. Sabit listesi ve sözlük miras sürümle aynı. **Ministral taban oranı:** debate koşumlarından önce baseline'ın 900 CoT yanıtında hesaplanır ve `sonuclar/h1-taban-ministral.md`'ye yazılır. Bu tanım ayarı değil, taban ölçümüdür.
- **H-1b (ikincil):** aritmetik hata oranı. `a op b = c` Python ile yeniden hesaplanır; |c − gerçek| > 1e-6·max(1, |gerçek|) ise hata sayılır.
- **Uyum (mekanizma):** t ≥ 1'de ajanın S^{t−1} modal cevabını benimseme oranı; **azınlık uyumu**: S^{t−1}'de modalden farklı olan ajanların t'de modale geçme oranı (Bertalanič tanımı).
- LLM-hakemli adım doğrulaması **kullanılmaz** (ProcessBench; çıpa §5.1). Güven skoru istenmediği için aşırı güven ölçülmez.

### 3.8 Temiz-val duyarlılığı (A12/A10; etiket değiştirilmez)
Her Δ ve geçiş sayısı ayrıca (i) altın-şüpheli 7 problem çıkarılarak (n=293) ve (ii) yalnız güçlü 2 problem çıkarılarak (n=298) raporlanır.

### 3.9 Uzunluk
Ajan ve tur başına `completion_tokens` dağılımı (medyan, p90, > 1000 oranı). Taze örneklerde AUROC(uzunluk → hata) (H03 mekanizması).

## 4. İstatistik testleri
1. **McNemar (süreklilik düzeltmeli, birincil):** seed başına eşleştirilmiş 2×2 tablo; b = W→C, c = C→W (§3.1). χ²_cc = (\|b − c\| − 1)² / (b + c), df = 1, p = P(χ²₁ ≥ χ²_cc). b + c = 0 ise p = 1. **İkincil:** kesin iki yönlü binom p (K3.5 tablolarıyla karşılaştırma için). Yön, b > c ile tanımlanır; yalnız b > c iken p < eşik "lehte" sayılır.
2. **≥2/3 seed kuralı:** "anlamlı ilerleme", 3 seed'in en az 2'sinde (seed S ↔ ebeveyn seed S) yön lehte ve p_χ²cc < 0.10 olmasıdır (konu.md). Seed'ler ayrı test edilir, birleştirilmez. Tek bir seed seçmek çatallanan yol olurdu ve yasaktır.
3. **Problem-bootstrap %95 GA (Δ için):** B = 10 000, rng tohumu 20261020. 300 problem yerine koyarak yeniden örneklenir. Her yeniden örneklemde Δ* = ort_S[acc_varyant(S) − acc_ebeveyn(S)] (aynı problem kümesi, 3 seed). Persentil GA [2.5, 97.5]. **İkincil:** iki düzeyli (seed × problem) bootstrap (Miller 2024, arXiv:2411.00640).
4. **Oranlar:** Wilson %95 GA (C→W, W→C, bozulma, tetik oranı).
5. **Çoklu karşılaştırma:** K4 (val) seçimi keşifsel kabul edilir ve düzeltme uygulanmaz; bütün kartlar ve kontroller raporlanır. K5 (test) birincil ailesinde (varyant vs CoT, varyant vs eşit-bütçe SC) Holm uygulanır.
6. **Eşitlik/None kuralları** §2'deki gibi. Test kümesine dayalı hiçbir seçim yapılmaz (M4).

## 5. Durma kuralı ve K5 (konu.md'den birebir; DEĞİŞMEZ)
- Tur "ilerleme" ⇔ en iyi varyantın ebeveynine karşı eşleştirilmiş Δ ≥ +2.0 puan **VE** ≥2/3 seed'de McNemar p < 0.10 (§4.1–4.2). Ardışık 2 turda ilerleme yoksa K5.
- K5-A = test'te CoT'a **ve** eşit-bütçe SC'ye karşı p < 0.05 ve Δ ≥ +2 puan. B = aksi ve mekanizma açıklandı. C = replikasyon KIRMIZI kaldı.
- **Tavan beyanı (ön-kayıtlı, makaleye girer):** val300'de oracle@30 − CoT = +2.34; güçlü altın-şüpheliler hariç +2.0; Δ ≥ +2 için b − c ≥ 6 gerekir ve p < 0.05 yalnız c = 0 ile mümkündür (K3.5 §4). K5-A ölçütü val300'de yapısal olarak ulaşılamaz. Bu bir eşik gevşetme gerekçesi **değildir**. Val, seçim kümesi olarak 2 puanlık etkiyi ayırt edemez; bu sınırlılık olarak raporlanır.

## 6. Sabitler (tüm kollarda aynı; `scripts/llm_istemci.py` tek kaynak)
Model `ministral-8b-2512` (pinli). T = 0.7, top_p = 0.95, max_tokens = 4096, thinking yok, sistem prompt'u yok. Tur-0 prompt'u = `cot-v1`
(sha1 73476251…6520). Debate seed ad alanı: `100000 + 1000·S + 100·t + 10·r + j` (r: Solver 0; Tur 2'de Critic 1, Judge 2). CoT seed'leri {0,1,2}
ve SC havuzu (9000+i, 10000+i, 11000+i) ile çakışmaz. (H01'de r = 0 olduğundan H01.md §2'deki formül bununla aynıdır.)

## 7. Doğruluk ilerlemesi ve maliyet (Pareto) bulgusu ayrımı
- "İlerleme" yalnız §5 ile tanımlıdır ve yalnız doğruluğu sayar.
- "PARETO-TUT" (H02, H03 ve sonraki maliyet kartları) kartta ön-kayıtlı bir maliyet-doğruluk ölçütüdür: doğruluk farkı bandı + maliyet azalması. Durma sayacını **etkilemez**. K5'te aynı test kaydından ek maliyetsiz bir satır olarak raporlanır ve makalede B-çıkışının ya da maliyet katkısının dayanağıdır.

## 8. Sürüm kaydı
| Sürüm | Tarih | Değişiklik | Durum |
|---|---|---|---|
| v1.0 | 2026-10-20 | İlk sürüm (K4a Tur 1, H01–H03 ile birlikte) | BAĞLAYICI |
