# Beklenti Kapısı — kuyruk `ek-test` aşama 2 → **GEÇTİ**
*2026-10-24 02:49* · metrik `cagri_per_problem` (max) · beklenti: `ek-test.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h07-tot-test | 1 | 1 | 1 | 21.6 |
| h04-test | 1 | 7 | 7 | 13.0 |
| h08-test | 1 | 8 | 8 | 4.0 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h07-tot-test: ort 1 ∈ [1, 1] (H07 kart Bütçe) |
| 🟢 OK | aralik | h04-test: ort 7 ∈ [7, 7] (H08 kart §2 maliyet) |
| 🟢 OK | aralik | h08-test: ort 8 ∈ [8, 8] (H08 kart Bütçe) |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 kirpildi_orani_tot=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h04-test/s0 none_orani_karar_h04=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-test/s0 none_orani_karar_h08=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-test/s0 none_orani_judge=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-test/s0 kirpildi_orani_judge=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h04-test/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04-test/s0 kirpildi_orani_critic=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h08-test/s0 kirpildi_orani_critic=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h04-test/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 egitim_sure_sn=21.5 ∈ [1,1500] |
| 🟢 OK | ikincil_aralik | h04-test/s0 egitim_sure_sn=12.8 ∈ [1,1500] |
| 🟢 OK | ikincil_aralik | h08-test/s0 egitim_sure_sn=3.8 ∈ [1,1500] |
