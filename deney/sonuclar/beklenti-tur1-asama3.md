# Beklenti Kapısı — kuyruk `tur1` aşama 3 → **GEÇTİ (uyarılı)**
*2026-10-20 18:27* · metrik `val_accuracy` (max) · beklenti: `tur1.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h01 | 3 | 0.9722 | 0.9733, 0.9733, 0.97 | 950.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | h01: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | aralik | h01: ort 0.9722 ∈ [0.9, 0.9967] (alt: H01 kartı ön-uçuş kapısı alt ucu (kaba bozulma; Ministral debate−tek ajan literatürde −4.0 Bertalanič&Fortuna 2026, −11.4 Hu ve ark. 2026 960-token); üst: CoT ort 0.9733 + 2.34 = val300 oracle@30 0.9967 (hata-analizi-sayilar.json tavan) = H01 kartı yapısal denetim eşiği 'H01 − CoT > +2.34 → İNCELE') |
| 🟡 UYARI | tavan | h01 veya baseline için veri yok |
| 🟢 OK | ikincil_aralik | h01/s1 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s0 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s2 n_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s1 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s0 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s2 n_model_uyumsuz=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s1 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s0 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s2 n_kayit_denetim_hata=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | h01/s1 cagri_per_problem=9 ∈ [9,9] |
| 🟢 OK | ikincil_aralik | h01/s0 cagri_per_problem=9 ∈ [9,9] |
| 🟢 OK | ikincil_aralik | h01/s2 cagri_per_problem=9 ∈ [9,9] |
| 🟢 OK | ikincil_aralik | h01/s1 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01/s0 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01/s2 none_orani=0 ∈ [0.0,0.02] |
| 🟢 OK | ikincil_aralik | h01/s1 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01/s0 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01/s2 kirpildi_orani_t1=0 ∈ [0.0,0.01] |
| 🟢 OK | ikincil_aralik | h01/s1 egitim_sure_sn=968.6 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h01/s0 egitim_sure_sn=936.5 ∈ [1,3600] |
| 🟢 OK | ikincil_aralik | h01/s2 egitim_sure_sn=946.5 ∈ [1,3600] |
