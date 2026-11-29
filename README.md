# Çok-Ajanlı Tartışmanın Kazancı Nereden Gelir?

Bu depo, aşağıdaki makalenin deney kodunu, ön-kayıt belgelerini ve özet sonuçlarını içerir:

> ALP, B., ASIL, U. *Çok-Ajanlı Tartışmanın Kazancı Nereden Gelir? Küçük Açık Bir Dil Modelinde GSM8K Üzerinde Eşit Bütçeli Öz-Tutarlılığa Karşı Ön-Kayıtlı Bir Sınama.* (Gönderime hazırlanıyor, 2026.)

**Özet.** Du ve ark.'nın çok-ajanlı tartışmasının tek-ajan düşünce zincirine (CoT) karşı kazancı iki bileşene ayrıldı: ilk tur oyu ve tartışma turu. Her ikisi de aynı çağrı ya da aynı token bütçesini alan öz-tutarlılıkla (SC) karşılaştırıldı. Deney `ministral-8b-2512` modeliyle, GSM8K test kümesinin 1 319 sorusunda, ön-kayıtlı bir protokolle ve üç seed'le yapıldı. Sonuçlar:

- Tartışma CoT'u +0.83 puan geçer; bu farkın tamamı oylamadan gelir (+0.94). Tartışma turunun payı −0.10 puandır.
- Tartışma, eşit bütçeli SC'yi geçmez.
- Bulgu, iki ek modelde (`ministral-3b-2512`, `zai-glm-5-3-flash`) yapılan keşifsel tekrarda da korunur.

---

## İçindekiler

