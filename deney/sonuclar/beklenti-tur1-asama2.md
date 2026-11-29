# Beklenti Kapısı — kuyruk `tur1` aşama 2 → **GEÇTİ**
*2026-10-20 17:39* · metrik `val_accuracy` (max) · beklenti: `tur1.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h01-onucus | 1 | 1 | 1 | 129.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | aralik | h01-onucus: ort 1 ∈ [0.9, 1.0] (H01 kartı Uygulama notu: ön-uçuş E-kapısı val300[0:40] doğruluğu ∈ [0.90, 1.00]; CoT bu dilimde s0/s1/s2 = 40/38/38) |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 abs_fark_t1_t0=0.05 ∈ [0.0,0.075] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 val_delta_vs_cot_eslesik=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 cagri_per_problem=9 ∈ [9,9] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01-onucus/s0 egitim_sure_sn=129.3 ∈ [1,900] |
