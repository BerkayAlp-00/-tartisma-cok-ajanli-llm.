# GSM8K val300: altın etiketin ikinci (bağımsız) okuması

- **Kapsam:** CoT baseline'ın (s0–s2) en az bir seed'de yanlış yaptığı 14 problem. Altın-şüpheli ve kurtarılabilir listelerin hepsi bu 14'ün alt kümesi, ek id çıkmadı.
- **Girdi:** `data/splits/val300.jsonl` (soru, resmî çözüm, `####` altını) ve `runs/*_baseline_s{0,1,2}/predictions.jsonl` (`pred`). API çağrısı yapılmadı, test kümesine bakılmadı.
- **Protokol (kör okuma):** `hata-kirilim.csv` ve `hata-analizi-sayilar.json` dosyalarından önce yalnız id listesi alındı. Her problem çözüldü ve etiketlendi. Birinci okuyucunun etiketleri (`altin_suphe_problem`, `hata-analizi.md`) ancak bundan sonra açıldı. Etiketler karşılaştırmadan sonra değiştirilmedi.
- **Etiketler:** DOĞRU (altın doğru), YANLIŞ (altın hatalı), BELİRSİZ (soru muğlak, altın tek savunulabilir okuma değil). İkili "altın-şüpheli = evet" demek, etiketin YANLIŞ ya da BELİRSİZ olması demek.
- Makine-okur tablo: `sonuclar/altin-ikinci-okuma.csv`.

## 1. Kör okuma sonuçları

| problem | altın | 2. okuyucu | etiket | makul yanlış pred | gerekçe |
|---|---|---|---|---|---|
| train-1969 | 21 | 21 | DOĞRU | — | Steve'in elinde aldıktan sonra 32−7=25 kalır, başlangıçta 21 vardı. 29 (25+4) işlemi ters yönde yapıyor. |
| train-201 | 10 | 10 | DOĞRU | 14 (zayıf) | 14+14+42=70, 70/7=10. 14, "aynı sayı" ifadesini haftalık okuyan (14+42+42) zorlama bir okuma. 11 makul değil. |
| train-2651 | 91 | 91 | DOĞRU | — | 35/5=7 bileme, 7·13=91. 90 makul değil. |
| train-3515 | 7200 | 7200 | DOĞRU | — | Karşılaştırmalı üstünlüğe göre Hugo küçük, Tom orta kutuları katlar. İki taraf tam 7200 s'de dengelenir, bu LP optimumu. "both" burada "either" anlamında. 0.83, 4320 ve 1800 olurlu değil. |
| train-4834 | 150 | 150 | DOĞRU | 151.5 (zayıf) | 600/6=100 basamak, 100·1.5 ft=150. 101 basamaklı çit direği okuması savunulabilir ama altın okuması baskın. |
| train-5458 | 172 | 172 | DOĞRU | — | 2·20+3=43, 4·43=172. "large cask" ile "a cask" aynı kap kabul edilir. 192 hiçbir doğal okumaya karşılık gelmiyor. |
| train-5502 | 240 | 240 | DOĞRU | — | Yazı kitabı 160, toplam 240. 120 ilişkiyi ters kuruyor. |
| train-5515 | 270 | **105** | **BELİRSİZ** | 105 (güçlü) | "each kid waits 2 minutes … 15 seconds" kişi başına bekleme süresini veriyor: 120−15=105. Altın kuyruk toplamını (360−90) alıyor ama metin buna dayanak vermiyor. Altın büyük olasılıkla yanlış. |
| train-5520 | 2100 | **2400** | **BELİRSİZ** | 2400 (güçlü) | Literal harcama 1500+300+600=2400. Altın eski kartın 300 $'ını düşüyor (yalnız farkı ödüyor), soru ise bunu söylemiyor. |
| train-5599 | 184 | 184 (?) | **BELİRSİZ** | 264 (orta) | Soru bozuk: "walks" iki kez geçiyor, "jogged" tanımsız. Altın ilk "walks"ı "jogs" sayıyor. "jogged = ran" okumasıyla 40+24+200=264 çıkıyor. |
| train-5776 | 7 | 7 | DOĞRU | 10.5 (zayıf) | 8 uygulama (0, 2, …, 14. saat), 24 oz, 2 şişe, 7 $. 16. saatteki 9. uygulama gereksiz. |
| train-6058 | 6 | 6 | DOĞRU | — | Örtük varsayım "misafir başına 1 parça" (28 misafir): 24·2=48 kepçe, 6 kova. 7, "all but 4" ifadesini yok sayıyor. |
| train-6286 | 27201 | 27201 | DOĞRU | 27200 (zayıf) | Soru açıkça "including the queen" diyor. 12500, kraliçenin arıları olarak verilmiş, kraliçe bu sayıya dahil değil. 27200 tuzağı kaçırıyor. |
| train-6998 | 4 | 4 | **BELİRSİZ** | 7 (güçlü) | Kalan 120 sayfa / 30 = 4 saat. "For how many hours will she be reading the book" kitabın toplam okuma süresi (210/30=7) olarak da okunabilir. |

