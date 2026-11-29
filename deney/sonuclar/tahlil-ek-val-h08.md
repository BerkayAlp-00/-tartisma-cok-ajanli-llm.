# Tahlil — EK kol E2 (H08 Solver × 3 + okuma-Critic + Judge), val300 × 3 seed

*2026-10-24 · deney-tahlilci (mod 2, ek-kol val tahlili). API çağrısı YOK. Belge keşifseldir: val'de Holm uygulanır ama karar
vermez (`on-kayit-metrikler.md` §4.5, `on-kayit-ek.md` §2.4). K5 kararı (B) değişmez. Kol, test görüldükten sonra eklenmiş,
ön-kayıtlı, M2 sapmalı bir birleşim koludur (`hipotezler/H08-tam-mimari.md` §0).*

- **Sayıların kaynağı:** (i) `sonuclar/ek-analiz-val.json/.md` ← `scripts/ek_analiz.py --split val300` (ön-kayıtlı betik, değişmedi,
  sha256 `c706b407…`). Bu çıktı test analizinde `--val-json` girdisi olacak. (ii) `sonuclar/tahlil-ek-val-h08.json` ←
  `scripts/h08_val_tahlil.py` (yeni, yalnız okuma yapar). Kartın "Yan etkiler" satırındaki, ek_analiz'in üretmediği kalemleri
  hesaplar: kümeler, temiz-val, Judge dilimleri ve vaka listesi, Critic havuzu, maliyet.
- **Regresyon kapısı (ek_analiz adım 1):** **513/513 eşit**. Kapsam: K5 kuru referansı, tahlil-tur1, tahlil-tur2 H04/H05.
  E1 satırları `tahlil-ek-val-h07.md` ile birebir aynı çıktı (Q1–Q3 Δ, b/c, p_Holm, GA).
- **Dışlanan koşumlar:** `20261021-181405_h08_s0` (rc=4, 132 hatalı çağrı) ve `20261021-181529_h08_s1` (yarım) **GEÇERSİZ**.
  Neden HTTP 402 (günlük arıza tablosu, 2026-10-21 18:15). Hiçbir hesaba girmedi. Ek-val v1 duman/ön-uçuş (`180729`, `180747`) ve
  kuyruk dışı `-fg` dumanları da yerine ek-val-v2 kullanıldığı için sayılmadı. Hepsi bütçeye girer (§6).
- **Kurgusal hata:** `scripts/kurgusal_hata.py --kol-json sonuclar/kol-ek-val.json` ile H08 val eklendi (tip `judge`, kaynak H04).
  Çapraz denetim **70/70 eşit**. Eski 64 satır bayt-değer eşit, yalnız 4 H08 satırı yeni. H08 satırları ek_analiz ile aynı:
  C→W 13/876, W→C 13/24, Judge H-1 2/900, oracle gap. Dosyalar: `sonuclar/kurgusal-hata.{csv,md,json}`. Val ek tablosu
  `sonuclar/kurgusal-hata-tablosu-val.md` adıyla kaydedildi; test analizinin yazacağı `kurgusal-hata-tablosu.md` ile karışmasın diye.

## 0. Aşama kapıları (ek-val-v2)

| aşama | rapor | sonuç | not |
|---|---|---|---|
| 1 duman | `beklenti-ek-val-v2-asama1.md` | GEÇTİ (uyarılı: min_kosum 1 < 2) | smoke20 1.00. Bayt denetimlerinin hepsi 0: Judge girdisi, H04 yedeği, tur-0, CRITIC_BLOK, maske kaçak. |
| 2 ön-uçuş | `beklenti-ek-val-v2-asama2.md` | GEÇTİ (uyarılı) | **E-kapısı:** val300[0:40] 0.975 ∈ [0.90, 1.00]; \|H08 − H04\| 0/40 ≤ 2; ezme 0/40 ≤ 3 |
| 3 tam | `beklenti-ek-val-v2-asama3.md` | GEÇTİ (uyarılı: min_kosum 3 < 6, tek kol) | Mekanik ihlal 0. `n_hata` 0, None 0, kırpılma 0, `test_` anahtarı 0. 429 sayısı 29 / 0 / 48, hepsi yeniden denendi. |

