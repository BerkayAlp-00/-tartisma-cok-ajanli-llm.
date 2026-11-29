# Beklenti Kapısı — kuyruk `tur2` aşama 1 → **GEÇTİ**
*2026-10-20 20:02* · metrik `val_accuracy` (max) · beklenti: `tur2.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h06-duman | 1 | 1 | 1 | 14.5 |
| h04-duman | 1 | 1 | 1 | 15.0 |
| h05-duman | 1 | 1 | 1 | 5.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h05-duman: ort 1 ∈ [0.5, 1.0] (metrik tanımı [0,1]; alt 0.50 kaba bozulma dedektörü (H01 duman smoke20 S=0 = 20/20, CoT = 20/20)) |
| 🟢 OK | aralik | h06-duman: ort 1 ∈ [0.5, 1.0] (metrik tanımı [0,1]; alt 0.50 kaba bozulma dedektörü (H01 duman smoke20 S=0 = 20/20)) |
| 🟢 OK | aralik | h04-duman: ort 1 ∈ [0.5, 1.0] (metrik tanımı [0,1]; alt 0.50 kaba bozulma dedektörü (H01 duman smoke20 S=0 = 20/20)) |
| 🟢 OK | ikincil_aralik | h06-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 judge_none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 judge_kirpildi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 critic_verdict_none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 critic_kirpildi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 paragraf_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 paragraf_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h06-duman/s0 egitim_sure_sn=14.3 ∈ [1,600] |
| 🟢 OK | ikincil_aralik | h04-duman/s0 egitim_sure_sn=14.8 ∈ [1,600] |
| 🟢 OK | ikincil_aralik | h05-duman/s0 egitim_sure_sn=4.9 ∈ [1,600] |
