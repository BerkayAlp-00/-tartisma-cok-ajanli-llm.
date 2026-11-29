# Beklenti Kapısı — kuyruk `izgara-val` aşama 5 → **GEÇTİ**
*2026-10-24 07:33* · metrik `val_accuracy` (max) · beklenti: `izgara-val.beklenti.json` · 9 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h10-h01-R3 | 3 | 0.9721 | 0.9731, 0.9733, 0.97 | 55.0 |
| h10-h06-R2 | 3 | 0.9721 | 0.9731, 0.9733, 0.97 | 60.1 |
| h10-h04-R2 | 3 | 0.9732 | 0.9731, 0.9733, 0.9733 | 71.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | h10-h01-R3: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h10-h06-R2: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h10-h04-R2: seed'ler farklı |
| 🟢 OK | min_kosum | 9 başarılı koşum (en az 9) |
| 🟢 OK | aralik | h10-h01-R3: ort 0.9721 ∈ [0.9, 0.9967] (alt: kaba bozulma (tur2 ile aynı); üst: CoT val ort. 0.9733 + 2.34 = oracle@30 0.9967 = kart 'hücre − CoT > +2.34 → İNCELE' (3-seed ortalaması; S0 = offset-40 parçası)) |
| 🟢 OK | aralik | h10-h04-R2: ort 0.9732 ∈ [0.9, 0.9967] (alt: kaba bozulma (tur2 ile aynı); üst: CoT val ort. 0.9733 + 2.34 = oracle@30 0.9967 = kart 'hücre − CoT > +2.34 → İNCELE' (3-seed ortalaması; S0 = offset-40 parçası)) |
| 🟢 OK | aralik | h10-h06-R2: ort 0.9721 ∈ [0.9, 0.9967] (alt: kaba bozulma (tur2 ile aynı); üst: CoT val ort. 0.9733 + 2.34 = oracle@30 0.9967 = kart 'hücre − CoT > +2.34 → İNCELE' (3-seed ortalaması; S0 = offset-40 parçası)) |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 delta_vs_ebeveyn=-0.0038 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 delta_vs_ebeveyn=-0.0034 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 delta_vs_ebeveyn=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 delta_vs_R1=-0.0038 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 delta_vs_R1=0 ∈ [-0.05,0.0199] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 yeni_tur_onceki_ayni_icerik_orani=0.0013 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 yeni_tur_onceki_ayni_icerik_orani=0.0022 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 yeni_tur_onceki_ayni_icerik_orani=0.0033 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 yeni_tur_onceki_ayni_icerik_orani=0.0011 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 butce_P=1.528e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 butce_P=1.528e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 butce_P=1.528e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 butce_P=1.527e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 butce_P=1.528e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 butce_P=1.528e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 butce_token_sayac=1.007e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 butce_token_sayac=1.136e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 butce_token_sayac=1.063e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 butce_token_sayac=1.024e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 butce_token_sayac=1.155e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 butce_token_sayac=1.044e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 butce_token_sayac=1.175e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 butce_token_sayac=1.111e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 butce_token_sayac=1.086e+08 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s0 egitim_sure_sn=46.2 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s0 egitim_sure_sn=57.2 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s0 egitim_sure_sn=67.9 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s1 egitim_sure_sn=67.4 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s1 egitim_sure_sn=63.4 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h01-R3/s2 egitim_sure_sn=50.3 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h06-R2/s2 egitim_sure_sn=58.9 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s2 egitim_sure_sn=72.9 ∈ [1,2700] |
| 🟢 OK | ikincil_aralik | h10-h04-R2/s1 egitim_sure_sn=72 ∈ [1,2700] |
