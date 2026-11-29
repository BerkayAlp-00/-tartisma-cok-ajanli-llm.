# Ön-Kayıt — EK KOLLAR ortak protokolü: (a) H07 sıfır-örnekli ToT, (b) H08 Solver + Critic + Judge, (c) kurgusal hata raporu — v1.0

*Statü: **BAĞLAYICI**. Yazıldı: 2026-10-21 (saat = dosya mtime'ı), hipotez-tasarımcısı. H07/H08 kartlarıyla birlikte, **ek kolların hiçbir
koşumundan ÖNCE** (M1: bu dosyanın ve kartların mtime'ı < ilk `h07-*` / `h08-*` / `h04-test` koşumunun `config.baslangic` alanı).*

*Bağlam ve dürüstlük beyanı:*
- *K5 test kilidi bir kez açıldı (2026-10-20 20:54:47) ve kapandı (2026-10-21 03:46:04). K5 kararı **B** (`sonuclar/karar.md`). CoT, SC ve
  H01 test sayıları bu dosyanın yazarı tarafından **görüldü**.*
- *Bu kollar `konu.md` "EK KOLLAR" kaydına (kullanıcı onayı 2026-10-21, "a, b, c hepsini onaylıyorum") dayanır. Bu, **test görüldükten sonra
  eklenen, ön-kayıtlı, seçimsiz, keşifsel** bir ektir. **K5 kararını değiştirmez**; makalede gizlenmez ve zaman çizelgesi olduğu gibi yazılır.*
- *Bu dosya `on-kayit-metrikler.md` v1.0 ve `on-kayit-K5.md` v1.0 tanımlarının **hiçbirini değiştirmez**; yalnız ek kollara uygulanışını sabitler.
  Çelişkide üst belge geçerlidir: `konu.md` > `on-kayit-metrikler.md` > `on-kayit-K5.md` > bu dosya > kartlar.*
- *Değişiklik yalnız yeni sürümle (v1.1 …), gerekçeyle ve ek test açılışından **önce** yapılır. Açılıştan sonraki her değişiklik "ek test görüldükten sonra" diye beyan edilir.*

---

## 0. Sabitler (K5 §0 ile aynı)
- Model `ministral-8b-2512` (pinli), T=0.7, top_p=0.95, max_tokens=4096, thinking yok, sistem prompt'u yok; tek kaynak `scripts/llm_istemci.py` (sha256 kilit dosyasına).
- Çıkarıcı/doğruluk `degerlendir.py` (\|pred − gold\| < 1e-6; ayrıştırılamayan = yanlış). Veri: `data/splits/val300.jsonl` ve `data/splits/test1319.jsonl` (sha256 `4088c51b…c210c`), tüm problemler, alt küme seçilmez.
- Seed'ler: CoT {0,1,2}; SC havuzu (val K3 / test K5; S·1000+i); debate `100000 + 1000·S + 100·t + 10·r + j`; ToT `200000 + 1000·S`. Etiket; çakışmazlık betikle denetlenir.
- **Yeniden koşulmayan kayıtlar (yalnız okunur):** val CoT `baseline_s{0,1,2}`, val SC havuzu `sc-havuz_s{9,10,11}`, val H01 `h01_s{0,1,2}`, val H04 `h04_s{0,1,2}`; test CoT, SC havuzu ve H01 K5 birleşik kayıtları. sha256'ları kilit dosyasına yazılır.
- **k eşleşmesi val'den:** H07 k_c = 1, k_t = round(val ToT token/problem ÷ 371.5); H08 k_c = 8, k_t = round(val H08 token/problem ÷ 371.5) (H08 token = kaynak H04 kaydının t ≤ 1 token'ı + Judge token'ı). k ∈ [1, 30]. Val tam koşumları bitince hesaplanır ve **ek test açılmadan önce** §10'daki ek satıra yazılır.

## 1. Kollar
| # | Kol | Kart | val | test | Yeni çağrı/problem (val / test) | Statü |
|---|---|---|---|---|---|---|
| E1 | **ToT** (Hulbert tek istem) | `hipotezler/H07-tot.md` | val300 × 3 | test1319 × 3 | 1 / 1 | ek rakip kolu, zorunlu |
| E2a | **H04-test** (H01 test tur-0 + Critic + tur-1) | `hipotezler/H08-tam-mimari.md` (bileşen) | — (H04 val kaydı) | test1319 × 3 | — / 4 | E2'nin kayıt kaynağı; ikincil ablasyon satırı |
| E2 | **H08** (H04 tur-1 + Judge) | `hipotezler/H08-tam-mimari.md` | val300 × 3 (H04 val kaydı üzerinde) | test1319 × 3 (`h04-test` üzerinde) | 1 / 1 | ek birleşim kolu, zorunlu |
| E2-ab | H05-test (H01 test tur-1 + Judge) | H08 ablasyon planı | — | test1319 × 3 | — / 1 | **isteğe bağlı**, bütçe aşımında ilk düşen |
| E3 | Kurgusal hata raporu | §6 | mevcut + yeni kayıtlar | mevcut + yeni kayıtlar | 0 | rapor, koşum yok |

Kapsam dışı: ReAct (araç gerektirir; `konu.md` araç kullanımını dışlar), Yao ToT-BFS çok-çağrılı sürüm (bütçe ve SC ailesiyle karışma; H07 kartı), başka tek-istem varyantları (istem araması olurdu), t=2 tartışma turu, H06/H03 (ÖLDÜR).

## 2. Kademeli akış (val → test; seçimsiz)
1. **val, aşama 1 — duman** (smoke20, S0): H07 20 çağrı; H08 20 Judge çağrısı (H04 duman kaydı `20261020-200151_h04-duman_s0`). Kapı: mekanik (rc=0, None, kırpılma, çağrı/problem, seed formülü, tek-değişken bayt denetimleri, şablon/README sha1).
2. **val, aşama 2 — ön-uçuş** (val300[0:40], S0): mekanik kapı + karttaki E-kapısı (H07: doğruluk ∈ [0.80, 1.00]; H08: doğruluk ∈ [0.90, 1.00], \|H08 − H04\| ≤ 2/40, ezme ≤ 3/40).
3. **val, aşama 3 — tam** (val300 × S∈{0,1,2}).
4. **Val ek tahlili** (keşifsel, Holm yok; `on-kayit-metrikler.md` §4.5): §4'teki karşılaştırmaların val karşılıkları, mekanizma sayaçları, görülmemiş-iyi denetimi (kart eşikleri), k_c/k_t ve §10 ek satırı.
5. **Seçimsizlik kuralı:** val sonucu, kolun test'e girip girmeyeceğini **belirlemez**. Test'i durduran yalnız şunlardır: (i) çözülmemiş mekanik ARIZA (kod hatası), (ii) teşhisi bitmemiş görülmemiş-iyi İNCELE, (iii) bütçe kuralı (§9). E-kapısı ihlali teşhis ister; teşhis arıza bulmazsa kol test'e geçer ve ihlal raporlanır.
6. **Ek test açılışı** (§3) → aşama 1 test-dalı duman (smoke20, test komutunun birebir aynısı; H07 20, H04-test 80 + H08 20 = H01 test dumanı `20261020-205602_h01-test-duman_s0` üzerinde) → aşama 2 test1319[0:40] S0 her kol (mekanik kapı, **doğruluk okunmaz**; nihai kaydın parçası) → aşama 3 tam (S0 `--offset 40`, S1, S2).
7. Sıra: E1 ∥ E2a; E2 seed S, E2a seed S birleşik kaydı hazır olunca; E2-ab en son ve yalnız §9 izin verirse.
8. Birleştirme `scripts/k5_birlestir.py` (aynı kurallar: id kümesi = 1319, tekrar yok, seed beklenen). Betik ek kolları tanımıyorsa ince bir sarmal yazılır; `k5_birlestir.py` değiştirilmez.

## 3. İkinci test açılışı (beyan) ve gizlilik
- **Beyan:** test1319 bu proje içinde **ikinci kez** açılır. Kapsam yalnız E1, E2a, E2 (ve varsa E2-ab) kollarının **yeni** çağrılarıdır. CoT, SC ve H01 test kayıtları yeniden koşulmaz, yalnız karşılaştırma için okunur. Bu açılış K5 kararını, K5 eşiklerini ve K5 tez cümlesini değiştirmez. Makaleye girecek cümle (öneri): *"Sıfır-örnekli ToT rakip kolu ve tam Solver+Critic+Judge mimarisi, K5 test kararından sonra, koşumdan önce yazılmış kartlarla ve aynı protokolle eklendi; test kümesi yalnız bu kollar için ikinci kez açıldı ve bu kollar ana kararı değiştirmez."*
- **Onay:** `konu.md` EK KOLLAR satırı (kullanıcı, 2026-10-21). Şef, açılıştan önce bu kaydı kullanıcının kendi mesajına karşı doğrular; doğrulanamazsa açılış yapılmaz ve kullanıcıya sorulur (`konu.md` OTONOMİ: "test kilidinin ikinci kez açılması gerekirse dur ve sor").
- **Kilit dosyası:** mevcut betikler kilit adını sabit kodlu okur (`sonuclar/K5_TEST_KILIDI_ACIK` + `--test-kilidi-ac`). Betiklerin sha256'larını korumak için betikler **değiştirilmez**; aynı adla **yeni** bir kilit dosyası oluşturulur. İçerik: `acilis: 2`, `kapsam` (kol adları), zaman damgası, bu dosyanın ve `H07-tot.md`/`H08-tam-mimari.md`'nin sha256'ları, `llm_istemci.py`, `promptlar.py`, `degerlendir.py`, `metrikler.py`, kart betikleri, `k5_test_sarmal.py`, `k5_birlestir.py`, `ek_analiz.py` sha256'ları, §10 ek satırı (k değerleri). K5'in `sonuclar/K5_TEST_KILIDI_KAPANDI` dosyasına dokunulmaz.
- **Gizlilik (K5 §6.2 aynen):** koşum sırasında yalnız `progress.json` mekanik alanları (adım, `n_hata`, 429, None, kırpılma) ve maliyet sayaçları okunur. Test doğruluğu, `predictions.jsonl` `dogru` alanı, leaderboard/dashboard `*-test` satırları analiz anına kadar açılmaz; testler `k5_test_sarmal.py` üzerinden koşar (doğruluk `test_kilitli.json`'a). Beklenti kapıları test'te doğruluk alanı içermez.
- **Kesinti (K5 §6.1 aynen):** aynı seed ve betikle yalnız eksik id'ler (`--ids`, `-ek<n>`); tamamlanmış id yeniden koşulmaz; kalıcı hata ≥ 60 dk arayla 3 deneme sonrası None = yanlış; bir kolda > %0.5 (≥ 7 id) ise dur ve sor. Tamamlanmış id'lerin yeniden koşulmasını gerektiren bir arıza **üçüncü açılış** sayılır → dur ve kullanıcıya sor.
- **Kapanış:** analiz bittikten sonra kilit dosyası `sonuclar/EK_TEST_KILIDI_KAPANDI` olarak yeniden adlandırılır ve analiz zaman damgası eklenir; günlüğe yazılır.

## 4. Karşılaştırmalar (test; ön-kayıtlı aileler)
"Lehte anlamlı" = b > c **ve** Holm düzeltmeli p_χ²cc < 0.05, seed başına (seed'ler birleştirilmez; tek seed seçmek yasak). Holm her seed içinde, her aile içinde ayrı uygulanır; aileler arasında düzeltme yoktur (K5 ile aynı yapı). SC karşılaştırmaları **kanonik** SC-k'ya karşı yapılır; beklenen SC-k nokta tahmini ve GA olarak raporlanır.

**Aile E1 (H07 ToT), m = 3:**
- **Q1** ToT − CoT
- **Q2** H01 − ToT (tartışma, tek-ajan ToT rakibine karşı; "lehte" = H01 iyi)
- **Q3** ToT − SC-k_t^ToT (eşit token)

**Aile E2 (H08), m = 4:**
- **R1** H08 − CoT
- **R2** H08 − SC-8 (eşit çağrı)
- **R3** H08 − SC-k_t^H08 (eşit token)
- **R4** H08 − H01 (rollerin tartışmaya katkısı)

**İkincil satırlar (düzeltmesiz, keşifsel; karar vermez):** ToT − SC-1 (eşit çağrı); H02 − ToT; H08 − ToT; H04-test − H01 (Critic payı, L2c − L2); H08 − H04-test (Judge payı, L2cj − L2c); E2-ab varsa H05-test − H01 ve Critic × Judge etkileşimi; beklenen SC-k satırları; maliyet-doğruluk düzlemi (CoT, SC-k k = 1..30, H01, H02, ToT, H04-test, H08); **val → test** Δ işaret/büyüklük tablosu her kol için (aşırı ayar işareti).

**Sınıflar (kartlarda tanımlı, yalnız tanımlayıcı):** H07 "güçlü / zayıf / ayırt edilemez" (Q1); H08 "TAM MİMARİ ÜSTÜN" (R1–R3 için K5 §5 A1–A4'ün aynısı) / "ROLLER KATKI VERMEZ" / "ROLLER ZARAR VERİR" (R4). Hiçbir sınıf K5 çıkışını değiştirmez. "TAM MİMARİ ÜSTÜN" çıkarsa şef kullanıcıya bildirir.

**val karşılıkları:** aynı satırlar val300'de raporlanır; K4 kuralıyla keşifseldir, Holm uygulanmaz (`on-kayit-metrikler.md` §4.5).

## 5. İstatistik (K5 §3.1 ile aynı)
- **McNemar χ²_cc** (birincil): seed başına eşleştirilmiş 2×2; b = W→C, c = C→W; χ²_cc = (\|b − c\| − 1)²/(b + c), df = 1; b + c = 0 → p = 1. İkincil: kesin iki yönlü binom p.
- **Problem-bootstrap %95 GA:** B = 10 000, rng 20261020, n = 1319 (test) / 300 (val) problem yerine koyarak; Δ* = ort_S[acc_kol(S) − acc_karşı(S)]; persentil. İkincil: iki düzeyli (seed × problem) B = 2 000.
- **Oranlar:** Wilson %95 GA (C→W, W→C, bozulma, ezme, yanlış alarm, H-1, H-1b).
- Her satır: ort ± std (n = 3), seed değerleri, Δ, b/c, p_χ²cc, p_Holm, p_binom, GA.
- **Platinum (ikincil, K5 §3.4 aynen):** tüm aile ve ikincil satırlar Platinum alt kümesinde (n = 1209, Platinum etiketleri) ayrıca; karar vermez.
- **Eşitlik/None:** `on-kayit-metrikler.md` §2 (None oy değil, eşitlikte ilk görülen, tümü None → yanlış).

## 6. Kurgusal hata (hallucination) raporu — (c); tüm kollar için AYNI tanım
Tanımlar `on-kayit-metrikler.md` §3.7 ve `scripts/metrikler.py` (H1 v2.1 DONMUŞ, `h1b_aritmetik`) — **değiştirilmez, yeni tanım eklenmez.** Hesap `ek_analiz.py` içinde, val ve test için, aynı fonksiyon çağrılarıyla yapılır. **Regresyon şartı:** betik, mevcut kayıtlar için `k5-analiz.md` §4'teki değerleri (CoT tabanı H-1 %1.64, H-1b %1.79; H01 t0/t1 H-1 ve H-1b seed başına) ve tahlil-tur1/tur2 val değerlerini yeniden üretmelidir (4 ondalık); üretemezse analiz koşmaz.

| Metrik | Tanım (bağlayıcı) | CoT | SC-k | H01 | H02 | ToT | H04-test | H08 |
|---|---|---|---|---|---|---|---|---|
| **H-ana-1** karar C→W / W→C | karar düzeyi, CoT_S'ye karşı (McNemar c / b), oran payda = #CoT_S doğru / #CoT_S yanlış; vaka listesi | — | ✓ (k_c, k_t) | ✓ | ✓ | ✓ | ✓ | ✓ |
| **H-ana-2** kayıt içi C→W / W→C | çok aşamalı kollarda ardışık karar basamakları: H01 `^0 → ^1`; H08 `^0 → ^1(H04) → hakem^1` | — | — | ✓ | ✓ | — | ✓ | ✓ |
| **H-ana-3** ajan t0→t1 | P(yanlış_{t1} \| doğru_{t0}), P(doğru_{t1} \| yanlış_{t0}); oybirliği / bölünmüş dilim; pay/payda | — | — | ✓ | — | — | ✓ | ✓ (= H04-test) |
| **Oracle gap** | (herhangi bir Solver'ın herhangi bir turda doğru ürettiği problem oranı) − (ana karar doğruluğu); SC-k için oracle@k − SC-k | — (tek çıktı) | ✓ | ✓ | ✓ | — (tek çıktı) | ✓ | ✓ |
| **H-1** dayanaksız sayısal öncül | `metrikler.h1(soru, content, baglam)`; baglam: CoT, SC örneği, ToT, Solver t0 → `None`; Solver t1 → önceki turun 3 Solver content'i + (H04/H08'de) Solver'a giden maskeli Critic metni (`debate_metrikleri` kuralı aynen); Judge → üç tur-1 content'i. Çözüm düzeyi oran; doğru/yanlış cevapta ayrı | ✓ | ✓ (örnek) | ✓ t0/t1 | (H01) | ✓ | ✓ t0/t1 | ✓ Judge |
| **H-1b** aritmetik | `metrikler.h1b_aritmetik(content)`; yuvarlama hariç hatalı ifade içeren çözüm oranı | ✓ | ✓ (örnek) | ✓ t0/t1 | (H01) | ✓ | ✓ t0/t1 | ✓ Judge |
| Rol eki: Critic yanlış alarm | H04.md §3 tanımı | — | — | — | — | — | ✓ | ✓ |
| Rol eki: Judge yanlış onay | #{pred(J) = karar_cogunluk^1 ∧ karar_cogunluk^1 yanlış} / #{karar_cogunluk^1 yanlış} (`literatur-cipa.md` §5.2) | — | — | — | — | — | — | ✓ |

- **Yorum kuralları (ön-kayıtlı):** (i) t ≥ 1 ve Judge'da H-1 düşüşü kısmen **tanımdan** gelir (akran sayıları baglam'da dayanaklı sayılır); "tartışma kurgusal hatayı azalttı" diye yazılmaz (tahlil-tur1 §1.8, karar.md §3). Karşılaştırılabilir taban yalnız baglam = `None` olan satırlardır (CoT, SC örneği, ToT, Solver t0). (ii) ToT content'i birden çok "uzmanın" adımlarını içerir; ayrılan uzmanların ifadeleri de sayılır. Bu tanımın bilinen bir sonucudur ve olduğu gibi raporlanır; ek bir "son uzman" alt tanımı **eklenmez**. (iii) H-1 tabanının debate'ten önce dosyalanmaması sapması (karar.md §7.10) burada da beyan edilir. (iv) LLM-hakemli adım doğrulaması kullanılmaz (ProcessBench).
- **Rapor:** `sonuclar/kurgusal-hata-tablosu.md` — val ve test ayrı, seed başına ve 3-seed ortalaması, Wilson GA. (c) yeni çağrı gerektirmez.

## 7. Görülmemiş-iyi denetimi
Her ek kol için K5 §4.1 bayrakları aynı eşiklerle, D yerine o kol konularak: **F1** kol − eşit bütçe SC (k_c ya da k_t; kanonik ya da beklenen) > +3.0; **F2** kol − CoT > +8.0; **F4** CoT'a karşı net W→C'nin ≥ %50'si Platinum'un çıkardığı/yeniden etiketlediği 120 problemden; **F5** hiçbir CoT seed'inde ve 30 havuz örneğinde doğru görülmemiş problemlerde kol doğru, ≥ 5 problem; **F6** mekanik ihlaller (son karar None > %2 — ToT için kart eşiği %5; tur-1/Judge `length` > %1; kalıcı API hatası > 0; `####`/altın; seed çakışması; tek-değişken bayt denetimi; herhangi bir val `metrics.json`'da `test_` anahtarı). Ayrıca kartlara özgü eşikler (H07: ToT − CoT > +4.0, test ToT > 0.960; H08: Judge payı > +1.5, Judge havuz dışı doğru ≥ 5). F3 (CoT > 0.960) yeniden koşulmayan CoT için uygulanmaz.
- **İNCELE:** ölçülebilir teşhis (vaka okuma, `####` taraması, Platinum, çıkarıcı denetimi). Bayrak gerçek çıkarsa sınıf verilir ama "teşhisli" etiketiyle ve şef kullanıcıya bildirir. Arıza çıkarsa ve düzeltme tamamlanmış id'lerin yeniden koşulmasını gerektiriyorsa → üçüncü açılış → dur ve sor.

## 8. Analiz betiği (bir kez)
- `scripts/ek_analiz.py` **ek test açılmadan önce** yazılır. Doğrulama: (i) val'de tahlil-tur1/tur2 sayılarını (H01, H04, H05 Δ, b/c, GA) yeniden üretir; (ii) mevcut test kayıtlarında `k5-analiz.json` P1–P3, L1−L0, L2−L1, SC-k eğrisi ve H-1/H-1b değerlerini yeniden üretir (bu kayıtlar zaten açıktır; yeni kolların test kaydı bu doğrulamada yoktur); (iii) sahte ek-kol kayıtlarıyla birim testi. sha256 kilit dosyasına yazılır.
- Analiz anı: tüm ek kollar birleştirilip mekanik kapıdan geçtikten sonra **bir kez** koşar. Çıktılar: `sonuclar/ek-analiz.md`, `sonuclar/ek-analiz.json`, `sonuclar/ek-test-leaderboard.md/csv`, `sonuclar/kurgusal-hata-tablosu.md`. Analizden sonra test'e dayalı istem, eşik, kart ya da kol değişikliği **yasaktır**; ek keşifsel analizler "ek test görüldükten sonra" etiketi taşır.

## 9. Bütçe ve sıra
**Sayaç (deney-günlüğü, K5 sonrası):** ≈ 96 535 çağrı, ≈ 62.9 M token. Tavan **140 000** çağrı (kullanıcı onayı) / 300 M token; %80 uyarısı **112 000**'de.

| Kalem | Çağrı | Token (tahmin) | Not |
|---|---|---|---|
| H07 val (duman 20 + ön-uçuş 40 + tam 900) | 960 | ≈ 0.9 M | 1 çağrı/problem |
| H07 test (duman 20 + 3 × 1319) | 3 977 | ≈ 3.6 M | |
| H08 val (duman 20 + ön-uçuş 40 + tam 900; H04 val kaydı üzerinde Judge) | 960 | ≈ 1.3 M | |
| H04-test + H08 test (duman 100 + 5 × 3 × 1319) | 19 885 | ≈ 31 M | tur-0 H01 test kaydından |
| Yeniden deneme / 429 payı %2 | ≈ 520 | | |
| **Zorunlu toplam** | **≈ 26.3k** | **≈ 37 M** | proje ≈ **122.8k** çağrı / ≈ 100 M token → %80 uyarısı günlüğe yazılır |
| E2-ab H05-test (isteğe bağlı) | +3 957 | +≈ 5 M | proje ≈ 126.8k |

- **Aşım kuralı:** (1) E2-ab düşer. (2) Proje projeksiyonu yine 140k'yı ya da token 300 M'yi aşıyorsa **dur ve kullanıcıya sor**. H07 ve H08 test kolları düşürülmez (biri düşerse ek kol eksik raporlanır, sessizce atlanmaz).
- **Kullanıcı tahmininden fark:** (a) ≈ 5k ile uyumlu. (b) ≈ 35k tahminine karşı ≈ 21.3k: val'de H04 kaydı, test'te H01 tur-0 kaydı yeniden kullanılır (K5 T4 tasarımıyla aynı); bu, tek-değişken çiftlerini (H08 ↔ H04, H04 ↔ H01) bayt düzeyinde kurar. Şef taze val koşumu isterse +6.3k çağrı (bu dosyanın v1.1'i gerekir).
- **Sıra ve gerekçe (beklenen bilgi × olasılık / maliyet; doğruluk kazancı beklentisi her iki kolda ≈ 0):**

| Sıra | Kol | Maliyet (1k çağrı) | P(kesin sınıf) | Bilgi değeri | Skor | Gerekçe |
|---|---|---|---|---|---|---|
| 1 | **H07 ToT** | 4.9 | ≈ 0.45 (güçlü ya da zayıf; aksi "ayırt edilemez" de rakip tablosunu tamamlar) | 1.0 (konu kartının adlandırdığı rakip; K5 sınırlılık §7.5'i kapatır) | ≈ 0.09 | En ucuz; debate'in tek-ajan ToT'ye karşı konumunu (Q2) ilk kez verir. |
| 2 | **H08 tam mimari** | 21.3 | ≈ 0.35 (R4 aleyhte anlamlı ya da R1–R3 üstün) | 1.0 (konu kartı strateji 2'nin tam hali) | ≈ 0.02 | Pahalı; val bileşenleri ≈ 0 olduğu için en olası sınıf "ROLLER KATKI VERMEZ". Test'te H04'ün ilk ölçümünü yan ürün olarak verir. |
| 3 | E2-ab | 4.0 | düşük | 0.3 (faktöriyel etkileşim) | ≈ 0.01 | Yalnız bütçe izin verirse. |

- Öldürülmüş/kapanmış kartlara referans: H03 ÖLDÜR (uzunluk tetikli yükseltme), H05 ÖLDÜR (Judge isabeti %25), H06 ÖLDÜR(b) (karar vektörü H01 ile aynı), H04 AYIRT EDİLEMEDİ. H08 bunların tekrarı değildir: H05'in Judge'ını H04'ün Critic'li tur-1'i üzerinde, konu kartının mimarisi olarak tek bir kez ölçer (M2 sapması kartta beyanlı).

## 10. Sürüm kaydı
| Sürüm | Tarih-saat | Değişiklik | Durum |
|---|---|---|---|
| v1.0 | 2026-10-21 | İlk sürüm (H07, H08 ile birlikte; ek kolların hiçbir koşumundan önce; K5 test sonuçları görülmüş, beyanlı) | BAĞLAYICI |
| (ek satır) | ek test açılışından önce — dolduruldu 2026-10-24 (deney-tahlilci; val tam koşumları bitti, ek test henüz açılmadı) | val'den k_c/k_t (§0 formülü, k ∈ [1, 30]): **H07 k_c = 1, k_t = 2** (ToT val token/problem 621.5 ÷ 371.5 = 1.67 → 2; `tahlil-ek-val-h07.json`). **H08 k_c = 8, k_t = 21** (H08 val token/problem 7 870.0 = H04 kaynak t ≤ 1 + Critic 6 959.4 + Judge 910.6; ÷ 371.5 = 21.18 → 21; koşumlar `20261024-023037/023202/023333_h08_s{0,1,2}`, ek-val-v2; 402 GEÇERSİZ `20261021-181405/181529` dışlandı; `ek-analiz-val.json`). Test komutu: `--tot-kt 2 --h08-kt 21 --val-tok-tot 621.5 --val-tok-h08 7870.0 --val-json sonuclar/ek-analiz-val.json`. **Val ek tahlili özeti (keşifsel):** H07 0.9545 ± 0.0069, Q1 ToT − CoT −1.89 [−3.44, −0.44], "ayırt edilemez" (0/3 Holm), bayrak 0. H08 0.9733 ± 0.0034, R1 0.00, R2 −0.22, R3 −0.33, R4 +0.11 [−0.44, +0.67], p_Holm 1. R1–R3 üstünlük yok, R4 "ROLLER KATKI VERMEZ", bayrak 0 (`tahlil-ek-val-h07.md`, `tahlil-ek-val-h08.md`). **Test kolları (§2.5 seçimsiz; val sonucu girişi belirlemedi):** E1 H07 ToT, E2a H04-test, E2 H08 — **ikisi de (H07 ve H08) test'e girer.** **E2-ab:** §9 aşım koşulu tetiklenmiyor (proje ≈ 99.4k çağrı; zorunlu kalemlerle ≈ 123.7k, E2-ab ile ≈ 127.6k < 140k; token ≈ 100 M < 300 M). İsteğe bağlı statüsü sürüyor; koşulup koşulmayacağı şefin ve kullanıcının kararı. — **kural değişikliği değil, yalnız uygulanış** | DOLDURULDU (kilit dosyasına aynen kopyalanır) |
| v1.1 | 2026-10-24 (saat = mtime; ikinci test açılışından **sonra**, 02:48:49; hiçbir `h09-*` koşumundan **önce**; hiçbir ek-test doğruluğu görülmeden) | **§11 eklendi:** H09 ReAct rakip kolu (`konu.md` (a2), kullanıcı 2026-10-24), aile E3, bütçe kapısı, kilit penceresi, kurgusal hata uygulanışı. §0–§10 kuralları **değişmedi**. §1'deki "Kapsam dışı: ReAct" ifadesi **yalnız H09 için** kaldırıldı (§11.0). Bu satırdan önceki metin bayt düzeyinde değişmedi (§11.0 doğrulama). | BAĞLAYICI |
| (H09 ek satırı) | H09 tam val'den sonra, **H09 test koşumundan önce** — dolduruldu 2026-10-24 (deney-tahlilci; h09-react val300 × 3 bitti, hiçbir h09-react-test* koşumu yok) | **H09 k_c = 3, k_t = 5** (§11.2: val çağrı/problem 2.74 → 3; token/problem 1 780.1 ÷ 371.5 = 4.79 → 5; koşumlar `20261024-032130/032227/032320_h09-react_s{0,1,2}`; `ek-analiz-h09-val.json`). Test komutu: `--kc 3 --kt 5 --val-tok 1780.1 --val-json sonuclar/ek-analiz-h09-val.json`. **Val ek tahlili özeti (keşifsel; araçlı):** H09 0.9533 ± 0.0100; S1 H09 − CoT −2.00 [−3.78, −0.33] (b/c 10/28; aleyhte anlamlı 1/3 seed) → "ayırt edilemez"; S2 − SC-3 −1.78; S3 − SC-5 −2.00; bayrak 0 (F1/F2/F5/F6, kart eşikleri); mekanizma: araç kullanımı %88–90, araç hata %0.4–0.8, ayrıştırma %0.9–2.1, generate %1.7–2.7, None 0; H-1 %1.78 (16/900; baglam = gözlemler, CoT ile karşılaştırılamaz), H-1b %0.56 (`tahlil-ek-val-h09.md`). Regresyon 513/513, H07 doğrulama 97/97, birim GEÇTİ. **Bütçe kapısı 2 (tavan 160k, `konu.md` (d)):** P = 125 659 (sayaç) + 0 (ek-test kalan; tampon 477) + 11 115 (H09 test, c̄ 2.74 × 3 977 × 1.02) + 15 950 (H10 ızgara) = **152 724 ≤ 160 000 → GEÇTİ**; token ≈ 151 M < 300 M. E2-ab (+4 036) ile 157 237 — yalnız H09 test c̄ ≤ 3.42 kalırsa; §11.8(1) gereği ilk düşer. **H09 test'e girer (§2.5 seçimsiz).** — **kural değişikliği değil, yalnız uygulanış** | DOLDURULDU (kilit dosyasına `k_t_ek` / `sha256_ek` ek alanı olarak) |

## 11. EK v1.1 (2026-10-24) — H09 ReAct rakip kolu (`konu.md` "(a2)")

### 11.0 Statü, beyan ve doğrulama
- **Onay:** `konu.md` EK KOLLAR "(a2) ReAct rakip kolu — kullanıcı 2026-10-24" ve `orkestrasyon_durumu.md` [KULLANICI 2026-10-24]. Şef, H09 test koşumundan önce bu kaydı kullanıcının kendi mesajına karşı doğrular; doğrulayamazsa H09 test aşaması başlamaz.
- **Zaman çizelgesi beyanı:** bu ek ikinci test açılışından **sonra** yazıldı (kilit `acilis` 2026-10-24T02:48:49; kilidin `kapsam` alanı "ardından H09 ReAct (kart koşumdan önce)" diyerek H09'u önceden anar).
  - Yazar ek-test kollarının (H07, H04-test, H08) hiçbir test doğruluğunu görmedi; §3 gizlilik kuralı gereği bu değerler analiz anına kadar kapalıdır.
  - Görülenler: K5 test sayıları, H07/H08 val sonuçları ve §10 ek satırı.
  - §0 notundaki "açılıştan sonraki her değişiklik 'ek test görüldükten sonra' diye beyan edilir" kuralı gereği bu ek, makalede **"ek test açıldıktan sonra, ek test sonuçları görülmeden, H09 koşumundan önce"** diye beyan edilir.
- **Bayt doğrulaması:** kilit dosyasındaki `notlar/on-kayit-ek.md` sha256'sı (`46535743…f2bee7`), bu dosyanın `| v1.1 |` satırından önceki bayt önekine karşı doğrulanır. Uyuşmazlık (yalnız satır sonu farkı dahil) şefe bildirilir ve `diff` günlüğe yazılır. v1.1 dosyasının tam sha256'sı kilit dosyasına **ek alan** olarak yazılır (§11.5).
- **Kapsam:** §1'deki "Kapsam dışı: ReAct (araç gerektirir; `konu.md` araç kullanımını dışlar)" cümlesi v1.0 kaydı olarak yerinde bırakılır. Bu cümle v1.1 ile **yalnız H09 için** geçersizdir; gerekçesi (araç asimetrisi) H09 kartındaki bağlayıcı beyanla karşılanır. Araç kullanımı başka hiçbir kola açılmaz.
- **Bağlayıcı kurallar:** bu ek §0–§10 kurallarının hiçbirini değiştirmez; yalnız H09'a uygulanışını ve bütçe/sıra ilişkisini sabitler. Çelişkide §0 hiyerarşisi geçerlidir.

### 11.1 Kol satırı
| # | Kol | Kart | val | test | Yeni çağrı/problem (val / test) | Statü |
|---|---|---|---|---|---|---|
| E4 | **H09 ReAct** (LangChain `ZeroShotAgent` şablonu harfiyen + `Calculator`; ≤ 6 iterasyon + 1 "generate") | `hipotezler/H09-react.md` | val300 × 3 | test1319 × 3 | 1–7, tahmin 3.5 / aynı | ek rakip kolu, zorunlu; **araçlı (asimetri beyanlı)** |

**Adlandırma notu:**
- Kol kimliği **E4**'tür, çünkü §1'de E3 kurgusal hata raporunun satırıdır.
- Karşılaştırma **ailesinin** adı ise §4'teki E1/E2 dizisini sürdürerek **"Aile E3"** olur.
- Analiz anahtarı, karışmayı önlemek için `E3_H09`'dur.

### 11.2 Sabitler (§0'a ek)
- **Seed:** `seed_react(S, i) = 300000 + 1000·S + i`, i = problem içi çağrı sırası (0..6). Çakışmazlık §0 denetimine eklenir.
- **k eşleşmesi:** `k_c^H09 = round(val çağrı/problem)` ve `k_t^H09 = round(val token/problem ÷ 371.5)`, k ∈ [1, 30].
  - Token = problem başına tüm çağrıların girdi + çıktı token'ıdır (stop taklidiyle atılan çıktı dahil, çünkü faturalanır).
  - Değerler H09 tam val'den hesaplanır ve **H09 test koşumundan önce** §10 "(H09 ek satırı)" ile kilit dosyasına yazılır.
- **§0'dan sapma:** §0 "ek test açılmadan önce" der. H09 val ise kullanıcı kararı (2026-10-24) nedeniyle açılıştan sonra koşar. k değerleri yalnız val token/çağrı sayılarından türediği için test bilgisi taşımaz.
- **Yeniden koşulmayan kayıtlar:** §0 listesi aynen kullanılır (val CoT/SC havuzu/H01; test CoT/SC havuzu/H01). H07, H08 ve H04-test test kayıtları da **yalnız okunur** (ikincil satırlar için).

### 11.3 Aile E3 (H09 ReAct), m = 3 (§4 kurallarıyla: seed başına Holm, aile içinde; kanonik SC)
- **S1** H09 − CoT
- **S2** H09 − SC-k_c^H09 (eşit çağrı)
- **S3** H09 − SC-k_t^H09 (eşit token)

**İkincil satırlar (düzeltmesiz, keşifsel; karar vermez):**
- H01 − H09; H02 − H09; H07 − H09; H08 − H09
- H09 − SC-1
- beklenen SC-k satırları
- maliyet-doğruluk düzlemine H09 noktası
- val → test Δ tablosuna H09
- Platinum (§5)

Her H09 satırı tablolarda **"araçlı"** etiketi taşır.

**Sınıflar (kartta tanımlı, yalnız tanımlayıcı):** "ReAct CoT'tan güçlü / zayıf / ayırt edilemez" (S1, ≥ 2/3 seed Holm). Hiçbir sınıf K5 çıkışını, K5 tez cümlesini ya da E1/E2 sınıflarını değiştirmez. **val karşılıkları** keşifseldir; Holm uygulanmaz.

### 11.4 Kademeli akış (§2'nin H09'a uygulanışı)
0. **Kod ve birim testi** (`varyantlar/h09-react/test_react.py` yeşil; `tur2-ortak/test_ortak.py` ve `h07-tot/test_tot.py` regresyonu yeşil). Kilit dosyasındaki sha256'lı paylaşılan betiklerin (`promptlar.py`, `llm_istemci.py`, `degerlendir.py`, `metrikler.py`, `k5_test_sarmal.py`, `ek_birlestir.py`, `ek_analiz.py`) **hiçbiri değiştirilmez**; H09 kodu yalnız `varyantlar/h09-react/` altındadır.
1. **val duman** (smoke20, S0): mekanik kapı (kart "Öldürme kuralı" listesi; şablon/kaynak sha1; seed formülü).
2. **val ön-uçuş** (val300[0:40], S0):
   - mekanik kapı
   - E-kapısı: doğruluk ∈ [0.75, 1.00] ve çağrı/problem ∈ [1.5, 6.0]
   - **bütçe kapısı 1** (§11.8)
3. **val tam** (val300 × S∈{0,1,2}). Ardından:
   - val ek tahlili: E3 val karşılıkları, mekanizma sayaçları, görülmemiş-iyi (§11.7), k_c/k_t
   - **bütçe kapısı 2**
   - §10 "(H09 ek satırı)"
4. **Seçimsizlik:** §2.5 aynen geçerlidir. H09 test'ini yalnız şunlar durdurur:
   - (i) çözülmemiş mekanik arıza
   - (ii) teşhisi bitmemiş İNCELE
   - (iii) bütçe kapısı (kullanıcı kararı)
5. **Test** (aynı ikinci açılış penceresi, §11.5): test-dalı duman (smoke20) → test1319[0:40] S0 (mekanik kapı, **doğruluk okunmaz**; nihai kaydın parçası) → kalan (S0 `--offset 40`, S1, S2). Birleştirme §2.8 kurallarıyla yapılır; `ek_birlestir.py` H09'u tanımıyorsa `varyantlar/h09-react/` altında ince bir sarmal yazılır.
6. **Sıra:** H09 val, E1/E2 test kollarıyla paralel koşabilir; toplam istek hızı hesap limitini (188 istek/dk) aşmamalıdır. H09 test, E2-ab'den **önce** gelir.

### 11.5 Test penceresi, kilit ve tek analiz
- **Kapsam:** H09 test çağrıları ikinci açılışın kapsamındadır (kilit `kapsam` alanı H09'u anar). Kilit açıkken ve tek analizden önce koştukları için **üçüncü açılış sayılmazlar**.
- **Kilit dosyasına ek alanlar:** H09 test koşumundan önce kilit dosyasına ek alanlar yazılır; mevcut alanlar **değişmez**. Yazılanlar:
  - `kapsam_ek_v1_1`: `["h09-react-test-duman", "h09-react-test"]`
  - `k_t_ek`: `{"H09": [k_c, k_t]}`
  - `sha256_ek`: v1.1 dosyası, `H09-react.md`, `varyantlar/h09-react/*.py` ve kaynak kopyaları, `ek_analiz_h09.py`
  
  Ekleme günlüğe yazılır.
- **Analiz betiği:** `scripts/ek_analiz.py` (sha256 kilitli) **değiştirilmez**. H09/E3 desteği ince bir eklentiyle sağlanır: `scripts/ek_analiz_h09.py`, `ek_analiz.py` fonksiyonlarını import eder ve aynı istatistikleri (§5) aynı rng ile hesaplar.
  - Eklenti H09 test koşumundan **önce** yazılır ve doğrulanır:
    - (i) `ek_analiz.py`'nin val regresyonunu yeniden üretir
    - (ii) H07'nin val Q1 değerlerini (`tahlil-ek-val-h07.json`), bir "kol" olarak H07 verildiğinde, 4 ondalığa kadar yeniden üretir
    - (iii) sahte H09 kayıtlarıyla birim testinden geçer
  - `ek_analiz.py` daha önce test kipinde koşmuşsa (`sonuclar/ek-analiz.json` var) bu ek geçersizdir → **dur ve sor**.
- **Analiz bir kez:** tüm ek kollar (E1, E2a, E2, E4 ve varsa E2-ab) birleştirilip mekanik kapıdan geçtikten sonra `ek_analiz.py` ve hemen ardından `ek_analiz_h09.py` aynı oturumda **birer kez** koşar.
  - H07/H08 testleri önce biterse analiz H09'u bekler.
  - Bütçe kapısı H09 testini durdurur ve kullanıcı ek bütçeyi reddederse: analiz H09 test satırı olmadan bir kez koşar ve H09 "yalnız val; test koşulmadı (bütçe)" diye raporlanır. H09 testinin sonradan koşulması yeni bir açılıştır → **dur ve sor**.
- **Gizlilik ve kapanış:** §3 aynen. H09 test koşumu sırasında yalnız mekanik alanlar okunur: adım, `n_hata`, 429, None, kırpılma, çağrı/problem, araç hata ve ayrıştırma hatası oranları. `progress.json` doğruluk alanı içermez.
- **Kesinti (§3 + çok çağrılı kola özgü):** problem kaydı, problemin bütün çağrıları bitince **tek seferde** yazılır. Yarım kalmış bir problem (bazı çağrıları yapılmış, kaydı yazılmamış) "tamamlanmamış id"dir; aynı seed'lerle baştan koşulur. Bu, "tamamlanmış id'nin yeniden koşulması" sayılmaz. Yarım problemlerin çağrıları bütçe sayacına girer.

### 11.6 Kurgusal hata uygulanışı (§6; yeni tanım YOK)
- **Uygulanan / uygulanmayan ölçüler:**
  - H-ana-1: ✓ (karar düzeyi, CoT_S'ye karşı).
  - H-ana-2 / H-ana-3: — (tek ajan; iterasyonlar karar basamağı değildir).
  - Oracle gap: — (tek çıktı).
- **H-1:** `metrikler.h1(soru, model_metni, baglam=gozlem_metni)`.
  - `model_metni`: problemin bütün `log`'ları ve final çıktısı, `"\n"` ile birleştirilmiş; model tarafından yazılmış metindir.
  - `gozlem_metni`: bütün `Observation` metinleri, hata ve ayrıştırma iletileri dahil.
  - Gerekçe: §6 tablosundaki baglam kuralı (modelin isteminde **görülen** önceki metin dayanaklıdır). Araç sonucu "önceki hesap sonucu"dur.
- **H-1b:** `metrikler.h1b_aritmetik(model_metni)`.
- **Yorum kuralı (v), ön-kayıtlı:** H09'un H-1 değeri, gözlemler dayanak sayıldığı için baglam = `None` tabanıyla (CoT, ToT) **doğrudan karşılaştırılamaz** (kural (i) ile aynı uyarı). H09'un H-1b değeri de aracın sonucunu kopyalayan çözümlerde **tanım gereği** düşer. "ReAct/araç kurgusal hatayı azalttı" diye yazılmaz. Tabloya bir H09 sütunu eklenir; dipnot bu kuralı anar.

### 11.7 Görülmemiş-iyi denetimi (§7'nin H09'a uygulanışı)
- **Standart bayraklar:** F1, F2, F4, F5 ve F6 aynı eşiklerle uygulanır (D = H09). F6'da son karar None eşiği kart gereği %5'tir (ToT ile aynı); `length` eşiği çağrı düzeyinde %1'dir.
- **Karta özgü eşikler:**
  - H09 − CoT > +3.5 (Wei Ek B Tablo 1 hesap makinesi azamisi)
  - val Δ > +2.34
  - test H09 > 0.960
  - havuz dışı doğru: val ≥ 3, test ≥ 5
- **İNCELE işlemi:** §7 aynen. Ek olarak araç girdi/çıktı günlüğü ve "gözlemde gold var / karar yanlış" vaka listesi okunur.

### 11.8 Bütçe ve sıra (§9'a ek)
**Sayaç ve projeksiyon (§10 ek satırından):** proje ≈ 99.4k çağrı; zorunlu E1/E2 kalemleriyle ≈ 123.7k (E2-ab ile ≈ 127.6k). Tavan 140 000 çağrı / 300 M token.

| Kalem | Problem-koşusu | Çağrı (tahmin; aralık) | Token (tahmin) |
|---|---|---|---|
| H09 val (duman 20 + ön-uçuş 40 + tam 900) | 960 | ≈ 3.4k (1.9k–4.8k) | ≈ 2.7 M |
| H09 test (duman 20 + 3 × 1319) | 3 977 | ≈ 13.9k (8.0k–19.9k) | ≈ 11 M |
| Yeniden deneme / 429 payı %2 | | ≈ 0.35k | |
| **H09 toplam** | **4 937** | **≈ 17.6k (10.1k–25.2k; en kötü 35.3k)** | **≈ 14 M (7–30 M)** |

- **Projeksiyon:** zorunlu kalemler + H09 ≈ **141.3k** (aralık 133.8k–148.9k).
  - Nokta tahmini tavanın **üstündedir**. Başa baş noktası **c̄ ≈ 3.24 çağrı/problem** (E2-ab de koşulursa ≈ 2.46).
  - `konu.md`'nin "~15k → ≈ 139k" tahmini c̄ ≈ 3.0'a karşılık gelir. P(aşım) ≈ 0.5.
  - Token: ≈ 114 M < 300 M.
- **Aşım kuralı (v1.1; §9 kuralına ek, onu değiştirmez):**
  - (1) **E2-ab, H09'dan sonra gelir ve ilk düşer.** H09 kullanıcının açık isteğidir ve konu kartı rakip listesini tamamlar; E2-ab isteğe bağlı bir ablasyondur.
  - (2) **Bütçe kapısı 1** (val ön-uçuş sonrası) ve **bütçe kapısı 2** (tam val sonrası) şu projeksiyonu hesaplar:
    `P = proje sayacı (scripts/butce_toplam.py) + bekleyen zorunlu E1/E2 test çağrıları + c̄_ölçülen × kalan H09 problem-koşusu × 1.02`
    **P > 140 000 ya da token > 300 M → DUR ve kullanıcıya sor** (`konu.md`). Kullanıcıya şu seçenekler sunulur ama şef seçmez: tavan artırımı ya da H09 testinin koşulmaması (val-only rapor).
  - (3) İterasyon sınırı, istem, araç açıklaması ve test kapsamı (tüm problemler × 3 seed) maliyet nedeniyle **değiştirilmez**. Değişiklik ancak H09b + kullanıcı onayıyla yapılır.

**Sıra (beklenen bilgi × olasılık / maliyet):**

| Sıra | Kol | Maliyet (1k çağrı) | P(kesin sınıf) | Bilgi değeri | Skor | Gerekçe |
|---|---|---|---|---|---|---|
| (koşuyor) | H07, H04-test, H08 test | — | — | — | — | §9 sırası değişmez |
| 1 | **H09 ReAct** | 17.6 | ≈ 0.5 (biçim maliyeti nedeniyle "zayıf" olasılığı orta; aksi "ayırt edilemez") | 1.0 (konu kartının adlandırdığı son rakip; kullanıcının açık isteği) | ≈ 0.03 | Rakip listesini tamamlar. H07'den pahalı, H08'den ucuz. Araç asimetrisi nedeniyle debate hakkında karar vermez; yalnız rakip tablosu. |
| 2 | E2-ab | 4.0 | düşük | 0.3 | ≈ 0.01 | Yalnız bütçe kapısı 2'den sonra pay kalırsa. |

- **Öldürülmüş/kapanmış kartlara referans:** H03 ÖLDÜR, H05 ÖLDÜR, H06 ÖLDÜR(b), H04 AYIRT EDİLEMEDİ. H09 bunların tekrarı değildir: debate manipülasyonu değil, araçlı tek-ajan rakip koludur. H07 (araçsız tek-istem ToT) ile ortak yanı yalnız "ek rakip kolu" statüsüdür.

### 11.9 Makale cümlesi (öneri)
*"ReAct rakip kolu (LangChain sıfır-örnekli ReAct şablonu, hesap makinesi aracıyla), kullanıcı isteği üzerine K5 kararından ve ikinci test açılışından sonra, koşumdan önce yazılmış bir kartla eklendi ve aynı açılış penceresinde koşuldu. Diğer kolların hiçbirinde olmayan bir araca eriştiği için karşılaştırması eşit koşullu değildir ve ana kararı değiştirmez."*
