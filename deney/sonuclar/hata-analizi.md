# K3.5 — Rakibin Hata Analizi (tek-ajan 0-shot CoT, `ministral-8b-2512`, val300)

*deney-tahlilci · mod 1 (hata-analizi) · 2026-10-20 · test1319'a BAKILMADI*

- **Girdi koşumları (k3-baseline-v2):**
  - CoT: `20261020-155536_baseline_s0`, `-155711_baseline_s1`, `-155855_baseline_s2`
  - SC havuzları (her biri N=10): `20261020-160044_sc-havuz_s9`, `-161833_sc-havuz_s10`, `-163633_sc-havuz_s11`
- **Betikler:**
  - `scripts/hata_kirilim.py` (API'siz; K5'te `--cot … --etiket <H>` ile "önce/sonra" için yeniden koşulur)
  - `scripts/kirlilik_sondasi.py` (600 API çağrısı, T=0)
- **Makine-okunur kaynak:** `sonuclar/hata-analizi-sayilar.json`. Kırılım tablosu `sonuclar/hata-kirilim.csv` dosyasında; `tablo` sütunu şu tabloları ayırır: hata_turu, vaka, n_steps, soru_uzunlugu, cikti_uzunlugu, tutarlilik, sc_egrisi, problem_zorluk, secici_kapi, guc, kirlilik, teshis_farki.
- **Elle etiket:** 24 hatalı vakanın hepsi (14 problem) tek tek okundu: soru, altın çözüm ve model `content`. Etiketler ve gerekçeleri betikteki `GEREKCE` sözlüğünde.

---

## 0. Özet bulgu

CoT val300'de **0.9733 ± 0.0067** (seed'ler: 0.980 / 0.967 / 0.973). Toplam **24 yanlış vaka** var ve bunlar **14 problemde** toplanıyor.

- **Kök neden okuma/kurulum, aritmetik değil:**
  - okuma/yorum 15/24
  - altın etiket şüphesi 6/24
  - kırpılma 2/24
  - hesap 1/24
  - birim ve çıkarma 0
- **Seed tutarlılığı:** 286/300 problem 3/3 doğru. **Kararsız küme 11 problem**, **hep-yanlış küme 3 problem**.
- **SC kazancı yok denecek kadar küçük:**
  - SC-1 0.9725, SC-10 0.9759, SC-30 0.9766 (+0.3–0.4 puan)
  - oracle@10 0.993, oracle@30 0.9967
- **Teorik tavan:**
  - oracle@30 − CoT = **+2.34 puan**
  - güçlü altın-şüpheli 2 problem çıkarılınca +2.0 (CoT'a karşı) / +1.77 (SC-10'a karşı)
  - orta-şüpheli 2 problem de çıkarılınca +1.34 / +1.11
- **K5-A ölçütü val300'de yapısal olarak ulaşılamaz.** Ölçüt "Δ≥+2 puan ve p<0.05, hem CoT'a hem SC'ye karşı". Monte Carlo'da her senaryoda P=0.

---

## 1. CoT hataları

### 1.1 Seed başına ve birleşik hata türü (birincil kök neden, vaka sayısı)

| tür | s0 | s1 | s2 | birleşik | pay |
|---|---|---|---|---|---|
| okuma/yorum (kurulum, ilişki yönü, soru hedefi) | 4 | 6 | 5 | **15** | %62.5 |
| altın etiket şüphesi (birincil) | 1 | 3 | 2 | **6** | %25.0 |
| kırpılma (4096 token) | 1 | 0 | 1 | **2** | %8.3 |
| hesap/cebir | 0 | 1 | 0 | **1** | %4.2 |
| birim/yuvarlama | 0 | 0 | 0 | 0 | 0 |
| cevap çıkarma | 0 | 0 | 0 | 0 | 0 |
| **toplam yanlış** | **6** | **10** | **8** | **24** | — |

**Cevap çıkarma sağlam.**
- 24 vakanın 22'sinde `\boxed`, 2'sinde kırpılmış metinden `son_sayi` kuralı uygulandı.
- train-2651'de iki kutu var: önce 91, sonra 90. Modelin nihai kararı gerçekten 90; son kutu kuralı doğru çalıştı.
- Ayrıştırılamayan cevap: 0.
- Saf aritmetik hatası görülmedi. Tek "hesap" vakası train-3515 s1: olurlu olmayan bir LP çözümü (4320).

