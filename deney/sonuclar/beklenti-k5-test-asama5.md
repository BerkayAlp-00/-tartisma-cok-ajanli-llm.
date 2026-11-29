# Beklenti Kapısı — kuyruk `k5-test` aşama 5 → **GEÇTİ**
*2026-10-21 03:41* · metrik `cagri_per_problem` (max) · beklenti: `k5-test.beklenti.json` · 6 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h01-test | 3 | 6 | 6, 6, 6 | 2796.0 |
| sc-havuz-test | 3 | 10 | 10, 10, 10 | 4756.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 6 başarılı koşum (en az 6) |
| 🟢 OK | aralik | sc-havuz-test: ort 10 ∈ [10, 10] (on-kayit-K5 §1.1: havuz 10 çağrı/problem) |
| 🟢 OK | aralik | h01-test: ort 6 ∈ [6, 6] (on-kayit-K5 §1.2: H01 R=1 6 çağrı/problem) |
| 🟢 OK | ikincil_aralik | h01-test/s2 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h01-test/s1 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n=1279 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 n=1279 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h01-test/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-test/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-test/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-test/s2 kirpildi_orani=0.0015 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 kirpildi_orani=0.0031 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-test/s1 kirpildi_orani=0.0016 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 kirpildi_orani=0.003 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-test/s0 kirpildi_orani=0.0012 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 kirpildi_orani=0.0041 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-test/s2 kirpildi_orani_t1=0.0003 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01-test/s1 kirpildi_orani_t1=0.0003 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01-test/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01-test/s2 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s1 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s2 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s1 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h01-test/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s2 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s1 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s2 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s1 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test/s2 egitim_sure_sn=2867 ∈ [1,9000] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s10 egitim_sure_sn=4906 ∈ [1,9000] |
| 🟢 OK | ikincil_aralik | h01-test/s1 egitim_sure_sn=2803 ∈ [1,9000] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s11 egitim_sure_sn=4714 ∈ [1,9000] |
| 🟢 OK | ikincil_aralik | h01-test/s0 egitim_sure_sn=2717 ∈ [1,9000] |
| 🟢 OK | ikincil_aralik | sc-havuz-test/s9 egitim_sure_sn=4648 ∈ [1,9000] |
