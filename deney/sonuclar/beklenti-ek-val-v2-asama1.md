# Beklenti Kapısı — kuyruk `ek-val-v2` aşama 1 → **GEÇTİ (uyarılı)**
*2026-10-24 02:30* · metrik `val_accuracy` (max) · beklenti: `ek-val-v2.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h08-duman | 1 | 1 | 1 | 4.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟡 UYARI | min_kosum | 1 başarılı koşum (en az 2) |
| 🟢 OK | aralik | h08-duman: ort 1 ∈ [0.8, 1.0] (kaynak kayıt H04 dumanı 20/20 (runs/20261020-200151_h04-duman_s0); kart Judge ezme %0.3–2 ve E-kapısı |H08−H04| ≤ 2/40 → smoke20'de ≥ 5 bozulma (< 0.8) kod/ayrıştırma arızası şüphesi) |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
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
| 🟢 OK | ikincil_aralik | h08-duman/s0 egitim_sure_sn=4.2 ∈ [1,600] |
