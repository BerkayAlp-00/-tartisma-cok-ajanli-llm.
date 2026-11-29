# Başarısız Denemeler Tablosu — TASLAK (D4; K4 Tur 1–2, val300, ministral-8b-2512)

*deney-tahlilci, 2026-10-20 20:51. Kaynaklar: `sonuclar/tahlil-tur1.md`, `sonuclar/tahlil-tur2.md` ve sayılar
(`tahlil-tur1-sayilar.json`, `tahlil-tur2-sayilar.json`, `H02-H03-ozet.json`). Val300 üzerindeki seçim keşifseldir; test sonucu
içermez. "Başarısız" = kartın ön-kayıtlı İLERLEME ölçütü tutmadı (Δ ≥ +2.0 puan ve ≥ 2/3 seed'de McNemar p<0.10). H01 ve H02 tabloda
kalır, çünkü ikisi de ilerleme almadı. H01 K5'te birincil debate koludur, H02 PARETO satırıdır.*

| Kart | Ne denendi (tek değişiklik) | Ebeveyn | Δ (3-seed ort., puan) [%95 GA] | b/c (3 seed) | Karar | Neden (mekanizma, ölçülen) |
|---|---|---|---|---|---|---|
| **H01** | Du tartışması: 3 Solver, 1 tartışma turu, tur-1 çoğunluk oyu | CoT | **−0.11** [−1.56, +1.22]. SC-3'e karşı −0.22; SC-6 −0.44; SC-13 −0.22 | 11/12 (CoT'a karşı) | REFERANS (ilerleme yok) | Bölünmüş dilimde W→C %59 ama C→W %33. Azınlık uyumu %88. Kayıt içi `^0→^1` W→C 2, C→W 4. Kararlı-doğru 2706 üç seed'de akran baskısıyla bozuldu. Val tavanı (oracle@30 − CoT = +2.34) +2'yi yapısal olarak neredeyse imkânsız kılıyor |
| **H02** | Seçici tartışma: tur-0 3/3 oybirliğinde tartışma atlanır | H01 | **+0.11**. Token −%69.1 | 1/0 | PARETO-TUT (ilerleme sayılmaz) | Tartışmanın etki alanı bölünmüş dilimle (%3.3) sınırlı. Kapı H01 doğruluğunu SC-3 maliyetinde koruyor ve oybirliğindeki tek C→W'yi (487) engelliyor. Doğruluk kazancı yok; SC-3/SC-4'e karşı Δ ∈ [−0.22, +0.22] |
| **H03** | Uzunluk tetikli yükseltme: `S_0^0` > 1000 token, kırpık ya da None ise tartış | `S_0^0` (CoT) | **+0.55** (`S_0^0`'a karşı). CoT'a karşı +0.44 | 5/0 | ÖLDÜR (b): token 1.75 × CoT > 1.5× | Uzunluk sinyali doğru: tetiklenenlerin %91'i yanlış, AUROC 0.68–0.88. Ama tetik tanım gereği en uzun çıktıları seçiyor. Bu problemlerde tartışma girdisi ≈ 25.6k token/tetik (varsayım 5.5k), bu yüzden maliyet kapısı aşıldı |
| **H04** | Tur-0 ile tur-1 arasında okuma odaklı tek Critic; dayanaksız sayılar `[N]` maskeli | H01 | **+0.22** [−0.44, +1.00]. CoT +0.11; SC-7 0.00; SC-19 −0.11 | 5/3 | AYIRT EDİLEMEDİ (kart kapanır) | Critic H01'in akran-uyum bozulmalarını (2706 × 2, 487 × 2) geri aldı. Yanlış alarm ise yeni C→W kanalı açtı: bölünmüş dilimde %35, INCORRECT sonrası cevap değiştirme %77, yanlış alarm kaynaklı 12 ajan-C→W. Net ≈ 0. Sızıntı kanalı bu modelde yok (M1 %0.22). Maliyet 18.7 × CoT |
| **H05** | Karar kuralı: tur-1 çoğunluk oyu yerine aynı modelden tek Judge | H01 | **−0.11** [−0.56, +0.22]. CoT −0.22; SC-7 −0.33; SC-15 −0.44 | 1/2 | ÖLDÜR (Δ ≤ 0; 2/3 seed Δ<0) | Tur-1 uyumu %99 olduğu için ezme alanı yalnız 4/900 problem. Ezme isabeti %25. Judge oybirliğiyle doğruyu havuz dışı bir cevapla ezdi (6314). Tek doğru ezme altın-şüpheli 5520'de. "Oy ≥ hakem" yönü Ministral'de de geçerli |
| **H06** | Du mesajına inatçılık paragrafı ("yalnız kendi çözümünde somut hata bulursan değiştir") | H01 | **0.00** [0, 0]: karar vektörü 3 seed'de birebir aynı. CoT −0.11; SC-3 −0.22; SC-6 −0.45 | 0/0 | ÖLDÜR (b): bölünmüş ajan C→W 16 ≥ 15 | Talimat azınlık uyumunu düşürdü (%88 → %66) ve W→C'yi kesti (26 → 21). Akran kaynaklı C→W'yi düşürmedi (15 → 16). "Önce yeniden kontrol et" kısmı oybirliğinde yeni C→W üretti (2 → 6) ve çıktıyı +%50 uzattı. Ajan düzeyindeki farklar hiçbir çoğunluk kararını değiştirmedi |

## Ortak ders (makale için taslak cümleler; karar kullanıcının)
- Ministral-8B'de tartışmanın val300'deki **net etkisi ≈ 0**. Bu bir yetersizlik değil, iki yönün dengesi: bölünmüş dilimde W→C ile C→W aynı büyüklükte. Denenen üç rol/kural manipülasyonu (Critic, Judge, inatçılık) bu dengeyi bozmadı. Her biri bir yönü kısarken öbürünü de taşıdı.
- Eşit bütçeli self-consistency'ye karşı hiçbir kart lehte değil. Bütün Δ değerleri [−0.45, 0.00] aralığında ve GA'ları 0'ı içeriyor.
- Etki alanı küçük: tur-0 bölünmüş dilim ≈ %3, oracle tavanı +2.34. Bu, ön-kayıtlı tavan beyanıyla (on-kayit §5) tutarlı.

## K5'te tamamlanacak (D5)
- Test sonuçlarıyla "Δ_test" sütunu yalnız H01 ve H02 için eklenir (§1.3: T4/T5 yok). H03–H06 val'de kalır ve tabloda "test'e girmedi" diye işaretlenir.
- Tablo makaleye `\begin{table}` olarak girerken GA'lar ve b/c korunur; "Neden" sütunu kısaltılır.


**Test notu (şef):** Test'te yalnız H01 (ve kaydından H02) koşuldu; H03–H06 val'de kapandığı için Δ_test yoktur (ön-kayıt K5 §1.3). H01 test: CoT'a +0.83, SC-6'ya 0.00, tartışma payı −0.10.
