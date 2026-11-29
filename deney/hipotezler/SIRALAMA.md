# SIRALAMA — K4a Tur 1 (ministral-8b-2512), 2026-10-20

*hipotez-tasarimcisi. Hiçbir debate koşumundan ÖNCE yazıldı. Bağlayıcı belgeler: `notlar/on-kayit-metrikler.md` v1.0, `konu.md`
(durma kuralı DEĞİŞMEZ; K5-A eşiği DEĞİŞMEZ), `sonuclar/hata-analizi.md` (K3.5). Bu WS'de öldürülmüş ya da kapanmış
kart yok (ilk tur). Miras qwen3 kartlarının (H01, H01b, H02, H03, K-SECICI) id'leri o WS'ye aittir ve burada yeniden
kullanılmıyor. Buradaki H01–H03 yeni kartlardır.*

## 1. Kartlar (Tur 1)
| Id | Tek satır | Ebeveyn | Hedef Z | Ek çağrı | Onay |
|---|---|---|---|---|---|
| **H01** | Tek CoT yerine Du tartışması: 3 Solver (cot-v1), 1 tartışma turu (Du `construct_message`, tam geçmiş), tur-1 çoğunluk oyu; Critic ve Judge yok | `baseline` (CoT s0/s1/s2) | Z1 (okuma/kurulum, bölünmüş dilim), Z4 (kırpılma kurtarma); risk: Ministral C→W | **≈ 8 640** (≈ 10.5 M token) | gerekmez (REFERANS istisnası şef kararı, OTONOMİ) |
| **H02** | Seçici tartışma: tur-0 3/3 oybirliğinde tartışma atlanır | H01 | Z3 (çeşitlilik yok, %2.7 kapı), Ministral C→W koruması | **0** (H01 kaydından) | gerekmez |
| **H03** | Uzunluk tetikli yükseltme: tek CoT > 1000 token, kırpılmış ya da None ise tartışmaya geç | H01 | Z4 (uzunluk hatayı AUROC 0.76 ile ayırt ediyor) | **0** (H01 kaydından) | gerekmez |

