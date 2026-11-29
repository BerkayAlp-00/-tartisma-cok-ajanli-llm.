# Deney Günlüğü — 11.1 · Debate (ministral-8b-2512, GSM8K)

Bu günlük makalenin iki bölümünü doğrudan besler: **"Deney kaydı / orkestrasyon günlüğü"**
(kaç varyant, hangi komutlarla) ve **"Başarısız denemelerin analizi"** (yz5 raporu §9 — notlandırma
maddesi 5). Her tur bir satırdır; silinmez, üstü çizilmez.

## Tur tablosu

| Tur | Tarih | Hipotez | Ebeveyn → Varyant | Koşum id'leri | Ana metrik (ort±std, n) | Δ vs ebeveyn | Karar | Öğrenilen |
|---|---|---|---|---|---|---|---|---|
| 2026-10-20 15:52 | k3-baseline aşama 2 İHLAL: CoT val300[0:60] 0.9833 > üst 0.98; SC20 1.0 > 0.99 | (a) sızıntı (b) seed bağlı değil (c) beklenti yanlış | val[0:60] adım dağılımı, s1/s2 content karşılaştırması, 3 örnek elle, sızıntı assert'i | Beklenti üst sınırının dayanağı K1 sondasının yanlış 0.72'si (kaba regex); val[0:60] kolay (6+ adım %3.3 vs %7.3); kod doğru (56/60 content farklı) | kaynaklı yeni beklenti (train T=0.7 p≈0.943 ±2SE) → k3-baseline-v2 duman'dan | yok (4 koşum geçerli ama v2'de yeniden koşuluyor; k3-baseline koşumları kapıya girmez) |
| 0 | 2026-10-20 | — (replikasyon) | — → baseline | 20261020-155536/155711/155855_baseline_s0..2 | 0.9733±0.0067 (n=3) | — | SARI (şef: protokol farkı, devam) | val ⊂ train; tavan; SC-10 0.9756 |
| 1 | 2026-10-20 | H01 | baseline → h01 (Du debate) | 20261020-173927/175504/181112_h01_s0..2 | 0.9722±0.0019 (n=3) | −0.11 (p=0.75/0.72/1.0) | REFERANS | tartışma payı −0.22; tur0→tur1 W→C 2 / C→W 4; 12.7× token |
| 1 | 2026-10-20 | H02 | h01 → seçici (oybirliğinde atla) | (h01 kaydından) | — | +0.11 vs H01; token −%69.1 | PARETO-TUT (ilerleme sayılmaz) | SC-3/4'e üstün değil |
| 1 | 2026-10-20 | H03 | h01 → uzunluk tetikli | (h01 kaydından) | — | net +5 kurtarma; token 1.75× CoT | ÖLDÜR (kural b, eşik 1.5) | tetik başına 25.6k token |
| 2 | 2026-10-20 | H04 | h01 → okuma-Critic (maskeli) | 20261020-2025../h04_s0..2 | 0.9744±0.0020 (n=3) | +0.22 vs H01 (0/3 seed p<0.10) | AYIRT EDİLEMEDİ (kapanır) | Critic 2706/487'yi geri aldı ama 12 yeni ajan-C→W; maskeleme %0.22 |
| 2 | 2026-10-20 | H05 | h01 → Judge | 20261020-2003../h05_s0..2 | 0.9711±0.0051 (n=3) | −0.11 vs H01 | ÖLDÜR | 900 kararın 4'ünü ezdi, 1'inde haklı; 6314'ü havuz dışı cevapla bozdu |
| 2 | 2026-10-20 | H06 | h01 → inatçılık paragrafı | 20261020-2009../h06_s0..2 | 0.9722±0.0019 (n=3) | 0.00 vs H01 | ÖLDÜR (b) | bölünmüş C→W 16 vs 15; çıktı +%50; azınlık uyumu %88→%66 |
| — | 2026-10-20 | (durma) | — | — | — | — | ardışık 2 ilerlemesiz tur → K5 | test kilidi 20:54:47 tek açılış |
| K5 | 2026-10-21 03:41 | (test, bir kez) | CoT → H01 (D, R=1); H02 kayıttan; SC havuzu 3×10 | cot-test_s{0,1,2}, sc-havuz-test_s{9,10,11}, h01-test_s{0,1,2} (+[0:40] parçaları; `*_birlesik`) | test1319: CoT 0.9447±0.0042 · H01 0.9530±0.0015 · H02 0.9535±0.0012 · SC-6 0.9530 · SC-13 0.9563 (n=3) | H01−CoT +0.83 [+0.28,+1.42], Holm lehte 1/3; −SC-6 0.00; −SC-13 −0.33 | **B (ANLAŞILDI-GEÇEMEDİ)** — mekanik kural (on-kayit-K5 §5) + OTONOMİ; bayrak 0; CoT bandı YEŞİL; kilit kapandı 03:46:04 | kazanç tamamen örnekleme+oy (L1−L0 +0.94); tartışma payı −0.10 [−0.48,+0.30]; H02 token −%67 / çağrı −%48, SC-4'e +0.05; Platinum aynı yön; `sonuclar/karar.md` |
| EK-E1 (val) | 2026-10-23 | H07 (ek rakip kolu; test sonrası, ön-kayıtlı) | baseline (CoT) → h07-tot (Hulbert tek istem ToT) | 20261021-180754/180940/181204_h07-tot_s0..2 (+ duman 180717, ön-uçuş 180733) | val300: 0.9545±0.0069 (n=3) | −1.89 vs CoT [−3.44,−0.44], b/c 12/29, p_Holm 0.45/0.21/0.53; −1.89 vs SC-2(=SC-1) eşit token; H01−ToT +1.78 | TUT (rakip kolu, doğrulukla öldürülmez; val sınıfı ayırt edilemez, yön 3/3 aleyhte); bayrak 0; k_t=2 | açık tamamen yeni C→W (kararlı-doğru 286'da 6/9/7); 'uzmanlar' ilk kurulumu onaylıyor; 1.67× token; H-1 %4.44 vs CoT %1.56; aşama-3 İHLAL yalnız H08 (402); `sonuclar/tahlil-ek-val-h07.md` |
| EK-E2 (val) | 2026-10-24 | H08 (ek birleşim kolu; test sonrası, ön-kayıtlı, M2 sapmalı) | H04 val kaydı (çoğunluk^1) → h08 (+ Judge; Solver×3 + Critic + Judge) | 20261024-023037/023202/023333_h08_s0..2 (+ duman 023024, ön-uçuş 023029; ek-val-v2). 402 GEÇERSİZ 20261021-181405/181529 dışlandı | val300: 0.9733±0.0034 (n=3) | R1 −CoT 0.00 [−1.22,+1.33] b/c 13/13. R2 −SC-8 −0.22. R3 −SC-21 −0.33. R4 −H01 +0.11 [−0.44,+0.67]. p_Holm hepsi 1. Judge payı (−H04) −0.11 | TUT (birleşim kolu, doğrulukla öldürülmez; val sınıfı R1–R3 üstünlük yok, R4 ROLLER KATKI VERMEZ); bayrak 0; k_c=8, k_t=21 | Judge 3/900 ezme, hepsi 2/1 azınlık seçimi, isabet 1/3 (tek isabet altın-şüpheli 5599). 2706/487'de Critic'in düzelttiğini geri aldı. Yanlış onay 22/23. 21.2× CoT token; `sonuclar/tahlil-ek-val-h08.md` |
| EK-E4 (val) | 2026-10-24 | H09 (ReAct ARAÇLI ek rakip kolu; ikinci test açılışından sonra, ön-kayıtlı, §11) | baseline (CoT) → h09-react (LangChain zero-shot-react + Calculator, ≤6 iter + generate) | 20261024-032130/032227/032320_h09-react_s0..2 (+ duman 032032, ön-uçuş 032100) | val300: 0.9533±0.0100 (n=3) | S1 −CoT −2.00 [−3.78,−0.33] b/c 10/28 (aleyhte anlamlı 1/3); S2 −SC-3 −1.78; S3 −SC-5 −2.00 | TUT (rakip kolu; val sınıfı ayırt edilemez); bayrak 0; k_c=3, k_t=5 (§10 H09 ek satırı + kilit k_t_ek/sha256_ek); bütçe kapısı 2 P=152 724 ≤ 160k GEÇTİ | 2.74 çağrı / 1 780 token/problem; araç %88–90, araç hata ≤%0.8, ayrıştırma ≤%2.1, generate ≤%2.7; C→W kurulum hatası kaynaklı (araç düzeltmez); H-1 %1.78 (gözlem baglamlı, karşılaştırılamaz); %80 (128k) uyarısı H09 test sırasında aşılacak; butce_toplam.py ValueError (h07-tot-duman-fg) — sayaç elle; `sonuclar/tahlil-ek-val-h09.md` |
| K7 / EK-E1 (test) | 2026-10-24 08:07 | H07 ToT (ikinci açılış; bir kez) | CoT → h07-tot | h07-tot-test s0 (024907 [0:40] + 024946 offset40), s1 025222, s2 025503 → `080655/080657/080659_*_birlesik` | test1319: 0.9214±0.0057 (n=3) | Q1 −CoT −2.32 [−3.26,−1.39] Holm aleyhte 3/3; Q2 H01−ToT +3.16 (3/3 lehte); Q3 −SC-2 −2.78 (3/3 aleyhte) | **ZAYIF** (tanımlayıcı; K5 B değişmez); bayrak 0; kırpılma ≤0.99% | açık yeni C→W (%4.55); H-1 4.14% vs CoT 1.64%; 1.65× token; `sonuclar/tahlil-ek-test.md` |
| K7 / EK-E2 (test) | 2026-10-24 08:07 | H08 (+ H04-test ara ürünü) | H01 test tur-0 → H04-test (+Critic) → H08 (+Judge) | h04-test 024929+025750/030335/031001; h08-test 024942+030225/030832/031510 → `*_birlesik` | H04-test 0.9523±0.0027; H08 0.9510±0.0031 (n=3) | R1 −CoT +0.63 [+0.08,+1.21] 0/3; R2 −SC-8 −0.33; R3 −SC-21 −0.53 [−1.04,−0.05]; R4 −H01 −0.20 0/3; Critic payı −0.08, Judge payı −0.13 | R1–R3 üstünlük yok; **ROLLER KATKI VERMEZ**; bayrak 0 | Judge yanlış onay 180/189, ezme 20 (isabet 6); 20.5× CoT token |
| K7 / EK-E4 (test) | 2026-10-24 08:12 | H09 ReAct [araçlı] | CoT → h09-react | h09-react-test s0 (074649 [0:40] + 074749), s1 075508, s2 080049 → `*_birlesik` | test1319: 0.9436±0.0029 (n=3) | S1 −CoT −0.10 [−0.96,+0.78] 0/0; S2 −SC-3 −0.78; S3 −SC-5 −0.99 [−1.84,−0.13] 0/0 | **ayırt edilemez (teşhisli F5, F6)**; K5 B değişmez | araç %84 kullanımda kazanç yok; val −2.00 → test −0.10; F5 = 5 (eşik) yorum-belirsiz problemler, sızıntı yok; F6 kırpılma 1.21% (stop yok, beyanlı) |
| K7 | 2026-10-24 08:20:31 | (kilit) | — | `sonuclar/K5_TEST_KILIDI_ACIK` → `K5_TEST_KILIDI_KAPANDI_2` (+kapanış, analiz sha256) | — | — | İKİNCİ AÇILIŞ KAPANDI; ek_analiz 1×, ek_analiz_h09 1×; regresyon 338/338; kurgusal-hata.* test kolları eklendi (70/70) | test-kilidi testleri yeşil (test_react `kilitli_betikler_degismedi` sabit-ad nedeniyle kırmızı; elle eşdeğer denetim temiz); E2-ab koşulmadı |

## Arıza / beklenti ihlali kayıtları
| Tarih | Belirti | Hipotez | Teşhis yöntemi | Kök neden | Düzeltme | Etkilenen koşumlar (geçersiz sayılan) |
|---|---|---|---|---|---|---|
| 2026-10-24 08:12 (analiz) | ek-analiz-h09 test: H09 bayrak F5 (havuz dışı doğru 5 = eşik) ve F6 (çağrı kırpılma 1.21% > 1%) | (a) sızıntı/#### (b) çıkarıcı (c) araç etkisi (d) belirsiz problem | `####` taraması (3 kayıt, hepsi markdown başlığı), 5 problem elle okuma, araç kullanımı sayacı | F5: yorum-belirsizliği tipi problemler (4/5 Platinum'da etiket aynı, test-306 Platinum dışı); 7 doğru problem-seed'in 4'ü araçsız — sızıntı/arıza yok. F6: 08:10 satırıyla aynı (stop yok) | düzeltme yok; sınıf 'teşhisli' etiketiyle; makalede beyan | yok — koşumlar GEÇERLİ |
| 2026-10-24 08:15 | kurgusal_hata.py test H08: `ad_judge` iddiası `kaynak_run` = tek dizin; birleşik H04-test'te tutmaz (H08 parçaları H04 parçalarına bağlı) | şema farkı | iddia metni, manifest `ek_sarmal.kaynak_h04_parcalari` | kayıt şeması (parçalı kaynak) | `scripts/kurgusal_hata_ek_test.py` (EK TEST GÖRÜLDÜKTEN SONRA; ad_judge'ın birebir aynısı, iddia parça kümesine karşı); kilitli betikler değişmedi; sonuç ek_analiz H08 Judge H-1 (4/3957) ile aynı | yok |
| 2026-10-24 08:10 | ek-test-react aşama 3 İHLAL: kirpildi s0 1.22%, s2 1.14% > 1% | (a) kod hatası (b) tasarım sonucu (stop parametresi yok) | kırpılan problem kaydının çağrı alanları (finish_reason, completion_tokens, adim_turu) | (b): istemciye stop eklenmedi (kart §: 'çıktı ilk \nObservation: noktasında sonradan kesilir; dağılım aynı, yalnız token maliyeti fazla'); kırpılan çağrılar sahte Observation üretip 4096'ya kadar sürüyor, kullanılan kısım kesme noktasına kadar tam | düzeltme yok (protokol değişikliği olur); makalede ReAct kırpılma/israf token oranı beyan | yok — koşumlar GEÇERLİ |
| 2026-10-24 08:12 | TEST PROTOKOLÜ OLAYI: şef kayıt yapısını incelerken bir test probleminin (H09 test s0, tek kayıt) pred/dogru alanları ekrana düştü | — | — | inceleme betiği tüm alanları bastı | karar etkisi yok: analiz ön-kayıtlı kurallarla, bir kez; kural eki: test kayıtları yalnız anahtar listesi/mekanik alanlarla incelenir | yok (makalede beyan: 'test kaydının mekanik incelemesinde tek bir problemin doğruluğu görüldü') |
| 2026-10-24 03:16 | ek-test aşama 3 İHLAL: h07-tot-test s0 kirpildi 0.0102 > 0.01 (ön-kayıtlı mekanik eşik) | (a) kod/istem hatası (b) yöntem özelliği (c) parça payda etkisi | kırpılan 13/7/12 çıktının son 160 karakteri (doğruluğa bakılmadan); s0 birleşik oran | (b)+(c): ToT çok-uzmanlı müzakere belirsiz/tutarsız sorularda uzayıp 4096 sınırına çarpıyor, bazıları 'Final Answer' tekrar döngüsü; s0 BİRLEŞİK oran 13/1319=0.99% ≤ eşik (ihlal yalnız offset-40 parçasının paydasında) | düzeltme yok (max_tokens değiştirmek protokol değişikliği); kırpılanlar yanlış sayılır (CoT kuralı); makalede ToT kırpılma oranları beyan | yok — koşumlar GEÇERLİ |
| 2026-10-21 18:15 | ek-val: H08 s0 rc=4 (n_hata 132/300, problem ~168'den itibaren); s1 yarıda | API/ağ/kod | hata metni, doğrudan API çağrısı | Mistral API HTTP 402 `billing_api_budget_exhausted` (hesap API bütçesi doldu) — kod hatası değil | kuyruk durduruldu (şef); bütçe artırılınca H08 val s0/s1/s2 yeniden (ek-val-v2) | 20261021-181405_h08_s0 GEÇERSİZ (132 hatalı çağrı), 20261021-181529_h08_s1 GEÇERSİZ (yarım); H07 val s0/s1/s2 GEÇERLİ |
| 2026-10-20 15:52 | k3-baseline aşama 2 İHLAL: CoT val300[0:60] 0.9833 > üst 0.98; SC20 1.0 > 0.99 | (a) sızıntı (b) seed bağlı değil (c) beklenti yanlış | val[0:60] adım dağılımı, s1/s2 content karşılaştırması, 3 örnek elle, sızıntı assert'i | Beklenti üst sınırı K1 sondasının yanlış 0.72'sine dayanıyordu (kaba regex); val[0:60] kolay; kod doğru | kaynaklı yeni beklenti → k3-baseline-v2 | yok (4 koşum geçerli, kapıya girmez). *Not (K5, tahlilci): bu kayıt önce yanlışlıkla Tur tablosunun 1. satırına yazılmıştı; orada silinmeden bırakıldı, buraya taşındı.* |
| 2026-10-20 (tahlil-tur1 §9 #6) | Ön-kayıt sapması: `sonuclar/h1-taban-ministral.md` debate'ten önce yazılmadı | — | dosya varlığı | taban ölçümü zamanında dosyalanmadı | taban tahlilde sonradan hesaplandı (H-1 14/900, H-1b 8/900); tanım değişmedi; makalede beyan | yok |

## Bütçe sayacı
*Son durum 2026-10-21 (K5 sonrası). Kaynak: `runs/2026*/metrics.json` (`n_cagri`, `toplam_token`; 56 kosum.py koşumu, `*_birlesik` dizinleri sayılmaz — parçaların kopyası) + runs dışı sondalar (orkestrasyon_durumu sayacı).*

| faz | çağrı | token | koşum | not |
|---|---|---|---|---|
| K1 sonda + sıcaklık teşhisi + K3.5 kirlilik sondası (runs dışı) | ≈ 1 660 | ≈ 0.6 M (tahmin) | — | train_rest/val300 |
| K3 rakip (k3-baseline v1+v2, teşhis-sc-yol) | 10 606 | 3.92 M | 16 | val300 |
| Tur 1 (H01 duman/ön-uçuş/tam) | 8 820 | 9.69 M | 6 | val300 |
| Tur 2 (H04/H05/H06) | 7 840 | 10.45 M | 18 | val300 |
| K5 test (duman, [0:40], CoT×3, SC havuzu×3, H01×3) | 67 609 | 38.27 M | 16 | test1319 (ön-kayıt tahmini ≈ 69.5k / 36 M) |
| **TOPLAM** | **≈ 96 535** (runs 94 875 + ≈ 1 660) | **≈ 62.9 M** (runs 62.33 M + ≈ 0.6 M) | 56 | tavan 120 000 / 300 M |

- **%80 UYARISI:** çağrı sayacı ≈ 96.5k ≥ 96k eşiği (%80.4). Ön-kayıtlı olarak bekleniyordu (on-kayit-K5 §2: "proje ≈ 98k, %80 uyarısı günlüğe yazılır"); tavan aşılmadı, K5 sonrası yeni koşum planlanmıyor. Token %21.
- Toplam duvar süresi (koşum başına, BILDIRIM.log `BİTTİ` satırları): **≈ 9.46 sa** (CPU istemci + Mistral API; GPU yok). 429 olayı toplam 392 (yeniden denendi, kalıcı hata 0).
- Tur sayısı / üst sınır: **2 / 6** (durma kuralı: ardışık 2 ilerlemesiz tur). Test açılışı: **1**.
- Kalan bütçe: ≈ 23.5k çağrı / ≈ 237 M token (yalnız K5 sonrası ek kart açılırsa; açılırsa "test görüldükten sonra" beyanı zorunlu).

### Bütçe sayacı — son durum 2026-10-24 08:20 (K7, ikinci açılış kapandı)
*Kaynak: `runs/2026*/metrics.json` (`n_cagri`, `toplam_token`; 129 koşum; `*_birlesik` hariç) + runs dışı ≈ 1 660. `scripts/butce_toplam.py` ValueError (h07-tot-duman-fg) — elle toplandı.*

| faz | çağrı | token |
|---|---|---|
| K5 sonuna kadar (56 koşum) | 94 875 | 62.33 M |
| EK val (H07, H08 v1 402-GEÇERSİZ dahil + v2, H04 sonda) | 2 372 | 1.76 M |
| EK test (H07 3 977; H04-test 16 068; H08 4 017) | 24 062 | 31.74 M |
| H09 val + test | 13 060 | 9.16 M |
| H10 ızgara (val) | 15 640 | 39.17 M |
| **runs toplamı** | **150 009** | **144.16 M** |
| **PROJE (runs dışı ≈ 1 660 dahil)** | **≈ 151 669** | **≈ 144.8 M** |

- Tavan 160 000 (konu.md (d)) → %94.8; %80 (128k) aşıldı (beklenen, kayıtlı). Token %48. Bütçe kapısı 2 projeksiyonu 152 724 → gerçekleşen ≈ 151.7k. Test açılışı: **2** (ikisi de kapalı). Yeni koşum planı yok; E2-ab koşulmadı.

