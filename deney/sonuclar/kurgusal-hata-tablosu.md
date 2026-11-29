# Kurgusal hata tablosu — EK kollar (GERÇEK (test1319, bir kez))

*on-kayit-ek §6; metrikler.py H1 v2.1 DONMUŞ + h1b_aritmetik; tanım eklenmedi. Oranlar yüzde, 3 seed havuzlu; Wilson %95 GA.*

| kol | içerik / baglam | H-1 (pay/payda) | Wilson | H-1b | Wilson |
|---|---|---|---|---|---|
| CoT | tek yanıt / None | 1.64 (65/3957) | — | 1.79 (71/3957) | — |
| H01 t0 | Solver t0 | 0.0164, 0.0162, 0.0167 (seed) | — | 0.0187, 0.0182, 0.0177 | — |
| H01 t1 | Solver t1 | 0.0008, 0.0008, 0.0003 (seed) | — | 0.0088, 0.0083, 0.0073 | — |
| ToT | tek yanıt (uzmanlar dahil) / None | 4.14 (164/3957) | [0.0357, 0.0481] | 1.97 (78/3957) | [0.0158, 0.0245] |
| H08 | Judge / üç tur-1 çözümü | 0.10 (4/3957) | [0.0004, 0.0026] | 0.33 (13/3957) | [0.0019, 0.0056] |
| H04-test t0 | Solver t0 (debate baglam kuralı) | 0.0164, 0.0162, 0.0167 (seed) | — | 0.0187, 0.0182, 0.0177 | — |
| H04-test t1 | Solver t1 (debate baglam kuralı) | 0.0, 0.0, 0.0 (seed) | — | 0.0094, 0.0101, 0.0088 | — |

Oracle gap (puan): H04-test +1.29, +1.74, +1.14; H08 +1.29, +1.90, +1.36; ToT —.

*t ≥ 1 ve Judge'da H-1 düşüşü kısmen TANIMDAN gelir (önceki turun/akranların sayıları baglam'da dayanaklı); karşılaştırılabilir taban yalnız baglam=None satırlarıdır (CoT, SC örneği, ToT, Solver t0). ToT content'i birden çok 'uzmanın' adımlarını içerir; ayrılan uzmanların ifadeleri de sayılır (on-kayit-ek §6 yorum kuralları).*