**Z2** (oybirliğiyle yanlış ya da altın-şüpheli kütle; SC hatalarının ~%50'si) için kart açılmadı. Bu kütleye hiçbir
seçim veya oy yöntemi ulaşamaz. Bunun yerine her kartta **temiz-val raporu** (A12/A10) ön-kayıtlı ikincil katmandır
(`on-kayit-metrikler.md` §3.8). Etiketler değiştirilmez. Bu bir protokol değişikliği değildir, yalnız ek raporlamadır.

**Bu turda bilinçli olarak önerilmeyenler:**
- max_tokens'ı büyütmek (Z4 kırpılması): protokol değişikliği, **KULLANICI ONAYI GEREKİR**, bütün kollara simetrik olmalı.
- "zor-val" kurmak (train_rest'ten seçimle): ortalamaya dönüş yanlılığı taşır ve bir kapsam değişikliğidir, **KULLANICI ONAYI GEREKİR**.
- Durma kuralını ya da K5-A eşiğini gevşetmek: yasak.

## 2. Sıra ve gerekçe (beklenen kazanç × olasılık / maliyet)
Doğruluk tavanı dar: oracle@30 − CoT = +2.34. Güçlü altın-şüpheliler hariç tutulunca +2.0, gerçekçi temiz kurtarma
+0.67 (K3.5 §4). Durma kuralının "ilerleme" yolu (Δ ≥ +2.0 ve ≥2/3 seed'de p<0.10) K3.5 Monte Carlo'suna göre yalnız
C→W ≈ 0 olan mükemmel bir seçiciyle açılır. Bu yüzden doğruluk sütunu bütün kartlarda ≈ 0. Sıralamayı iki şey
belirliyor: **zorunluluk** (yöntemin kendisi ve kayıt kaynağı) ve **maliyet ekseni bulgusunun bilgi değeri**.
Maliyet birimi: 1 000 LLM çağrısı. Kayıttan türetilen analizler için ε = 0.1 alındı.

| Sıra | Kart | E[kazanç] | P(başarı) | Maliyet | Skor E×P/M | Gerekçe |
|---|---|---|---|---|---|---|
| 1 | **H01** | doğruluk: 0.0 puan (aralık −1.0 ile +0.7, CoT'a karşı) | İLERLEME < 0.02; REFERANS ~0.75; ÖLDÜR ~0.23 | 8.6 | ≈ 0 (doğruluk) | **Zorunlu:** konunun yöntemi ve H02/H03'ün tek kayıt kaynağı. Ministral'de tartışmanın GSM8K'da C→W üretip üretmediği (Bertalanič/Hu'nun dar token sınırı olmadan sınanması) tek başına raporlanabilir bir bulgu. |
| 2 | **H02** | maliyet: −%65 ile −%80 token, doğruluk ≈ H01 | PARETO-TUT ~0.70 | 0.1 | 0.72 × 0.70 / 0.1 ≈ **5.0** | En olası makale katkısı: "SC-3 maliyetinde tam tartışmanın doğruluğu". Ministral'e özgü koruma hipotezi (oybirliğindeki C→W'nin sıfırlanması) ek bilgi değeri taşıyor. |
| 3 | **H03** | doğruluk: +0.3 puan (`S_0^0`'a karşı), CoT'un ≈ 1.2 katı maliyetle | PARETO-TUT ~0.40 | 0.1 | 0.3 × 0.40 / 0.1 ≈ **1.2** | Ölçülmüş Z4 sinyalini doğrudan kullanıyor ve CoT maliyetine en yakın nokta. Az olay (≈ 5–18 tetik) yüzünden belirsizliği yüksek; bu yüzden H02'nin arkasında. |

Skorlar kayıttan türetilen kartlar için maliyetin ε olması yüzünden büyük çıkıyor. Sıra mantıksal olarak da zorunlu:
H02 ve H03, H01 kaydı olmadan hesaplanamaz. Bu yüzden yürütme sırası **H01 → (H02, H03 paralel analiz)**.

## 3. Ebeveyn zinciri
```
baseline (CoT, runs/20261020-155536/155711/155855_baseline_s{0,1,2})
  └─ H01  Du tartışması (tek değişiklik: çıkarım prosedürü = 3 ajan + 1 tartışma turu + çoğunluk)
       ├─ H02  tetik: her zaman → tur-0 oybirliği yoksa         (kayıttan)
       └─ H03  tetik: her zaman → tek çıktı uzun/kırpık/None ise (kayıttan)
```
- H01 ÖLDÜR alırsa H02 ve H03 yine hesaplanır (bedava), ama "zararlı ebeveyne karşı" diye etiketlenir. Tur 2 rol kartları (aşağıda) o durumda açılmaz. Tur 2'de C→W mekanizmasına yönelik tek kart (inatçılık) koşulur ya da doğrudan K5'e geçilir.
- H01 REFERANS alırsa (beklenen) Tur 2 kartlarının ebeveyni olur (şef istisnası, OTONOMİ; H01 öldürme kuralı bölümü).

## 4. Kontrol kolu (kart DEĞİL): maliyet-eşleşmiş self-consistency
- Yeni çağrı yok. Havuz: K3 `sc-havuz` s9, s10, s11 (her biri 10 örnek; problem başına toplam 30).
- **Kanonik SC-k (seed S için):** [havuz_{9+S}(0..9), havuz_{9+(S+1) mod 3}(0..9), havuz_{9+(S+2) mod 3}(0..9)] dizisinin ilk k elemanının çoğunluk oyu. McNemar bu kanonik kola karşı yapılır.
- **Beklenen SC-k:** 30'luk havuzdan 400 rastgele k-alt kümenin ortalaması (K3.5 tanımı). Nokta tahmini ve bootstrap CI için kullanılır.
- k_c (çağrı) = kartın problem başına çağrı ortalamasının yuvarlanmışı. k_t (token) = round(token/problem ÷ 371.5), en fazla 30. Ayrıntı `on-kayit-metrikler.md` §3.4'te.
- **Uyarı:** k > 10 için seed'lerin kanonik SC dizileri ortak örnek paylaşır. SC'nin seed std'si bu yüzden olduğundan küçük çıkar; makalede beyan edilir.

## 5. Tur planı ve bütçe
| Tur | İçerik (≤3 kart) | Çağrı (tahmin) | İlerleme beklentisi |
|---|---|---|---|
| **1** | H01 (koşum) + H02, H03 (kayıttan) | ≈ 8 640 | Yok (ön-kayıtlı beklenen sonuç; K3.5 §4) |
| 2 (önizleme, dondurulmadı) | H01 REFERANS ise şu adaylardan en fazla 3'ü: **(a)** Critic eklemek: okuma/kurulum odaklı Critic, tur-1'den önce tek çağrı; Z1 hedefli; tur-0 H01'den paylaşılır; ≈ 4 çağrı/problem → ≈ 3 600. **(b)** Uzlaşı kuralı: çoğunluk → Judge (strateji 4); H01 tur-1 çözümleri üzerinde tek Judge çağrısı → ≈ 900. **(c)** İnatçılık paragrafı (Ministral uyumculuğu): yalnız H01'de C→W koşulu tutarsa (ön-kayıt §3.2: bölünmüş dilimde ajan C→W ≥ 3 olay ya da karar düzeyinde C→W ≥ 2) → ≈ 2 700. Rol kartları Critic/Judge'ın kendi cevabını yazmasını yasaklamaz, ama metin kanalı sızıntısını sayar (`scripts/critic_kanal.py` tanımı). | ≈ 3.6–7.2k | Yok (tavan) |
| ≥3 | Yalnız Tur 1 ya da Tur 2'de İLERLEME varsa: finalist ablasyonu ya da birleşim kartı (iki bileşen de tek başına TUT ise). **Ardışık 2 turda ilerleme yoksa K5.** | — | — |

- **Ön-kayıtlı beklenti:** Tur 1 ve Tur 2'de ilerleme yok, Tur 2 sonunda K5. Çıkış büyük olasılıkla B (anlaşıldı-geçemedi). Katkı maliyet ekseninde (H02/H03) ve Ministral'in tartışma davranışının (C→W/W→C, uyum) ölçümünde. Bu sonuç günlüğe **beklenen sonuç** olarak yazılır, başarısızlık olarak değil.
- **Bütçe sayacı:** şimdiye kadar ≈ 12k çağrı. Tur 1 ≈ +8.6k, Tur 2 ≈ +3.6–7.2k. K5 (test1319 × 3 seed; CoT, H01 ve gerekirse SC havuzu) ≈ 35–55k. **Toplam ≈ 60–83k çağrı**, tavan 120k (%80 uyarısı 96k'da). Token ≈ 60–90 M, tavan 300 M.

## 6. Riskler (şefin izlemesi için)
- **Ministral C→W gerçekleşirse** (beklenti aralığının alt ucu, Δ ≤ −0.67): H01 ÖLDÜR alır. Bu bir bulgudur ve makalenin "başarısız denemeler" ile mekanizma tablosuna girer. H02 bu durumda koruma bulgusuna dönüşebilir.
- **Az olay:** bölünmüş dilim ≈ 8–15 problem/seed, H03 tetiği ≈ 2–6/seed. Mekanizma metrikleri vaka listesiyle raporlanır ve oranlar Wilson GA ile verilir.
- **Altın-şüpheli kazanç:** her Δ temiz-val'de de raporlanır. Görülmemiş-iyi denetimleri kartlarda.
- **Tur-0 prompt sapması:** Du'nun ilk prompt'u yerine cot-v1 kullanılıyor (tek-değişken gereği). Makalede beyan edilir.
- **Seed bağımlılığı:** API `random_seed` belirlenimliliği doğrulanamadı. Tekrar koşumunda farklılık olursa kayıt esas alınır, yeniden koşum yapılmaz.

---

# SIRALAMA — K4a Tur 2 (ministral-8b-2512), 2026-10-20

*hipotez-tasarimcisi. **H01 sonuçları GÖRÜLMEDEN yazıldı** (H01 tam koşumu sürerken; `runs/*h01*`, `sonuclar/leaderboard*` ve H01 tahlil
dosyaları okunmadı; M1 = dosya mtime'ı). Tur 1 bölümü (yukarıda, §1–§6) değiştirilmedi. Bağlayıcı: `notlar/on-kayit-metrikler.md` v1.0
(§3.2 dahil), `hipotezler/H01.md` öldürme kuralı (REFERANS istisnası), `konu.md` durma kuralı. Bu WS'de öldürülmüş kart yok; Tur 1
kartlarının kararı henüz bilinmiyor. Miras qwen3 kolunda K-UZLASI (Judge > çoğunluk) ÖLDÜR almıştı ve Critic kazançları Critic'in kendi
sayısını yazmasından gelmişti; ikisi de yalnız tasarım hammaddesidir (H04 sızıntı maskesi, H05 ezme sayaçları), kanıt değildir.*

## 7. Kartlar (Tur 2)
| Id | Tek satır | Ebeveyn (H01 REFERANS/TUT) | H01 ÖLDÜR dalı | Hedef | Yeni çağrı | Onay |
|---|---|---|---|---|---|---|
| **H04** | Tur-0 ile tur-1 arasına okuma/kurulum odaklı tek Critic çağrısı (`critic-okuma-v2`); dayanaksız sayılar `[N]` ile maskelenip Du mesajına eklenir | H01 (tur-0 kayıttan aynen) | **DÜŞER** (Tur 1 §3 ile uyumlu) | Z1 (okuma/kurulum %62.5), bölünmüş dilim W→C; risk: yanlış alarm → C→W | **≈ 3 840** (≈ 6.3 M token) | gerekmez |
| **H05** | Karar kuralı: tur-1 çoğunluk oyu yerine aynı modelden tek Judge (`judge-v1`), None'da çoğunluk yedeği | H01 (Solver çıktıları kayıttan aynen) | **H05-t0:** Judge tur-0'ın 3 bağımsız CoT örneğini okur; diff-ebeveyn SC-3 (`karar_cogunluk^0`), ilerleme CoT'a karşı | Konu stratejisi 4; bölünmüş dilimde azınlık-doğru kurtarma | **≈ 960** (≈ 1.2 M token) | gerekmez |
| **H06** | Du tartışma mesajına inatçılık paragrafı ("yalnız kendi çözümünde somut hata bulursan değiştir") | H01 (tur-0 kayıttan aynen) | KOŞULUR; diff-ebeveyn H01, ilerleme CoT'a karşı, "onarım" yalnız H06 ≥ SC-3 ise | Ministral uyumculuğu → bölünmüş dilim C→W | **≈ 2 880** (≈ 3.8 M token); **yalnız §3.2 koşulu tutarsa** | gerekmez |

**Hiçbir kart protokol/veri/metrik değiştirmiyor; KULLANICI ONAYI GEREKEN kart yok.** Üç kart da tek değişikliklidir ve tek-değişken
kanıtı betikle denetlenir (H04/H06: eklenen blok çıkarılınca H01 Du mesajına bayt eşitliği; H05: Judge girdisi = ebeveynin oy verdiği
content'ler, bayt eşit). Birleşim kartı yok (hiçbir bileşen henüz tek başına TUT almadı).

**Tur 1 §3 önizlemesinden tek sapma (H01 sonucu görülmeden, beyanla):** önizleme "H01 ÖLDÜR'de rol kartları açılmaz" diyordu. H05 bu
durumda düşmek yerine tartışmasız dala (H05-t0) geçer. Gerekçe: konu stratejisi 4 (çoğunluk mu hakem mi) tartışmadan bağımsız bir
sorudur ve tur-0'daki 3 bağımsız CoT örneği zararlı tartışmayla kirlenmemiştir; yeni çağrı sayısı ve şablon aynıdır. **Şef bu sapmayı
kabul etmezse varsayılan geri dönüş: H05 ÖLDÜR'de düşer** (Tur 1 §3 aynen). H04'ün ÖLDÜR'de düşmesi Tur 1 §3 ile aynıdır.

## 8. Koşullu yürütme matrisi (şef mekanik uygular)
| H01 kararı | H04 | H05 | H06 (§3.2 tutarsa / tutmazsa) | Tur 2 çağrı |
|---|---|---|---|---|
| REFERANS (beklenen ~0.75) | koşar | ana dal (t1) | koşar / açılmaz | 7 680 / 4 800 |
| İLERLEME (TUT) (< 0.02) | koşar | ana dal (t1) | koşar / açılmaz | 7 680 / 4 800 |
| ÖLDÜR (~0.23) | düşer | H05-t0 (şef reddederse düşer) | koşar / açılmaz → doğrudan K5 | 3 840 / 960 (ya da 0) |
| İNCELE | bekler | bekler | bekler | — |

## 9. Sıra ve gerekçe (Tur 2)
Doğruluk tavanı Tur 1'deki gibi dar (K3.5 §4). Üç kartın da doğruluk beklentisi H01'e karşı ≈ 0 ve ilerleme olasılığı < %1, bu yüzden
"E[kazanç] × P / M" doğruluk sütununda bütün kartlar için ≈ 0'dır. Sırayı **bilgi değeri** belirler: kartın ön-kayıtlı bir **kesin karar**
(ÖLDÜR ya da DESTEK/ONARIM; "ayırt edilemedi" değil) üretme olasılığı × makale değeri (konu stratejisinin zorunlu kolu = 1.0) / maliyet
(1 000 çağrı). H06 için maliyet açılma olasılığıyla (P(koşul) ≈ 0.7; H01 kartının bölünmüş dilim C→W beklentisi %10–60) çarpılır.

| Sıra | Kart | E[Δ doğruluk] (H01'e karşı) | P(kesin karar) | Maliyet (beklenen) | Bilgi skoru | Gerekçe |
|---|---|---|---|---|---|---|
| 1 | **H05** | −0.1 puan [−0.67, +0.33] | ÖLDÜR ~0.65 + DESTEK ~0.08 = **0.73** | 0.96 | 1.0 × 0.73 / 0.96 ≈ **0.76** | En ucuz; ebeveynle kusursuz eşleşme (aynı Solver çıktıları, b + c = ezmeler); konu stratejisi 4'ü doğrudan kapatır. Literatür (Choi Tablo 1, Kaesberg) çoğunluğun lehine; Ministral'de bunun tekrarlanması kendi başına raporlanabilir. |
| 2 | **H06** | 0.0 puan [−0.67, +0.67] | ÖLDÜR ~0.35 + ONARIM ~0.30 = **0.65** | 2.88 × 0.7 ≈ 2.0 | 1.0 × 0.65 / 2.0 ≈ **0.32** | H01'in ana riskini (Ministral C→W) nedensel olarak sınayan tek kart; mekanizma metriği (bölünmüş dilim C→W) doğruluktan bağımsız karar veriyor. Literatür çelişkili (Du lehte, Wynn §6.3 ve Choi Tablo 2 aleyhte), bu yüzden bilgi değeri yüksek. Koşullu: koşul tutmazsa maliyeti 0. |
| 3 | **H04** | 0.0 puan [−1.0, +0.67] | ÖLDÜR ~0.30 + DESTEK ~0.12 = **0.42** | 3.84 | 1.0 × 0.42 / 3.84 ≈ **0.11** | En büyük hata kütlesini (Z1) hedefleyen tek kart ve konu stratejisi 2'nin (Solver + Critic) kolu; skoru düşük olduğu hâlde **düşürülmez**. Maliyetin büyük kısmı Critic bloğunun tur-1 girdisini büyütmesinden. Sızıntı maskesi kazancı "4. çözücü" etkisinden arındırdığı için olası bir DESTEK makalede doğrudan Critic katkısı olarak yazılabilir. |

- **Yürütme sırası:** H01 tamamlanıp kararı verildikten sonra **H05 → H04** (H04 dumanı H05 tamken başlayabilir; ikisi bağımsız), **H06** §3.2 koşulu H01 tahlilinde hesaplandıktan sonra. Üçü toplam ≈ 7.7k çağrı ≈ 45–90 dk (170 istek/dk); sıra yalnız hız sınırını paylaştırır, bütçe seçimi gerektirmez.
- **Kartlar arası bağımsızlık:** üçü de H01 kaydını yalnız okur ve birbirinin çıktısını kullanmaz. Aynı tur-0'ı paylaştıkları için H04/H06 farkları birbirleriyle de eşleştirilmiş kıyaslanabilir (keşifsel; ana karar yalnız H01'e karşı).
- **Durma kuralı:** Tur 2'de de ilerleme beklenmiyor (her kartta < %1). Tur 1 ve Tur 2 ardışık "ilerleme yok" olursa **K5**. DESTEK, ONARIM ve PARETO-TUT kararları ilerleme sayılmaz, sayacı sıfırlamaz. Bir kart İLERLEME alırsa Tur 3 (§5 satır ≥3) kuralı uygulanır.
- **K5'e öneri (şef kararı):** K5 debate kolu H01'dir (REFERANS); Tur 2'de DESTEK/ONARIM alan kart K5'te ek maliyetli ikincil satır adayıdır. Ana karar kuralı çoğunluk kalır (H05 İLERLEME almadıkça).

## 10. Ebeveyn zinciri (Tur 2)
```
baseline (CoT s0/s1/s2)
  └─ H01  Du tartışması (REFERANS/TUT dalında Tur 2'nin ebeveyni)
       ├─ H04  + Critic (okuma odaklı, sayı-maskeli) tur-0 → tur-1 arası        [tur-0 kayıttan]
       ├─ H05  çoğunluk^1 → Judge^1                                            [Solver'lar kayıttan]
       └─ H06  + inatçılık paragrafı (Du mesajında)                            [tur-0 kayıttan; §3.2 koşullu]
ÖLDÜR dalı:
  baseline ─ (H01 kaydı tur-0 = SC-3) ─ H05-t0  çoğunluk^0 → Judge^0             [ilerleme CoT'a karşı]
  H01 ─ H06 (diff-ebeveyn H01; ilerleme CoT'a karşı; "onarım" ⇔ H06 ≥ SC-3)
```

## 11. Bütçe (Tur 2 sonrası)
- **Sayaç:** Tur 1 sonrası ≈ 20.6k çağrı (≈ 12k + H01 ≈ 8.6k; H01 gerçek sayımı koşum bitince yazılır). Tur 2: REFERANS/TUT dalında **≤ 7.7k** (H06 açılmazsa 4.8k), ÖLDÜR dalında **≤ 3.8k**. Token Tur 2 ≤ ≈ 11.3 M.
- **Toplam projeksiyon:** ≈ 28.3k + K5 35–55k ≈ **63–83k çağrı** (tavan 120k; %80 uyarısı 96k'da). Token ≈ 70–100 M (tavan 300 M). Tur 1'deki ≈ 60–83k projeksiyonuyla uyumlu.

## 12. Riskler (Tur 2)
- **Critic yanlış alarmı (H04):** oybirliğiyle doğru ≈ 280 problemde H01'de olmayan bir C→W kanalı açar; öldürme kuralı (b) bunu ayrıca sayar.
- **Maske aşırı katılığı (H04):** sabitler (60, 100 …) de maskelenir; Critic metni bazı yerlerde okunaksızlaşabilir. Bilinçli bir maliyettir; M1 sayacı raporlanır.
- **Judge'ın 4. çözücü etkisi (H05):** havuz dışı doğru cevaplar görülmemiş-iyi denetimine bağlandı (≥ 3 → İNCELE).
- **Az olay (H06):** bölünmüş dilimde 3 seed toplamı C→W ≈ 3–15 olay bekleniyor; oranlar Wilson GA ile, karar sayımla (≥) verilir.
- **Tur-0 yeniden kullanımı:** H04/H06 tur-0'ı kayıttan alır; bu, H01 ile tek farkın tur-1'de olmasını sağlar ama örnekleme gürültüsü yalnız tur-1'den gelir. Seed etiketleri ortaktır; API belirlenimliliği doğrulanamadığı için yalnız etikettir.


## Durum (şef, 2026-10-21)
Tur 1: H01 REFERANS · H02 PARETO-TUT · H03 ÖLDÜR. Tur 2: H04 AYIRT EDİLEMEDİ · H05 ÖLDÜR · H06 ÖLDÜR(b). Ardışık 2 ilerlemesiz tur → K5. Test'e giren: CoT, SC havuzu, H01 (+H02 hesap). K5 kararı B (sonuclar/karar.md).