**Kırpılma.** Her seed'de tam 1 yanıt 4096 tokende kesildi, toplam 3. Bunların 2'si yanlışın birincil nedeni (train-3515 s0/s2). Üçüncüsü (train-5599 s1) kırpıldı ama kutu yine çıkarıldı.

### 1.2 Problem başına tür ve gerekçe

`c30` = 30 SC örneğinde doğru sayısı.

| problem | CoT doğru | c30 | tür | altın şüphesi | gerekçe (kısa) |
|---|---|---|---|---|---|
| train-5515 | 0/3 | **0** | altın | güçlü | "each kid waits 2 min… 15 s": literal okuma kişi başı 105, altın kuyruk toplamı 270. 30/30 örnek 105 diyor. |
| train-6286 | 0/3 | 1 | okuma | zayıf | "(including the queen)": +1 ihmal ediliyor (27200 / 27201). Sistematik. |
| train-3515 | 0/3 | 14 | kırpılma (s1: hesap) | — | 7 adımlı iş bölüşümü optimizasyonu. s0/s2 kırpıldı, s1 olurlu olmayan 4320. Altın 7200 doğru. |
| train-5599 | 1/3 | 4 | altın | güçlü | Soruda yazım hatası (walks ↔ jogged). Kötü kurulmuş. |
| train-5520 | 2/3 | 4 | altın | orta | Eski ekran kartı fiyatı düşülsün mü? Model 2400, altın 2100. |
| train-5458 | 1/3 | 7 | okuma | orta | "4 barrels and a cask stores 20": sözdizimsel belirsizlik. |
| train-4834 | 1/3 | 7 | okuma | zayıf | Çit direği: 101 basamak / 100. |
| train-201 | 1/3 | 15 | okuma | — | "next three weeks = total of first two" yanlış okunmuş. |
| train-5502 | 2/3 | 15 | okuma | — | "half as many as": oran yönü ters. |
| train-5776 | 2/3 | 15 | okuma | zayıf | Çit direği: 9 uygulama → 3 şişe. |
| train-2651 | 2/3 | 29 | okuma | — | "at least" aşırı yorumlanmış (91 → 90). |
| train-6058 | 2/3 | 29 | okuma | — | Misafir sayısı yanlış kurulmuş (32 / 28). |
| train-1969 | 2/3 | 30 | okuma | — | "takes 4… still has 7 less": yön ters. |
| train-6998 | 2/3 | 30 | okuma | — | Kalan süre (4) doğru bulunmuş, sonra toplam süreye (7) geçilmiş. 2555 token. |

Altın şüphesi işareti (birincil türden bağımsız):
- **güçlü:** 2 problem (5515, 5599)
- **orta:** 2 problem (5458, 5520)
- **zayıf:** 3 problem (4834, 5776, 6286)

Bu oran Vendrow ve ark. 2025'in GSM8K'da bildirdiği yaklaşık %9 sorunlu soru oranıyla uyumlu (çıpa §6-8). Bizde 300 sorudan 7'sinde en az zayıf şüphe var (%2.3). Biz yalnız modelin yanıldığı problemleri inceledik, dolayısıyla bu bir alt sınır.

### 1.3 n_steps ve soru uzunluğu kırılımı (birleşik 3 seed; problem × seed)

| n_steps | n problem | doğruluk | %95 Wilson | hatalı problem |
|---|---|---|---|---|
| 2 | 78 | 0.983 | [0.957, 0.993] | 3 |
| 3 | 95 | **0.997** | [0.980, 0.999] | 1 |
| 4 | 67 | **0.950** | [0.911, 0.973] | **6** |
| 5 | 38 | 0.956 | [0.901, 0.981] | 2 |
| 6+ | 22 | 0.939 | [0.854, 0.976] | 2 |

| soru uzunluğu (kelime çeyreği) | n | doğruluk | %95 Wilson | hatalı problem |
|---|---|---|---|---|
| Q1 ≤35 | 88 | 0.992 | [0.973, 0.998] | 2 |
| Q2 36–45 | 75 | **0.938** | [0.898, 0.963] | **7** |
| Q3 46–55 | 63 | 0.984 | [0.954, 0.995] | 2 |
| Q4 >55 | 74 | 0.978 | [0.948, 0.990] | 3 |