## 1. Doğruluk ve birincil karşılaştırmalar (Aile E2, val karşılığı; m = 4, Holm seed içinde)

| kol | s0 | s1 | s2 | ort ± std |
|---|---|---|---|---|
| CoT | 0.9800 | 0.9667 | 0.9733 | 0.9733 ± 0.0067 |
| H01 (Du, t=1) | 0.9733 | 0.9733 | 0.9700 | 0.9722 ± 0.0019 |
| H04 (H01 + Critic; diff-ebeveyn) | 0.9767 | 0.9733 | 0.9733 | 0.9744 ± 0.0020 |
| **H08 (H04 tur-1 + Judge)** | **0.9767** | **0.9733** | **0.9700** | **0.9733 ± 0.0034** |
| SC-8 kanonik (eşit çağrı) | 0.9700 | 0.9767 | 0.9800 | 0.9756 ± 0.0051 |
| SC-21 kanonik (eşit token) | 0.9767 | 0.9767 | 0.9767 | 0.9767 ± 0.0000 |
| ToT (H07; ikincil) | 0.9600 | 0.9467 | 0.9567 | 0.9545 ± 0.0069 |

**k eşleşmesi (`on-kayit-ek` §0):** H08 token/problem = **7 870.0**. Seed değerleri 7 967.7 / 7 796.1 / 7 846.3. Hesap: H04 kaynak
kaydının t ≤ 1 + Critic token'ı (6 959.4) + Judge token'ı (910.6). Buradan **k_c = 8** ve **k_t = round(7 870.0 / 371.5 = 21.18) = 21**.
Kartın tahmini ≈ 22 idi; ölçülen 21 sınırın (≤ 30) içinde. `metrics.json` `token_per_problem` ile ek_analiz `deb_token` aynı değeri veriyor.

| satır | Δ ort (puan) | seed Δ | b (W→C) / c (C→W) seed | p_χ²cc seed | p_Holm seed | p_binom seed | bootstrap %95 GA (problem, B=10k) | iki düzeyli (B=2k) |
|---|---|---|---|---|---|---|---|---|
| **R1 H08 − CoT** | **0.00** | −0.33 / +0.67 / −0.33 | 4/5 · 6/4 · 3/4 (Σ 13/13) | 1.000 / 0.752 / 1.000 | 1 / 1 / 1 | 1.000 / 0.754 / 1.000 | [−1.22, +1.33] | [−1.67, +1.67] |
| **R2 H08 − SC-8 kanonik** | **−0.22** | +0.67 / −0.33 / −1.00 | 2/0 · 1/2 · 1/4 (Σ 4/6) | 0.480 / 1.000 / 0.371 | 1 / 1 / 1 | 0.500 / 1.000 / 0.375 | [−1.00, +0.56] | [−1.67, +0.89] |
| **R3 H08 − SC-21 kanonik** | **−0.33** | 0.00 / −0.33 / −0.67 | 1/1 · 2/3 · 1/3 (Σ 4/7) | 0.480 / 1.000 / 0.617 | 1 / 1 / 1 | 1.000 / 1.000 / 0.625 | [−1.11, +0.44] | [−1.44, +0.67] |
| **R4 H08 − H01** | **+0.11** | +0.33 / 0.00 / 0.00 | 2/1 · 1/1 · 1/1 (Σ 4/3) | 1.000 / 0.480 / 0.480 | 1 / 1 / 1 | 1.000 / 1.000 / 1.000 | [−0.44, +0.67] | [−0.67, +1.00] |
| H08 − beklenen SC-8 | −0.22 | +0.11 / −0.22 / −0.55 | — | — | — | — | [−1.10, +0.63] | — |
| H08 − beklenen SC-21 | −0.26 | +0.08 / −0.26 / −0.59 | — | — | — | — | [−1.11, +0.57] | — |
| *Critic payı: H04 − H01 (L2c − L2)* | +0.22 | +0.33 / 0.00 / +0.33 | 2/1 · 1/1 · 2/1 | — | — | — | [−0.44, +1.00] | — |
| *Judge payı: H08 − H04 (L2cj − L2c)* | **−0.11** | 0.00 / 0.00 / −0.33 | 0/0 · 1/1 · 0/1 | 1 / 0.480 / 1 | — | — | [−0.56, +0.22] | — |
| *H08 − ToT* | +1.89 | +1.67 / +2.67 / +1.33 | 7/2 · 12/4 · 9/5 | 0.182 / 0.080 / 0.423 | — | — | [+0.33, +3.56] | — |

