# Veri Manifesti — GSM8K (`openai/gsm8k`, config `main`) (11.1 / agentic-1, kol: ministral-8b-2512)

İndirme ve hazırlama komutları (WS kökünden; V1, elle kopyalama yok):
```bash
export HF_HOME=$PWD/data/hf_cache
env/.venv/bin/python -I scripts/veri_hazirla.py --data-dir data --test-kilitli     # indir + split + sızıntı
env/.venv/bin/python -I scripts/test500_ids_uret.py --data-dir data                # miras test500 id'leri (yalnız indeks)
env/.venv/bin/python -I scripts/miras_karsilastir.py --data-dir data \
    --miras-data-dir ../11-1-debate-enhanced-multi-agent-consensus-improving/data  # miras sha256 eşleşmesi
```

| Alan | Değer |
|---|---|
| Kaynak | https://huggingface.co/datasets/openai/gsm8k (config `main`) |
| HF revizyonu (commit sha) | `740312add88f781978c0658806c59bc2815b9866`. Betikte sabit; HF API `dataset_info(revision=…).sha` ile doğrulandı. |
| Repo son değişiklik (HF API) | 2026-03-23 10:18:13 UTC |
| Tarih | 2026-10-20 (koşum 19:31:58Z; manifest JSON `olusturma_utc` 2026-10-20T19:32:29Z) |
| Hedef makine | yerel istemci (CPU, GPU yok), ssh yok. **LLM API'ye istek atılmadı.** |
| Ortam | `env/.venv` Python 3.11.17 · datasets 5.1.0 · huggingface_hub 2.2.0 · numpy 2.4.6 · scipy 1.17.1 (miras ile aynı) |
| HF önbelleği | `data/hf_cache` (23 dosya, 7 571 041 bayt ≈ 7.3 MB) |
| Makine-okunur kaynak | `data/data_manifest.json`. Bu dosyadaki her sayı oradan alındı; miras eşleşmesi `miras_eslesme` anahtarında. |

### Betik değişikliği (miras → bu WS)
`scripts/veri_hazirla.py` miras betiğin kopyası. Değişen tek şey yeni **`--test-kilitli`** bayrağı
(betik sha256 `1e4bf37f…`; miras kopyası `83c555e7…`). Bu bayrakla test içeriği **analiz edilmez**.
Atlananlar: test dağılımı, val↔test temsiliyet testleri, 8-gram/unigram yakın-kopya taraması,
manifestteki test soru metni örnekleri ve test altın-cevap biçim sayımı. Test için yalnız satır sayısı,
dosya sha256'sı ve normalize-soru-hash çakışması hesaplanır. Yazma yolu (indirme, ayrıştırma, permütasyon,
`write_jsonl`) değişmedi, yani üretilen dosyalar bayt düzeyinde aynı (aşağıdaki tablo). Yollar `--data-dir`
ile WS köküne göre veriliyor (`data/` → WS/data); sabit kodlanmış bir mutlak yol yok.
Yeni yardımcı betikler: `scripts/test500_ids_uret.py` ve `scripts/miras_karsilastir.py` (ikisi de test
içeriğini okumaz).

## Bütünlük (V2)

Resmî parquet dosyaları (HF LFS sha256 ↔ ölçülen):

| Dosya | Boyut (bayt) | Resmî LFS sha256 | Ölçülen | Eşleşme |
|---|---|---|---|---|
| `main/train-00000-of-00001.parquet` | 2 306 545 | `ea82612ea9582142387730c793eb67d3b12849002bc0b7fa6f8efafa7351419d` | aynı | EVET |
| `main/test-00000-of-00001.parquet` | 419 088 | `ee7b8da9e381df27b9e3f7758a159ab2bdaa4dbaa910546cbbc47e0cb44e4f59` | aynı | EVET |

Resmî split: train 7473 · test 1319. Başka split yok (`ek_bolumler = []`).

Üretilen dosyalar: `data/raw` + `data/splits` altında 8 dosya. `raw/` 4 914 966 bayt (4.7 MB),
`splits/` 6 235 745 bayt (6.0 MB).

