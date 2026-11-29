# Beklenti Kapısı — kuyruk `k3-baseline-v2` aşama 1 → **GEÇTİ**
*2026-10-20 15:53* · metrik `val_accuracy` (max) · beklenti: `k3-baseline-v2.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline-duman | 1 | 1 | 1 | 5.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | baseline-duman: ort 1 ∈ [0.5, 1.0] (metrik tanımı [0,1]; alt 0.50 = K1 sondası 0.72'nin n=20'de ~2.2 SE altı (kaba bozulma dedektörü)) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | baseline-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | baseline-duman/s0 kirpildi_orani=0 ∈ [0.0,0.02] |