- **Sınıf (val, keşifsel; kart kuralı):** R1–R3 için **"üstünlük koşulları sağlanmadı"**. 0/3 seed Holm-lehte. R2/R3'ün yönü
  aleyhte ama anlamlı değil. R4 için **"ROLLER KATKI VERMEZ"**: 0/3 seed lehte, 0/3 aleyhte, Holm sonrası p'lerin hepsi 1.
  Kartın öngördüğü en olası sınıf buydu (`on-kayit-ek` §9: "en olası sınıf ROLLER KATKI VERMEZ"). Sınıf test'te Holm ile yeniden belirlenir.
- **Okuma:** val300'de H08, CoT'la **aynı** doğrulukta (Σ b/c 13/13). H01'den yalnız 1 problem/900 farklı: Σ 4/3.
  Eşit bütçeli SC'nin 0.2–0.3 puan altında, GA'lar sıfırı içeriyor. 8 çağrı ve 21× CoT token karşılığında doğruluk kazancı yok.
- **Bileşen ayrışması:** H01 → H04 Critic payı +0.22, H04 → H08 Judge payı −0.11. Net R4 = +0.11. Judge, Critic'in küçük
  kazancının yarısını geri veriyor (§3).

## 2. Ön-kayıtlı beklentilere karşı (kart "Beklenen etki")

| beklenti (kart) | ölçülen | durum |
|---|---|---|
| Δ(H08 − H04) ∈ [−0.67, +0.33], nokta −0.1 | **−0.11** | içinde, noktada |
| Δ(H08 − H01) val ∈ [−0.56, +0.67], nokta +0.1 | **+0.11** | içinde, noktada |
| Δ(H08 − SC-k_c), Δ(H08 − SC-k_t) kanonik ∈ [−1.5, +0.5], nokta −0.3 | −0.22 / −0.33 | içinde |
| Critic yanlış alarm %0.5–4 (val %0.80) | **%0.80** (21/2620) [Wilson 0.52, 1.22] | içinde; kaynak kayıt H04 ile aynı (kopya) |
| Critic duyarlılık %20–60 | %33.8 (27/80) | içinde |
| INCORRECT sonrası değiştirme ≥ %50 | %77.1 (seed 75.0 / 84.6 / 73.3) | içinde |
| Yanlış alarm kaynaklı ajan C→W %0.3–3 | 12/900 = %1.33 (2 / 5 / 5) | içinde |
| Judge ezme oranı %0.3–2 | **%0.33** (3/900) [0.11, 0.98] | içinde (alt uç) |
| Ezme isabeti ≤ %50 | **1/3** (%33); tek isabet güçlü altın-şüpheli 5599 | içinde (§3) |
| Oybirliği diliminde ezme ≤ 1/seed (val) | 0 / 0 / 0 | içinde |
| Judge havuz dışı ≤ %1; None ≤ %2 | 0 / 0 | içinde |
| M1 maske oranı < %5 | %0 / %0.33 / %0.33 | içinde |
| İlerleme/üstünlük olasılığı < %1 | R1–R3 0/3 seed lehte | beklentiyle uyumlu |

Beklentinin tersi yok. Kartın her nokta tahmini ölçümle örtüşüyor. Bunun bir nedeni var: val'de tur-0, Critic ve tur-1 H04
kaydından aynen alındı ve bu kayıt kart yazılırken biliniyordu. **Val ölçümünün yeni bilgisi yalnız Judge adımıdır.**

## 3. Judge mekanizması (yeni bilgi)

| tur-1 bölünme dilimi | problem-seed | ezme | ezme doğru | not |
|---|---|---|---|---|
| 3/3 oybirliği | 895 | 0 | — | Judge oybirliğini hiç ezmedi |
| 2/1 | 5 | 3 (hepsi azınlık seçimi) | 1 | Judge doğru 2/5, çoğunluk doğru **3/5** |
| 1/1/1, None'lu | 0 | — | — | |

