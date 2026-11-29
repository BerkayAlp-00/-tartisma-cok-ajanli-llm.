# Beklenti Kapısı — kuyruk `tur1` aşama 1 → **GEÇTİ**
*2026-10-20 17:37* · metrik `val_accuracy` (max) · beklenti: `tur1.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h01-duman | 1 | 1 | 1 | 62.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | h01-duman: ort 1 ∈ [0.5, 1.0] (metrik tanımı [0,1]; alt 0.50 kaba bozulma dedektörü (CoT smoke20 seed 0 = 20/20; k3-baseline-v2 duman)) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | h01-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-duman/s0 cagri_per_problem=9 ∈ [9,9] |
| 🟢 OK | ikincil_aralik | h01-duman/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-duman/s0 egitim_sure_sn=62.5 ∈ [1,600] |
