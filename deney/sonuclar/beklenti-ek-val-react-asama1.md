# Beklenti Kapısı — kuyruk `ek-val-react` aşama 1 → **GEÇTİ**
*2026-10-24 03:21* · metrik `val_accuracy` (max) · beklenti: `ek-val-react.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h09-react-duman | 1 | 1 | 1 | 28.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | aralik | h09-react-duman: ort 1 ∈ [0.6, 1.0] (kod yolu denetimi: smoke20'de CoT dumanı (runs/20261020-155342_baseline-duman_s0) 20/20; kartın alt ucu Δ = −6.0 ve ReWOO GSM8K ReAct − CoT = −5.4 → < 0.6 (≥ 8 yanlış/20) ayrıştırıcı/çıkarıcı/şablon arızası şüphesi) |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 cagri_per_problem=2.85 ∈ [1.0,7.0] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 toplam_arac_kullanim_orani=0.95 ∈ [0.01,1.0] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 k5_metrics_test_anahtar=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 n=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 kirpildi_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 toplam_adim_siniri_orani=0.05 ∈ [0.0,0.25] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 toplam_arac_hata_orani=0 ∈ [0.0,0.4] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 toplam_ayristirma_hatasi_orani=0 ∈ [0.0,0.3] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 maks_cagri_per_problem=7 ∈ [1,7] |
| 🟢 OK | ikincil_aralik | h09-react-duman/s0 egitim_sure_sn=28.1 ∈ [1,900] |