**Ezme vaka listesi:**

| S | id | tur-1 cevapları | altın | Judge | sonuç | not |
|---|---|---|---|---|---|---|
| 1 | train-2706 | 33, 33, 35 | 33 | 35 | **C→W** | Judge "son gust'tan sonra geri gitmez" diye yeniden yorumladı. **Critic'in H01'de geri aldığı problem** (tahlil-tur2). |
| 2 | train-487 | 72, 72, 342 | 72 | 342 | **C→W** | "4 halkayı 5 $'a" okunuşunu "halka başı 5 $" diye seçti. ToT'nin de düştüğü okuma hatası. **Critic'in geri aldığı ikinci problem.** |
| 1 | train-5599 | 88, 184, 88 | 184 | 184 | W→C | **Güçlü altın-şüpheli** (`ALTIN_GUCLU`). Judge "reviewers' feedback"e, yani Solver metnine taşınan Critic bilgisine dayandı. |

- **Asıl bulgu:** Judge'ın iki C→W'si, val'de Critic'in H01 akran-uyum bozulmalarından geri aldığı iki problem (2706, 487).
  Kart mekanizması (1) "Judge, Critic'in yanlış alarmla açtığı C→W'leri telafi eder" öngörüyordu. Ölçüm tersini gösteriyor:
  `judge_geri_aldi_critic_cw` = **0/0/0**, `judge_bozdu_h04_dogru` = **0/1/1**. Judge, bölünmüş dilimde gerekçesi daha
  "yorumlayıcı" olan azınlığı seçiyor ve Critic'in düzelttiği okumayı yeniden bozuyor. Tek "isabet" güçlü altın-şüpheli bir
  problemde. Temiz problemlerde isabet **0/2**.
- **Yanlış onay:** çoğunluk yanlışken Judge çoğunluğa katıldı: **22/23 = %95.7** [Wilson 79.0, 99.2]. Seed değerleri 7/7, 7/8, 8/8.
  Judge yanlış çoğunluğu yakalamıyor, onaylıyor. Etkisi neredeyse yalnız bölünmüş 5 problemle sınırlı ve orada da çoğunluktan kötü.
- Yedekli ile katı fark 0/0/0 (None yok). Judge çıktısı ort. 162–169 token. Tek uç değer: s2 train-6314, 2 445 token, `stop`.
  Bu vakada Judge önce 4'e kaydı, sonra oybirliğiyle 7'ye döndü; son `\boxed` 7 olduğu için doğru. H05 val'de aynı problem havuz
  dışı cevapla bozulmuştu. Test'te de izlenmeli: uzun Judge çıktısı + son kutu kuralı.
- Seçici hakem (keşifsel; yalnız bölünmüş problemde Judge) aynı doğruluğu veriyor (0.9767 / 0.9733 / 0.9700): oybirliğinde ezme yok.

## 4. Critic, C→W / W→C (H-ana) ve kümeler

**Critic (kaynak H04 val kaydı, H08 koşumunda yeniden sayıldı):**
- Yanlış alarm: oybirliği diliminde 5/2574, bölünmüş dilimde 16/46. VERDICT dağılımı CORRECT 2 652, INCORRECT 48, None 0.
- Critic-uyumu: INCORRECT sonrası %77.1, CORRECT sonrası %0.38.
- Sızıntı sayaçları: M3 0. K3 1 olay (s2). Maske kaçağı 0.
- Bu değerler `tahlil-tur2.md` H04 satırlarıyla aynı. Val'de Critic yeni çağrı değil.

