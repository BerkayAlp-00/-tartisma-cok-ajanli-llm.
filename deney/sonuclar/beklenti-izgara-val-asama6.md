# Beklenti Kapısı — kuyruk `izgara-val` aşama 6 → **GEÇTİ**
*2026-10-24 07:45* · metrik `val_accuracy` (max) · beklenti: `izgara-val.beklenti.json` · 6 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h10-h04-R3 | 3 | 0.9721 | 0.97, 0.9731, 0.9733 | 96.1 |
| h10-h06-R3 | 3 | 0.9721 | 0.9731, 0.97, 0.9733 | 129.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | h10-h04-R3: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h10-h06-R3: seed'ler farklı |
| 🟢 OK | min_kosum | 6 başarılı koşum (en az 6) |
| 🟢 OK | aralik | h10-h04-R3: ort 0.9721 ∈ [0.9, 0.9967] (alt: kaba bozulma; üst: oracle@30 0.9967 (kart 'hücre − CoT > +2.34 → İNCELE')) |
| 🟢 OK | aralik | h10-h06-R3: ort 0.9721 ∈ [0.9, 0.9967] (alt: kaba bozulma; üst: oracle@30 0.9967 (kart 'hücre − CoT > +2.34 → İNCELE')) |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 delta_vs_ebeveyn=-0.0033 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 delta_vs_R1=-0.0033 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 delta_vs_R1=-0.0038 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 yeni_tur_onceki_ayni_icerik_orani=0.0022 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 butce_P=1.527e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 butce_P=1.527e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 butce_P=1.526e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 butce_P=1.527e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 butce_P=1.526e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 butce_P=1.527e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 butce_token_sayac=1.225e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 butce_token_sayac=1.29e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 butce_token_sayac=1.345e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 butce_token_sayac=1.196e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 butce_token_sayac=1.316e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 butce_token_sayac=1.258e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s1 egitim_sure_sn=98.2 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s0 egitim_sure_sn=106.3 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s2 egitim_sure_sn=139.1 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s0 egitim_sure_sn=82.3 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h06-R3/s1 egitim_sure_sn=142.7 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h04-R3/s2 egitim_sure_sn=105.7 ∈ [1,2700] |
