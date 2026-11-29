# Tahlil — EK kol E1 (H07 sıfır-örnekli ToT), val300 × 3 seed

*2026-10-23 · deney-tahlilci (mod 2, ek-kol val tahlili). API çağrısı YOK. Bu belge keşifseldir: val'de Holm uygulanır ama karar
vermez (`on-kayit-metrikler.md` §4.5, `on-kayit-ek.md` §2.4). K5 kararı (B) değişmez. Kol, test görüldükten sonra eklenmiş,
ön-kayıtlı bir rakip koludur (`hipotezler/H07-tot.md`).*

- **Sayıların kaynağı:** `sonuclar/tahlil-ek-val-h07.json` ← `scripts/h07_val_tahlil.py` (yeni, yalnız okuma yapar). Betik
  `ek_analiz.py` ve `k5_analiz.py` fonksiyonlarını değiştirmeden import eder. **Neden `ek_analiz.py --split val300` koşulmadı:**
  val kipi `--h04t` ve `--h08` kayıtlarını zorunlu istiyor. H08 val s0/s1 HTTP 402 nedeniyle GEÇERSİZ (aşağıda §0). Betik E1'i
  ek_analiz ile aynı fonksiyonlarla (`Analiz.kiyas`, `holm_uygula`, `Boot`, `mekanizma`/`bayraklar` ToT dalı) hesaplar.
