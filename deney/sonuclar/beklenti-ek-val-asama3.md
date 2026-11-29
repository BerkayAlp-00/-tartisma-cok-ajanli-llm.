# Beklenti Kapısı — kuyruk `ek-val` aşama 3 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-23 19:02* · metrik `val_accuracy` (max) · beklenti: `ek-val.beklenti.json` · 5 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h07-tot | 3 | 0.9545 | 0.9567, 0.9467, 0.96 | 123.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🔴 İHLAL | mekanik | 2 koşum rc≠0: 20261021-181405_h08_s0(rc=4), 20261021-181529_h08_s1(rc=130) |
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟡 UYARI | min_kosum | 3 başarılı koşum (en az 6) |
| 🟢 OK | farkli_seedler_farkli | h07-tot: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | ikincil_aralik | h07-tot/s2 val_delta_vs_cot_eslesik=-0.0166 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 val_delta_vs_cot_eslesik=-0.02 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 val_delta_vs_cot_eslesik=-0.02 ∈ [-1.0,0.0234] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 n=300 ∈ [300,300] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 n=300 ∈ [300,300] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 n=300 ∈ [300,300] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 yeni_cagri_per_problem=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 none_orani_tot=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 kirpildi_orani_tot=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 kirpildi_orani_tot=0.01 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 kirpildi_orani_tot=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 uzman_uyum_orani=0.9833 ∈ [0.05,1.0] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 uzman_uyum_orani=0.97 ∈ [0.05,1.0] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 uzman_uyum_orani=0.9767 ∈ [0.05,1.0] |
| 🟢 OK | ikincil_aralik | h07-tot/s2 egitim_sure_sn=121.2 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h07-tot/s1 egitim_sure_sn=143.4 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h07-tot/s0 egitim_sure_sn=106.1 ∈ [1,3600] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
