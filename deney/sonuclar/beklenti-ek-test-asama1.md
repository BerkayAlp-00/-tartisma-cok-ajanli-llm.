# Beklenti Kapısı — kuyruk `ek-test` aşama 1 → **GEÇTİ**
*2026-10-24 02:49* · metrik `cagri_per_problem` (max) · beklenti: `ek-test.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h04-test-duman | 1 | 7 | 7 | 6.1 |
| h07-tot-test-duman | 1 | 1 | 1 | 4.7 |
| h08-test-duman | 1 | 8 | 8 | 2.9 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h07-tot-test-duman: ort 1 ∈ [1, 1] (H07 kart Bütçe: 1 çağrı/problem) |
| 🟢 OK | aralik | h04-test-duman: ort 7 ∈ [7, 7] (H08 kart §2 maliyet: tur-0 3 (kayıt) + Critic 1 + tur-1 3) |
| 🟢 OK | aralik | h08-test-duman: ort 8 ∈ [8, 8] (H08 kart Bütçe: 8 çağrı/problem) |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 kirpildi_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 none_orani_karar_h04=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 none_orani_karar_h08=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 none_orani_judge=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 kirpildi_orani_judge=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 kirpildi_orani_critic=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 kirpildi_orani_critic=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 k5_test_kipi=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 k5_test_kipi=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 k5_test_kipi=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test-duman/s0 egitim_sure_sn=6 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h07-tot-test-duman/s0 egitim_sure_sn=4.6 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h08-test-duman/s0 egitim_sure_sn=2.7 ∈ [1,900] |