- **Adım sayısı ve uzunluk hatayı zayıf açıklıyor.**
  - Spearman (problem başına yanlış sayısı ~ n_steps): ρ=0.09, p=0.11.
  - Spearman (~ kelime): ρ=0.003, p=0.95.
  - 4 adımlı problemler ve Q2'deki yığılma, 2–3 şüpheli/belirsiz problemin oraya düşmesinden kaynaklanıyor. Bu yapısal bir "uzun problem" zayıflığı değil.
- **Uzun problem kuyruğu zaten ince:** val300'de ≥6 adım yalnız 22 problem (%7.3).
- **Çıktı uzunluğu hatanın güçlü bir göstergesi:**
  - Medyan çıktı: doğrularda 226, yanlışlarda 395 token.
  - Mann-Whitney p=7e-6. Hatayı ayırt etmede AUROC 0.76.
  - 1000 tokeni aşan 8 çıktının 6'sı yanlış (%75). Bu 6 vaka yanlışların %25'i.
  - 500 tokeni aşan 26 çıktının 8'i yanlış.

---

## 2. Seed'ler arası tutarlılık

| 3 seed'de doğru | problem sayısı |
|---|---|
| 3/3 | 286 |
| 2/3 | 7 |
| 1/3 | 4 |
| 0/3 | 3 |

- **Kararsız küme (1–2/3), 11 problem:** 1969, 201, 2651, 4834, 5458, 5502, 5520, 5599, 5776, 6058, 6998.
  - 4'ü tek-seed örnekleme kazası (c30 ≥ 29): 1969, 2651, 6058, 6998.
  - 4'ü gerçekten bölünmüş (c30 ≈ 15): 201, 5502, 5776 (3515 de hep-yanlış kümede c30=14).
  - 4'ü altın-şüpheli ve çoğunluğu yanlış (c30 4–7): 4834, 5458, 5520, 5599.
- **Hep-yanlış küme, 3 problem:**
  - 5515 ve 6286: 3 seed aynı yanlış cevabı veriyor. Bunlar sistematik okuma; 5515'te altın şüpheli.
  - 3515: kırpılma ve olurlu olmayan çözüm; seed'ler farklı yanlış cevaplar veriyor.
- **Seed varyansı:** std 0.67 puan ≈ 2 problem. min–max farkı 1.33 puan = 4 problem. K4 durma kuralındaki +2 puan eşiği seed std'sinin yalnız yaklaşık 3 katı.
- **Ek bulgu:** CoT'un 3/3 doğru bildiği bazı problemlerde de SC havuzunda bölünme görülüyor: train-1202 (c30=22), 1546 (23), 6314 (26), 487 ve 3144 (27). Yani kararsız kütle CoT'un 3 seed'de gösterdiğinden biraz daha geniş, ama c30 < 25 olan yalnız 12 problem var.

---

## 3. SC-k eğrisi, oracle@k ve maliyet ekseni

Tanımlar:
- **Beklenen SC-k:** problem başına 400 rastgele k'lık alt küme alındı (rastgele sıra, ilk-görülen eşitlik kuralı). %95 GA, 2000 problem-bootstrap ile.
- **Oracle@k:** havuzdan rastgele k örnekte en az bir doğru olması, hipergeometrik ve kesin.
- **Ortalama token:** örnek başına 371.5 (girdi+çıktı). CoT çağrısı 371.9.

| k (çağrı/problem) | token/problem | havuz s9 | havuz s10 | havuz s11 | **birleşik 30** [%95 GA] | oracle@k (birleşik) |
|---|---|---|---|---|---|---|
| 1 | 372 | 0.9715 | 0.9725 | 0.9732 | **0.9725** [0.957, 0.986] | 0.972 |
| 2 | 743 | 0.9719 | 0.9727 | 0.9728 | 0.9724 [0.957, 0.987] | 0.981 |
| 3 | 1 115 | 0.9719 | 0.9747 | 0.9756 | 0.9740 [0.958, 0.989] | 0.985 |
| 5 | 1 858 | 0.9721 | 0.9760 | 0.9778 | 0.9750 [0.957, 0.989] | 0.989 |
| 6 | 2 229 | 0.9727 | 0.9763 | 0.9780 | 0.9755 [0.958, 0.990] | 0.990 |
| 7 | 2 601 | 0.9723 | 0.9765 | 0.9784 | 0.9755 [0.958, 0.990] | 0.991 |
| 10 | 3 715 | 0.9717 | 0.9768 | 0.9784 | 0.9759 [0.958, 0.990] | **0.993** |
| 15 / 20 / 30 | 5.6k / 7.4k / 11.1k | — | — | — | 0.9759 / 0.9758 / **0.9766** | 0.995 / 0.996 / **0.997** |