1. [Depo yapısı](#1-depo-yapısı)
2. [Kurulum](#2-kurulum)
3. [Testler](#3-testler)
4. [Ön-kayıt kilidinin doğrulanması](#4-ön-kayıt-kilidinin-doğrulanması)
5. [Deneyleri yeniden koşma](#5-deneyleri-yeniden-koşma)
6. [Analizleri yeniden üretme](#6-analizleri-yeniden-üretme)
7. [Kollar ve dosyalar](#7-kollar-ve-dosyalar)
8. [Ham koşum kayıtları](#8-ham-koşum-kayıtları)
9. [Önemli notlar](#9-önemli-notlar)
10. [Lisans ve üçüncü taraf kodu](#10-lisans-ve-üçüncü-taraf-kodu)
11. [Atıf](#11-atıf)

---

## 1. Depo yapısı

```text
.
├── deney/                      # ana deney (ministral-8b-2512); dosyalar test kilidindeki hâliyle, bayt düzeyinde değişmedi
│   ├── scripts/                # istemci, istemler, değerlendirme, analiz betikleri (+ birim testleri)
│   ├── varyantlar/             # kollar: h01-du-debate … h10-izgara, tur2-ortak (+ kart başına README ve testler)
│   ├── hipotezler/             # ön-kayıtlı kartlar H01–H10 (beklenti, öldürme kuralı, sonuç)
│   ├── notlar/                 # ön-kayıt belgeleri: metrikler, test protokolü (K5), ek kollar, sıcaklık kararı
│   ├── data/                   # GSM8K bölmeleri (val300 kaynağı train.jsonl, test1319), Platinum eşlemesi, veri manifestosu
│   ├── kuyruk/                 # koşum listeleri ve beklenti kayıtları (her koşumun tam komutu)
│   ├── sonuclar/               # analiz çıktıları (md/json/csv), test kilidi kayıtları
│   ├── gunluk/                 # deney günlüğü (zaman çizelgesi)
│   ├── env/                    # requirements.lock, ortam kaydı, kurulum notu
│   └── rakip/KURULUM.md        # Du ve ark. resmî kodunun sabitlenmiş commit'i (kurulumda indirilir)
├── coklu_model/                # çok-model keşifsel tekrarı (3B, GLM)
│   ├── kos_hepsi.sh            # ek modellerde CoT + SC havuzu + H01 koşar
│   ├── analiz_hepsi.sh         # model_analiz.py + tablo_uret.py
│   ├── llm_istemci.py          # deney/scripts/llm_istemci.py ile aynı; model DEBATE_MODEL ortam değişkeninden okunur
│   ├── sonuclar/<model>/model-analiz.json
│   └── tablolar/               # makaledeki Tablo 9–10 (LaTeX)
├── araclar/
│   ├── kurulum.sh              # sanal ortam + Du deposu
│   ├── testleri_kos.sh         # bütün birim testleri (çevrimdışı)
│   └── kilit_dogrula.py        # dosyaları test kilidindeki sha256 özetleriyle karşılaştırır
├── requirements.txt            # = deney/env/requirements.lock
├── SHA256SUMS                  # depodaki her dosyanın özeti
├── CITATION.cff
├── LICENSE
└── UCUNCU_TARAF_LISANSLARI.md   # LangChain ve Hulbert MIT lisans metinleri
```

## 2. Kurulum

Gerekenler: Python 3.11, `git`. `uv` varsa kullanılır, yoksa `venv` ve `pip` ile kurulur. GPU gerekmez; model sağlayıcı arayüzü üzerinden çağrılır.

```bash
bash araclar/kurulum.sh
# → deney/env/.venv  (requirements.lock ile birebir paketler)
# → deney/rakip/llm_multiagent_debate  (Du ve ark., commit 9846749350eb917ae5bfaaff4c645fc705b8d3af)

export MISTRAL_API_KEY=...        # ya da ~/.config/mistral/api_key (izin 600). Anahtar hiçbir çıktıya yazılmaz.
```

| Ayar | Değer | Nerede |
|---|---|---|
| Model | `ministral-8b-2512` (sabitlenmiş sürüm) | `deney/scripts/llm_istemci.py` |
| Örnekleme | T = 0.7, top_p = 0.95, en çok 4 096 çıktı token'ı, sistem istemi yok | `deney/scripts/llm_istemci.py` |
| Hız sınırı | `MISTRAL_RPM` (varsayılan 170/dk), `DEBATE_PARALEL` (varsayılan 12) | ortam değişkeni |
| İstemler | sürüm kimliğiyle sabit (ör. `cot-v1`, `du-construct-message-9846749`) | `deney/scripts/promptlar.py` |

## 3. Testler

```bash
bash araclar/testleri_kos.sh
```

| Test grubu | Gerekenler | Beklenen |
|---|---|---|
| `scripts/test_degerlendir.py`, `h01`, `h02-h03`, `h04`, `h05`, `h06` (6 dosya) | kurulum | GEÇTİ |
| `scripts/test_ek_birlestir.py`, `scripts/test_k5_sarmal_birlestir.py`, `h07`, `h08`, `h10`, `tur2-ortak` (6 dosya) | kurulum + kayıt arşivi (§8) | GEÇTİ |
| `varyantlar/h09-react/test_react.py` | kurulum + kayıt arşivi | 17 alt testin 16'sı geçer |

Kayıt testleri, gerçek koşum kayıtlarındaki mesajları yeniden üretip bayt düzeyinde karşılaştırır. Kayıt arşivi olmadan bu 7 dosya "KALDI" verir; bu bir hata değildir.

`test_react.py` içindeki `kilitli_betikler_degismedi` alt testi, ikinci test penceresi açıkken yazıldı ve açık kilit dosyasını (`sonuclar/K5_TEST_KILIDI_ACIK`) okur. Pencere kapandıktan sonra bu dosya bulunmadığından alt test kalır; aynı sonuç orijinal deney ortamında da alınır. Kilit dosyalarının bütünlüğü §4'teki `kilit_dogrula.py` ile denetlenir.

Paketin bağımsız doğrulaması (2026-11-26): depo temiz bir klasöre kopyalandı, kayıt arşivi açıldı ve testler çalıştırıldı (12/13 dosya geçti, H09 yukarıdaki gibi 16/17). `scripts/kategori_analiz.py` kayıtlardan yeniden çalıştırıldı; çıktısı (`sonuclar/kategori-analiz/`) bayt düzeyinde aynı çıktı.

## 4. Ön-kayıt kilidinin doğrulanması

Test kümesi iki kez açıldı. Her açılışta karar veren betiklerin ve ön-kayıt belgelerinin sha256 özetleri kilit kaydına yazıldı (`deney/sonuclar/K5_TEST_KILIDI_KAPANDI`, `…_2`).

```bash
python3 -I araclar/kilit_dogrula.py
```

Beklenen çıktı `Sonuç: beklenmeyen fark yok` satırıdır. Kilitteki 40 dosyanın 36'sı bayt düzeyinde eşleşir. Kalan 4 dosya, dosyaların içinde belgelenmiş açılış sonrası değişikliklerdir:

| Dosya | Kilit | Neden |
|---|---|---|
| `scripts/promptlar.py` | 1. açılış | ToT (H07) şablonu iki açılış arasında eklendi; bugünkü hâli 2. açılışın özetiyle eşleşir |
| `hipotezler/H07-tot.md`, `hipotezler/H08-tam-mimari.md` | 2. açılış | Kartların "Sonuç (koşumdan SONRA doldurulur)" bölümü koşumdan sonra dolduruldu |
| `notlar/on-kayit-ek.md` | 2. açılış | v1.1 (§11, H09 ReAct) açılıştan sonra ve hiçbir H09 koşumundan önce eklendi (§10 sürüm kaydı) |

Bu nedenle `deney/` altındaki dosyalar yayımlanırken düzenlenmedi: yorum satırları, iç rol adları ve mutlak yollar dahil hepsi kilitlendikleri hâlleriyle duruyor (bkz. §9).

## 5. Deneyleri yeniden koşma

Bütün komutlar `deney/` klasöründen çalıştırılır. Örnekler seed 0 içindir; makalede seed 0, 1 ve 2 kullanıldı. Doğruluk değerleri koşum sırasında ekrana basılmaz.

```bash
cd deney
PY=env/.venv/bin/python

# Doğrulama (val300)
$PY -I scripts/rakip_kos.py --split val300 --seed 0 --out runs/cot-val_s0                                    # CoT
$PY -I scripts/rakip_kos.py --split val300 --seed 9 --n-ornek 10 --out runs/sc-havuz-val_s9                  # SC havuzu (seed 9/10/11)
$PY -I varyantlar/h01-du-debate/varyant_kos.py --split val300 --R 1 --seed 0 --out runs/h01-val_s0           # Du tartışması

# Test (yalnız kilit dosyası varken; k5_test_sarmal doğruluk alanlarını test_kilitli.json'a taşır)
touch sonuclar/K5_TEST_KILIDI_ACIK
$PY -I scripts/k5_test_sarmal.py scripts/rakip_kos.py --split test1319 --seed 0 --test-kilidi-ac --out runs/cot-test_s0
$PY -I scripts/k5_test_sarmal.py scripts/rakip_kos.py --split test1319 --seed 9 --n-ornek 10 --test-kilidi-ac --out runs/sc-havuz-test_s9
$PY -I scripts/k5_test_sarmal.py varyantlar/h01-du-debate/varyant_kos.py --split test1319 --R 1 --seed 0 --test-kilidi-ac --out runs/h01-test_s0
rm sonuclar/K5_TEST_KILIDI_ACIK
```

Makalede koşulan her komutun tam listesi, seed'i ve beklenti kaydı `deney/kuyruk/*.jsonl` dosyalarındadır (`tur1`, `tur2`, `k5-test`, `ek-val`, `ek-test`, `ek-val-react`, `ek-test-react`, `izgara-val`). Diğer kolların çalıştırma örnekleri kendi `varyantlar/<kol>/README.md` dosyalarında bulunur.

**Çok-model tekrarı:**

```bash
MISTRAL_API_KEY=... bash coklu_model/kos_hepsi.sh                    # 3B ve GLM; ya da: ... kos_hepsi.sh <model-kimliği>
bash coklu_model/analiz_hepsi.sh                                     # → coklu_model/sonuclar, tablolar, coklu-ozet.md
```

| Bütçe (makaledeki koşumlar) | Çağrı | Token |
|---|---:|---:|
| 1. test açılışı (CoT + SC havuzu + H01, 3 seed) | 67 269 | ≈ 38.1 M |
| Ana model, proje toplamı | 151 669 | ≈ 144.8 M |
| Ek model başına (CoT + SC havuzu + H01, 3 seed) | ≈ 67 600 | modele göre değişir |

## 6. Analizleri yeniden üretme

| Çıktı (makale) | Komut (`deney/` içinden) | Girdi |
|---|---|---|
| Ana deney, P1–P3, ayrıştırma (Tablo 4–5, Şekil 1–3) | `$PY -I scripts/k5_analiz.py --split test1319 --cot … --sc … --h01 …` | `runs/` (CoT, SC, H01 × 3 seed) |
| Keşifsel kollar E1–E3 (Tablo 6–7) | `$PY -I scripts/ek_analiz.py --split test1319 …` ve `scripts/ek_analiz_h09.py` | `runs/` |
| Soru türü (Tablo 8) | `$PY -I scripts/kategori_analiz.py` | `runs/`, `data/splits` |
| Tur × rol ızgarası (Ek Tablo S6) | `$PY -I scripts/izgara_analiz.py` | `runs/` |
| Kurgusal hata (Ek Tablo S7–S8) | `$PY -I scripts/kurgusal_hata.py`, `kurgusal_hata_ek_test.py`, `kurgusal_hata_h09.py` | `runs/` |
| Çok-model (Tablo 9–10, Ek Tablo S15) | `bash ../coklu_model/analiz_hepsi.sh` | `coklu_model/calisma/*/runs/` |

Ham kayıtlar olmadan da özet sonuçlar incelenebilir: `deney/sonuclar/` (ör. `k5-analiz.md`, `ek-analiz.md`, `kategori-analiz/`, `karar.md`) ve `coklu_model/sonuclar/`. `coklu_model/tablo_uret.py`, özet JSON'lardan makaledeki Tablo 9–10'u bayt düzeyinde aynı üretir.

## 7. Kollar ve dosyalar

| Kod | Kol | Çağrı / problem | Dosya |
|---|---|---:|---|
| L0 | Tek-ajan sıfır-örnekli CoT | 1 | `scripts/rakip_kos.py` |
| SC-k | Öz-tutarlılık, ayrı havuzdan | k | `scripts/rakip_kos.py --n-ornek` |
| H01 (L1, L2) | Du tartışması, N = 3, R = 1 | 6 | `varyantlar/h01-du-debate/` |
| H02 | Seçici tartışma (oybirliği kapısı) | 3 ya da 6 | `varyantlar/h02-h03-hesap/` (H01 kaydından) |
| H03 | Uzunluk tetikli yükseltme | ~1.06 | `varyantlar/h02-h03-hesap/` |
| H04 | Okuma odaklı Critic | 7 | `varyantlar/h04-critic-okuma/` |
| H05 | Judge | 7 | `varyantlar/h05-judge/` |
| H06 | İnatçılık talimatı | 6 | `varyantlar/h06-inatcilik/` |
| H07 | Tek-istem ToT (Hulbert) | 1 | `varyantlar/h07-tot/` |
| H08 | Solver + Critic + Judge | 8 | `varyantlar/h08-tam-mimari/` |
| H09 | ReAct + hesap makinesi (LangChain şablonu) | 1–7 | `varyantlar/h09-react/` |
| H10 | Tur × rol ızgarası (yalnız val300) | 6–30 | `varyantlar/h10-izgara/` |

Her kartın ön-kayıtlı beklentisi, öldürme kuralı ve sonucu `deney/hipotezler/H0x*.md` dosyalarındadır.

## 8. Ham koşum kayıtları

Ham koşum kayıtları (model yanıtları ve problem düzeyindeki kararlar) açık hâlde yaklaşık 1.2 GB tutar ve GitHub'a konmaz. Ayrı bir arşiv olarak yayımlanır:

| Dosya | İçerik | Açılış yeri |
|---|---|---|
| `kayitlar_runs.tar.gz` (≈ 115 MB) | `deney/runs/` (ana model, 158 koşum), `deney/sonuclar/_kuru-kosu*` (analiz betiklerinin kuru koşu çıktıları) ve `coklu_model/calisma/<model>/runs/` (3B, GLM) | depo kökü: `tar -xzf kayitlar_runs.tar.gz` |

Arşiv açıldıktan sonra kayıt testleri (§3) çalışır ve §6'daki analizler yeniden üretilebilir. Arşivin kalıcı bağlantısı (DOI) makale yayımlandığında buraya eklenecektir.

## 9. Önemli notlar

- **Belirlenimlilik:** Mistral arayüzünün `random_seed` parametresi bit düzeyinde belirlenimlilik garanti etmez. Yeniden koşumlar aynı dağılımdan örnek verir ama birebir aynı yanıtları vermeyebilir. Makaledeki sayılar §8'deki kayıtlardan üretilmiştir.
- **Dosyalar düzenlenmedi:** `deney/` altındaki betikler ve belgeler, test kilidindeki özetler doğrulanabilsin diye yazıldıkları hâlleriyle yayımlandı. Bu yüzden bazı dosyalarda mutlak yollar (`/home/ubuntu/...`), iç süreç adları (ör. "K5", "şef") ve kullanılmayan bir koşum yöneticisine (`kosum.py`, `kuyruk.py`) göndermeler bulunur. Betikler bu yönetici olmadan, §5'teki komutlarla doğrudan çalışır.
- **Veri:** GSM8K (MIT lisansı) ve GSM8K-Platinum. `deney/data/` altındaki bölmeler test kilidindeki özetle eşleşir (`data/splits/test1319.jsonl`).
- **Çok-model:** DeepSeek ve `ministral-14b-2512` koşumları API bütçesi bittiği için yarıda kaldı; makaleye ve bu depoya alınmadı.

## 10. Lisans ve üçüncü taraf kodu

Bu depodaki özgün kod MIT lisansıyla yayımlanır (`LICENSE`). Üçüncü taraf parçalar kendi lisanslarıyla gelir ve değiştirilmeden, kaynağıyla birlikte saklanır. Lisans metinleri `UCUNCU_TARAF_LISANSLARI.md` dosyasındadır:

| Parça | Kaynak | Lisans | Kullanım |
|---|---|---|---|
| `varyantlar/h09-react/kaynak/lc_*.py`, `lcc_load_tools.py` | langchain-ai/langchain (0.3.27), langchain-community | MIT | Yalnız okunur; istem parçaları harfiyen karşılaştırılır (`KAYNAK.md`, `SHA1SUMS`) |
| `varyantlar/h07-tot/kaynak/hulbert_README_c508ff76.md` | dave1010/tree-of-thought-prompting | MIT | Tek-istem ToT bloğunun harfiyen kaynağı |
| Du ve ark. tartışma mesajı | composable-models/llm_multiagent_debate | depo lisansı | Depoya konmaz; `araclar/kurulum.sh` sabitlenmiş commit'i indirir |

## 11. Atıf

```bibtex
@article{alp_asil_2026_tartisma,
  author = {ALP, Berkay and ASIL, Ufuk},
  title  = {Çok-Ajanlı Tartışmanın Kazancı Nereden Gelir? Küçük Açık Bir Dil Modelinde {GSM8K}
            Üzerinde Eşit Bütçeli Öz-Tutarlılığa Karşı Ön-Kayıtlı Bir Sınama},
  year   = {2026},
  note   = {Gönderime hazırlanıyor}
}
```
