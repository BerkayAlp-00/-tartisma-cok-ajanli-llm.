# H10 — Tur × rol-prompt ızgarası (keşifsel, val300, test YOK): rol {Du standart H01, okuma-Critic H04, inatçılık H06} × tartışma turu R ∈ {1, 2, 3}

*Ön-kayıt tarihi: 2026-10-24 (saat = dosya mtime'ı; M1). Kart, hiçbir `h10-*` koşumundan ÖNCE yazıldı (kanıt: bu dosyanın mtime'ı < ilk
`runs/*_h10-*` koşumunun `config.baslangic` alanı) ve sonradan değiştirilmez. Düzeltme gerekirse H10b açılır.*

*Bağlayıcı belgeler: `konu.md` "(d)" satırı (kullanıcı onayı 2026-10-24: "onaylıyorum ızgarayı ekle"; val300 × 3 seed; proje çağrı tavanı
140k → 160k), `notlar/on-kayit-metrikler.md` v1.0 (tanımlar DEĞİŞMEZ), `notlar/on-kayit-ek.md` v1.1 (§0 sabitler, §5 istatistik, §6
kurgusal hata, §9/§11.8 bütçe), `hipotezler/H01.md`, `H04.md`, `H06.md` (rol tanımları birebir). Çelişkide üst belge geçerlidir:
`konu.md` > `on-kayit-metrikler.md` > `on-kayit-K5.md` > `on-kayit-ek.md` > bu kart.*

*Dürüstlük beyanı (yazarın gördükleri):*
- *Mevcut 4 hücrenin val sonuçları **görüldü**: H01 R=1 0.9722 ± 0.0019, H01 R=2 (`karar_cogunluk^2`) 0.9733 ± 0.0034, H04 R=1
  0.9744 ± 0.0020, H06 R=1 0.9722 ± 0.0019; H01 ajan t1→t2 geçişleri C→W 7/2629, W→C 4/71, s2'de t1 sonrası geçiş yok
  (`tahlil-tur1.md` §1.3, §1.6; `tahlil-tur2.md` §1).*
- *K5 test sonuçları (CoT, SC, H01 R=1) **görüldü** (`karar.md`, K5 kararı B).*
- *Ek-test kollarının (H07, H04-test, H08) ve H09'un **hiçbir test doğruluğu görülmedi** (§3 gizlilik; analiz anına kadar kapalı).*
- *Eksik 5 hücrenin hiçbir verisi yok (kod bile yazılmadı).*
- *Bu ızgara K5 kararından ve ikinci test açılışından **sonra**, kullanıcı isteğiyle eklendi. Makalede **keşifsel / tanımlayıcı** diye
  etiketlenir. K5 kararını, K5 tez cümlesini ve ek kolların (E1–E4) sınıflarını **değiştirmez**.*

**Kullanıcı onayı:** VERİLDİ (`konu.md` (d), 2026-10-24) — ızgara, val300, 3 seed, tavan 160k. Protokol/split/metrik/veri değişmez; test
kümesi **kullanılmaz**. Şef, ilk `h10-*` koşumundan önce bu kaydı kullanıcının kendi mesajına karşı doğrular (`orkestrasyon_durumu.md`
[KULLANICI 2026-10-24] satırı). Doğrulanamazsa koşum başlamaz. **Bu kart ek bir kullanıcı onayı gerektirmez**; tek istisna bütçe
kapısıdır (§6: P > 160 000 → DUR ve sor).

---

## 0. Izgara ve hücre statüleri

R = **tartışma turu sayısı** (tur-0 bağımsız çözümler hariç). R = 1 ↔ Du `rounds = 2` (H01 ana kararı). Hücre kararı = `karar_cogunluk^R`
(son turun 3 Solver cevabının çoğunluk oyu; None oy değil, eşitlikte ilk görülen, 3 None → yanlış; `on-kayit-metrikler.md` §2).

| Rol \ R | R = 1 | R = 2 | R = 3 |
|---|---|---|---|
| **Du standart (H01)** | MEVCUT — `h01_s{0,1,2}` `karar_cogunluk^1` | MEVCUT — aynı kayıt, `karar_cogunluk^2` | **YENİ** — H01 kaydı + t=3 |
| **Okuma-Critic (H04)** | MEVCUT — `h04_s{0,1,2}` `karar_cogunluk^1` | **YENİ** — H04 kaydı + (Critic², t=2) | **YENİ** — H04-R2 kaydı + (Critic³, t=3) |
| **İnatçılık (H06)** | MEVCUT — `h06_s{0,1,2}` `karar_cogunluk^1` | **YENİ** — H06 kaydı + t=2 | **YENİ** — H06-R2 kaydı + t=3 |

Kaynak koşumlar (yalnız okunur, **yeniden koşulmaz**, sha256'ları koşumdan önce `varyantlar/h10-izgara/kaynak_kilit.json`'a yazılır):
- H01: `runs/20261020-173927_h01_s0`, `…175504_h01_s1`, `…181112_h01_s2` (t ≤ 2 kayıtlı); duman `20261020-173615_h01-duman_s0`.
- H04: `runs/20261020-202502_h04_s0`, `…203209_h04_s1`, `…203914_h04_s2`; duman `20261020-200151_h04-duman_s0`.
- H06: `runs/20261020-200905_h06_s0`, `…201417_h06_s1`, `…201935_h06_s2`; duman `20261020-200137_h06-duman_s0`.
- CoT `…155536/155711/155855_baseline_s{0,1,2}`; SC havuzu `…sc-havuz_s{9,10,11}`.

