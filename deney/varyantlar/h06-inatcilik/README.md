# h06-inatcilik — H06: Du tartışma mesajına inatçılık paragrafı

**Ebeveynden farkı (tek cümle):** H01'in tur-1 Du mesajına, son ajan bloğu ile Du soneki arasına sabit `INATCILIK_DU` paragrafı ("kendi çözümünü yalnız somut bir hata bulursan değiştir"; `inatcilik-du-v1`) eklenir; tur-0 H01 kaydından aynen alınır, başka hiçbir şey değişmez (`hipotezler/H06.md`).

- Açılma koşulu (on-kayıt §3.2) tahlil-tur1 §4'te sağlandı: (a) 15 ≥ 3, (b) 4 ≥ 2.
- Tur-1 seed'leri H01 ile aynı etiket: 100000 + 1000S + 100 + j. Tur-2 koşulmaz. Ana karar `karar_cogunluk^1`.
- Tek-değişken kanıtı her kayıtta denetlenir: paragraf tam bir kez ve `DU_SONEK`'ten hemen önce; paragraf çıkarılınca mesaj H01'in aynı problem/seed/j için kaydettiği Du mesajına ve tam girdi sha1'ine bayt eşit; tur-0 H01 ile bayt eşit.
- Maliyet: 3 (tur-0 kaydı) + 3 tur-1 = 6 çağrı/problem; yeni çağrı 3/problem.

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h06-inatcilik/test_h06.py        # rc=0 ⇔ 9/9
python3 ../../.claude/skills/konudan-makale/scripts/kosum.py --kok $PWD --varyant h06-duman --seed 0 --asama 1 \
  --hipotez H06 --ebeveyn 20261020-173615_h01-duman_s0 --zaman-siniri-dk 8 -- \
  $PWD/env/.venv/bin/python -I $PWD/varyantlar/h06-inatcilik/varyant_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
# ön-uçuş / tam: kuyruk tur2 (ŞEF başlatır)
```

## Kayıt
H01 alanları (t ≤ 1; `turlar[0]` H01'in kopyası) + `tur0_kaynak_run`, `kaynak_run`; tur-1 ajanlarında `tur1_du_mesaji_paragraf_cikarilmis_sha1` ve `cevap_korundu`.

## metrics.json (seçme)
H01 anahtarları (`DC.ozet_metrikler`, R=1): `val_accuracy` (= t1 çoğunluk), `cw/wc_ajan_t0_t1_{tum,oybirligi,bolunmus}_{n,payda}`, `cw/wc_karar_t0_t1`, `uyum_orani_t1`, `azinlik_uyum_orani_t1`, `kirpildi_orani_t1`, `none_orani`. Aynı problemlerde H01 değerleri `h01_*` önekiyle (birincil mekanizma metriği `cw_ajan_t0_t1_bolunmus_n` vs `h01_cw_ajan_t0_t1_bolunmus_n`). Ek: `cevap_koruma_dogru/yanlis`, `medyan_cikti_token_t1` vs `h01_medyan_cikti_token_t1`, `delta_vs_h01` / `h06_delta_vs_h01`, `mcnemar_*_vs_h01`, `mcnemar_*_vs_cot`, `tur1_h01_ayni_icerik_orani` (plasebo), `tur0_bayt_esit_degil_n`, `paragraf_hatali_n`, `paragraf_cikarilinca_h01_esit_degil_n`, `cagri_per_problem` (6), `token_per_problem`. Test metriği yazılmaz.
