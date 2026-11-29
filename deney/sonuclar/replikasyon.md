# Replikasyon Kapısı — SARI
*2026-10-20 16:24* · metrik `val_accuracy` (yüksek iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.849 – 0.924 |
| Kaynak | vLLM Recipes lm-eval 5-shot 84.91/85.60 (test1319); Fu ve ark. 2026 Tablo 5 92.42; destek Hu 2026 greedy 90.7 |
| Tolerans (mutlak) | ±0.036 → kabul aralığı [0.813, 0.96] |
| Bizim baseline (baseline) | **0.9733 ± 0.00665** (n=3 seed: 0, 1, 2) |
| Seed değerleri | 0.98, 0.9667, 0.9733 |

**Karar:** SARI — Baseline literatür aralığının dışında ama 2×tolerans içinde. Protokol farkı (split, epoch, önişleme) belgelenmeli; kullanıcı onayıyla devam edilebilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).

## Şef kararı (2026-10-20 16:26, otonomi yetkisi) — SARI → devam, protokol farkları belgeli
| fark | literatür | biz | beklenen yön |
|---|---|---|---|
| prompt | vLLM: lm-eval 5-shot, CoT'suz, strict/flexible match; Fu 2026: NeMo-Skills (shot/T belirsiz) | 0-shot CoT (Kojima tetik + Du \boxed{} talimatı), resmî degerlendir.py | CoT, 8B instruct modellerde GSM8K'da tipik olarak + (Kojima 2022) |
| split | test1319 | val300 ⊂ GSM8K **train** | train kirliliği (eğitim verisinde görülme olasılığı) → val'de yukarı sapma; val[0:60] ayrıca kolay |
| örnekleme | greedy / belirsiz | T=0.7 (train teşhisinde greedy ile fark 1 puan) | ≈0 |
**Ön-kayıtlı koşul (K5):** CoT test1319 (3 seed) ortalaması [0.813, 0.960] kabul aralığında olmalı (aynı lit/tolerans; test n=1319 için tol 0.017 → [0.832, 0.941] ikincil, raporlanır). Değilse makalede "replikasyon SARI kaldı" beyanı + C-çıkışı değerlendirmesi.
**Ek teşhis (K3.5'e devredildi):** val300'de ezber/kirlilik sondası (soru yarısından devam testi) ve val–train_rest doğruluk farkı.
**Tavan uyarısı:** CoT val ≈ 0.973 → oracle tavanına ≤ ~2.5 puan; K5-A eşiği (Δ ≥ +2 hem CoT'a hem SC'ye karşı) yapısal olarak zor. Bu, hipotez tasarımına girdi (zor alt küme, seçici debate, maliyet ekseni).

## K5 test1319 CoT replikasyon kapısı (on-kayit-K5 §4.2; `scripts/k5_replikasyon_kapisi.py`) — 2026-10-20 21:23
| | değer |
|---|---|
| CoT test1319 3-seed ortalaması | **0.9447** |
| Bant | **YEŞİL** — koşul sağlandı; diğer kollar devam |
| İkincil bant [0.832, 0.941] | dışında (karar vermez) |
| None maks / kırpılma maks (seed başına) | 0.0000 / 0.0045 |
| Parçalar | {"0": ["20261020-205620_cot-test_s0", "20261020-210045_cot-test_s0"], "1": ["20261020-210808_cot-test_s1"], "2": ["20261020-211550_cot-test_s2"]} |
*Yalnız ortalama ve bant yazılır (§6.2 tek istisna); seed değerleri ve diğer kollar analiz anına kadar açılmaz.*
