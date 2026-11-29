# Beklenti Kapısı — kuyruk `izgara-val` aşama 3 → **GEÇTİ**
*2026-10-24 07:24* · metrik `val_accuracy` (max) · beklenti: `izgara-val.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h10-h06-R2-onucus | 1 | 0.975 | 0.975 | 11.4 |
| h10-h01-R3-onucus | 1 | 0.975 | 0.975 | 11.3 |
| h10-h04-R2-onucus | 1 | 0.975 | 0.975 | 14.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h10-h01-R3-onucus: ort 0.975 ∈ [0.9, 1.0] (H01/H04 kartı ön-uçuş E-kapısı val300[0:40] ∈ [0.90, 1.00] (tur2 ile aynı dilim); kaynaklar bu dilimde H01 t1/t2 39/40, H04 t1 39/40, H06 t1 39/40) |
| 🟢 OK | aralik | h10-h04-R2-onucus: ort 0.975 ∈ [0.9, 1.0] (H01/H04 kartı ön-uçuş E-kapısı val300[0:40] ∈ [0.90, 1.00] (tur2 ile aynı dilim); kaynaklar bu dilimde H01 t1/t2 39/40, H04 t1 39/40, H06 t1 39/40) |
| 🟢 OK | aralik | h10-h06-R2-onucus: ort 0.975 ∈ [0.9, 1.0] (H01/H04 kartı ön-uçuş E-kapısı val300[0:40] ∈ [0.90, 1.00] (tur2 ile aynı dilim); kaynaklar bu dilimde H01 t1/t2 39/40, H04 t1 39/40, H06 t1 39/40) |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 delta_vs_ebeveyn=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 delta_vs_ebeveyn=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 delta_vs_ebeveyn=0 ∈ [-0.075,0.075] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 yeni_tur_onceki_ayni_icerik_orani=0.0083 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 butce_token_sayac=9.959e+07 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 butce_token_sayac=9.901e+07 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 butce_token_sayac=9.926e+07 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2-onucus/s0 egitim_sure_sn=11.2 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h10-h01-R3-onucus/s0 egitim_sure_sn=11.2 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | h10-h04-R2-onucus/s0 egitim_sure_sn=14.1 ∈ [1,900] |
