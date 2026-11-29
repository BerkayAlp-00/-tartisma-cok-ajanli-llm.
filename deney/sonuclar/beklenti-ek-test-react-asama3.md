# Beklenti Kapısı — kuyruk `ek-test-react` aşama 3 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-24 08:05* · metrik `cagri_per_problem` (max) · beklenti: `ek-test-react.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h09-react-test | 3 | 2.61 | 2.605, 2.586, 2.638 | 343.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h09-react-test: ort 2.61 ∈ [1.0, 7.0] (H09 kart §3) |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 k5_test_kipi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 k5_test_kilitli_var=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 k5_metrics_val_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 k5_progress_skor_alani=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 n=1319 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 n=1279 ∈ [1279,1319] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 none_orani=0.0008 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 kirpildi_orani=0.0073 ∈ [0.0,0.01] |
| 🔴 İHLAL | ikincil_aralik | h09-react-test/s2 kirpildi_orani=0.0114 ∉ [0.0,0.01] |
| 🔴 İHLAL | ikincil_aralik | h09-react-test/s0 kirpildi_orani=0.0122 ∉ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 toplam_adim_siniri_orani=0.0099 ∈ [0.0,0.25] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 toplam_adim_siniri_orani=0.0068 ∈ [0.0,0.25] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 toplam_adim_siniri_orani=0.0086 ∈ [0.0,0.25] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 toplam_arac_hata_orani=0.0113 ∈ [0.0,0.4] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 toplam_arac_hata_orani=0.0065 ∈ [0.0,0.4] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 toplam_arac_hata_orani=0.009 ∈ [0.0,0.4] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 toplam_ayristirma_hatasi_orani=0.0195 ∈ [0.0,0.3] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 toplam_ayristirma_hatasi_orani=0.0208 ∈ [0.0,0.3] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 toplam_ayristirma_hatasi_orani=0.0222 ∈ [0.0,0.3] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 maks_cagri_per_problem=7 ∈ [1,7] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 maks_cagri_per_problem=7 ∈ [1,7] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 maks_cagri_per_problem=7 ∈ [1,7] |
| 🟢 OK | ikincil_aralik | h09-react-test/s1 egitim_sure_sn=340.8 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h09-react-test/s2 egitim_sure_sn=249.9 ∈ [1,7200] |
| 🟢 OK | ikincil_aralik | h09-react-test/s0 egitim_sure_sn=439.4 ∈ [1,7200] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
