# Tahlil — EK val: H09 ReAct (araçlı rakip kolu), Aile E3 val karşılıkları (keşifsel)

*deney-tahlilci · 2026-10-24 · mod: tur-tahlili (EK val) · kaynak `sonuclar/ek-analiz-h09-val.{md,json}` (`scripts/ek_analiz_h09.py --split val300 --dogrula`; regresyon **513/513**, H07 doğrulaması **97/97**, birim testi **GEÇTİ**) · sayılar `tahlil-ek-val-h09.json`. LLM çağrısı yok.*
*Araç asimetrisi: H09, diğer kolların hiçbirinde olmayan bir hesap makinesine erişir. Bu karşılaştırma eşit koşullu değildir ve K5 kararını (B) değiştirmez. val'de Holm uygulanmış olsa da sonuç karar vermez.*

Koşumlar: `runs/20261024-032130_h09-react_s0`, `…032227_h09-react_s1`, `…032320_h09-react_s2` (ek-val-react; aşama 1–3 kapıları GEÇTİ).

## 1. Ölçüm okuması (n = 300 × 3)
| satır | H09 acc | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | %95 GA | lehte/aleyhte anlamlı seed |
|---|---|---|---|---|---|---|
| S1 H09 − CoT | 95.33 ± 1.00 | **−2.00** | −3.67, −0.33, −2.00 | 2/13, 6/7, 2/8 | [−3.78, −0.33] | 0/1 (s0 p_Holm 0.0295) |
| S2 H09 − SC-3 (eşit çağrı, k_c) | | −1.78 | −2.33, −1.00, −2.00 | 3/10, 3/6, 3/9 | [−3.56, −0.22] | 0/0 |
| S3 H09 − SC-5 (eşit token, k_t) | | −2.00 | −2.33, −1.00, −2.67 | 3/10, 3/6, 2/10 | [−3.67, −0.44] | 0/0 |

İkincil satırlar (düzeltmesiz): H01 − H09 +1.89, H02 − H09 +2.00, H07 − H09 +0.11 [−1.78, +2.00], H08 − H09 +2.00, H09 − SC-1 −2.00.

**Val sınıfı (tanımlayıcı): "ayırt edilemez"**. S1'de 3/3 seed aleyhte yönde, ancak Holm'a göre anlamlı olan yalnız 1/3 seed var (kural ≥ 2/3). Δ, kart beklentisi [−6.0, +0.5] (nokta −1.5) içinde. S2/S3 de [−6.5, +0.5] (nokta −1.8) içinde.

## 2. Kırmızı bayrak taraması: **0**
- F1/F2/F5/F6 temiz. Kart eşiklerinin (Δ > +3.5, val Δ > +2.34) ikisi de yanlış. Havuz dışı doğru sayısı 0 (eşik 3). F4 val'de tanımsız.
- Ebeveynle bit-bit aynılık yok: b+c = 15/13/10. Kalıcı hata 0, kayıt denetimi 0, `####` sızıntısı yok (kapı).
- Beklentinin tersi çıkmadı: ReAct, ReWOO yönünde küçük bir kayıp gösteriyor.

## 3. Mekanizma (kart beklentileri; 14/14 aralık içinde)
- **Maliyet:** çağrı/problem 2.74 (seed 2.72/2.69/2.80; medyan 2, p90 4–5, maks 7). Beklenti 3.5 [2.0, 5.0]; ölçülen değer bunun altında. Token/problem 1 780 (beklenti ≈ 2.8k [1.5k, 6k]); bu, CoT'un ≈ 4.8 katıdır. Stop taklidiyle atılan çıktı her seedde ≈ 43k token.
- **Araç:** kullanım %88–90, geçerli gözlem alan problem %87–90 (≥ %60). Araç hata oranı %0.4–0.8 (hepsi sözdizimi; ≤ %15). Geçersiz araç adı ≤ %0.24.
- **Biçim:** ayrıştırma hatası %0.9–2.1 (≤ %10), adım sınırı/generate %1.7–2.7 (≤ %5; bu dilimde acc 0.60–0.80). None 0. Kırpılma (çağrı) ≤ %0.59. Final çıktıda `\boxed` %99.3–99.7. Stop taklidiyle kesilen çağrı %60–61.
- **Gözlem = gold ∧ karar yanlış:** 2/0/1 problem. Transkripsiyon kaybı ihmal edilebilir düzeyde.
- **Fiilen araçsız dilim** (n 36/38/31): acc 0.89/0.97/0.87. Araçlı dilim: 0.951/0.962/0.963 (keşifsel; dilimler seçilmiş örneklerdir).
- **Vaka okuması:** üç seedde de tekrarlayan C→W'ler (train-118, -2962, -3599) yanlış kurulmuş ifadenin kesin hesaplanmasından geliyor. Örnek 2962: 120 + 15 + 40 = 175, oysa gold 226. 3599 ise generate_ham yolunda bitiyor. Bu, kartın mekanizma (2) beklentisini doğruluyor: araç okuma/kurulum hatasını düzeltmez. Ortak yanlış cevap (CoT ile aynı) 3/4/5.

