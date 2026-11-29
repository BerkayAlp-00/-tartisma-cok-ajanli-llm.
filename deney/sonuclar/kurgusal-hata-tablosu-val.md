# Kurgusal hata tablosu — EK kollar (VAL ek tahlili (keşifsel; Holm uygulanır ama karar vermez))

*on-kayit-ek §6; metrikler.py H1 v2.1 DONMUŞ + h1b_aritmetik; tanım eklenmedi. Oranlar yüzde, 3 seed havuzlu; Wilson %95 GA.*

| kol | içerik / baglam | H-1 (pay/payda) | Wilson | H-1b | Wilson |
|---|---|---|---|---|---|
| CoT | tek yanıt / None | 1.56 (14/900) | — | 0.89 (8/900) | — |
| H01 t0 | Solver t0 | 0.0122, 0.0167, 0.0133 (seed) | — | 0.01, 0.01, 0.0133 | — |
| H01 t1 | Solver t1 | 0.0011, 0.0, 0.0011 (seed) | — | 0.01, 0.0044, 0.0111 | — |
| ToT | tek yanıt (uzmanlar dahil) / None | 4.44 (40/900) | [0.0328, 0.06] | 1.56 (14/900) | [0.0093, 0.0259] |
| H08 | Judge / üç tur-1 çözümü | 0.22 (2/900) | [0.0006, 0.0081] | 0.44 (4/900) | [0.0017, 0.0114] |
| H04-test t0 | Solver t0 (debate baglam kuralı) | 0.0122, 0.0167, 0.0133 (seed) | — | 0.01, 0.01, 0.0133 | — |
| H04-test t1 | Solver t1 (debate baglam kuralı) | 0.0011, 0.0, 0.0022 (seed) | — | 0.0133, 0.0133, 0.0178 | — |

Oracle gap (puan): H04-test +0.67, +1.67, +1.33; H08 +0.67, +1.67, +1.67; ToT —.

*t ≥ 1 ve Judge'da H-1 düşüşü kısmen TANIMDAN gelir (önceki turun/akranların sayıları baglam'da dayanaklı); karşılaştırılabilir taban yalnız baglam=None satırlarıdır (CoT, SC örneği, ToT, Solver t0). ToT content'i birden çok 'uzmanın' adımlarını içerir; ayrılan uzmanların ifadeleri de sayılır (on-kayit-ek §6 yorum kuralları).*
