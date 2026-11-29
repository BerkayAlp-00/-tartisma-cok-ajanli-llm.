# Beklenti Kapısı — kuyruk `izgara-val` aşama 2 → **GEÇTİ**
*2026-10-24 07:23* · metrik `val_accuracy` (max) · beklenti: `izgara-val.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h10-h04-R3-duman | 1 | 1 | 1 | 7.6 |
| h10-h06-R3-duman | 1 | 1 | 1 | 7.9 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
| 🟢 OK | aralik | h10-h04-R3-duman: ort 1 ∈ [0.5, 1.0] (kaba bozulma dedektörü (kaynak R2 dumanı; H04/H06 R1 dumanları 20/20)) |
| 🟢 OK | aralik | h10-h06-R3-duman: ort 1 ∈ [0.5, 1.0] (kaba bozulma dedektörü (kaynak R2 dumanı; H04/H06 R1 dumanları 20/20)) |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 kirpildi_orani_yeni=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 critic_kirpildi_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 critic_verdict_none_orani_yeni=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 kopya_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 tek_degisken_orani=1 ∈ [1.0,1.0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 rol_blogu_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 seed_hata_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 girdi_token_32k_asan_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 yeni_tur_onceki_ayni_icerik_orani=0 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 butce_P=1.529e+05 ∈ [0,160000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 butce_token_sayac=9.861e+07 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 butce_token_sayac=9.883e+07 ∈ [0,248000000] |
| 🟢 OK | ikincil_aralik | h10-h04-R3-duman/s0 egitim_sure_sn=7.4 ∈ [1,600] |
| 🟢 OK | ikincil_aralik | h10-h06-R3-duman/s0 egitim_sure_sn=7.8 ∈ [1,600] |