- **Regresyon kapısı (ek_analiz adım 1'in aynısı):** **513/513 eşit**. Kapsam: K5 kuru referansı, tahlil-tur1 ve tahlil-tur2 H04/H05.
- **Kurgusal hata:** `scripts/kurgusal_hata.py --kol-json` ile H07 val eklendi (tip `cot`). Çapraz denetim **70/70 eşit**. Diğer
  tüm satırlar eski `kurgusal-hata.csv` ile bayt eşit; dosyalar yeniden yazıldı (`sonuclar/kurgusal-hata.{csv,md,json}`).
  H-1/H-1b ve C→W/W→C sayıları iki betikte aynı çıktı.

## 0. Aşama kapıları ve arıza ayrımı

| aşama | rapor | sonuç | H07 için anlamı |
|---|---|---|---|
| 1 duman | `beklenti-ek-val-asama1.md` | GEÇTİ | — |
| 2 ön-uçuş | `beklenti-ek-val-asama2.md` | GEÇTİ: h07-tot-onucus 0.925 ∈ [0.80, 1.00], mekanik 0 ihlal | E-kapısı geçti |
| 3 tam | `beklenti-ek-val-asama3.md` (2026-10-23 bu tahlil için üretildi) | **İHLAL**: tek kırmızı satır `mekanik: 20261021-181405_h08_s0 (rc=4), 20261021-181529_h08_s1 (rc=130)` + `min_kosum` UYARI (3 < 6) | **Kaynağı 402, H07'yi etkilemez.** |

- **402 ayrımı:** İHLAL ve UYARI satırlarının ikisi de yalnız H08 koşumlarından geliyor. Neden Mistral API HTTP 402
  `billing_api_budget_exhausted`; kod hatası değil (günlük arıza tablosu, 2026-10-21 18:15). H07'nin üç koşumu H08'den önce bitti
  (18:07:54 → 18:14 civarı), rc=0, `n_hata`=0, 429=0. Aşama-3 raporundaki **H07 kurallarının hepsi 🟢 OK**: n=300, 1 çağrı/problem,
  None 0, model uyumsuz 0, kayıt denetim hatası 0, `test_` anahtarı 0, uzman uyumu ≥0.97 ve Δ vs CoT ∈ [−1, +0.0234].
- **Sınırdaki tek değer:** s1 kırpılma oranı 3/300 = **%1.00**. Kart eşiği "> %1" olduğundan ihlal değil. Kırpılan id'ler
  3515, 3557 ve 4657; birinde cevap doğru. Test'te izlenmeli: %1'in biraz üstü bile mekanik durdurmayı tetikler.
- **Süreç notu:** kuyruk dışında, `-fg`/`-fg3` adlı 2 ek duman koşumu (20 + 20 çağrı) var. Doğruluk alanı okunsa bile istem
  değişmedi: `prompt_sha1` tek, `d7e3d4b7…7923`. Bunlar sayılmaz, bütçeye girer.

## 1. Doğruluk ve birincil karşılaştırmalar (Aile E1, val karşılığı)

| kol | s0 | s1 | s2 | ort ± std |
|---|---|---|---|---|
| CoT (ebeveyn) | 0.9800 | 0.9667 | 0.9733 | 0.9733 ± 0.0067 |
| **ToT (H07)** | **0.9600** | **0.9467** | **0.9567** | **0.9545 ± 0.0069** |
| SC-1 = SC-2 kanonik | 0.9633 | 0.9767 | 0.9800 | 0.9733 ± 0.0088 |
| H01 (Du, t=1) | 0.9733 | 0.9733 | 0.9700 | 0.9722 ± 0.0019 |
| H02 | 0.9767 | 0.9733 | 0.9700 | 0.9733 ± 0.0034 |

k eşleşmesi (§0): ToT token/problem = **621.5** (seed 609.3 / 643.3 / 612.0), yani **k_t = round(621.5 / 371.5) = 2**, k_c = 1.
Bu değer §10 ek satırına yazılacak (test'te değişmez). **Tanım notu:** "None oy değil, eşitlikte ilk görülen" kuralı yüzünden
kanonik SC-2, SC-1 ile bit-bit aynı (1-1 eşitlikte ilk örnek kazanır). Bu yüzden Q3 ile "ToT − SC-1" satırı aynı sayıları verir.
Bu bir hata değil, ön-kayıtlı tanımın sonucu. Beklenen SC-2 de SC-1'e eşit (0.9722).

| satır | Δ ort (puan) | seed Δ | b (W→C) / c (C→W) seed | p_χ²cc (seed) | p_Holm (seed) | bootstrap %95 GA (problem, B=10k) | iki düzeyli GA (B=2k) |
|---|---|---|---|---|---|---|---|
| **Q1 ToT − CoT** | **−1.89** | −2.00 / −2.00 / −1.67 | 3/9 · 5/11 · 4/9 (Σ 12/29) | 0.149 / 0.211 / 0.267 | 0.447 / 0.211 / 0.535 | **[−3.44, −0.44]** | [−3.78, 0.00] |
| **Q2 H01 − ToT** | **+1.78** | +1.33 / +2.67 / +1.33 | 6/2 · 11/3 · 8/4 (Σ 25/9) | 0.289 / 0.061 / 0.386 | 0.578 / 0.123 / 0.535 | [+0.22, +3.33] | [−0.11, +3.78] |
| **Q3 ToT − SC-2 kanonik (eşit token)** | **−1.89** | −0.33 / −3.00 / −2.33 | 5/6 · 2/11 · 2/9 (Σ 9/26) | 1.000 / 0.027 / 0.070 | 1.000 / 0.080 / 0.211 | [−3.56, −0.33] | [−4.11, +0.33] |
| ToT − SC-1 kanonik (eşit çağrı; ikincil) | −1.89 | = Q3 | = Q3 | = Q3 | — | [−3.56, −0.33] | — |
| ToT − beklenen SC-1 / SC-2 | −1.77 / −1.78 | −1.22 / −2.55 / −1.55 | — | — | — | [−3.23, −0.44] / [−3.23, −0.45] | [−3.65, −0.09] / [−3.64, −0.12] |
| H02 − ToT (ikincil) | +1.89 | +1.67 / +2.67 / +1.33 | 7/2 · 11/3 · 8/4 | 0.182 / 0.061 / 0.386 | — | [+0.33, +3.44] | [0.00, +3.89] |

- **Sınıf (val, keşifsel; Q1 kuralı):** **ayırt edilemez.** Holm sonrası 0/3 seed aleyhte anlamlı (en küçük p_Holm 0.211).
  Yön ise 3/3 seed'de negatif ve problem-bootstrap GA'sı sıfırı dışlıyor. Doğru okuma: val300'de ToT CoT'tan **tutarlı biçimde
  ≈2 puan geride** ama seed başına McNemar bunu ayıramıyor (b+c = 12–16). Bu sınıf test'te Holm ile yeniden belirlenecek.
- **Q2 (debate ToT'ye karşı):** H01, ToT'nin +1.78 puan önünde, ama 0/3 seed Holm-lehte (s1 p_cc 0.061). Bu kazanç tartışmadan
  gelmiyor: H01'in CoT'a karşı farkı −0.11 (tahlil-tur1), yani fark ToT'nin kendi açığından doğuyor. Makalede "debate ToT'yi
  yendi" diye **yazılmamalı**. Doğru cümle: "ToT, CoT'un altında kaldı."

## 2. Ön-kayıtlı beklentilere karşı (kart "Beklenen etki")

| beklenti (kart) | ölçülen | durum |
|---|---|---|
| Δ(ToT − CoT) ∈ [−2.0, +1.0], nokta −0.5 | **−1.89** | aralık içinde, **alt uca yakın** (nokta tahmininin 1.4 puan altında) |
| Δ(ToT − SC-k_t) ∈ [−2.5, +0.5], nokta −0.8 | −1.89 | içinde |
| çıktı token medyanı = CoT × [1.5, 3.5] | ×1.84 / 1.78 / 1.76 (medyan 419.5/399.5/397 vs 228.5/224.5/226) | içinde (alt yarı) |
| toplam token/problem ≈ 0.7–1.4k | 621.5 | **biraz altında** (çıktı tahmini 500–1 200 iken ölçülen ort. 470; girdi 151) |
| k_t ∈ [2, 4] | 2 | içinde (alt uç) |
| son karar None ≤ %2 | %0 / %0 / %0 | içinde |
| `finish_reason=length` ≤ %1 | %0 / **%1.00** / %0 | sınırda (eşik dahil) |
| son `\boxed` ≥ %95 | %100 / %99 / %100 (s1'de 2 son sayı + 1 "answer is") | içinde |
| uzman yapısına uyum ≥ %70 | %97.7 / %97.0 / %98.3 | içinde |

Literatür çıpasına göre yön doğru: PanelGPT'de gpt-3.5 için Hulbert − CoT = −1.2. Büyüklük, ön-kayıtlı aralığın içinde.
"Beklentinin tersi" bayrağı yok.

## 3. Kırmızı bayrak taraması (on-kayit-ek §7, kart eşikleri)

| bayrak | eşik | ölçülen | var mı |
|---|---|---|---|
| F1 kol − eşit bütçe SC (k_c/k_t, kanonik/beklenen) | > +3.0 | −1.89 / −1.89 / −1.77 / −1.78 | yok |
| F2 kol − CoT | > +8.0 | −1.89 | yok |
| Kart: ToT − CoT > +4.0; val ToT − CoT > +2.34 (oracle tavanı) | — | −1.89 | yok |
| F4 Platinum | yalnız test | — | val'de uygulanmaz |
| F5 havuz ve CoT dışı doğru (val ≥ 3) | 3 | **0** (aday küme yalnız train-5515; ToT 3/3 seed'de yanlış) | yok |
| F6 mekanik: None > %5, length > %1, kalıcı hata > 0, `####` > 0 | — | 0 / %1.00 / 0 / 0 | yok |
| Ebeveynle bit-bit aynı (R5) | — | 3 seed'de 12–16 farklı karar | yok (değişiklik devrede) |
| Çıkarıcı denetimi | pred = son `\boxed` | 900/900 tutarlı. 19 yanıtta birden çok `\boxed` var, hepsinde son kutu alınmış. 10 rastgele vaka + 12 W→C vakanın hepsinde son kutu "Final Answer" altında. Bir "uzmanın" ara sayısı alınmamış. | temiz |

**Kırmızı bayrak sayısı: 0.**

## 4. C→W / W→C ve mekanizma

**CoT_S'ye karşı (H-ana-1):** C→W **29/876 = %3.31** [Wilson 2.31, 4.71], W→C **12/24 = %50.0** [31.4, 68.6]. Karşılaştırma için
(aynı tablo): SC-6 C→W 8/876 (%0.91), H01 12/876 (%1.37), H04 11/876 (%1.26). W→C bütün kollarda 10–13/24 aralığında.
→ **ToT'nin açığı tamamen yeni bozulmalardan geliyor:** kurtarma sayısı diğer kollarla aynı (12), bozma sayısı 2.4 kat.

| küme | s0 | s1 | s2 | not |
|---|---|---|---|---|
| kararlı-doğru 286'da (CoT 3/3 doğru) ToT yanlış | 6 | 9 | 7 | Σ 22/858 = %2.56, 18 farklı problem. H01 aynı kümede 2/1/2. |
| kurtarılabilir 12: W→C / C→W vs CoT | 3 / 2 | 5 / 2 | 4 / 2 | ToT doğru 8/7/8, CoT doğru 7/4/6 |
| kararsız 11: W→C / C→W vs CoT | 2 / 3 | 5 / 2 | 3 / 2 | |
| ToT 3/3 seed yanlış | 4834, 5515, 5599, 6286 | | | 5515/5599 güçlü altın-şüpheli, 4834/6286 zayıf altın-şüpheli |
| ToT ve CoT aynı yanlış cevap (ikisi de yanlış) | 3/3 | 3/5 | 4/4 | ortak okuma hatası baskın |

**Temiz-val (altın şüphesi ayıklanmış):** n=293 (7 altın-şüpheli hariç) Δ **−1.71** [−3.19, −0.34], b/c 9/24. n=298 (güçlü 2 hariç)
Δ **−1.79** [−3.24, −0.34], b/c 12/28. Altın şüphesi açığı açıklamıyor.

**H01'e karşı (ToT bakışıyla):** W→C 2/3/4, C→W 6/11/8 (Σ 9/25). H01'in ToT'den doğru aldığı problemlerin çoğu, ToT'nin
CoT'a karşı C→W listesiyle aynı (2856, 3467, 3924, 487…).

**Vaka okuması (C→W, s0; 4 vaka):** Örüntü kartın "aleyhte (2)" mekanizmasıyla aynı. Bir uzman kurulumu yazıyor, diğer ikisi
"Confirms" diyerek kopyalıyor. "Ayrılma" seyrek (ifade oranı %22 / %16 / %21) ve okuma hatasını yakalamıyor.
- train-2856: ilk 10 dakikalık Uber unutulmuş (170 dk yerine 180). Üç uzman toplamı onaylıyor; pred 2.83, altın 3.
- train-487: "4 halkayı 5 $'a" yanlış okunmuş. Uzman 1 belirsizliği fark ediyor, üçü de yanlış okumada birleşiyor; pred 2, altın 72.
- train-3467 ve 1385: hatalı kurulum (11 banknot; çit kenarı) uzmanlar arasında tartışılıyor ama sonunda ilk yazılan kurulum
  kazanıyor.
→ **Tek çağrının içindeki "üç uzman" bağımsız örnek değil, uyumcu yankı.** Uzun rol metni yeni okuma/kurulum hatası getiriyor
ama hata yakalamıyor. Bu, H01/H04'ün tur-1 uyumculuk bulgusunun (tahlil-tur1/tur2) tek-çağrılı karşılığı.

**Uzman uyumu (keşifsel):** uyumsuz yanıt sayısı yalnız 7/9/5. Doğruluk uyumlu 0.963/0.945/0.956, uyumsuz 0.857/1.000/1.000.
n çok küçük, yorum yapılmaz.

## 5. Maliyet

| kol | çağrı/problem | token/problem | ×CoT | duvar (s, seed) |
|---|---|---|---|---|
| CoT | 1 | 371.9 | 1.00 | 95.7 / 103.4 / 108.5 |
| **ToT** | **1** | **621.5** (girdi 151.2 + çıktı 470.4) | **1.67** | 106.1 / 143.4 / 121.2 |
| SC-2 (eşit token) | 2 | ≈743 | 2.00 | — |
| H02 | 3.1 | 1 458 | 3.92 | — |
| H01 | 6 | 4 717 | 12.68 | 936.5 / 968.6 / 946.5 |

Çıktı > 1000 token oranı %2.7 / %4.3 / %4.0, p90 718 / 732 / 694. Maliyet-doğruluk düzleminde ToT, CoT'un **sağında ve altında**
kalıyor: 1.67× token karşılığında −1.89 puan. Aynı token'la SC-2 (= SC-1) CoT düzeyinde. **Pareto'da baskılanmış.**
Gerçekleşen bütçe: val kuyruğu 960 çağrı (duman 20 + ön-uçuş 40 + tam 900), ≈0.59 M token. Kuyruk dışı fg dumanlarıyla
1 020 çağrı, ≈0.62 M token. Kart tahmini 960 çağrı / ≈0.9 M token.

## 6. Kurgusal hata (on-kayit-ek §6; tanımlar DONMUŞ)

| metrik | CoT (taban, baglam=None) | ToT (baglam=None) | not |
|---|---|---|---|
| **H-ana-1** C→W vs CoT | — | **3.31 % (29/876)** [2.31, 4.71] | SC-6 0.91 %, H01 1.37 % |
| **H-ana-1** W→C vs CoT | — | 50.0 % (12/24) [31.4, 68.6] | diğer kollar 41.7–54.2 % |
| H-ana-2 / H-ana-3 | — | — (tek aşama / tek ajan) | tanımsız |
| Oracle gap | — | **—** (tek çıktı) | `kurgusal-hata.md` H07 satırında "0.00" yazıyor; kart gereği "—" okunmalı |
| **H-1** dayanaksız sayısal öncül | 1.56 % (14/900) [0.93, 2.59] | **4.44 % (40/900)** [3.28, 6.00]; seed 5.00 / 4.33 / 4.00 | doğru 4.19 % (36/859), yanlış 9.76 % (4/41) |
| **H-1b** aritmetik | 0.89 % (8/900) [0.45, 1.74] | **1.56 % (14/900)** [0.93, 2.59]; seed 1.33 / 2.00 / 1.33 | GA'lar örtüşüyor |

- **Yorum kuralı (ii) uygulandı:** ToT content'inde üç "uzmanın" adımları ve ayrılan uzmanların ifadeleri birlikte sayılıyor.
  Yanıt ≈1.8 kat uzun ve aynı sayılar birçok kez yeniden yazılıyor. Bu yüzden çözüm düzeyindeki H-1 oranı kısmen **uzunluk/tekrar
  etkisi** taşıyor. Ön-kayıt gereği "son uzman" alt tanımı **eklenmedi**. Makale cümlesi: "ToT çıktılarında dayanaksız sayısal
  öncül içeren çözüm oranı CoT'un ≈2.8 katı (4.44 % vs 1.56 %, Wilson GA'ları örtüşmüyor). Ölçü çözüm düzeyinde olduğu için daha
  uzun, çok sesli metinler bu orana yapısal olarak daha açıktır."
- Karşılaştırılabilir taban yalnız baglam=None satırları: CoT, SC örneği, ToT. H01 t1'in 0.07 %'si tanım gereği düşük; ToT ile
  kıyaslanmaz.
- `kurgusal_hata.py` H07 val satırına `test_sonrasi=0` yazıyor (bayrak yalnız test bölmesine bakıyor). Kol test görüldükten sonra
  eklendi; bu, kartta ve bu belgede beyan ediliyor.

## 7. Karar (kart kuralı) ve test'e geçiş

- **H07 — TUT (rakip kolu; seçimsiz test'e geçer). Val sınıfı (keşifsel): "ayırt edilemez", yön aleyhte (3/3 seed).** Kart
  hükmü: "Rakip kolu doğrulukla öldürülmez." Val sonucu test'e girişi belirlemez (`on-kayit-ek` §2.5). Mekanik durdurma kuralı
  tetiklenmedi, E-kapısı geçti, kırmızı bayrak 0. Kart beklentileri karşılandı; Δ aralığın alt ucunda.
- **Öğrenilen (makaleye):** "Hulbert'in tek-istem ToT'si ministral-8b'de val300'de CoT'un 1.9 puan altında kaldı (3/3 seed aynı
  yön, seed başına McNemar ayırt edemedi). Bunu 1.67× token harcayarak yaptı. Açığın tamamı yeni C→W'den geliyor (29 vs 12 W→C).
  Tek çağrıdaki 'uzmanlar' bağımsız örnek değil; ilk yazılan kurulumu onaylayan bir yankı."
- **Test öncesi yapılacaklar (şef):**
  1. `on-kayit-ek.md` §10 ek satırına **H07 k_t = 2** yazılacak. Ek: SC-2 kanonik = SC-1 eşdeğerliği; ToT val token/problem 621.5.
     Test'te > %25 sapmada SC-k′ keşifsel kuralı ("test token'ı > %25 farklıysa") için referans 621.5.
  2. §10 satırı H08 k_t'yi de istiyor. H08 val (ek-val-v2) **API bütçesi gelene kadar koşamaz**. H07 test'i bu yüzden §10
     tamamlanmadan açılmamalı. Alternatif: şef §10'u kollara bölen bir v1.1 yazar. Bu bir uygulanış değişikliğidir ve test
     açılışından önce yapılmalıdır.
  3. Test'te s1'deki %1.00 kırpılma sınırda. Aşama-2'de (test1319[0:40]) "> %1" kuralı aynen uygulanacak.
- **Bütçe görüşü:** H07 test 3 957 çağrı / ≈2.5 M token (val ölçümüyle; kart tahmini 3.6 M). Şu an API bütçesi tükenmiş (402).
  Proje çağrı sayacı ≈ 96.5k + ek-val (H07 1 020 + H08'in yarım koşumları). Tavan 140k'nın altında.

## 8. Kaynak dosyalar
`runs/20261021-180754_h07-tot_s0`, `…180940_h07-tot_s1`, `…181204_h07-tot_s2` · CoT `runs/20261020-155536/155711/155855_baseline_s{0,1,2}` ·
SC havuzu `runs/20261020-160044/161833/163633_sc-havuz_s{9,10,11}` · H01 `runs/20261020-173927/175504/181112_h01_s{0,1,2}` ·
`sonuclar/beklenti-ek-val-asama{1,2,3}.md` · `scripts/h07_val_tahlil.py` · `sonuclar/tahlil-ek-val-h07.json` · `sonuclar/kurgusal-hata.{md,csv,json}`.
