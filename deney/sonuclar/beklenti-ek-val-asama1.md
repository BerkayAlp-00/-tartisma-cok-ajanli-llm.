# Beklenti Kapısı — kuyruk `ek-val` aşama 1 → **GEÇTİ**
*2026-10-21 18:07* · metrik `val_accuracy` (max) · beklenti: `ek-val.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h08-duman | 1 | 1 | 1 | 4.0 |
| h07-tot-duman | 1 | 1 | 1 | 12.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
| 🟢 OK | aralik | h07-tot-duman: ort 1 ∈ [0.6, 1.0] (kod yolu denetimi: smoke20'de CoT duman (runs/20261020-155342_baseline-duman_s0) ve H01/H04 dumanları 20/20; PanelGPT Hulbert−CoT −1.2 puan (kart Kaynak) → < 0.6 (≥ 8 yanlış/20) çıkarıcı/şablon arızası şüphesi) |
| 🟢 OK | aralik | h08-duman: ort 1 ∈ [0.8, 1.0] (kaynak kayıt H04 dumanı 20/20 (runs/20261020-200151_h04-duman_s0); kart Judge ezme %0.3–2 ve E-kapısı |H08−H04| ≤ 2/40 → smoke20'de ≥ 5 bozulma (< 0.8) kod/ayrıştırma arızası şüphesi) |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 kirpildi_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 uzman_uyum_orani=1 ∈ [0.05,1.0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 none_orani_karar_h08=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 none_orani_judge=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 kirpildi_orani_judge=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 kirpildi_orani_critic=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 yedek_h04_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 egitim_sure_sn=3.8 ∈ [1,600] |
| 🟢 OK | ikincil_aralik | h07-tot-duman/s0 egitim_sure_sn=12.1 ∈ [1,600] |