| karşılaştırma | C→W | W→C | not |
|---|---|---|---|
| **H-ana-1** karar, CoT_S'ye karşı | **13/876 = %1.48** [0.87, 2.52] | **13/24 = %54.2** [35.1, 72.1] | H01 12/876, H04 11/876, ToT 29/876 |
| **H-ana-2** L1 (tur-0 çoğunluk) → L2c (H04 tur-1) | 3 | 3 | Critic'li tartışma turu |
| H-ana-2 L2c → L2cj (Judge) | **2** | 1 | 2706, 487 → C→W; 5599 → W→C |
| H-ana-2 L2 (H01) → L2cj (H08) = R4 | 3 | 4 | |
| **H-ana-3** ajan t0→t1, oybirliği diliminde C→W | 0/2574 | — | |
| H-ana-3 ajan t0→t1, bölünmüş dilim | 15/46 = %32.6 [20.9, 47.0] | 23/44 = %52.3 [37.9, 66.3] | = H04 val; tur-1 uyumu %98.9–99.2 |

| küme | s0 | s1 | s2 | not |
|---|---|---|---|---|
| kararlı-doğru 286'da (CoT 3/3 doğru) bozulma: H08 / H04 / H01 | 0 / 0 / 2 | 2 / 1 / 1 | 3 / 2 / 2 | Σ H08 **5**, H04 3, H01 5. Fark Judge'ın 2706/487 ezmeleri. |
| kurtarılabilir 12: W→C / C→W vs CoT | 4 / 4 | 5 / 2 | 3 / 1 | H08 doğru 7 / 7 / 8 |
| kararsız 11: W→C / C→W vs CoT | 3 / 5 | 5 / 2 | 2 / 1 | |
| H08 3/3 seed yanlış | 5458, 5515, 5520, 5776, 6286 | | | 5515 güçlü, 6286 zayıf altın-şüpheli |

**Temiz-val:** n = 293 (7 altın-şüpheli hariç): R1 **+0.46** [−0.57, +1.59] (b/c 10/6), R4 −0.11 [−0.57, +0.34].
n = 298 (güçlü 2 hariç): R1 0.00 [−1.23, +1.34], R4 0.00 [−0.56, +0.56]. Altın şüphesi sonucu değiştirmiyor. R4'ün tek
pozitif problemi (5599) güçlü-2 çıkarılınca R4 tam sıfıra iniyor.

## 5. Kırmızı bayrak taraması (on-kayit-ek §7, kart eşikleri)

| bayrak | eşik | ölçülen | var mı |
|---|---|---|---|
| F1 H08 − eşit bütçe SC (k_c/k_t; kanonik/beklenen) | > +3.0 | −0.22 / −0.33 / −0.22 / −0.26 | yok |
| F2 H08 − CoT | > +8.0 | 0.00 | yok |
| Kart: Judge payı Δ(H08 − H04) | > +1.5 | −0.11 | yok |
| Kart (val): Δ(H08 − H01) | > +1.0 | +0.11 | yok |
| Kart (val): Δ(H08 − CoT) | > +2.34 (oracle tavanı) | 0.00 | yok |
| Kart: Judge havuz dışı doğru (3 seed) | ≥ 3 | 0 | yok |
| Kart: W→C (vs CoT) ≥ %50'si 5515/5599 ya da M3 > 0 problemlerden | — | 13 W→C'nin 1'i (5599, s1); M3 > 0 problem yok | yok |
| F4 Platinum | yalnız test | — | val'de uygulanmaz |
| F5 havuz ve CoT dışı doğru | ≥ 5 | 0 | yok |
| F6 mekanik: son karar None > %2, Judge None > %3, Judge/tur-1 `length` > %1, kalıcı hata, seed, kopya bayt, tur-0 bayt | — | hepsi 0 | yok |
| Ebeveynle bit-bit aynı (R5) | — | H04'ten s1'de 2, s2'de 1 farklı karar; s0 aynı | yok. Değişiklik devrede ama etki alanı 3/900. |

**Kırmızı bayrak sayısı: 0.**

## 6. Maliyet ve bütçe

| kol | çağrı/problem | token/problem | ×CoT | not |
|---|---|---|---|---|
| CoT | 1 | 371.9 | 1.00 | |
| SC-8 / SC-21 | 8 / 21 | ≈ 2 972 / ≈ 7 802 | 8.0 / 21.0 | eşit çağrı / eşit token |
| H01 | 6 | 4 717 | 12.7 | |
| H04 | 7 | 6 959 | 18.7 | |
| **H08** | **8** | **7 870** (H04 kısmı 6 959 + Judge 911; Critic 1 345) | **21.2** | Judge girdisi ort. 746, çıktısı 164 |