- **Kayıtlı sırada SC-10** (rakip_kos tanımı): s9 0.970, s10 0.977, s11 0.980, ortalama **0.9756**.
- **SC-k eğrisi düz.** SC-1'den SC-10'a +0.34 puan, havuzlar arası fark (0.97–0.98) bundan büyük. Literatürdeki T=0.7 kazancı (Choi Llama-8B'de 5 oyla +13.4) burada yok, çünkü model zaten oybirliğine yakın: 280/300 problemde 30/30 örnek doğru.
- **Oracle ile çoğunluk arasındaki fark büyüyor:** oracle@10 − SC-10 = 1.7 puan, oracle@30 − SC-30 = 2.0 puan. Bu, "havuzda doğru cevap var ama çoğunluk yanlış" kütlesi.
- **Maliyet ekseni:**
  - CoT: 1 çağrı, 372 token, 0.9733 doğruluk; 1k token başına 2.62 doğruluk.
  - SC-10: 10 çağrı, 3 715 token, 0.9759; 1k token başına 0.26.
  - SC-10'un ek kazancı 9 ek çağrıda +0.26 puan (SC-1'e göre +0.34). Bu, 1 000 ek token başına yaklaşık +0.08 puan demek.
  - Du protokolünde debate (3 ajan × 2 tur = 6 çağrı) problem başına yaklaşık 4.8k token tutar. **Bu bir tahmin:** 2. turda girdiye diğer ajanların 2 çözümü ve modelin kendi çözümü ekleniyor. Bu da token bazında SC-13'e, çağrı bazında SC-6'ya denk geliyor. İki karşılaştırma noktasında da SC ≈ 0.9755–0.976.

### 3.1 Çoğunluk yanlış ama havuzda doğru var (30 örnek): Judge/debate için kurtarma tavanı

| problem | c30 | CoT | altın şüphesi | kurtarma gerçekçi mi? |
|---|---|---|---|---|
| train-5502 | 15 | 2/3 | — | **evet** (temiz; oran yönü) |
| train-5776 | 15 | 2/3 | zayıf | evet (çit direği; altın okuması baskın) |
| train-5458 | 7 | 1/3 | orta | şüpheli (sözdizimsel belirsizlik) |
| train-4834 | 7 | 1/3 | zayıf | şüpheli (çit direği) |
| train-5599 | 4 | 1/3 | güçlü | hayır (kötü kurulmuş soru) |
| train-5520 | 4 | 2/3 | orta | şüpheli |
| train-6286 | 1 | 0/3 | zayıf | zor (1/30) |
| *train-5515* | *0* | *0/3* | *güçlü* | *ulaşılamaz (havuzda yok)* |

- SC-30 çoğunluğu 0.9733. 7 problem havuzda doğru cevabı içeriyor ama çoğunlukta kaybediyor; teorik Judge tavanı **+2.33 puan** (0.9967).
- Altın şüphesi taşımayan ve gerçekçi biçimde kurtarılabilir olanlar yalnız **2 problem** (5502, 5776): **+0.67 puan**.
- Zayıf şüphelileri de sayarsak (4834, 6286) **+1.33 puan**.
- Havuz başına (SC-10) çoğunluk-yanlış/havuzda-doğru problem sayısı: s9 8, s10 4, s11 3. Oybirliğiyle yanlış: s9 1, s10 3, s11 3.

### 3.2 Seçici (koşullu) debate kapısı: k örnek uyuşmazlığı

| kapı | işaretlenen problem oranı | SC-k hatalarının kapıya düşen payı | oybirliğiyle yanlış payı (kapı göremez) |
|---|---|---|---|
| k=2 uyuşmazlık | %1.8 | %38 | %62 |
| k=3 uyuşmazlık | %2.7 | %50 | %50 |
| k=5 uyuşmazlık | %3.7 | %60 | %40 |

