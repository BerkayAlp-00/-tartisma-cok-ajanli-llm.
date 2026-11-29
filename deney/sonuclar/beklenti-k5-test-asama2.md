# Beklenti Kapısı — kuyruk `k5-test` aşama 2 → **GEÇTİ**
*2026-10-20 21:00* · metrik `cagri_per_problem` (max) · beklenti: `k5-test.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| sc-havuz-test | 1 | 10 | 10 | 171.1 |
| h01-test | 1 | 6 | 6 | 81.0 |
| cot-test | 1 | 1 | 1 | 12.8 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | cot-test: ort 1 ∈ [1, 1] (on-kayit-K5 §7 aşama 2: çağrı/problem) |
| 🟢 OK | aralik | sc-havuz-test: ort 10 ∈ [10, 10] (on-kayit-K5 §7 aşama 2: çağrı/problem) |
| 🟢 OK | aralik | h01-test: ort 6 ∈ [6, 6] (on-kayit-K5 §7 aşama 2: çağrı/problem) |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | cot-test/s0 n=40 ∈ [40,40] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 none_orani=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | h01-test/s0 none_orani=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | cot-test/s0 none_orani=0 ∈ [0.0,0.025] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 kirpildi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h01-test/s0 kirpildi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | cot-test/s0 kirpildi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h01-test/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | cot-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | cot-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 egitim_sure_sn=171 ∈ [1,1200] |
| 🟢 OK | ikincil_aralik | h01-test/s0 egitim_sure_sn=80.9 ∈ [1,1200] |
| 🟢 OK | ikincil_aralik | cot-test/s0 egitim_sure_sn=12.6 ∈ [1,1200] |