| Dosya | Satır | Boyut (bayt) | sha256 | Kip | Not |
|---|---|---|---|---|---|
| `raw/train.jsonl` | 7473 | 4 161 937 | `6043ef64147b59871f4fd3adf669c306fe0a4c27e5a5c4bfb761f3f084895a13` | 0644 | ham `{question, answer}`, orijinal sıra |
| `raw/test.jsonl` | 1319 | 748 933 | `752adc99f23132275139f1f7be57126b08735a55daf0c56859ee6df70abafbac` | 0444 | ham, **KİLİTLİ** |
| `splits/train_rest.jsonl` | 7173 | 5 057 708 | `061429ac838faa52810cda079559f6dbb7fac9d25cfea70c659fc78994c7dbeb` | 0644 | train − val300, orijinal sıra |
| `splits/val300.jsonl` | 300 | 210 311 | `4069142df04199bc982b6eef1cfaf201914778673befaea59482c6d0f8fcc9b4` | 0644 | seçim kümesi, permütasyon sırası |
| `splits/smoke20.jsonl` | 20 | 13 692 | `b5654e520deb3e5d0808e05c28a6062877b999e30cdfaca092e816e4679a893c` | 0644 | = val300[:20] |
| `splits/test1319.jsonl` | 1319 | 939 662 | `4088c51b6548e604e744c3b7d5e9d360215f382709252822ba846a51ba2c210c` | 0444 | **KİLİTLİ, yalnız K5** |
| `splits/val300_seed20261012.json` | — | 2 798 | `1e64e5d9a22c9a40d182d251f0cb165730c0e6ddfa51247a6a4df22d194b0dd5` | 0664 | seed, yöntem, 300 orijinal indeks |
| `splits/test500_ids.json` | — | 7 478 | `0637c6925a882b66791da2151154fe54ceab89d740ed5eb99407c9be7497348f` | 0444 | miras test alt kümesi (500 id); bu WS'de **kullanılmaz** |

**Determinizm:** Komutlar ardışık iki kez koşuldu. Sekiz dosyanın sha256 listeleri `diff` ile karşılaştırıldı:
fark 0. (`data_manifest.json` zaman damgası içerdiği için bu karşılaştırmaya alınmadı.)

İşlenmiş kayıt şeması (`splits/*.jsonl`): `id` (`train-<idx>` / `test-<idx>`), `orig_split`, `orig_idx`,
`question`, `answer` (altın çözüm, `####` dahil), `gold`, `n_steps`, `question_sha1`.
**K3 uyarısı:** Prompt yalnız `question` alanından kurulur. `answer` veya `gold` prompt'a girerse sızıntı olur.

Altın cevap ayrıştırma (son satır `#### <sayı>`; `,` `$` `%` boşluk ve sondaki `.` silinir): ayrıştırılamayan
**train 0 · test 0**. Binlik virgül normalizasyonu gereken train altın cevabı: 79. Test bu sayımda yok (kilitli kip).

## Miras eşleşmesi (qwen3 kolu ↔ ministral kolu)

Miras dizini: `../11-1-debate-enhanced-multi-agent-consensus-improving/data`. Komut: `scripts/miras_karsilastir.py`.

| Dosya | Bu WS sha256 | Miras sha256 | Bayt (WS / miras) | Eşleşme |
|---|---|---|---|---|
| `raw/train.jsonl` | `6043ef64…5a13` | `6043ef64…5a13` | 4 161 937 / 4 161 937 | **EVET** |
| `raw/test.jsonl` | `752adc99…bac` | `752adc99…bac` | 748 933 / 748 933 | **EVET** |
| `splits/train_rest.jsonl` | `061429ac…dbeb` | `061429ac…dbeb` | 5 057 708 / 5 057 708 | **EVET** |
| `splits/val300.jsonl` | `4069142d…c9b4` | `4069142d…c9b4` | 210 311 / 210 311 | **EVET** |
| `splits/smoke20.jsonl` | `b5654e52…893c` | `b5654e52…893c` | 13 692 / 13 692 | **EVET** |
| `splits/test1319.jsonl` | `4088c51b…c210c` | `4088c51b…c210c` | 939 662 / 939 662 | **EVET** |
| `splits/val300_seed20261012.json` | `1e64e5d9…0dd5` | `1e64e5d9…0dd5` | 2 798 / 2 798 | **EVET** |
| `splits/test500_ids.json` | `0637c692…348f` | `ec297535…97da` | 7 478 / 7 477 | **HAYIR (yalnız biçim)** |

