# Beklenti Kapısı — kuyruk `k5-test` aşama 1 → **GEÇTİ**
*2026-10-20 20:56* · metrik `cagri_per_problem` (max) · beklenti: `k5-test.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| sc-havuz-test-duman | 1 | 10 | 10 | 66.4 |
| h01-test-duman | 1 | 6 | 6 | 17.9 |
| cot-test-duman | 1 | 1 | 1 | 4.9 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | cot-test-duman: ort 1 ∈ [1, 1] (on-kayit-K5 §1/§7: CoT 1 çağrı/problem) |
| 🟢 OK | aralik | sc-havuz-test-duman: ort 10 ∈ [10, 10] (on-kayit-K5 §1.1/§7: havuz 10 çağrı/problem) |
| 🟢 OK | aralik | h01-test-duman: ort 6 ∈ [6, 6] (on-kayit-K5 §1.2/§7: H01 R=1 6 çağrı/problem) |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 kirpildi_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 kirpildi_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 kirpildi_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 kirpildi_orani_t1=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 k5_test_kipi=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 k5_test_kipi=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 k5_test_kipi=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 k5_test_kilitli_var=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 k5_test_kilitli_var=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 k5_test_kilitli_var=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-test-duman/s9 egitim_sure_sn=66.3 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h01-test-duman/s0 egitim_sure_sn=17.8 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | cot-test-duman/s0 egitim_sure_sn=4.8 ∈ [1,900] |