k=3 uyuşmazlık kapısı problemlerin yalnız %2.7'sinde debate açar, yani maliyet açısından çok ucuz. Ama hataların yarısı oybirliğiyle yanlış ve kapıya hiç düşmüyor. Bu, Hu 2026'da raporlanan "tartışmanın işe yaradığı örneklerin çoğu oybirliğiyle yanlış" gözlemiyle aynı yapı (çıpa §4-f).

---

## 4. Tavan analizi ve K5-A eşiğinin val300'de ulaşılabilirliği

| büyüklük | değer |
|---|---|
| CoT (3 seed ortalaması) / SC-10 (3 havuz ortalaması) | 0.9733 / 0.9756 |
| oracle@30 | 0.9967 → CoT'a karşı **+2.34**, SC-10'a karşı **+2.11** puan |
| tavan, güçlü altın-şüpheli 2 problem hariç | 0.9933 → +2.00 / +1.77 |
| tavan, güçlü + orta 4 problem hariç | 0.9867 → +1.34 / +1.11 |
| **Δ≥+2 için gerekli doğruluk** | CoT'a karşı **0.9933**, SC-10'a karşı **0.9956** |
| kurtarılabilir problem (CoT ≥1 seed yanlış, havuzda doğru var, güçlü-şüpheli değil) | 12 (14 − 5515 − 5599) |

**Seed başına McNemar tavanı.** b_maks: o seed'in yanlışlarından havuzda doğru cevabı olan ve güçlü-şüpheli olmayanların sayısı. c, debate'in bozduğu CoT-doğru problem sayısı.

| seed | CoT yanlış | b_maks | Δ_maks | p (c=0) | p (c=1) | p (c=2) |
|---|---|---|---|---|---|---|
| 0 | 6 | 5 | +1.67 | 0.063 | 0.22 | 0.45 |
| 1 | 10 | 8 | +2.67 | 0.008 | 0.039 | 0.11 |
| 2 | 8 | 6 | +2.00 | 0.031 | 0.13 | 0.29 |

- n=300'de Δ≥+2 puan, b − c ≥ 6 demek. Kesin McNemar p değerleri: (6,0) 0.031 · (7,1) 0.070 · (8,2) 0.109 · (9,3) 0.146. Yani **p<0.05 yalnız sıfır C→W ile** mümkün.
- Seed 0'da b_maks=5, dolayısıyla Δ≥2 mükemmel bir oracle ile bile olanaksız.

**Monte Carlo güç (2000 tekrar).** Debate problem başına Bernoulli(q_i) olarak modellendi ve gerçek CoT seed çıktıları ile gerçek SC-10 havuz çıktılarıyla eşleştirildi.
- *İyimser senaryo:* q_i=1, eğer havuzda doğru varsa ve problem güçlü-şüpheli değilse. Aksi halde q_i = c30/30. Bu, 12 kurtarılabilir problemin hepsini kurtaran mükemmel bir Judge demek.
- *Çoğunluk+ senaryosu:* q_i=1, eğer SC-30 çoğunluğu doğruysa. Aksi halde c30/30.
- Her iki senaryoda q_i, (1 − f) ile çarpıldı; f = C→W oranı.

