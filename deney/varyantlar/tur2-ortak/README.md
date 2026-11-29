# tur2-ortak — Tur 2 kartlarının (H04, H05, H06) ortak çekirdeği

Bir varyant değil, paylaşılan kod. `varyantlar/h01-du-debate/du_cekirdek.py` dosyasını **import eder, değiştirmez**.

| Dosya | Görev |
|---|---|
| `tur2_ortak.py` | H01 kayıt haritası (`H01_KAYIT`: smoke20 S=0 → `20261020-173615_h01-duman_s0`; val300 S → `h01_s{0,1,2}`), kayıt yükleme (damga rc=0, seed/split tutarlılığı), `seed_rol(S,t,r,j) = 100000+1000S+100t+10r+j` (on-kayıt §6), `tur1_kos` (tur-0 H01 kaydından AYNEN + tur-1 Du mesajına isteğe bağlı ek blok), `tur1_denetle` (tek-değişken kanıtı), koşucu iskeleti `kos_ana` (H01 `varyant_kos.py` ile aynı: test kilidi, ön kontrol, paralellik, progress.json, metrics.json, çıkış kodları). |
| `sahte.py` | Testler için sahte LLM ve sahte H01 kaydı. |
| `test_ortak.py` | 9 test. **H01 regresyonu** bunlardan dördü: promptlar.py yalnız EKLEME (eski önek sha256 + 7 şablon sha1), H01 dosyalarının sha256'sı H01 koşumlarının kaydıyla aynı, `test_du.py` 14/14, ek = "" iken `tur1_kos` = `DC.problem_kos(R=1)`. Ayrıca gerçek H01 kayıtlarında 2 760 tur-1 çağrısının Du mesajı ve girdi sha1'i yeniden üretiliyor. |

`scripts/promptlar.py`'ye yalnız ekleme yapıldı: `INATCILIK_DU` (`inatcilik-du-v1`), `CRITIC_BLOK_DU` (`critic-blok-du-v1`), `du_tartisma_mesaji_ekli`, `inatcilik_du_mesaji`, `critic_blok_du`. Metinler kartlardan harfiyen alındı (testte kart dosyasından okunup karşılaştırılıyor).

```bash
env/.venv/bin/python -I varyantlar/tur2-ortak/test_ortak.py      # rc=0 ⇔ 9/9
```
