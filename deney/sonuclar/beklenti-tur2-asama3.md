# Beklenti Kapısı — kuyruk `tur2` aşama 3 → **GEÇTİ**
*2026-10-20 20:46* · metrik `val_accuracy` (max) · beklenti: `tur2.beklenti.json` · 9 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h04 | 3 | 0.9744 | 0.9733, 0.9733, 0.9767 | 425.4 |
| h06 | 3 | 0.9722 | 0.9733, 0.97, 0.9733 | 319.1 |
| h05 | 3 | 0.9711 | 0.97, 0.9667, 0.9767 | 106.9 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | h04: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h06: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h05: seed'ler farklı |
| 🟢 OK | min_kosum | 9 başarılı koşum (en az 9) |
| 🟢 OK | aralik | h05: ort 0.9711 ∈ [0.9, 0.9967] (alt: kaba bozulma (H01 ile aynı; çıpa §4(c) hakem −1 ile −10 puan); üst: CoT ort. 0.9733 + 2.34 = oracle@30 0.9967 = H05 kartı 'H05 − CoT > +2.34 → İNCELE') |
| 🟢 OK | aralik | h06: ort 0.9722 ∈ [0.9, 0.9967] (alt: kaba bozulma (H01 ile aynı); üst: oracle@30 0.9967 = H06 kartı 'H06 − CoT > +2.34 → İNCELE') |
| 🟢 OK | aralik | h04: ort 0.9744 ∈ [0.9, 0.9967] (alt: kaba bozulma (H01 ile aynı; Zhang 2025 Tablo 6 rol-MAD Llama-8B'de −32.5'e kadar); üst: oracle@30 0.9967 = H04 kartı 'H04 − CoT > +2.34 → İNCELE') |
| 🟢 OK | ikincil_aralik | h05/s0 h05_delta_vs_h01=-0.0033 ∈ [-0.1,0.0099] |
| 🟢 OK | ikincil_aralik | h05/s2 h05_delta_vs_h01=-0.0033 ∈ [-0.1,0.0099] |
| 🟢 OK | ikincil_aralik | h05/s1 h05_delta_vs_h01=0.0034 ∈ [-0.1,0.0099] |
| 🟢 OK | ikincil_aralik | h06/s0 h06_delta_vs_h01=0 ∈ [-0.05,0.015] |
| 🟢 OK | ikincil_aralik | h06/s2 h06_delta_vs_h01=0 ∈ [-0.05,0.015] |
| 🟢 OK | ikincil_aralik | h06/s1 h06_delta_vs_h01=0 ∈ [-0.05,0.015] |
| 🟢 OK | ikincil_aralik | h04/s2 h04_delta_vs_h01=0.0033 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h04/s1 h04_delta_vs_h01=0 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h04/s0 h04_delta_vs_h01=0.0034 ∈ [-0.05,0.0099] |
| 🟢 OK | ikincil_aralik | h04/s2 h04_critic_yanlis_alarm=0.0092 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h04/s1 h04_critic_yanlis_alarm=0.0069 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h04/s0 h04_critic_yanlis_alarm=0.008 ∈ [0.0,0.1] |
| 🟢 OK | ikincil_aralik | h05/s0 ezme_orani=0.0067 ∈ [0.0,0.06] |
| 🟢 OK | ikincil_aralik | h05/s2 ezme_orani=0.0033 ∈ [0.0,0.06] |
| 🟢 OK | ikincil_aralik | h05/s1 ezme_orani=0.0033 ∈ [0.0,0.06] |
| 🟢 OK | ikincil_aralik | h05/s0 havuz_disi_orani=0.0033 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05/s2 havuz_disi_orani=0.0033 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05/s1 havuz_disi_orani=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05/s0 havuz_disi_dogru_n=0 ∈ [0,2] |
| 🟢 OK | ikincil_aralik | h05/s2 havuz_disi_dogru_n=0 ∈ [0,2] |
| 🟢 OK | ikincil_aralik | h05/s1 havuz_disi_dogru_n=0 ∈ [0,2] |
| 🟢 OK | ikincil_aralik | h06/s0 h06_uyum_orani_t1=0.9767 ∈ [0.7,1.0] |
| 🟢 OK | ikincil_aralik | h06/s2 h06_uyum_orani_t1=0.9933 ∈ [0.7,1.0] |
| 🟢 OK | ikincil_aralik | h06/s1 h06_uyum_orani_t1=0.9911 ∈ [0.7,1.0] |
| 🟢 OK | ikincil_aralik | h04/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s2 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s1 kart_cagri_sapma=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h06/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h05/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h06/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h06/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h05/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h05/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04/s2 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h06/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04/s1 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h06/s2 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h06/s1 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h05/s0 judge_none_orani=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05/s2 judge_none_orani=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05/s1 judge_none_orani=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h05/s0 judge_kirpildi_orani=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h05/s2 judge_kirpildi_orani=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h05/s1 judge_kirpildi_orani=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h05/s0 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s2 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s1 judge_girdi_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s0 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s2 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h05/s1 judge_eksik_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 critic_verdict_none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04/s1 critic_verdict_none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04/s0 critic_verdict_none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04/s2 critic_kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04/s1 critic_kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04/s0 critic_kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04/s2 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 maske_kacak_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 tur0_bayt_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 paragraf_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 paragraf_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 paragraf_hatali_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s0 paragraf_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s2 paragraf_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h06/s1 paragraf_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s1 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s0 critic_blok_cikarilinca_h01_esit_degil_n=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04/s2 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h06/s0 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h04/s1 tur1_h01_ayni_icerik_orani=0.0022 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h06/s2 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h04/s0 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h06/s1 tur1_h01_ayni_icerik_orani=0 ∈ [0.0,0.9] |
| 🟢 OK | ikincil_aralik | h04/s2 egitim_sure_sn=424.1 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h06/s0 egitim_sure_sn=312.1 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h04/s1 egitim_sure_sn=423.7 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h05/s0 egitim_sure_sn=104.7 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h06/s2 egitim_sure_sn=326.6 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h04/s0 egitim_sure_sn=426.7 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h06/s1 egitim_sure_sn=318 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h05/s2 egitim_sure_sn=93.3 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h05/s1 egitim_sure_sn=122.4 ∈ [1,3600] |
