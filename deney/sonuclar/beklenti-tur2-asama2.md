# Beklenti Kapısı — kuyruk `tur2` aşama 2 → **GEÇTİ**
*2026-10-20 20:03* · metrik `val_accuracy` (max) · beklenti: `tur2.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h06-onucus | 1 | 0.975 | 0.975 | 57.0 |
| h04-onucus | 1 | 0.975 | 0.975 | 29.8 |
| h05-onucus | 1 | 0.975 | 0.975 | 10.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h05-onucus: ort 0.975 ∈ [0.9, 1.0] (H01/H04 kartı ön-uçuş E-kapısı val300[0:40] ∈ [0.90, 1.00] (aynı dilim, aynı ebeveyn); H01 s0 bu dilimde 39/40, CoT s0/s1/s2 40/38/38) |
| 🟢 OK | aralik | h06-onucus: ort 0.975 ∈ [0.9, 1.0] (H01/H04 kartı ön-uçuş E-kapısı val300[0:40] ∈ [0.90, 1.00]; H01 s0 bu dilimde 39/40) |
| 🟢 OK | aralik | h04-onucus: ort 0.975 ∈ [0.9, 1.0] (H04 kartı Uygulama notu: ön-uçuş E-kapısı val300[0:40] doğruluğu ∈ [0.90, 1.00]) |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 delta_vs_h01=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 delta_vs_h01=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 delta_vs_h01=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 h04_critic_yanlis_alarm=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 ezme_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 havuz_disi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 h06_uyum_orani_t1=0.975 ∈ [0.7,1.0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 judge_none_orani=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 judge_kirpildi_orani=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 critic_verdict_none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 critic_kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 paragraf_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 paragraf_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h06-onucus/s0 egitim_sure_sn=56.8 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h04-onucus/s0 egitim_sure_sn=29.6 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h05-onucus/s0 egitim_sure_sn=10.3 ∈ [1,900] |
