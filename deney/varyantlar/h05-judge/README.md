# h05-judge — H05: tur-1 çoğunluk oyu yerine tek Judge kararı (ana dal t=1)

**Ebeveynden farkı (tek cümle):** H01'in tur-1'deki üç Solver çözümünü (H01 kaydından aynen; yeni Solver çağrısı yok) çoğunluk oyu yerine aynı modelin tek bir `judge-v1` çağrısı karara bağlar; Judge cevabı ayrıştırılamazsa çoğunluk oyu yedek olarak kullanılır (`hipotezler/H05.md`).

- Dal: `--dal t1` (H01 REFERANS → ana dal; şef onayı 2026-10-20). `--dal t0` (H05-t0) uygulanmış ama koşulmuyor.
- Judge seed'i `seed_rol(S, 1, 2, 0) = 100120 + 1000S` (t0 dalında 100020 + 1000S). Judge her problemde çağrılır (oybirliği dahil). Çıktısı Solver'lara verilmez.
- Ana karar `karar_hakem`: pred(J), None ise `karar_cogunluk^1`. Katı sürüm (`karar_hakem_kati`, None = yanlış) ikincil.
- Ezme = pred(J) ≠ çoğunluk (Judge None değil). Havuz dışı = pred(J) üç pred'den hiçbiri değil. Eşitlik toleransı degerlendir.py ile aynı (1e-6).
- Maliyet: 6 çağrı (H01 t ≤ 1 kaydı, maliyete sayılır) + 1 Judge = 7 çağrı/problem; yeni çağrı 1/problem.

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h05-judge/test_h05.py            # rc=0 ⇔ 9/9
# duman (foreground, ~10 s):
python3 ../../.claude/skills/konudan-makale/scripts/kosum.py --kok $PWD --varyant h05-duman --seed 0 --asama 1 \
  --hipotez H05 --ebeveyn 20261020-173615_h01-duman_s0 --zaman-siniri-dk 8 -- \
  $PWD/env/.venv/bin/python -I $PWD/varyantlar/h05-judge/varyant_kos.py --dal t1 --split smoke20 --seed 0 --out {RUN_DIR}
# ön-uçuş / tam: kuyruk tur2 (beklenti kuyruk/tur2.beklenti.json). ŞEF başlatır: kuyruk.py --kok WS kos tur2 --kademeli
```

## Kayıt (`predictions.jsonl`, problem başına)
`id, gold, n_steps, split, seed_S, dal, t_yildiz, judge{seed, content, pred, dogru, cikarma_kurali, prompt_tokens, completion_tokens, finish_reason, kirpildi, prompt_sha1, girdi_cozum_sha1[3], …}, predler, bolunme, oybirligi, karar_cogunluk, karar_hakem, karar_hakem_kati, ezme, havuz_disi, azinlik_secti, yedek_kullanildi, dogru_cogunluk, dogru_hakem, dogru_hakem_kati, karar, dogru, cot_eslesik_dogru, kaynak_run`.

## metrics.json (seçme)
`val_accuracy` (= karar_hakem), `val_accuracy_cogunluk` (ebeveyn, aynı problemler), `val_accuracy_kati`, `delta_vs_ebeveyn`, `delta_vs_h01` / `h05_delta_vs_h01`, `mcnemar_b_wc_vs_h01` / `mcnemar_c_cw_vs_h01` (= ezme sonuçları), `mcnemar_*_vs_cot`, `ezme_n/orani/isabet`, bölünme dilimine göre ezme (`ezme_n_{3_3,2_1,1_1_1,none_lu}`), `oybirligi_ezme_n`, `havuz_disi_n/orani/dogru_n`, `azinlik_secme_*`, `judge_none_orani`, `judge_kirpildi_orani`, `judge_eksik_n`, `judge_girdi_bayt_esit_degil_n`, `cagri_per_problem` (7), `token_per_problem`, `judge_token_per_problem`, keşifsel `val_accuracy_secici_hakem_kesifsel`, `alt_grup`, `kart_cagri_sapma`. Test metriği yazılmaz.
