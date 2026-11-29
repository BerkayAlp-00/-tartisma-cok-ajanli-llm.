# h04-critic-okuma — H04: okuma/kurulum odaklı tek Critic, sayı-maskeli geri bildirim Du mesajında

**Ebeveynden farkı (tek cümle):** H01'in tur-0'ı (kayıttan aynen) ile tur-1'i arasına tek bir `critic-okuma-v2` çağrısı eklenir; Critic metnindeki dayanaksız sayılar `[N]` ile maskelenir ve sonuç her Solver'ın Du mesajına, son ajan bloğu ile Du soneki arasına `CRITIC_BLOK_DU` (`critic-blok-du-v1`) olarak eklenir (`hipotezler/H04.md`).

| Dosya | Görev |
|---|---|
| `varyant_kos.py` | Akış, VERDICT ayrıştırma (her k için son `VERDICT k:` satırı; CORRECT/INCORRECT dışı → None), kayıt denetimi, metrikler. |
| `maske.py` | §2 maskeleme (saf fonksiyon). D = soru ∪ üç tur-0 content'inin sayıları (`degerlendir._sayilar`); muaf yalnız `Review k:`, `VERDICT k:`, `Solution k` indeksleri; H1 sabitleri muaf değil. Her çağrıda doğrulama yapılır: maskeli metinde dayanaksız sayı kalırsa daha katı yedek geçişe düşer, yine kalırsa assert. |
| `critic_kanal_h04.py` | `scripts/critic_kanal.py` K1–K3 tanımlarının bu kayıt biçimine ince uyarlayıcısı (tanım aynı, alan yolları farklı). |
| `test_h04.py` | 13 test (sahte LLM). |

- Critic seed'i `seed_rol(S, 1, 1, 0) = 100110 + 1000S`. Tur-1 seed'leri H01 ile aynı etiket. Critic her problemde çağrılır. Critic metni hiçbir zaman oy ya da pred kaynağı değildir. Ham metin yalnız kayda yazılır; Solver'a maskeli metin gider.
- Maliyet: 3 (tur-0 kaydı) + 1 Critic + 3 tur-1 = 7 çağrı/problem; yeni çağrı 4/problem.

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h04-critic-okuma/test_h04.py     # rc=0 ⇔ 13/13
python3 ../../.claude/skills/konudan-makale/scripts/kosum.py --kok $PWD --varyant h04-duman --seed 0 --asama 1 \
  --hipotez H04 --ebeveyn 20261020-173615_h01-duman_s0 --zaman-siniri-dk 8 -- \
  $PWD/env/.venv/bin/python -I $PWD/varyantlar/h04-critic-okuma/varyant_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
env/.venv/bin/python -I varyantlar/h04-critic-okuma/critic_kanal_h04.py --run runs/<h04 koşumu>   # K1–K3 olay listesi
# ön-uçuş / tam: kuyruk tur2 (ŞEF başlatır)
```

## Kayıt
H01 alanları (t ≤ 1) + `critic` = {seed, content_ham, content_maskeli, verdict[3], n_maske, maskelenen_sayilar, maske_yedek, prompt_tokens, completion_tokens, finish_reason, kirpildi, prompt_sha1, boxed_iceriyor, …}, `tur0_kaynak_run`; tur-1 ajanlarında `tur1_du_mesaji_critic_cikarilmis_sha1`, `solver_mesaj_dayanaksiz`, `cevap_korundu`.

## metrics.json (seçme)
H01 anahtarları (R=1) + `critic_yanlis_alarm[_oybirligi|_bolunmus]` (pay/payda), `critic_duyarlilik[…]`, `verdict_{correct,incorrect,none}_n`, `critic_verdict_none_orani`, `critic_kirpildi_orani`, `critic_uyum_incorrect/correct`, `cw_yanlis_alarm_n` (öldürme kuralı b), `M1/M1_n/M2/M3`, `maske_yedek_n`, `maske_kacak_n`, `K1/K2/K3` (+ `_problem_n`), `tur0_bayt_esit_degil_n`, `critic_blok_cikarilinca_h01_esit_degil_n`, `tur1_h01_ayni_icerik_orani`, `h01_*` (aynı problemlerde), `delta_vs_h01` / `h04_delta_vs_h01`, `mcnemar_*_vs_h01`, `mcnemar_*_vs_cot`, `cagri_per_problem` (7), `token_per_problem` (Critic dahil), `critic_token_per_problem`. Test metriği yazılmaz.
