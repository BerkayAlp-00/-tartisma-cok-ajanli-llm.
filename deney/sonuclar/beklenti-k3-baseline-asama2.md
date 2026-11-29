# Beklenti Kapısı — kuyruk `k3-baseline` aşama 2 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-20 15:52* · metrik `val_accuracy` (max) · beklenti: `k3-baseline.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline-onucus | 2 | 0.9833 | 0.9833, 0.9833 | 20.2 |
| sc-havuz-onucus | 1 | 1 | 1 | 72.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🔴 İHLAL | aralik | baseline-onucus: ort 0.9833 ∉ [0.55, 0.98] (K1 sondası ~0.72 (32 train, T=0.7) −2SE → 0.55; Ministral-3-8B-Instruct-2512 model kartı MATH Maj@1 0.876 (GSM8K yok); üst = GSM8K etiket gürültüsü tavanı (Vendrow ve ark. 2025, arXiv:2502.03461; data_manifest >0.981 bayrak). n=60'ta SE ≈ 0.04, gevşetme yok (aynı tam kod yolu, yalnız problem sayısı kısa)) |
| 🔴 İHLAL | aralik | sc-havuz-onucus: ort 1 ∉ [0.55, 0.99] (SC çoğunluk oyu ≥ tek örnek CoT (Wang ve ark. 2023, ICLR, arXiv:2203.11171); alt = CoT alt sınırı; n=20 tanecik 0.05 olduğundan üst 0.99) |
| 🟢 OK | sure_orani | sc-havuz-onucus/baseline-onucus süre oranı 3.59 ≤ 8.0 |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 none_orani=0 ∈ [0.0,0.05] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 kirpildi_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s2 egitim_sure_sn=20.8 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | sc-havuz-onucus/s8 egitim_sure_sn=72.5 ∈ [1,900] |
| 🟢 OK | ikincil_aralik | baseline-onucus/s1 egitim_sure_sn=19.5 ∈ [1,900] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