**Hücreler iç içedir (yörünge tasarımı).** Bir rolün R = 3 hücresi, aynı rolün R = 2 kaydının üzerine tek bir tur ekler; R = 2 de R = 1'in
üzerine. Yani bir satırdaki hücreler **aynı yörüngenin ardışık turlarıdır** (H01'in L2/L3 ablasyonuyla aynı tasarım). Avantajı: Δ(R − 1)
yalnız eklenen turun etkisidir (ortak tur-0 ve ortak önceki turlar). Sonucu: satır içi hücreler bağımsız tahminler değildir. Bu durum makalede
beyan edilir. Sütun içi hücreler (aynı R, farklı rol) **tur-0'ı ortak** paylaşır (H04/H06 tur-0 = H01 tur-0, bayt eşit).

| Alan | İçerik |
|---|---|
| Ebeveyn varyant | Her yeni hücrenin ebeveyni **aynı rolün R − 1 hücresidir**: H01-R3 ← H01 kaydı (t ≤ 2, `h01_s{0,1,2}`); H04-R2 ← `h04_s{0,1,2}`; H04-R3 ← H04-R2 (bu kart, `h10-h04-R2_s{S}`); H06-R2 ← `h06_s{0,1,2}`; H06-R3 ← H06-R2 (`h10-h06-R2_s{S}`). Satır referansı (Δ kıyası) aynı rolün **R = 1** hücresidir. Eşleştirme problem düzeyinde, seed S ↔ seed S. |
| Değişen tek şey | **Tek eksen R:** ebeveyn kaydının t ≤ R − 1 içeriği bayt düzeyinde aynen kopyalanır ve **bir tartışma turu (t = R) eklenir**. Bu turun mesajı, rolün R = 1'deki tanımının (Du mesajı + varsa rol bloğu) t = R'ye birebir genellemesidir (§1). Rol metinleri, model, örnekleme, max_tokens, çıkarıcı, karar kuralı ve seed formülü değişmez. |
| Mekanizma (neden işlesin / işlemesin?) | **(1) Sabit nokta:** H01'de t1 uyumu %98.8–99.7. t1'den sonra problemlerin ≈ %99'u oybirliğinde ve ek turun etki alanı t1'de hâlâ bölünmüş olan ≈ 1–3 problem/seed ile sınırlı. Oybirliğiyle yanlış ve altın-şüpheli kütle (≈ 4/seed) hiçbir tur sayısıyla ulaşılabilir değil (`tahlil-tur1` §7). Beklenen tur etkisi ≈ 0. **(2) Du yönü (artış):** ek tur, t1'de bölünmüş kalan problemlerde ikinci bir uzlaşma fırsatı verir (Du §3.3: aritmetikte turla monoton artış, 4 turdan sonra doygunluk). **(3) Choi/Bertalanič yönü (düşüş):** martingale sonucu: tartışma beklenen doğruluğu artırmaz. Her ek tur, oybirliği diliminde yeniden üretim gürültüsü ve akran uyumu ile yeni C→W fırsatı açar (Ministral vulnerability; H01 oybirliği C→W t0→t1 2/2574). **(4) Role özgü:** *H04*: Critic her turda yeniden çağrılır, yani yanlış alarm kanalı (R=1: oybirliği diliminde %0.19, bölünmüş dilimde %34.8; INCORRECT sonrası değiştirme %77) her turda yeniden açılır → aşağı yönlü kayma riski en yüksek rol. *H06*: paragraf azınlık uyumunu düşürdüğü için (%87.5 → %65.6) t1'de daha çok bölünmüş problem kalır → t2/t3'te kurtarma alanı H01'den geniş. Ama "önce yeniden oku ve kontrol et" kısmı oybirliği diliminde yeni C→W üretti (2 → 6) ve bu her turda tekrarlanır. Net yön belirsiz. |
| Kaynak | **Du ve ark. ICML 2024** (arXiv:2305.14325) §3.3, Şekil 10(b): aritmetik görevinde doğruluk tartışma turu sayısıyla monoton artıyor, 4 turdan sonra benzer başarım (GSM8K için tur eğrisi verilmiyor; sayılar yalnız şekilde; erişim 2026-10-24, https://arxiv.org/pdf/2305.14325, https://proceedings.mlr.press/v235/du24e.html). **Choi, Zhu, Li NeurIPS 2025** (arXiv:2508.17536) Tablo 1, merkeziyetsiz MAD, GSM8K n=300, T = 2/3/5: Qwen2.5-7B 0.8867/0.8533/0.8333 (T2→T3 **−3.3**, T2→T5 −5.3); Llama-3.1-8B 0.7933/0.7933/0.7800 (T2→T3 **0.0**, T2→T5 −1.3). Choi'nin T'si ile bizim R'miz arasındaki eşleme **DOĞRULANAMADI**; yalnız yön çıpası olarak kullanılır. **Bertalanič & Fortuna 2026** (arXiv:2605.00914) Tablo 1, **Ministral-3-8B**, GSM-Hard, R=3, 350 token/tur: R1 27.7 → R2 18.3 → R3 20.7. **Zhang ve ark. 2025** (arXiv:2502.08788v3) Şekil 3a: GSM8K'da SoM 2/3/4 turda CoT çevresinde küçük farklar (sayı yok). Hepsi `notlar/literatur-cipa.md` §4(a) ve §6-2'de. **İç çıpa:** H01 R=2 − R=1 = **+0.11** (GA [−0.22, +0.56]), t1→t2 ajan C→W 7/2629, W→C 4/71 (`tahlil-tur1` §1.3, §1.6). |
| Ana metrik + yön | Hücre başına `val_accuracy` = `karar_cogunluk^R` (3-seed ort. ± std, n = 3; seed değerleri ayrı). Yön `max`, ama **seçim yapılmaz** (§4). Birincil tanımlayıcı karşılaştırma: **Δ(rol, R) = acc(rol, R) − acc(rol, R=1)**, problem düzeyinde eşleştirilmiş, seed başına McNemar χ²cc (b/c) + problem-bootstrap %95 GA (B = 10 000, rng 20261020). Split: **yalnız validation val300**. |
| Beklenen etki (yön + büyüklük) | Ayrıntı ve hücre tablosu §2. Özet: **tur eğrisi düz ya da hafif negatif**. 5 yeni hücrenin Δ(R − R1) değerlerinin hepsi **[−1.0, +0.67]** puan aralığında, nokta tahminleri **−0.11 ile +0.11** arasında. Satır sınıfı (§3) en olası **DÜZ ya da AYIRT EDİLEMEDİ**. P(herhangi bir rolde TURLA ARTIŞ) **< %2**. P(en az bir rolde TURLA DÜŞÜŞ) **≈ %10** (en olası H04). Kaynak: yukarıdaki satır + `tahlil-tur1` §1.6 iç çıpası + `literatur-cipa.md` §4(a) ("1 tartışma turu ≈ 0; turlar arttıkça düz ya da negatif"). |
| Literatürde görülmemiş kadar iyi eşiği | **Literatür (çıpa §3.1, §4a):** herhangi bir hücrede **tur artışı başına > +2.0 puan** (Δ(R) − Δ(R−1)); hücre − SC_eşit (k_c ya da k_t) > **+3.0**; hücre − CoT > **+8.0**. **val300 yapısal (aşılırsa hücre "teşhisli" etiketlenir, İNCELE açılır):** hücre − CoT > **+2.34** (oracle@30 tavanı); **Δ(rol, R) − Δ(rol, R−1) > +1.0** (tek bir ek turdan ≥ 3 net problem/seed; t1 sonrası bölünmüş dilimin 1–3 problem/seed'lik etki alanının üstü); bir hücrenin W→C'lerinin (aynı rol R=1'e karşı) ≥ %50'si güçlü altın-şüpheli {5515, 5599} problemlerinden geliyor; c30 = 0 olan bir problemde hücre kararı doğru (≥ 1); H04'te maskelenen sayılardan biri altına eşit (M3 ≥ 1). **Denetim listesi:** prompt'larda `####`/altın metin, seed çakışması, çıkarıcının rol bloğundan sayı çekmesi, kopyalanan turların bayt eşitliği. |
| Bütçe | Ayrıntı §6. **Yeni çağrı:** 17/problem (5 hücre toplamı) → val300 × 3 seed = **15 300**, duman (smoke20, S0) **340**, yeniden deneme/429 payı %2 ≈ **310** → **≈ 15.95k çağrı** (hedef ≈ 15k; fark duman ve yeniden deneme payından). Ön-uçuş (val300[0:40], S0) **ayrı koşulmaz**: S0 tam koşumunun ilk 40 problemidir ve nihai kaydın parçasıdır (`--offset 40`). **Token ≈ 41 M** (aralık 33–52 M). Duvar süresi ≈ 1–2 sa (Pro hız; problem içi sıralı aşama 1 [H01, H06] ya da 2 [H04], problemler arası paralel). **160k tavan kapısı §6.** |
| Öldürme kuralı (kill) | Bu kart bir arama değil, tanımlayıcı bir ızgaradır; "öldürme" (i) **mekanik durdurma** ve (ii) **satır sınıfının** betikle verilmesi anlamına gelir. Satır sınıfının "ilerleme" anlamı yoktur. **(i) Mekanik (duman ve ilk 40 problem; hücre başına; tetiklenirse o hücre durur ve H10b açılır, diğer hücreler sürer):** son karar None > %2; yeni turda `finish_reason=length` > %1 (Solver ya da Critic, ayrı); kalıcı API hatası > 0; **kopyalanan turlar** (t ≤ R − 1, H04'te Critic^{≤R−1} dahil) kaynak kayıtla bayt eşit değil (> 0 problem); **tek-değişken kanıtı** (§1.4) < %100; H04'te Solver mesajında maskelenmemiş dayanaksız sayı > 0; VERDICT ayrıştırılamayan Critic çağrısı > %5; seed formülü dışı ya da çakışan seed > 0; herhangi bir `metrics.json`'da `test_` anahtarı > 0; girdi token > 32 000 (bağlam taşması bekçisi). **(ii) Satır sınıfı (tam koşum; `scripts/izgara_analiz.py` → `sonuclar/izgara-analiz.json`, alanlar `delta_vs_R1[rol][R]`, `mcnemar_b_c_vs_R1[rol][R][S]`, `p_chi2cc`):** §3'teki dört sınıf, birebir eşiklerle. **(iii) Bütçe:** §6 kapısında P > 160 000 → DUR ve kullanıcıya sor. |
| Yan etkiler / izlenecek ikincil metrikler | Her hücre için (§5'in tamamı): **tur başına C→W / W→C** (karar düzeyi `^{t−1} → ^t` ve ajan düzeyi t−1 → t; oybirliği/bölünmüş dilim; pay/payda, Wilson GA), **uyum ve azınlık uyumu** (t ≥ 1), oybirliği oranı tur başına, Δ vs CoT, Δ vs SC-3 (t0), **maliyet-eşleşmiş SC** (k_c, k_t; kanonik + beklenen), kararlı-doğru 286'da bozulma, kurtarılabilir 12 / kararsız 11'de W→C, temiz-val (n = 298 birincil, n = 293 ikincil), oracle gap, H-1 / H-1b (yeni tur için; baglam kuralı aynen), kırpılma/None, çıktı uzunluğu (medyan, p90), maliyet (çağrı, girdi/çıktı token, duvar). H04'e özgü sayaçlar (yanlış alarm, duyarlılık, Critic-uyumu, yanlış-alarm kaynaklı C→W, M1–M3, K1–K3) **tur başına**. H06'ya özgü cevap koruma oranı **tur başına**. |
| Ablasyon planı | Izgaranın kendisi bir ablasyondur; ek koşum yok. Aynı kayıtlardan (keşifsel, düzeltmesiz): **rol payı her R'de** = acc(H04, R) − acc(H01, R) ve acc(H06, R) − acc(H01, R) (ortak tur-0, eşleştirilmiş); **rol × tur etkileşimi** = [Δ(H04, R3)] − [Δ(H01, R3)] ve [Δ(H06, R3)] − [Δ(H01, R3)] (problem-bootstrap GA); **dilim ayrıştırması**: Δ(R − R1), t1 sonu oybirliği ve bölünmüş problemlerde ayrı. |

---

## 1. Tur ekleme tanımı (bağlayıcı)

Notasyon (H01 §1 ile aynı): `S_j^t` = Solver j'nin tur-t cevabı; `H_j` = ajan j'nin tam sohbet geçmişi; j = 0, 1, 2; diğer ajanlar artan j
sırasıyla verilir. Tüm çağrılar `scripts/llm_istemci.py` sabitleriyle yapılır (`ministral-8b-2512`, T 0.7, top_p 0.95, max_tokens 4096,
sistem prompt'u yok).

### 1.1 Du standart (H01) — t = 3 eklenmesi
```
kaynak:  H_j = [user: cot-v1(soru), asst: S_j^0, user: m_j^1, asst: S_j^1, user: m_j^2, asst: S_j^2]   (H01 kaydından AYNEN)
t = 3:   m_j^3 = construct_message(diğer iki ajanın bağlamı, soru, idx = 2·3 − 1 = 5)
         H_j += [user: m_j^3];  S_j^3 ← LLM(H_j)                      seed 100000 + 1000S + 100·3 + j
         karar_cogunluk^3  ← HÜCRE (H01, R=3) KARARI
```
- **Du `idx` kuralı:** Du `gen_gsm.py`'de diğer ajanın bağlam listesi `[user0, asst0, user1, asst1, …]` olduğu için `idx = 2t − 1`, yalnız
  **bir önceki turun** asistan cevabını (`S^{t−1}`) seçer: t = 1 → idx 1, t = 2 → idx 3, **t = 3 → idx 5**. Kendi cevabı hariçtir.
  Mesaj metni `du_tartisma` şablonudur (pinli commit `9846749…`, sha1 `7966fb3d…c7f2`), harfiyen.
- Geçmiş tam tutulur (Markov değil): t = 3 girdisi tur-0 istemini, üç önceki cevabı ve üç Du mesajını içerir.

### 1.2 Okuma-Critic (H04) — her tartışma turunda Critic yeniden çağrılır
```
kaynak (R−1 kaydı):  t ≤ R−1 Solver içerikleri, Critic^1..Critic^{R−1} (ham + maskeli)              [AYNEN, yeni çağrı yok]
Critic^R:  C^R ← LLM([user: critic-okuma-v2(soru, S_0^{R−1}, S_1^{R−1}, S_2^{R−1})])     seed 100000 + 1000S + 100·R + 10
           C_m^R ← maskele(C^R.content, soru, [S_0^{R−1}, S_1^{R−1}, S_2^{R−1}])        (H04 §2; D = soru ∪ Critic'e verilen 3 çözüm)
t = R:     m_j^R = DU_ONEK + blok(S_a^{R−1}) + blok(S_b^{R−1}) + CRITIC_BLOK(k=j+1, a+1, b+1, C_m^R) + DU_SONEK(soru)
           H_j += [user: m_j^R];  S_j^R ← LLM(H_j)                                       seed 100000 + 1000S + 100·R + j
           karar_cogunluk^R ← HÜCRE (H04, R) KARARI
```
- **Rol bloğu her turda tekrarlanır.** Her tartışma turunda bir Critic çağrısı yapılır. Critic yalnız **bir önceki turun** üç çözümünü görür
  ve bağlamsız tek bir çağrıdır (geçmiş yok). Maskeli Critic bloğu o turun Du mesajına, H04 §1'deki konuma eklenir. `critic-okuma-v2` ve
  `critic-blok-du-v1` metinleri harfiyen kullanılır. CRITIC_BLOK'taki "from the previous round" ifadesi her turda doğrudur.
- Bu tanım, "Critic yalnız t = 1'de" seçeneğine **tercih edildi** (karar koşumdan önce verildi): ilk turdan sonra Critic'i kaldırmak, R ≥ 2
  hücrelerini "H04 t1 + Du standart turlar" karışımına çevirirdi ve rol ekseni ile tur ekseni birbirine karışırdı.
- Maskeleme dayanak kümesi D, H04 §2'nin harfiyen genellemesidir: soru ∪ **Critic'e verilen** üç çözümün content'i. Critic'in görmediği
  önceki turların sayıları dayanak sayılmaz (daha katı yön).
- Ajanın tam geçmişi önceki turların Critic bloklarını da içerir (rol tanımının doğal sonucu; `m_j^t` H_j'ye eklenir).

### 1.3 İnatçılık (H06) — paragraf her tartışma turunda
```
kaynak (R−1 kaydı):  t ≤ R−1 AYNEN
t = R:   m_j^R = DU_ONEK + blok(S_a^{R−1}) + blok(S_b^{R−1}) + INATCILIK + DU_SONEK(soru)
         H_j += [user: m_j^R];  S_j^R ← LLM(H_j)                      seed 100000 + 1000S + 100·R + j
         karar_cogunluk^R ← HÜCRE (H06, R) KARARI
```
- `INATCILIK_DU` (`inatcilik-du-v1`) metni harfiyen, H06 §1'deki konumda, **her tartışma turunun** mesajında tam bir kez. t = R'de ajanın
  geçmişinde paragraf R kez bulunur (önceki mesajlarda da vardı). Bu, rol tanımının doğal sonucudur ve beyan edilir.

### 1.4 Tek-değişken ve kopya denetimleri (her kayıtta; mekanik kill §0)
- **Kopya:** t ≤ R − 1 için her ajanın `content`, `pred`, `prompt_tokens`, `completion_tokens`, `finish_reason`, `prompt_sha1` ve (H04)
  Critic^{≤R−1} alanları kaynak kayıtla bayt eşittir. Kaynak `run_id` ve sha256 kayda yazılır.
- **Rol bloğu çıkarılınca Du mesajı:** H04/H06'da `m_j^R`'den rol bloğu (CRITIC_BLOK ya da INATCILIK) çıkarılınca kalan metin,
  `du_tartisma_mesaji(diğerlerinin S^{R−1}'i, soru)` ile bayt eşittir (assert).
- **Genelleme regresyonu (koşumdan önce, gerçek kayıtla):** yeni tur-ekleme kodu, H01 kaydının t ≤ 1 kısmına t = 2 eklemek üzere sahte
  LLM'le çağrıldığında, H01'in gerçek t = 2 kaydındaki **2 700** Du mesajını ve girdi `prompt_sha1`'ini birebir yeniden üretmelidir. Bu,
  `idx` ve geçmiş genellemesinin H01'in kendi t = 2 tanımıyla aynı olduğunu kanıtlar. Üretemezse koşum başlamaz.
- Kendi cevabı "diğer" bloklarında yok; diğerleri artan j sırasında; `####`/altın taraması (H01 kuralı).

### 1.5 Seed ad alanı
`seed(S, t, r, j) = 100000 + 1000·S + 100·t + 10·r + j` (`on-kayit-metrikler.md` §6), t ∈ {2, 3}, r ∈ {0 Solver, 1 Critic}.
- Solver tur-t etiketleri **üç rolde ortaktır** (ortak rastgele sayı; API belirlenimliliği doğrulanamadığı için yalnız etiket).
- H01 t = 2 etiketleri (100200 + 1000S + j) zaten kullanıldı. H04/H06 t = 2 aynı etiketi taşır. Bu çakışma değil, H04/H06 t = 1'deki ortak
  etiket kuralının aynısıdır.
- t ≤ 3 için 100·t + 10·r + j < 1000 → seed'ler arası çakışma yok. CoT {0,1,2}, SC havuzu, ToT 200000 + 1000S ve ReAct 300000 + 1000S + i
  ile kesişim 0 (betikle denetlenir).

---

## 2. Beklentiler (hücre düzeyinde; ön-kayıtlı, 3-seed ortalaması, puan)

| Hücre | Durum | acc beklenti (nokta) | **Δ vs aynı rol R=1** | Δ(R) − Δ(R−1) (tur başına) | Dayanak |
|---|---|---|---|---|---|
| H01 R1 | mevcut | 0.9722 (ölçüldü) | — | — | tahlil-tur1 |
| H01 R2 | mevcut | 0.9733 (ölçüldü) | +0.11 (ölçüldü) | +0.11 | tahlil-tur1 §1.6 |
| **H01 R3** | yeni | 0.9733 | **[−0.67, +0.44], nokta +0.11** | [−0.33, +0.33], nokta 0.00 | t1→t2 geçişleri 11 olay/900 problem·3; t2→t3'te daha az bekleniyor (sabit nokta); Choi Llama T2→T3 0.0 |
| H04 R1 | mevcut | 0.9744 (ölçüldü) | — | — | tahlil-tur2 |
| **H04 R2** | yeni | 0.9733 | **[−0.67, +0.33], nokta −0.11** | [−0.67, +0.33], nokta −0.11 | Critic yanlış alarmı her turda; t1 sonu bölünmüş dilim küçük olduğu için kurtarma alanı dar |
| **H04 R3** | yeni | 0.9733 | **[−1.0, +0.33], nokta −0.11** | [−0.33, +0.33], nokta 0.00 | aynı kanal; Bertalanič Ministral R1→R2 düşüş yönü |
| H06 R1 | mevcut | 0.9722 (ölçüldü) | — | — | tahlil-tur2 |
| **H06 R2** | yeni | 0.9722 | **[−0.33, +0.67], nokta 0.00** | [−0.33, +0.67], nokta 0.00 | t1'de korunan azınlık → t2'de ek uzlaşma alanı (+); oybirliğinde "yeniden kontrol" C→W'si (−) |
| **H06 R3** | yeni | 0.9722 | **[−0.67, +0.67], nokta 0.00** | [−0.33, +0.33], nokta 0.00 | aynı |

**Mekanizma beklentileri (ön-kayıtlı, 3 seed toplamı):**
- **H01 t2→t3:** ajan C→W ≤ 10/≈2 630 ve W→C ≤ 6; karar düzeyi `^2 → ^3` değişen problem ≤ 3 (her iki yön toplamı).
- **H04:** her yeni turda Critic yanlış alarm oranı (tüm doğru çözümler içinde) **%0.2–2**. Bu oran R=1'in %0.80'inin altında ya da yakınında
  bekleniyor, çünkü t ≥ 1 çözümleri çoğunlukla oybirliğinde. Yanlış-alarm kaynaklı ajan C→W tur başına **1–8**. Karar düzeyi `^{R−1} → ^R`:
  C→W ≥ W→C (nokta: C→W 2, W→C 1, tur başına).
- **H06:** t1 sonunda bölünmüş kalan problem sayısı H01'inkinden **büyük ya da eşit** (bu mevcut kayıttan hesaplanır, beklenti değil
  bağlam bilgisidir). t1→t2 bölünmüş dilim W→C olay sayısı H01 t1→t2'ninkinden ≥. Oybirliği dilimi ajan C→W tur başına 1–8.
- **Uyum** (t ≥ 2, tüm roller): ≥ %98.0. **Oybirliği oranı** H01 ve H06'da t ile azalmaz (±1 problem/seed); H04'te en fazla 2 problem/seed azalır.
- **Kırpılma:** yeni turlarda `length` = 0 (≤ 1 olay). Girdi token maksimumu ≤ 20k.
- **Sütun içi (aynı R'de rol payı):** |acc(H04, R) − acc(H01, R)| ≤ 0.67 ve |acc(H06, R) − acc(H01, R)| ≤ 0.67 (R = 2, 3).
- **Maliyet-eşleşmiş SC'ye karşı:** her yeni hücrede Δ(hücre − SC-k_c) ve Δ(hücre − SC-k_t) ∈ [−1.3, +0.5] (H01 kartı ve çıpa §3.1).

---

## 3. Satır sınıfları (yalnız tanımlayıcı; betikle; eşikler sonradan değişmez)
Her rol satırı için, R* ∈ {2, 3} üzerinden (iki R'den biri koşulu sağlarsa yeterli; hangisi olduğu raporlanır):

| Sınıf | Koşul |
|---|---|
| **TURLA ARTIŞ** | Δ(rol, R*) ≥ **+0.67** **ve** ≥ 2/3 seed'de b > c ve p_χ²cc < 0.10 (aynı rol R=1'e karşı) |
| **TURLA DÜŞÜŞ** | Δ(rol, R*) ≤ **−0.67** **ve** ≥ 2/3 seed'de c > b ve p_χ²cc < 0.10 |
| **DÜZ** | \|Δ(rol, 2)\| ≤ **0.33** **ve** \|Δ(rol, 3)\| ≤ **0.33** (≤ 1 problem/seed) |
| **AYIRT EDİLEMEDİ** | hiçbiri |

- ARTIŞ ve DÜŞÜŞ aynı anda sağlanırsa (R = 2 ve R = 3 zıt yönde) sınıf "AYIRT EDİLEMEDİ (zıt)" olur ve iki değer de yazılır.
- Sınıflar **ilerleme değildir**; durma sayacına, K5 kararına ve ek kol sınıflarına girmez. "TURLA ARTIŞ" çıkarsa şef kullanıcıya bildirir
  ama **test koşumu açılmaz** (§4).

---

## 4. Seçimsizlik, test yasağı ve çoklu karşılaştırma (bağlayıcı)
- **Seçim yapılmaz.** "En iyi hücre" belirlenmez, adlandırılmaz ve **test1319'a GÖNDERİLMEZ**. Hiçbir hücre K5 ya da ek kolların yerine geçmez.
  Izgara kodu test split'ini **reddeder**: `--test-kilidi-ac` seçeneği yoktur, `split == "test1319"` → assert. `K5_TEST_KILIDI_ACIK` ya da
  ek kilit dosyası varken bile çalışmaz. `izgara_analiz.py` test kayıtlarını okumaz (`runs/*-test*` yolları assert ile reddedilir).
- **Raporlama:** 9 hücrenin tamamı aynı tabloda ve ısı haritasında gösterilir; yazıdaki iddialar **satır ve sütun desenleri** (tur eğrisinin
  yönü, rolün tur eğrisini değiştirip değiştirmediği) ile sınırlıdır. Tek bir hücrenin val değeri "bulgu" olarak öne çıkarılmaz.
  Gerekçe: dokuz hücre arasından en iyisinin val değeri yukarı yanlıdır (kazananın laneti). val300'de seed std'si 0.2–0.7 puan olduğu için
  en iyi hücrenin beklenen yanlılığı, tek başına bu ızgaranın ayırt edebileceği farklar kadar büyüktür.
- **Çoklu karşılaştırma notu:** Birincil tanımlayıcı aile = 5 yeni Δ(rol, R) (+ mevcut H01 R2 ile 6) × 3 seed; ikincil = 6 sütun içi rol
  payı + 2 etkileşim + SC kıyasları. val keşifseldir: `on-kayit-metrikler.md` §4.5 gereği **düzeltme uygulanmaz**, ama aşağıdaki iki şey
  raporlanır:
  - (i) Her satır sınıfı için ≥ 2/3 seed kuralı. Tek bir karşılaştırmada H0 altında yanlış "lehte/aleyhte" sınıf olasılığı ≈ 3·(0.05)² ≈
    %0.75 (seed'ler bağımsızsa). 12 karşılaştırmada en az bir yanlış sınıf olasılığı ≈ %9. Bu oran makalede yazılır.
  - (ii) **Duyarlılık satırı:** seed başına p değerlerine aile içinde (6 birincil karşılaştırma) Holm uygulanmış hali. Yalnız bilgi, sınıfı
    değiştirmez.
- Bu ızgaradan **yeni kart türetilmez**. Izgaranın sonucuna göre bir rol × tur tasarımı önerilirse, bu ayrı bir kart, ayrı bir veri ve
  kullanıcı onayı gerektirir. val300 artık bu soru için "görülmüş" sayılır.

---

## 5. Ölçümler ve figür (bağlayıcı tanımlar)
Tüm tanımlar `on-kayit-metrikler.md` §3 ve `on-kayit-ek.md` §5–§6 ile aynıdır. Yalnız tur indeksine genelleme burada sabitlenir.

**Hücre tablosu (`sonuclar/izgara-tablo.md` + `.csv`), hücre başına:**
- Seed değerleri, ort ± std (n = 3).
- Δ vs aynı rol R=1: seed başına b/c, p_χ²cc, kesin binom p, bootstrap GA.
- Δ vs CoT; Δ vs SC-3 (= `karar_cogunluk^0`, üç rolde ortak).
- Δ vs SC-k_c ve SC-k_t (kanonik + beklenen). Çağrı/problem: H01 R → 3(R+1) = 6/9/12; H04 R → 3 + 4R = 7/11/15; H06 R → 3(R+1) = 6/9/12.
  k_t = round(ölçülen token/problem ÷ 371.5). **k_t > 30 ise SC-30** kullanılır (havuz sınırı). Bu durumda Δ, eşit-token SC'ye karşı
  tartışmanın **lehine yanlı bir üst sınırdır** ve öyle etiketlenir. H01 R=2 için k_t = 27 (tahlil-tur1 §1.5).
- Kararlı-doğru 286'da bozulma; kurtarılabilir 12 / kararsız 11'de W→C; temiz-val n = 298 / 293; oracle gap.
- Maliyet: çağrı, girdi/çıktı token, duvar; çıktı uzunluğu medyan/p90; kırpılma; None.

**Tur başına geçiş tablosu (`sonuclar/izgara-gecis.md`):** her rol ve her t ∈ {1, 2, 3} için:
- Karar düzeyi `karar_cogunluk^{t−1} → karar_cogunluk^t`: C→W ve W→C (vaka listesi).
- Ajan düzeyi t−1 → t: C→W = #{ajan_{t−1} doğru ∧ ajan_t yanlış} / #{ajan_{t−1} doğru}; W→C eşleniği.
  - **Dilim tanımı (bu kartın tanımı, yeni):** dilim **tur t−1'in bölünmesine** göre belirlenir (oybirliği = tur t−1'de 3 geçerli ve eşit
    pred).
  - Karşılaştırılabilirlik için tur-0 bölünmesine göre dilim de ayrıca raporlanır (`on-kayit-metrikler.md` §3.1 tanımı).
  - t = 1 satırları mevcut değerleri yeniden üretir (regresyon §7).
- **Uyum** (t ≥ 1): ajanın S^{t−1} modal cevabını benimseme oranı. **Azınlık uyumu**: S^{t−1}'de modalden farklı olan ajanların t'de modale
  geçme oranı. Oybirliği oranı tur başına.
- H04: Critic^t yanlış alarm, duyarlılık, Critic-uyumu (INCORRECT/CORRECT sonrası değiştirme), yanlış-alarm kaynaklı C→W, M1–M3, K1–K3 —
  tur başına. H06: cevap koruma oranı (doğru/yanlış t−1 ajanı) tur başına.
- H-1 / H-1b: yeni turlar için `metrikler.h1(soru, content, baglam)`. Baglam = ajanın önceki turlardaki content'i + o turun Du mesajı (H04'te
  Solver'a giden maskeli Critic metni dahil). `on-kayit-ek.md` §6 yorum kuralı (i) aynen: t ≥ 1 düşüşü tanımdan gelir.

**Isı haritası figürü (`sonuclar/sekil-izgara.pdf`; biçim koşumdan önce sabit):**
- **Panel A:** 3 × 3 (satır rol, sütun R), hücre rengi = 3-seed ortalama doğruluk − **CoT val ortalaması (0.9733)**, puan cinsinden.
  Ayrışan (diverging) renk ölçeği, sıfır merkezli, **sabit aralık [−1.0, +1.0] puan** (aralık dışı değerler kenar rengine kırpılır ve
  hücrede yıldızla işaretlenir). Hücre metni: `acc ± std` ve alt satırda `Δ vs R1 [GA]`.
- **Panel B:** aynı ızgara, renk = Δ(hücre − SC-k_t kanonik), aynı sabit ölçek; k_t ≥ 30 hücrelerinde "≥" işareti.
- **Panel C (çizgi):** x = R ∈ {0, 1, 2, 3} (R = 0 = `karar_cogunluk^0` = SC-3, üç rolde ortak), y = doğruluk. Rol başına bir çizgi, seed
  başına ince çizgiler, CoT ve SC-k_c yatay referansları.
- Renk ölçeği, sıralama ve panel düzeni veriye göre **değiştirilmez**. "En iyi hücre" vurgulanmaz (çerçeve, kalın yazı ya da ok yok).

---

## 6. Bütçe ve 160k tavan kapısı

| Hücre | Kaynak kayıt | Yeni çağrı/problem | val300 × 3 | Duman (smoke20, S0) | Toplam çağrı | Yeni token/problem (tahmin) | Token (tahmin) |
|---|---|---|---|---|---|---|---|
| H01 R3 | H01 (t ≤ 2) | 3 | 2 700 | 60 | 2 760 | ≈ 7.0k (t3: 3 × ~2.3k) | ≈ 6.4 M |
| H04 R2 | H04 | 4 (1 Critic + 3) | 3 600 | 80 | 3 680 | ≈ 9.0k (Critic ~1.2k + 3 × ~2.6k) | ≈ 8.3 M |
| H04 R3 | H04-R2 (bu kart) | 4 | 3 600 | 80 | 3 680 | ≈ 12.4k (1.2k + 3 × ~3.75k) | ≈ 11.4 M |
| H06 R2 | H06 | 3 | 2 700 | 60 | 2 760 | ≈ 6.7k (3 × ~2.25k) | ≈ 6.2 M |
| H06 R3 | H06-R2 (bu kart) | 3 | 2 700 | 60 | 2 760 | ≈ 9.3k (3 × ~3.1k) | ≈ 8.6 M |
| **Toplam** | | **17** | **15 300** | **340** | **15 640** | **≈ 44.4k** | **≈ 41 M** (33–52 M) |
| Yeniden deneme / 429 payı %2 | | | | | ≈ 310 | | |
| **H10 toplam** | | | | | **≈ 15.95k** | | |

- Token tahminleri ölçülen değerlerden türetildi: H01 t2 ≈ 1 744 token/çağrı (9 948 − 4 717 = 5 231 / 3); H04 t1 ≈ 1 414/çağrı; H06 t1 ≈
  1 372/çağrı; her ek tur girdiye ≈ (önceki çıktı + yeni Du mesajı [+ rol bloğu]) ekler.
- Çağrı sayısı belirlenimlidir (17/problem; yalnız yeniden denemeler değişir). Bu yüzden projeksiyon belirsizliği ızgaradan değil, önceki
  kollardan (H09 c̄) gelir.

**Kapı (bağlayıcı; `konu.md`: "aşılacaksa DUR ve sor"):**
- **Kapı 0 (ilk `h10-*` koşumundan önce) ve Kapı 1 (S0 ilk 40 problemden sonra):**
  `P = scripts/butce_toplam.py sayacı + bekleyen zorunlu çağrılar (ek-test kalan + H09 kalan) + kalan H10 çağrıları × 1.02`
  - **P > 160 000** ya da token sayacı + kalan token > **300 M** → **DUR ve kullanıcıya sor**. Sunulan seçenekler (şef seçmez): (a) tavan
    artırımı; (b) kısmi ızgara.
  - Kısmi ızgara için ön-kayıtlı öncelik sırası: **(1) H01 R3 → (2) H04 R2 → (3) H06 R2 → (4) H04 R3 → (5) H06 R3**.
    Gerekçe: Du'nun kendi tur ekseni en ucuz ve en çok atıf alan sütundur; R=2 hücreleri R=3'ün ön koşuludur (iç içe kayıt).
    Kısmi ızgarada eksik hücreler ısı haritasında "koşulmadı (bütçe)" diye gri gösterilir, sessizce atlanmaz.
  - **%80 uyarısı** (128 000) günlüğe yazılır. Proje zaten bu eşiğin üstündeyse yalnız not düşülür.
- **Projeksiyon (bilgi):** `on-kayit-ek.md` §11.8'e göre zorunlu kalemler + H09 ≈ 141.3k (aralık 133.8k–148.9k). + H10 ≈ 16.0k →
  **≈ 157.3k (149.8k–164.9k)**.
  - Başa baş: H09 test bittikten sonraki sayaç ≤ **≈ 144.0k** ise ızgara tavana sığar.
  - P(kapı tetiklenir) ≈ %25–35 (H09'un ölçülen çağrı/problem değerine bağlı).
- **E2-ab** (isteğe bağlı H05-test) ızgaradan **sonra** gelir ve bütçe gerekirse **ilk düşer**. Izgara, kullanıcının açık isteğidir.
- İstem, rol metni, R kümesi, seed sayısı ve problem kümesi maliyet nedeniyle **değiştirilmez**. Değişiklik ancak H10b + kullanıcı onayıyla
  yapılır.

**Kademeli akış:**
1. **Kod ve birim testi** (§7): yeşil olmadan koşum yok.
2. **Aşama 1 — duman** (smoke20, S0, 5 hücre; R3 hücreleri kendi R2 dumanı üzerinde). Kapı: §0 mekanik liste + şablon/kaynak sha1 + seed
   formülü.
3. **Aşama 2 — S0 val300[0:40]** (nihai kaydın parçası). Kapı: mekanik liste + bütçe Kapı 1.
   - **E-kapısı (teşhis ister, durdurmaz):** her hücrede \|acc(rol, R) − acc(rol, R−1)\| ≤ 3 problem / 40. İhlal → vaka okuma. Arıza
     bulunmazsa devam edilir ve ihlal raporlanır (seçimsizlik; doğruluk değeri durdurma ölçütü değildir).
4. **Aşama 3 — tam:** S0 `--offset 40`, S1, S2. Sıra: H01-R3 ∥ H04-R2 ∥ H06-R2 → H04-R3 ∥ H06-R3 (her R3, aynı seed'in R2 kaydı rc=0 ve
   kapıdan geçmiş olunca başlar). Toplam istek hızı hesap limitinin altında kalır.
5. **Analiz bir kez:** `scripts/izgara_analiz.py` beş hücrenin tamamı (ya da kapıyla belirlenen kısmi küme) birleştirilip mekanik kapıdan
   geçince **bir kez** koşar. Sonrasında eşik, sınıf, figür ölçeği ya da hücre kümesi değişikliği **yasaktır**. Ek analizler "ızgara
   görüldükten sonra" etiketi taşır.
- **Kesinti:** problem kaydı, problemin yeni çağrılarının hepsi bitince tek seferde yazılır. Yarım problem aynı seed'lerle baştan koşulur.
  Kalıcı hata ≥ 60 dk arayla 3 deneme sonrası None = yanlış. Bir hücrede > %0.5 olursa dur ve sor.

---

## 7. Uygulama notu (rakip ve önceki varyant kodlarına dokunulmaz)
- **Yeni dizin `varyantlar/h10-izgara/`:**
  - `tur_ekle.py`: `--rol {h01,h04,h06} --kaynak-run <run> --hedef-R {2,3} --seed S --split {smoke20,val300} [--offset N] --out {RUN_DIR}`.
    Tur-t kurucusu H01 `du_cekirdek.py`'yi, H04 `maske.py` ve VERDICT ayrıştırıcısını, `tur2-ortak/tur2_ortak.py`'yi **import eder,
    değiştirmez**.
  - `test_h10.py` (sahte LLM):
    - §1.4 kopya eşitliği.
    - Rol bloğu çıkarılınca Du mesajına bayt eşitlik.
    - idx = 2t − 1.
    - Kendi cevabı hariç.
    - Rol bloğu turda tam bir kez ve doğru konumda.
    - H04 Critic^t girdisi = S^{t−1} (önceki turlar değil).
    - Maske D kümesi.
    - Seed formülü.
    - Test split reddi.
  - Gerçek-kayıt regresyonu: H01 t = 2'nin 2 700 Du mesajı ve `prompt_sha1`'i yeniden üretilir.
  - `README.md` (tek cümle ebeveyn farkı: "kaynak kayda aynı rol tanımıyla bir tartışma turu eklenir").
- **Regresyon (koşumdan önce):** `tur2-ortak/test_ortak.py` 9/9, `h01-du-debate/test_du.py` 14/14, `h04-critic-okuma/test_h04.py` 13/13,
  `h06-inatcilik/test_h06.py` 9/9 yeşil. H01/H04/H06 varyant dosyalarının, `promptlar.py`'nin ve kilitli paylaşılan betiklerin
  (`llm_istemci.py`, `degerlendir.py`, `metrikler.py`, `ek_analiz.py`, `ek_analiz_h09.py`, `k5_test_sarmal.py`) sha256'ları **değişmez**.
  `promptlar.py`'ye ekleme **gerekmez** (tüm metinler mevcut şablonlar).
- **`scripts/izgara_analiz.py`** (yeni; ilk `h10-*` tam koşumundan önce yazılır ve doğrulanır):
  - **(i)** Mevcut 4 hücrenin değerlerini 4 ondalığa kadar yeniden üretir: H01 R1 0.9722, R2 0.9733; H04 R1 0.9744; H06 R1 0.9722; H01
    t0→t1 bölünmüş C→W 15/46, W→C 26/44; t1→t2 C→W 7/2629, W→C 4/71; H04 yanlış alarm 21/2620; H06 bölünmüş C→W 16/46; ilgili b/c ve GA.
    Üretemezse analiz koşmaz.
  - **(ii)** Sahte hücre kayıtlarıyla birim testi.
  - **(iii)** `metrikler.py` ve `ek_analiz.py` fonksiyonlarını import eder, aynı rng'yi kullanır, değiştirmez.
  - sha256'sı `varyantlar/h10-izgara/kaynak_kilit.json`'a yazılır.
- **Kayıt (`predictions.jsonl`, problem başına):** H01 alan şeması, t ≤ R. Ek alanlar:
  - `kaynak_run`, `kaynak_sha256`, `R`, `rol`.
  - H04: `critic[t]` (t = 1..R, H04 alanlarıyla aynı).
  - Yeni tur ajanlarında `rol_blogu_cikarilinca_du_sha1`, `cevap_korundu`.
- **`metrics.json`:**
  - `val_accuracy` (= `karar_cogunluk^R`), `val_accuracy_tur{0..R}`.
  - Tur başına geçiş/uyum anahtarları: `cw/wc_karar_t{t-1}_t{t}`, `cw/wc_ajan_t{t-1}_t{t}_{tum,oybirligi,bolunmus}_{n,payda}` (dilim = tur t−1) ve `_t0dilim` sürümleri, `uyum_orani_t{t}`, `azinlik_uyum_orani_t{t}`.
  - `delta_vs_R1`, `mcnemar_b/c_vs_R1`, `mcnemar_b/c_vs_cot`.
  - `cagri_per_problem`, `token_per_problem` (t ≤ R, Critic dahil), `token_per_problem_yeni`.
  - Mekanik sayaçlar.
  - **Test metriği yazılmaz.**
- **Kuyruk:** `kuyruk/ek-izgara.jsonl` + `.beklenti.json` (deney-yürütücü). Beklenti kapıları yalnız mekanik ve §6 E-kapısı. Varyant adları:
  `h10-{h01-R3,h04-R2,h04-R3,h06-R2,h06-R3}[-duman]_s{S}`.

---

## 8. Sıra notu (SIRALAMA.md yerine; tek kart)
- **Beklenen bilgi × olasılık / maliyet:** maliyet ≈ 16.0k çağrı. Doğruluk kazancı beklentisi ≈ 0. P(kesin satır sınıfı: DÜZ ya da DÜŞÜŞ)
  ≈ 0.5. Bilgi değeri: konu kartı strateji 3'ün ("tartışma turu sayısı ve rol-prompt'ları ızgarası") tam karşılığı ve kullanıcının açık
  isteği. Makaleye "tur eğrisi Ministral'de düz/negatif mi, rol bunu değiştiriyor mu" tanımlayıcı figürünü verir. Skor ≈ 0.03 (H09 ile
  aynı sınıf).
- **Sıra:** `orkestrasyon_durumu.md` [KULLANICI 2026-10-24]: ek-test (H07/H08) → H09 val/test → **H10 ızgara val** → ek_analiz bir kez →
  makale. E2-ab ızgaradan sonra gelir ve ilk düşer.
- **Kapanmış kartlara referans:** H03 ÖLDÜR (uzunluk tetikli yükseltme), H05 ÖLDÜR (Judge isabeti %25), **H06 ÖLDÜR(b)** (bölünmüş C→W
  16 ≥ 15; karar vektörü H01 ile aynı), **H04 AYIRT EDİLEMEDİ** (+0.22). H10 bunların tekrarı değildir: H04/H06'yı yeniden "kazanan arama"
  olarak koşmaz, rol tanımlarını aynen alır ve yalnız tur eksenini ölçer. H06'nın ÖLDÜR(b) kararı ve H04'ün kapanışı değişmez. Izgara
  sonucu bu kararları yeniden açmaz.

## Sonuç (koşumdan SONRA doldurulur — kart üstü değiştirilmez)
*(boş)*