Sonuç: veri ve split dosyalarının 7'si de bayt düzeyinde aynı. İki kol (qwen3:8b ve ministral-8b-2512)
aynı train_rest / val300 / smoke20 / test1319 kümelerini kullanıyor.

**test500_ids.json farkının teşhisi:** İki dosyanın JSON içeriği eşit (`json.load(a) == json.load(b)` → True;
500 id, aynı sıra). `cmp` ilk farkı miras dosyasının son baytından sonra (bayt 7477, satır 508) buluyor.
Fark, yeni yazılan `test500_ids_uret.py`'nin dosya sonuna eklediği `\n`. Miras dosyası `}` ile bitiyor.
Kanıt: WS dosyasının son baytı atılınca sha256 `ec29753569581807aa72c88b07573b446fee828241643ba38e99a25bb91c97da`
çıkıyor; bu miras hash'inin aynısı. Kısacası fark yalnız üretici betiğin biçim seçiminden geliyor, split
içeriğinde değil. Talimat gereği **düzeltilmedi**; sondaki `\n`'yi kaldırıp yeniden üretme kararı orkestratörde.
Bu WS'de K5 test1319'un tamamını kullandığı için deneylere etkisi yok.

## Split (V3, V4)

| Bölüm | Örnek | Kaynak | Kullanım |
|---|---|---|---|
| train (resmî) | 7473 | resmî HF split | aşağıdaki ikiye bölündü |
| `train_rest` | 7173 | train − val300 | K1 sondası; ileride gerekirse few-shot |
| `val300` | 300 | train'den, seed=20261012, oran 300/7473 = 0.040145 | tüm seçim ve arama (K3–K4), 3 seed |
| `smoke20` | 20 | val300[:20] (val'in alt kümesi; smoke20∖val300 = 0) | duman testi |
| `test1319` | 1319 | resmî HF test | **KİLİTLİ.** Yalnız K5'te, bir kez × 3 seed |
| `test500_ids` | 500 id | `default_rng(20261012).permutation(1319)[:500]`, sıralı (yalnız indeks) | miras kayıt; bu WS'de kullanılmaz |

- GSM8K'nın resmî validation kümesi yok. V4 gereği train'den seed'li ayrıldı. GLUE tipi "dev raporlama"
  geleneği burada geçerli değil (alan-protokolleri §11). Test kilitli; seçim yalnız val300 üzerinde.
- Yöntem: `numpy.random.default_rng(20261012).permutation(7473)[:300]`. Orijinal indeksler
  `splits/val300_seed20261012.json` içinde. Koşumlar split'i yeniden üretmez, bu dosyaları okur.
- train_rest ∩ val300 orijinal indeks: 0. train_rest ∪ val300 = 7473 (tam ayrışım).
- smoke20 id'leri: train-20, 5136, 1002, 2487, 6121, 1289, 480, 3862, 1700, 7062, 2609, 5689, 3797, 5345,
  540, 6436, 6655, 2370, 3924, 6331.
- **KİLİT:** `splits/test1319.jsonl` ve `raw/test.jsonl` 0444. Bu WS'nin K2 aşamasında test içeriği analiz
  edilmedi: yalnız satır sayısı, dosya sha256'sı ve normalize-soru-hash çakışması hesaplandı. Model koşumu
  yapılmadı. `sonuclar/K5_TEST_KILIDI_ACIK` **oluşturulmadı** (`sonuclar/` boş, 0 dosya).

## Dağılım (yalnız train tarafı; test kilitli)

Soru uzunluğu (boşlukla ayrılmış kelime):

| Küme | n | ort | medyan | std | min | maks |
|---|---|---|---|---|---|---|
| val300 | 300 | 46.37 | 45 | 17.57 | 15 | 157 |
| train_rest | 7173 | 45.04 | 42 | 17.48 | 9 | 183 |
| train (7473) | 7473 | 45.09 | 42 | 17.48 | 9 | 183 |
| smoke20 | 20 | 42.8 | 41.5 | 10.27 | 28 | 60 |

Satır tabanlı çözüm adımı `n_steps` (altın çözümde `####` öncesi boş olmayan satır):

| n_steps | val300 | train_rest | train |
|---|---|---|---|
| 2 | 78 | 1883 | 1961 |
| 3 | 95 | 2054 | 2149 |
| 4 | 67 | 1592 | 1659 |
| 5 | 38 | 917 | 955 |
| 6 | 13 | 406 | 419 |
| 7 | 7 | 220 | 227 |
| 8 | 2 | 88 | 90 |
| 9 | 0 | 13 | 13 |
| ≥6 toplam | 22 (%7.3) | 727 (%10.1) | 749 (%10.0) |
| ort / medyan / maks | 3.47 / 3 / 8 | 3.58 / 3 / 9 | 3.58 / 3 / 9 |

Altın cevap: val300'de negatif 0, ondalık 0, |gold| ≥ 1000 sayısı 32, medyan 49.5, maks 845 640.
Train'de negatif 3, ondalık 0, ≥1000 sayısı 797, medyan 44, maks 192 000 000.
Not: val300'de uzun-çözüm kuyruğu (≥6 adım) train oranından ince (%7.3 ↔ %10.0). Seed önceden sabitlendiği
için split değiştirilmedi. K3.5/K5'te doğruluk `n_steps` kırılımıyla raporlanmalı.

## Sızıntı denetimi (V5)

Yöntem: yalnız `question` alanı; `sha256(re.sub(r'\s+',' ', soru.lower()).strip())` (küçük harf + boşluk
sıkıştırma sonrası normalize-hash). Sayılar `data_manifest.json → sizinti_hash` anahtarında.

| Denetim | Çakışan örnek | Çakışan farklı hash |
|---|---|---|
| train_rest ∩ val300 | **0** | 0 |
| train (7473) ∩ test1319 | **0** | 0 |
| train_rest ∩ test1319 | **0** | 0 |
| val300 ∩ test1319 | **0** | 0 |
| smoke20 ∩ test1319 | **0** | 0 |
| Split içi normalize kopya | train 0 · train_rest 0 · val300 0 · smoke20 0 · test1319 0 | — |

- Bölme türü: resmî train/test, problem düzeyinde (Cobbe ve ark. 2021). val300, train'den problem düzeyinde
  rastgele seçildi. Zaman/belge bölmesi bu veri için geçerli değil.
- Yakın-kopya (8-gram/unigram Jaccard) bu WS'de **koşulmadı**, çünkü test kilitli ve kullanıcı talimatı yalnız
  hash denetimi istiyor. Miras manifestinde bu taramalar bayt düzeyinde **aynı** dosyalar üzerinde yapılmıştı.
  Sonuçları: 8-gram J ≥ 0.8 → 0 çift; unigram J ≥ 0.8 → 0 çift. Eşik altı iki "şablon kardeşi" val300'de
  (train-1314, train-20). Bu bilgi miras kaydıdır; burada yeniden ölçülmedi.
- Bu çalışmada eğitim/ince ayar yok; val yalnız seçim için kullanılıyor.

## Lisans ve etik (V6)
- **Lisans: MIT.** HF API `card_data.license = ['mit']`. Kart metni, revizyon `740312a…`,
  `data/hf_cache/hub/datasets--openai--gsm8k/snapshots/740312a…/README.md` satır 211:
  > "The GSM8K dataset is licensed under the [MIT License](https://opensource.org/licenses/MIT)."
- Ticari kısıt yok (MIT). Telif ve izin bildirimi korunmalı. Makalede atıf: Cobbe ve ark. 2021,
  "Training Verifiers to Solve Math Word Problems", arXiv:2110.14168.
- Kişisel veri yok: insan yazımı, kurgusal ilkokul matematik problemleri. Kartın "Personal and Sensitive
  Information" bölümünde resmî beyan yok ("[Needs More Information]"). Tıbbi veya klinik veri değil.
- **Bilinen etiket hataları:** Vendrow ve ark. 2025 (arXiv:2502.03461, "platinum benchmarks") rastgele 300
  GSM8K sorusu inceliyor. Bunlardan 26'sı belirsiz veya kötü kurulmuş olduğu için çıkarılmış, 1'inin etiketi
  düzeltilmiş (miras literatür çıpası §3.4/§7; K1.5'te bu WS için yeniden doğrulanmalı). Bu çalışmada
  orijinal etiketler **değiştirilmeden** kullanılıyor, bu yüzden doğruluk tavanı %100'ün altında. Test
  doğruluğu > 0.981 çıkarsa kırmızı bayrak sayılır.
- **Test kirliliği:** ministral-8b-2512'nin ön-eğitim verisinde GSM8K test kümesinin olup olmadığı bilinmiyor
  (K1.5'te aranacak). Tüm kollar aynı modeli kullandığı için göreli karşılaştırma bundan daha az etkilenir.
  Makalede kirlilik beyanı yer almalı.

## Literatürle uyum
| Kalem | Literatür / kart | Ölçülen | Uyum |
|---|---|---|---|
| train / test | 7473 / 1319 (konu.md "7,5K / 1,3K") | 7473 / 1319 | EVET |
| Boyut | konu.md "<10 MB" | parquet 2 725 633 bayt (2.6 MiB); HF önbelleği 7.3 MB | EVET |
| Altın cevap biçimi | son satır `#### <sayı>` | ayrıştırılamayan train 0 / test 0 | EVET |
| Lisans | MIT | MIT (kart YAML + metin) | EVET |
| Adım sayısı | HF kartı "2 ile 8 adım" | train satır tabanlı min 2, maks 9 (9 satırlı: 13) | KISMEN. `n_steps` satır sayısı, kartın "adım" kavramıyla birebir aynı değil. Makalede "satır tabanlı adım" diye adlandırılmalı. |
| Miras manifesti (qwen3 kolu) | 7473/1319, val300 seed 20261012, sızıntı 0/0/0 | aynı sayılar; 7/7 veri dosyası sha256 eşit | EVET (test500_ids: yalnız sondaki `\n` farkı) |
| Du ve ark. 2023 protokolü | test'ten 100 problem | tam test1319, seçim val300 | Bilinçli protokol farkı; replikasyon.md'de yazılmalı |

## Belirsizlikler
1. `test500_ids.json` miras dosyasından 1 bayt farklı (sondaki `\n`). İçerik eşit. Düzeltme kararı orkestratörde.
2. Bu revizyonun 2021 GitHub sürümüyle (`openai/grade-school-math`) bayt düzeyinde aynı olup olmadığı doğrulanmadı.
   Parquet'ler resmî LFS hash'iyle eşleşiyor, örnek sayıları tutuyor.
3. Yakın-kopya ve anlamsal parafraz denetimi bu WS'de yapılmadı (test kilitli). Miras sonuçları aynı baytlara ait.
4. Model tarafı kirlilik (üyelik çıkarımı vb.) ölçülmedi; K2 kapsamı dışında.
5. Etiket hatası oranı (26/300 çıkarılan) miras çıpasından aktarıldı; bu WS'nin K1.5 çıpasıyla teyit edilmeli.

## Ek: GSM8K-Platinum eşlemesi (on-kayit-K5 §3.4; 2026-10-21T00:14:34+00:00, `scripts/platinum_eslem.py`)
- Kaynak `madrylab/gsm8k-platinum` @ `e762492455a1cf7967de89f05b6bef72fc713b66` (parquet sha256 `0c466762794c…`, LFS ile eşleşti; lisans mit).
- Kural: NFC + boşluk normalizasyonu, birebir soru eşleşmesi. Platinum 1209 satır → test1319'da eşleşen **1209** (beklenen 1209, fark +0); çıkarılan 110; yeniden etiketli 10; Platinum'da eşleşmeyen satır 0.
- Dosyalar: `splits/test_platinum_ids.json`, `splits/test_platinum_gold.json`, `platinum_eslem.json`. Yalnız id/etiket eşlemesi; model çıktısı yok, doğruluk hesaplanmadı.