- Maliyet-doğruluk düzleminde H08, SC-21 ile **aynı token'da 0.33 puan altta**. CoT ile aynı doğrulukta. Baskılanmış (Pareto dışı).
- **Gerçekleşen yeni çağrı (ek-val-v2):** duman 20 + ön-uçuş 40 + tam 900 = **960 çağrı, ≈ 0.87 M token**.
  Kart tahmini 960 / ≈ 1.3 M. Duvar süreleri 84 / 90 / 124 s.
- **Bütçeye giren ama sayılmayan H08 val çağrıları:** GEÇERSİZ 402 koşumları 300 + 170 deneme. Ek-val v1 duman/ön-uçuş 60.
  `-fg`/`-fg3` dumanları 40.
- **Ek kollar toplam (2026-10-21 17:38 → 2026-10-24):** ≈ 2 822 çağrı, ≈ 2.0 M token. Test-dalı `-fg` dumanları dahil. İki
  `progress`-only kaydın token'ı bilinmiyor.
- **Proje sayacı:** ≈ 96.5k + 2.8k ≈ **99.4k çağrı**. Kalan zorunlu kalemler: H07 test ≈ 3 977, H04-test + H08 test ≈ 19 885,
  %2 pay. Bunlarla projeksiyon ≈ **123.7k**; E2-ab ile ≈ 127.6k. Tavan 140k, token ≈ 100 M / 300 M. §9 aşım kuralı tetiklenmiyor.
  %80 uyarısı (112k) test sırasında aşılacak; ön-kayıtta bekleniyor.

## 7. Kurgusal hata (on-kayit-ek §6; tanımlar DONMUŞ)

| metrik | CoT (taban, baglam = None) | H08 | not |
|---|---|---|---|
| **H-ana-1** C→W / W→C vs CoT | — | %1.48 (13/876) / %54.2 (13/24) | §4 |
| **H-ana-2** zincir | — | ^0 → ^1(H04): 3/3; ^1 → hakem: 2 C→W / 1 W→C | kurgusal_hata.py kayıt-içi (^0 → hakem): C→W 4/877, W→C 3/23 |
| **H-ana-3** ajan t0→t1 | — | = H04 val (bölünmüş C→W %32.6) | |
| **Oracle gap** | — | +0.67 / +1.67 / +1.67 puan | H04 +0.67 / +1.67 / +1.33. Judge s2'de oracle'dan bir doğruyu daha kaybetti (487). |
| **H-1** (Judge content; baglam = üç tur-1 çözümü) | 1.56 % (14/900) | **0.22 % (2/900)** [0.06, 0.81] | yanlış cevaplı Judge çıktısında 0/24. Baglamsız (keşifsel) 11/900. |
| **H-1b** aritmetik (Judge) | 0.89 % (8/900) | 0.44 % (4/900) [0.17, 1.14] | |
| Solver t0 / t1 H-1 | — | = H04 val (t0 1.22–1.67 %, t1 0–0.22 %) | kaynak kayıt aynı |
| Rol eki: Critic yanlış alarm | — | %0.80 (21/2620) | |
| Rol eki: Judge yanlış onay | — | **%95.7 (22/23)** | `literatur-cipa.md` §5.2 tanımı |

- **Yorum kuralı (i) uygulandı:** Judge H-1'in düşük olması büyük ölçüde **tanımdan** geliyor. Akranların sayıları baglam'a
  girdiği için dayanaklı sayılıyor. "Judge kurgusal hatayı azalttı" diye **yazılmaz**. Karşılaştırılabilir taban yalnız
  baglam = None satırlarıdır. Judge'a özgü anlamlı kurgusal hata göstergesi yanlış onay oranı: %95.7.
- `kurgusal_hata.py` H08 val satırına `test_sonrasi=0` yazıyor; bayrak yalnız test bölmesine bakıyor. Kol test görüldükten
  sonra eklendi; bu kartta ve burada beyan ediliyor (H07 ile aynı not).

## 8. Karar (kart kuralı) ve test'e geçiş

