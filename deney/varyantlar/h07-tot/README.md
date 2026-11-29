# h07-tot — H07: tek-ajan sıfır-örnekli Tree-of-Thought (Hulbert 2023), EK RAKİP KOLU

**Ebeveynden farkı (tek cümle):** CoT'un (`scripts/rakip_kos.py`, `cot-v1`) mesaj kurucusu yerine `promptlar.tot_mesajlari` kullanılır; Kojima tetikleyicisi ("Let's think step by step.", sorudan sonra) yerine Hulbert'in 6 satırlık "üç uzman" bloğu sorudan önce gelir, `BICIM_TALIMATI`, model, örnekleme, max_tokens, tek çağrı ve çıkarıcı aynıdır (`hipotezler/H07-tot.md`).

| Dosya | Görev |
|---|---|
| `tot_kos.py` | `rakip_kos.py`'yi **değiştirmeden** import eder; yalnız bu süreçte `cot_mesajlari`/`prompt_kimligi` adlarını ToT karşılıklarına bağlar, `rakip_kos.main()`'i aynen koşar (istemci, değerlendirici, test kilidi, sızıntı assert'i, progress/metrics/test_kilitli akışı CoT ile aynı). Sonra kayda karta özgü alanları (`seed_S`, `uzman_uyum`, `ayrilma_ifadesi`, `cot_eslesik_dogru`, `prompt_sha1`, `prompt_tokens/completion_tokens/finish_reason` takma adları, `kayit_denetim`) ve metrikleri ekler. Seed: `rakip_kos --seed 200000+1000S`. |
| `kaynak/hulbert_README_c508ff76.md` | Pinli commit `c508ff76b4732e69edfb5c13a784f7add5ed51ca` README.md'sinin yerel kopyası (sha1 `8782cd47…3ef5d`). Her koşumda blok bu dosyadan çıkarılıp `promptlar.HULBERT_TOT` ile karşılaştırılır; uyuşmazlık → rc=2. |
| `test_tot.py` | 9 test (sahte istemci; API yok). |

- `scripts/promptlar.py`: yalnız EKLEME — `HULBERT_TOT`, `HULBERT_COMMIT`, `HULBERT_README_SHA1`, `_SABLONLAR_EK["tot_hulbert"]` (sürüm `tot-hulbert-c508ff7`, sha1 `d7e3d4b7e2f5…`), `prompt_kimligi_ek`, `tot_mesajlari`. **Kart sapması (uygulama ayrıntısı):** kart `_SABLONLAR["tot_hulbert"]` diyor; `tur2-ortak/test_ortak.py` `_SABLONLAR` anahtar kümesini sabitlediği için (regresyon yeşil kalmalı) şablon ayrı `_SABLONLAR_EK` sözlüğünde. Mevcut şablon sha1'leri değişmedi (test_ortak 9/9, test_tot).
- Kayıt denetimi (`n_kayit_denetim_hata`, mekanik; kart öldürme kuralları): seed formülü, Hulbert bloğu + ayırıcı çıkarılınca CoT'un soru+biçim kısmına bayt eşitlik, istemde `####`/altın yok, `dogru` alanı yeniden üretilebilir.
- Uzman uyumu: kartın regex'i harfiyen (`Expert\s*(1|2|3|A|B|C|One|Two|Three)`, büyük/küçük harf duyarsız; ≥ 2 farklı etiket). Bilinen yan etki: "Expert answers" gibi dizgeler de "a" etiketi sayılır (tanım değiştirilmedi).
- Mekanik takma adlar (test kipinde `k5_test_sarmal` mekanik desenine uyar): `none_orani_tot`, `kirpildi_orani_tot`.

## Koşma (WS kökünden)
```bash
env/.venv/bin/python -I varyantlar/h07-tot/test_tot.py                       # rc=0 ⇔ 9/9
env/.venv/bin/python -I varyantlar/h07-tot/tot_kos.py --split smoke20 --seed 0 --out {RUN_DIR}          # duman
# val: kuyruk ek-val (aşama 1 duman, 2 val300[0:40] S0, 3 val300 × S=0,1,2) — ŞEF başlatır
# test: kuyruk ek-test, scripts/k5_test_sarmal.py içinden, --test-kilidi-ac; parçalar scripts/ek_birlestir.py --kol tot ile birleşir
```
