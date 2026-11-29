# Beklenti Kapısı — kuyruk `ek-val` aşama 2 → **GEÇTİ**
*2026-10-21 18:07* · metrik `val_accuracy` (max) · beklenti: `ek-val.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h07-tot-onucus | 1 | 0.925 | 0.925 | 14.2 |
| h08-onucus | 1 | 0.975 | 0.975 | 6.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
| 🟢 OK | aralik | h07-tot-onucus: ort 0.925 ∈ [0.8, 1.0] (H07 kart Beklenti kapısı (val ön-uçuş, E): val300[0:40] doğruluğu ∈ [0.80, 1.00]) |
| 🟢 OK | aralik | h08-onucus: ort 0.975 ∈ [0.9, 1.0] (H08 kart Beklenti kapısı (val ön-uçuş, E): val300[0:40] doğruluğu ∈ [0.90, 1.00]) |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 delta_vs_h04=0 ∈ [-0.05,0.05] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 ezme_n=0 ∈ [0,3] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 val_delta_vs_cot_eslesik=-0.075 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 val_delta_vs_cot_eslesik=-0.025 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 kirpildi_orani_tot=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 uzman_uyum_orani=0.975 ∈ [0.05,1.0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 none_orani_karar_h08=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 none_orani_judge=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 kirpildi_orani_judge=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 kirpildi_orani_critic=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 yedek_h04_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-onucus/s0 egitim_sure_sn=14.1 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h08-onucus/s0 egitim_sure_sn=6.3 ∈ [1,900] |
