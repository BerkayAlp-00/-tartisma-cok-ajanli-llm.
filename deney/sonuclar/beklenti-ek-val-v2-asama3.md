# Beklenti Kapısı — kuyruk `ek-val-v2` aşama 3 → **GEÇTİ (uyarılı)**
*2026-10-24 02:35* · metrik `val_accuracy` (max) · beklenti: `ek-val-v2.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h08 | 3 | 0.9733 | 0.97, 0.9733, 0.9767 | 100.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟡 UYARI | min_kosum | 3 başarılı koşum (en az 6) |
| 🟢 OK | farkli_seedler_farkli | h08: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | ikincil_aralik | h08/s2 val_delta_vs_cot_eslesik=-0.0033 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h08/s1 val_delta_vs_cot_eslesik=0.0066 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h08/s0 val_delta_vs_cot_eslesik=-0.0033 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h08/s2 delta_vs_h01=0 ∈ [-1.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s1 delta_vs_h01=0 ∈ [-1.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s0 delta_vs_h01=0.0034 ∈ [-1.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s2 delta_vs_h04=-0.0033 ∈ [-1.0,0.015] |
| 🟢 OK | ikincil_aralik | h08/s1 delta_vs_h04=0 ∈ [-1.0,0.015] |
| 🟢 OK | ikincil_aralik | h08/s0 delta_vs_h04=0 ∈ [-1.0,0.015] |
| 🟢 OK | ikincil_aralik | h08/s2 n=300 ∈ [300,300] |
| 🟢 OK | ikincil_aralik | h08/s1 n=300 ∈ [300,300] |
| 🟢 OK | ikincil_aralik | h08/s0 n=300 ∈ [300,300] |
| 🟢 OK | ikincil_aralik | h08/s2 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08/s1 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 none_orani_karar_h08=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08/s1 none_orani_karar_h08=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08/s0 none_orani_karar_h08=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08/s2 none_orani_judge=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h08/s1 none_orani_judge=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h08/s0 none_orani_judge=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h08/s2 kirpildi_orani_judge=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s1 kirpildi_orani_judge=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s0 kirpildi_orani_judge=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s2 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s1 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08/s2 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08/s1 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08/s0 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08/s2 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08/s1 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08/s2 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 yedek_h04_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 yedek_h04_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 yedek_h04_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08/s2 egitim_sure_sn=123.7 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h08/s1 egitim_sure_sn=89.6 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h08/s0 egitim_sure_sn=84.3 ∈ [1,3600] |