**Özet:** 14 problemin 0'ında altın açıkça YANLIŞ, 4'ünde BELİRSİZ (5515, 5520, 5599, 6998), 10'unda DOĞRU. 5515'te ikinci okuyucunun kendi cevabı altından farklı (105). En güçlü aday bu. 5520'de de cevap farklı (2400), çünkü literal okuma bunu veriyor.

**Makul yanlış pred'ler:** Güçlü olanlar 5515→105, 5520→2400 ve 6998→7. Orta: 5599→264. Zayıf ama savunulabilir olanlar 4834→151.5, 5776→10.5, 6286→27200 ve 201→14. Geri kalan yanlış pred'ler (90, 29, 120, 192, 7@6058, 11, 0.83, 4320, 1800) hesap ya da okuma hatası.

## 2. Birinci okuyucuyla karşılaştırma

Birinci okuyucunun etiketleri şöyle: güçlü {5515, 5599}, orta {5458, 5520}, zayıf {4834, 5776, 6286}, toplam 7.

| ikili tanım (1. okuyucu "evet") | uyum | p_e | Cohen κ |
|---|---|---|---|
| herhangi bir şüphe (7/14) vs 2. okuyucu BELİRSİZ/YANLIŞ (4/14) | 9/14 = 0.643 | 0.500 | **0.29** |
| orta+güçlü (4/14) vs 2. okuyucu (4/14) | 12/14 = 0.857 | 0.592 | **0.65** |
| yalnız güçlü (2/14) vs 2. okuyucu (4/14) | 12/14 = 0.857 | 0.653 | 0.59 |

İlk satır, görevin istediği birincil ikili ölçüt.

**Anlaşmazlıklar (birincil tanım, 5 problem):**

| problem | 1. okuyucu | 2. okuyucu | not |
|---|---|---|---|
| train-5458 | orta şüphe | DOĞRU | 2. okuyucu bir sözdizimsel muğlaklık görmüyor. Model cevabı 192, hiçbir alternatif okumaya (ör. 2·(20+3)=46 → 184) karşılık gelmiyor. |
| train-4834 | zayıf | DOĞRU (151.5 zayıf alternatif) | Aynı çit direği gözlemi var. Fark yalnız eşikte: 2. okuyucu zayıf alternatifi şüphe saymadı. |
| train-5776 | zayıf | DOĞRU (10.5 zayıf alternatif) | Bu da eşik farkı, aynı çit direği gözlemi. |
| train-6286 | zayıf | DOĞRU (27200 zayıf alternatif) | Bu da eşik farkı. Soru kraliçeyi açıkça dahil ediyor. |
| train-6998 | — (okuma hatası) | BELİRSİZ | "will be reading the book" toplam süre (7) olarak da okunabilir. Birinci okuyucu bunu model okuma hatası saymış. |

**Yorum:**
- Birincil κ=0.29 düşük. Bunun büyük kısmı zayıf-şüphe eşiğinden geliyor: 5 anlaşmazlığın 3'ü (4834, 5776, 6286) aynı gözlemin farklı eşikle etiketlenmesi.
- Orta+güçlü düzeyinde iki okuyucu 4 problemin 3'ünde (5515, 5520, 5599) buluşuyor, κ=0.65.
- Güçlü düzeyde 5515 ve 5599 iki okuyucuda da şüpheli, bu yüzden "güçlü altın-şüpheli 2 problem" kararı sağlam.
- Gerçek içerik anlaşmazlığı iki problemde var: 5458 (2. okuyucuya göre altın doğru) ve 6998 (2. okuyucuya göre muğlak).
- Sonuç: `hata-analizi.md` §tavan hesabındaki güçlü-şüpheli dışlama (5515, 5599) iki okuyucuyla destekleniyor. Zayıf şüphe katmanı tek okuyucuya bağlı ve sağlam değil. 6998, temiz alt küme raporunda üçüncü bir okuyucuya ya da GSM8K-Platinum gibi bir dış kaynağa danışılması gereken aday.
