# Beklenti Kapısı — kuyruk `ek-test` aşama 3 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-24 03:16* · metrik `cagri_per_problem` (max) · beklenti: `ek-test.beklenti.json` · 9 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h07-tot-test | 3 | 1 | 1, 1, 1 | 161.3 |
| h08-test | 3 | 8 | 8, 8, 8 | 77.3 |
| h04-test | 3 | 7 | 7, 7, 7 | 293.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 9 başarılı koşum (en az 9) |
| 🟢 OK | aralik | h07-tot-test: ort 1 ∈ [1, 1] (H07 kart Bütçe) |
| 🟢 OK | aralik | h04-test: ort 7 ∈ [7, 7] (H08 kart §2) |
| 🟢 OK | aralik | h08-test: ort 8 ∈ [8, 8] (H08 kart Bütçe) |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n=1279 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h04-test/s2 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n=1279 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h08-test/s2 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h04-test/s1 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h08-test/s1 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n=1279 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 kirpildi_orani_tot=0.0053 ∈ [0.0,0.01] |
| 🔴 İHLAL | ikincil_aralik | h07-tot-test/s0 kirpildi_orani_tot=0.0102 ∉ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 kirpildi_orani_tot=0.0091 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04-test/s2 none_orani_karar_h04=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-test/s1 none_orani_karar_h04=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-test/s0 none_orani_karar_h04=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s0 none_orani_karar_h08=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s2 none_orani_karar_h08=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s1 none_orani_karar_h08=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s0 none_orani_judge=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h08-test/s2 none_orani_judge=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h08-test/s1 none_orani_judge=0 ∈ [0.0,0.03] |
| 🟢 OK | ikincil_aralik | h08-test/s0 kirpildi_orani_judge=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s2 kirpildi_orani_judge=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s1 kirpildi_orani_judge=0.0008 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04-test/s2 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s2 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04-test/s1 kirpildi_orani_t1=0.0005 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s1 kirpildi_orani_t1=0.0005 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h04-test/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h08-test/s0 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-test/s2 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s2 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-test/s1 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s1 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h04-test/s0 kirpildi_orani_critic=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h08-test/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test/s2 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test/s2 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test/s1 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h08-test/s1 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h04-test/s0 none_orani_critic_verdict=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s2 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s2 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s1 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s1 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s2 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s2 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s1 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h08-test/s1 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s2 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s2 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s1 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s1 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s2 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s2 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s1 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h08-test/s1 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h04-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s1 egitim_sure_sn=160.5 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h08-test/s0 egitim_sure_sn=68 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h04-test/s2 egitim_sure_sn=306.7 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s0 egitim_sure_sn=156 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h08-test/s2 egitim_sure_sn=70.5 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h04-test/s1 egitim_sure_sn=294.7 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h08-test/s1 egitim_sure_sn=86.9 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h04-test/s0 egitim_sure_sn=273.4 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h07-tot-test/s2 egitim_sure_sn=166.5 ∈ [1,7200] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