## 4. Kurgusal hata (§11.6)
`scripts/kurgusal_hata_h09.py --kol-json sonuclar/kol-ek-val-h09.json` ile hesaplandı. Bu, kilitli `kurgusal_hata.py`'ye **dokunmayan** ince bir sarmaldır (ADAPTOR["react"]). Çıktı `sonuclar/kurgusal-hata.*` içine H09 satırı olarak yazıldı. Çapraz denetim 70/70 eşit; diğer satırlar önceki çıktıyla bayt-eşit (yedek `sonuclar/_yedek-kh-0243/`).
- H09 H-1 **1.78 %** (16/900) [Wilson 1.10, 2.87], H-1b **0.56 %** (5/900). Bu değerler `ek_analiz_h09` sonucuyla aynıdır.
- CoT tabanı: H-1 1.56 %, H-1b 0.89 %. Baglamsız (keşifsel) H-1: 2.44 %.
- H-ana-1, CoT'a karşı: C→W 28/876 (3.20 %), W→C 10/24. Oracle gap "—".
- **Yorum kuralı (v):** gözlemler dayanak sayıldığı için H09'un H-1 değeri CoT/ToT ile doğrudan karşılaştırılamaz. "Araç kurgusal hatayı azalttı" diye yazılmaz.

## 5. k eşleşmesi (§11.2; test'ten önce sabit)
- **k_c = round(2.74) = 3**
- **k_t = round(1 780.1 ÷ 371.5 = 4.79) = 5**

İkisi de kart aralığında (k_c [2, 5], k_t [4, 16]). Test komutu: `--kc 3 --kt 5 --val-tok 1780.1 --val-json sonuclar/ek-analiz-h09-val.json`.

## 6. Bütçe kapısı 2 (§11.8(2); tavan 160 000, `konu.md` (d))
| kalem | çağrı |
|---|---|
| Proje sayacı (runs/*/metrics.json 123 999 + runs dışı 1 660) | 125 659 |
| ek-test (E1/E2) kalan | 0 (23 862 bitti; betik tamponu 477) |
| H09 test: 2.74 × 3 977 × 1.02 | 11 115 (aralık ≈ 11–14k) |
| H10 ızgara (kart §6) | 15 950 |
| **P zorunlu** | **152 724** (tamponla 153 201) → **GEÇTİ** |
| E2-ab (isteğe bağlı, 3 957 × 1.02) | +4 036 → 157 237 |

- Token tahmini ≈ 151 M (en kötü ≈ 162 M), sınır 300 M'nin altında.
- **E2-ab** yalnız H09 test c̄ ≤ 3.42 kalırsa sığar. Kötü durumda (H09 ≈ 14k) toplam 160.1k olur ve aşar. §11.8(1) gereği ilk düşen kalem E2-ab'dir.
- **Aşım hâlinde öncelik** (kartlardan): E2-ab düşer → H09 test (§11.8 sıra 1) → H10 kısmi ızgara: H01 R3 → H04 R2 → H06 R2 → H04 R3 → H06 R3 (H10 §6).
- %80 uyarı eşiği (128k) H09 testi sırasında aşılır (≈ 136.8k). Bu durum günlüğe yazıldı.
- **Not:** `scripts/butce_toplam.py` şu anda `ValueError` veriyor (`faz_bul` `20261021-173826_h07-tot-duman-fg_s0` koşumunu tanımıyor). Sayaç bu nedenle metrics toplamından elle yeniden üretildi; şefin betiği düzeltmesi önerilir.

## 7. Karar ve ön koşullar
**H09: TUT** (rakip kolu doğrulukla öldürülmez). Val sınıfı "ayırt edilemez", yön aleyhte, bayrak 0. Test'e girer (§2.5 seçimsiz).
- **Öğrenilen:** 8B model sıfır-örnekli ReAct biçimine sorunsuz uyuyor (biçim maliyeti ≈ 0). Kayıp, aracın düzeltemediği kurulum hatalarından ve ek C→W'den geliyor.

`kuyruk/ek-test-react.beklenti.json` ön koşulları:
- (i) aşama 3 + ek_analiz_h09 val TAMAM: ✓
- (ii) §10 H09 ek satırı + kilit ek alanları: ✓ (bu oturumda)
- (iii) bütçe kapısı 2: ✓
- (iv) `konu.md` (a2) kaydının kullanıcının kendi mesajına karşı doğrulanması: **şefte**. Bu doğrulamayı tahlilci yapamaz.
