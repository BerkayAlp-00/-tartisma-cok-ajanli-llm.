# Sıcaklık Kararı — ÖN-KAYIT (şef, 2026-10-20 15:43, teşhis sonucu görülmeden)
Gerekçe: literatür çıpası (notlar/literatur-cipa.md §T=0.7 riski) — model kartı T<0.1 önerir; Hu 2026'da T=0.7 3'lü oy greedy'nin 16 puan altında. Rakibin zayıflatılmış hâline karşı kazanmak saman adamdır (ilke 1, 4).
Teşhis: scripts/teshis_sicaklik.py — YALNIZ train_rest, 200 problem (tohum 20261020); T∈{0,0.3,0.7}; val/test'e bakılmadı.
Karar kuralı (mekanik):
1. **Rakip (CoT) her zaman en güçlü hâliyle:** acc(T=0) − acc(T=0.7) ≥ 3 puan ise birincil baseline = **CoT greedy (T=0)**; aksi hâlde tek protokol T=0.7 korunur.
2. **Çok-örnekli kollar (SC, debate):** çeşitlilik ister. Tek örnekleme sıcaklığı T_s seçilir: T=0.3, eğer acc(0.3) ≥ acc(0) − 2 puan VE uyuşmazlık(0.3) ≥ 0.05 ise; değilse T=0.7. SC ve debate AYNI T_s'yi kullanır (eşit bütçe karşılaştırması aynı örnekleyicide).
3. CoT@T_s (tek örnek) ikincil kol olarak raporlanır (= SC-1); asıl rakip satırı kural 1'den gelir.
4. Bu karar K3 kuyruğundan önce verilir; sonra değişmez (değişirse yeni ön-kayıt + makalede beyan).

## SONUÇ (teşhis bitti, runs/teshis-sicaklik/ozet.json)
| kol | acc (n=200 train_rest) | kırpılma |
|---|---|---|
| T=0 | 0.945 | 2 |
| T=0.3 s0/s1 | 0.945 / 0.945 (uyuşmazlık 0.035, oracle@2 0.955) | 0/2 |
| T=0.7 s0/s1 | 0.935 / 0.950 (uyuşmazlık 0.055, oracle@2 0.960) | 1/1 |
- Kural 1: 0.945 − 0.935 = 1.0 < 3 puan → **tek protokol T=0.7** (ayrı greedy rakip kolu yok; makalede bu teşhis ve gerekçe beyan edilir).
- Kural 2: T=0.3 uyuşmazlığı 0.035 < 0.05 → **T_s = 0.7**. Tüm kollar T=0.7, top_p 0.95.
- Not: K1 sondasının ~0.72'si sondadaki kaba regex cevap çıkarıcısından kaynaklanıyor (resmî degerlendir.py ile 0.94). Tavan riski: CoT ~0.94 → debate için olası kazanç payı dar (oracle@2 ≈ 0.96).
