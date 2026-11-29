# Beklenti Kapısı — kuyruk `k3-baseline-v2` aşama 2 → **GEÇTİ**
*2026-10-20 15:55* · metrik `val_accuracy` (max) · beklenti: `k3-baseline-v2.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline-onucus | 2 | 0.9833 | 0.9833, 0.9833 | 16.4 |
| sc-havuz-onucus | 1 | 1 | 1 | 74.8 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | aralik | baseline-onucus: ort 0.9833 ∈ [0.8, 1.0] (düzeltme: runs/teshis-sicaklik (train T=0.7 p≈0.943) ± 2SE; aşama 3 alt = lit 0.849, üst = Vendrow etiket tavanı) |
| 🟢 OK | aralik | sc-havuz-onucus: ort 1 ∈ [0.8, 1.0] (düzeltme: runs/teshis-sicaklik (train T=0.7 p≈0.943) ± 2SE; aşama 3 alt = lit 0.849, üst = Vendrow etiket tavanı) |
| 🟢 OK | sure_orani | sc-havuz-onucus/baseline-onucus süre oranı 4.56 ≤ 8.0 |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 egitim_sure_sn=14.5 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 egitim_sure_sn=74.7 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 egitim_sure_sn=18.1 ∈ [1,900] |