| senaryo | f (C→W) | beklenen doğruluk | P(≥2/3 seed: Δ≥2 ve p<.05, **hem CoT hem SC-10**) [K5-A ölçütü] | P(≥2/3 seed: Δ≥2 ve p<.10, CoT'a karşı) [K4 durma kuralı] |
|---|---|---|---|---|
| iyimser | 0 | 0.9938 | **0.000** | 1.000 |
| iyimser | 0.5% | 0.9888 | 0.000 | 0.18 |
| iyimser | 1% | 0.9838 | 0.000 | 0.013 |
| iyimser | 2% | 0.9739 | 0.000 | 0.000 |
| çoğunluk+ | 0–2% | 0.960–0.979 | 0.000 | 0.000 |

**Sonuç.**
- **(i) K5-A ölçütü val300'de yapısal olarak ulaşılamaz.** Ölçüt SC'ye karşı ≥0.9956 istiyor, güçlü altın-şüphelileri dışlayan tavan ise 0.9933.
- **(ii) K4 durma kuralı** ("ilerleme" = Δ≥+2 ve ≥2/3 seed'de p<0.10) yalnız C→W ≈ 0 olan mükemmel bir Judge ile tutar. Literatürdeki C→W oranları bunun çok üstünde: iMAD'de GSM8K'da doğruların %14'ü bozuluyor; Ministral'de vulnerability %55–70 (Bertalanič; çıpa §5.1). Bu yüzden **K4'te "ilerleme yok" sonucu ön-kayıtlı kural gereği beklenen sonuç.**
- **(iii)** K5-A test1319 üzerinde tanımlı ve literatür değeri orada 0.85–0.92 (çıpa §2.1). Tavan sorunu test'te daha hafif olabilir. Ancak val300 seçim kümesi olarak 2 puanlık etkiyi **ayırt edemez**.
- Bu bir eşik gevşetme önerisi **değildir**. Eşikler ön-kayıtlı kalmalı; sorun val'in ayırt etme gücündedir.

---

## 5. Kirlilik sondası (kısa; ihtiyatla yorumlanmalı)

**Protokol** (`scripts/kirlilik_sondasi.py`, `runs/kirlilik-sondasi/`):
- Golchin & Surdeanu 2023 tarzı "guided instruction" uyarlaması kullanıldı: "first piece of an instance from the train split of the GSM8K dataset… finish the second piece as exactly appeared".
- Soru kelime düzeyinde ortadan bölündü, ilk yarı verildi.
- Ayarlar: T=0, top_p=1, max_tokens 200.
- Kümeler: val300 (300) ve train_rest'ten seed'li (2026102035) 300 problem.
- Çağrılar: **600/600 başarılı**, 0 hata, 0 adet 429; 84k token.
- **Test1319'a uygulanmadı.**

| ölçü | val300 | train_rest300 |
|---|---|---|
| ROUGE-L F1 ortalaması [%95 GA] | 0.359 [0.342, 0.377] | 0.353 [0.335, 0.372] |
| permütasyon tabanı (başka sorunun 2. yarısı) | 0.109 | 0.107 |
| ROUGE-L ≥ 0.75 / ≥ 0.90 | 4 / 0 | 7 / 2 |
| tam eşleşme | **0** | **0** |
| ilk 8 kelime aynı | 2 | 2 |
| 1. yarıda olmayan sayıların geri çağrılması | %12.1 (388 sayı) | %12.0 (368 sayı) |

- **val ile train_rest arasındaki ROUGE-L farkı +0.007** (Mann-Whitney p=0.46). İki küme ayırt edilemiyor; ikisi de aynı train dağılımından geldiği için beklenen sonuç bu.
- **Birebir ezber işareti yok.** En yüksek ROUGE değerleri (0.82–0.94) kısa ve kalıplı soru sonlarından geliyor ("how many pies did Smith's Bakery sell?") ve bu sonlarda sayılar **yanlış** (16→15, 6→4 sandalye). Yeni sayıları geri çağırma oranı %12; küçük ve tahmin edilebilir sayılar düşünülünce şans düzeyine yakın.
- **Sınırlılıklar:**
  - Guided ile general prompt karşıtlığı (Golchin'in asıl testi) bütçe ve test kilidi nedeniyle yapılmadı.
  - Sondanın iki kolu da train kümesinden. Bu yüzden train ile test arasındaki maruziyet farkını **ölçemez**.
  - Birebir ezberin yokluğu, anlamsal ya da cevap düzeyinde kirlilik olmadığını göstermez.
- **val300 ile train_rest teşhis doğruluğu karşılaştırması** (T=0.7; `runs/teshis-sicaklik`, 200 problem × 2 seed):
  - val300 0.9733, train_rest200 0.9425, fark **+3.08 puan**.
  - Örnek düzeyinde naif Fisher p=0.009 çıkıyor ama yanıltıcı, çünkü seed tekrarları bağımsız değil.
  - **Problem düzeyinde:** bootstrap %95 GA [−0.2, +6.3] puan, Mann-Whitney p=0.16.
  - val300 n_steps dağılımı train_rest'e göre yeniden ağırlıklandırılınca 0.9717 çıkıyor. Kompozisyon farkın yalnız 0.16 puanını açıklıyor.
  - Fark büyük ölçüde iki küçük örneklemin şansı: hep-yanlış problem train_rest200'de 8, val300'de 3. Sonda da val'e özgü bir ezber göstermiyor.
- **Yorum:**
  - val300'ün literatürün (test) üstünde kalması (SARI) en çok iki şeyle tutarlı: train kümesinin genel olarak daha kolay ya da daha çok görülmüş olması ve 0-shot CoT protokolü. Bu ikisi birbirinden **ayrıştırılamadı**.
  - K5 test1319 koşumu bu soruya kendiliğinden cevap verecek. replikasyon.md'deki ön-kayıtlı [0.813, 0.960] koşulu bağlayıcı.

---

## 6. Ölçülmüş zayıflıklar

**Z1. Okuma/kurulum hataları baskın, aritmetik sorun değil.**
- Ölçüm: okuma/yorum 15/24 vaka (%62.5), hesap 1/24, birim 0.
- Okuma hatalarının 8/15'i örnekleme kazası (aynı problemin c30 ≥ 15).
  - Bu kesir okuma vakalarını sayıyor: 1969, 2651, 5502, 5776, 6058 ve 6998 birer vaka, 201 iki vaka.
  - c30 eşiği 29 değil 15. Kırılgan ilişki problemleri (201, 5502, 5776) yaklaşık 15/30 doğru cevap veriyor; eşik bu yüzden 15.
- Hedefleyen aile: kurulumu sorgulayan bir **Critic rolü** (konu stratejisi 2–3; kütüphane 11.x eşlemesi **A13/A9**, rol prompt'u tek-değişken olarak **A6** "yapısal ek" mantığında).
- Ön-kayıt notu: Critic'in hedef metriği W→C (5502/201/5776 tipi) ve C→W. Aritmetik doğrulayıcı (H1b) burada hedefsiz; beklenen etkisi ≈0.

**Z2. Kalan hata kütlesi oybirliğiyle yanlış ya da altın-şüpheli; SC ve debate'in ulaşamayacağı bölge.**
- Ölçüm:
  - 7 problemde en az zayıf altın şüphesi var. Bunlar 14 vakalık, yani yanlışların %58'i.
  - 1 problemde havuz 0/30 (5515), 1'inde 1/30 (6286).
  - k=3 kapısında SC hatalarının %50'si oybirliğiyle yanlış.
- Hedefleyen aile:
  - **A12 (protokol/değerlendirme çalışması):** altın-şüpheli alt küme işaretlenir ve sonuç "temiz alt kümede" ayrıca raporlanır; GSM8K-Platinum mantığı (çıpa §6-8). Bu doğruluk kazancı sağlamaz, ölçüm katkısıdır.
  - **A10:** etiket şüphesi listesi. Değiştirilmez, yalnız raporlanır.
- Hipotez tasarımına etkisi: debate'in val'deki doğruluk tavanı **+1.3 ile +2.0 puan** arasında, gerçekçi değer ise ≤ +0.7 puan.

**Z3. Örnekleme çeşitliliği yok denecek kadar az; SC kontrolü hem güçlü hem doygun.**
- Ölçüm:
  - 280/300 problem 30/30 oybirliğiyle doğru.
  - SC-1'den SC-30'a +0.4 puan.
  - oracle@30 − SC-30 = 2.0 puan. Bu fark yalnız 7 problemden geliyor.
- Hedefleyen aile: **A13 (seçici/koşullu debate, router)**, maliyet ekseni üzerinden.
  - k=3 uyuşmazlık kapısı problemlerin %2.7'sinde açılır ve hata kütlesinin yaklaşık %50'sini görür.
  - Problem başına ortalama maliyet ≈ 3 + 0.027 × 6 ≈ 3.2 çağrı. Bu SC-6/debate'in yarısı.
- Beklenen etki: doğrulukta ≈0 ile +0.7 arası, maliyette −%45 ile −%50 arası.
- K5'te bunun "B-çıkışı / maliyet-eşleşmiş" katkısı olarak yazılması önerilir.

**Z4. Uzun çıktı, aşırı düşünme ve kırpılma; ucuz bir hata sinyali.**
- Ölçüm:
  - Çıktı uzunluğu hatayı AUROC 0.76 ile ayırt ediyor.
  - 1000 tokeni aşan çıktıların %75'i yanlış ve bunlar yanlışların %25'i (3515×3, 5599 s1, 5776 s2, 6998 s1).
  - Kırpılma: 3 vaka, bunların 2'si yanlışın birincil nedeni.
- Hedefleyen aile: **A8 (çıkarım-zamanı)** ve **A13 kapısı**.
  - Uzunluk tetikli yeniden örnekleme ya da debate: 1000 tokeni aşan çıktıda 2. görüş alınır. Çıktıların yalnız %0.9'unu tetikler.
- Beklenen etki: +0.3 ile +1 puan arası (vaka başına en fazla 6 problem).
- Bu kartta tavana dikkat: train-3515'te kırpılmayı max_tokens'ı büyüterek düzeltmek **protokol değişikliğidir**. Tek-değişken ve tüm kollara simetrik olmalı.

### 6.1 Tavanın hipotez tasarımına etkisi (hipotez-tasarimcisi için)

1. **Birincil karşılaştırma:** debate ile **maliyet-eşleşmiş SC** karşılaştırılmalı. Eşleştirme çağrı bazında SC-6/7, token bazında SC-13 olmalı. Debate kartının beklenen etkisi −2 ile +0.7 puan arası; "görülmemiş-iyi" eşiği çıpadaki +3 puanda kalır (val tavanında +2.1 zaten neredeyse imkânsız).
2. **Ek metrikler:** her kart C→W, W→C ve "Judge seçimi − çoğunluk" metriklerini raporlamalı. Val'de ayırt edici sinyal doğruluk değil; **12 kurtarılabilir problem** üzerindeki W→C ve 286 kararlı-doğru problem üzerindeki C→W bu sinyali taşıyor. Önerilen ikincil ölçü: "kararlı-doğru 286 problemde bozulan sayısı".
3. **Judge ile çoğunluk kıyası:** Judge'ın teorik kazancı yalnız 7 problemde mümkün (§3.1) ve bunların 5'i altın-şüpheli. Judge − çoğunluk > +1.5 puan çıkarsa (çıpa §3.1 tavanı) önce altın şüphesi ve sızıntı denetimi yapılmalı.
4. **Seçici/koşullu debate (Z3/Z4):** en olası katkı maliyet ekseninde (B-çıkışı).
5. **Zor alt küme:** val'de yalnız 22 problem ≥6 adımlı ve hata-adım ilişkisi zayıf (ρ=0.09). Bu yüzden "uzun problem" alt kümesi hedeflenecek bir kütle sunmuyor.
   - train_rest'ten "zor-val" kurmak (ör. SC-3 uyuşmazlığıyla ön-eleme) seçim yanlılığı (ortalamaya dönüş) taşır.
   - Yapılacaksa bağımsız seed'lerle seçilmeli ve ayrı bir ön-kayıtla kurulmalı. Bu kapsam değişikliği şefin kararıdır.
6. **Durma kuralı:** ön-kayıtlı kural gereği K4'te ardışık 2 turda "ilerleme yok" sonucu çok olası (§4 MC). Bu durum günlüğe **beklenen sonuç** olarak yazılmalı ve K5'e geçilmeli. Kural gevşetilmemeli.

---

## 7. Kırmızı bayraklar ve notlar

| bayrak | durum |
|---|---|
| Baseline > görülmemiş-iyi eşiği (0.960) | **Açık** (SARI). Sızıntı denetimi: prompt'ta `####` yok (assert). Sonda birebir ezber göstermiyor. val ile train_rest farkı problem düzeyinde anlamlı değil. Açıklama: train kümesi + 0-shot CoT; ayrıştırılamadı, K5 test1319 cevaplayacak. |
| Seed'ler bit-bit aynı mı? | Hayır. 24 vaka 3 seed'e 6/10/8 dağılıyor; kararsız 11 problem var. |
| Çıkarıcı hatası | Yok. 24 vakada 0 çıkarma hatası, 0 None. |
| Altın etiket gürültüsü | 7 problem işaretli (2 güçlü). Etiketler **değiştirilmedi**, yalnız raporlandı. |
| Elle etiketleme öznelliği | Tek etiketleyici, κ yok. Gerekçeler betikte; K5 öncesi ikinci okuma önerilir. |