- **H08 — TUT (birleşim kolu; seçimsiz test'e geçer). Val sınıfı (keşifsel): R1–R3 "üstünlük koşulları sağlanmadı", R4
  "ROLLER KATKI VERMEZ".** Kart: "Birleşim kolu doğrulukla öldürülmez." Mekanik durdurma kuralı tetiklenmedi, E-kapısı geçti,
  kırmızı bayrak 0, beklentiler karşılandı.
- **Öğrenilen (makaleye):** "Konu kartının Solver + Critic + Judge mimarisi val300'de CoT'la aynı doğrulukta (0.9733; Δ 0.00,
  b/c 13/13). H01'e katkısı +0.11 puan, Holm sonrası 0/3 seed. Bu sonucu 8 çağrı ve 21× CoT token'ıyla verdi; eşit token'lı
  SC-21'in 0.33 puan altında kaldı. Critic'in küçük kazancını (+0.22) Judge kısmen geri aldı (−0.11). Judge 900 kararın
  yalnız 3'ünü ezdi, üçü de bölünmüş tur-1'de azınlık seçimiydi. Bunların ikisi Critic'in düzelttiği okuma hatalarını geri
  getirdi, üçüncüsü altın-etiketi şüpheli bir problemdi. Yanlış çoğunluğu 23 vakanın 22'sinde onayladı."
- **Test öncesi (şef; kilit dosyası §3'ten önce):**
  1. `on-kayit-ek.md` §10 ek satırı dolduruldu: H07 k_c/k_t = 1/2, H08 k_c/k_t = 8/21. Test kipinde `--tot-kt 2 --h08-kt 21`
     ve `--val-tok-tot 621.5 --val-tok-h08 7870.0` kullanılacak. Test'te H08 token'ı val'den %25'ten fazla saparsa SC-k′
     keşifsel satırı açılır.
  2. Test analizi `--val-json sonuclar/ek-analiz-val.json` kullanacak. Bu dosyanın sha256'sı kilit dosyasına yazılmalı.
     `ek_analiz.py` sha256'sı `c706b407…` (değişmedi).
  3. Test'te izlenecekler:
     - Judge'ın Critic düzeltmelerini geri alması: `judge_bozdu_h04_dogru` ve `judge_geri_aldi_critic_cw`.
     - Bölünmüş dilim isabeti.
     - Uzun Judge çıktısında son-kutu davranışı.
     - H07 s1'in %1.00 kırpılması.
  4. Kuyruk dışı `-fg` test-dalı dumanları (`h04-test-duman-fg*`, `h08-test-duman-fg*`) smoke20 üzerinde. `--test-kilidi-ac`
     bayrağı taşıyanlar var (fg3). Şef, bunların test1319 problemine dokunmadığını kilit dosyasından önce doğrulamalı. Split alanı
     `smoke20`; doğruluk okunduğuna dair kayıt yok.

## 9. Kaynak dosyalar
`runs/20261024-023037_h08_s0`, `…023202_h08_s1`, `…023333_h08_s2` (+ duman `023024`, ön-uçuş `023029`) · H04
`runs/20261020-202502/203209/203914_h04_s{0,1,2}` · H01 `runs/20261020-173927/175504/181112_h01_s{0,1,2}` · CoT
`runs/20261020-155536/155711/155855_baseline_s{0,1,2}` · SC havuzu `runs/20261020-160044/161833/163633_sc-havuz_s{9,10,11}` · ToT
`runs/20261021-180754/180940/181204_h07-tot_s{0,1,2}` · `sonuclar/beklenti-ek-val-v2-asama{1,2,3}.md` · `sonuclar/ek-analiz-val.{json,md}` ·
`sonuclar/ek-val-leaderboard.{md,csv}` · `sonuclar/kurgusal-hata-tablosu-val.md` · `sonuclar/kurgusal-hata.{csv,md,json}` ·
`sonuclar/kol-ek-val.json` · `scripts/h08_val_tahlil.py` · `sonuclar/tahlil-ek-val-h08.json`. DIŞLANAN: `runs/20261021-181405_h08_s0`, `runs/20261021-181529_h08_s1`.
