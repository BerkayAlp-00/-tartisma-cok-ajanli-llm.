# Rakip Kurulumu (K3): tek-ajan sıfır-örnekli CoT + SC kontrol havuzu, ministral-8b-2512 (Mistral API)

*rakip-kurucu · 2026-10-20 · bağlayıcı: deney-sozlesmesi.md §K3 (R1–R6), kosum-izleme.md K1/K6*

## 1. Rakip ve kabul görmüş implementasyon (R1)
- **Otoriter rakip:** tek-ajan sıfır-örnekli düşünce zinciri (Kojima ve ark., NeurIPS 2022) ve aynı taban model.
  Prompt yöntemi olduğu için resmî bir "rakip kodu" yok. Kabul görmüş implementasyon iki parçadan kuruldu:
  Kojima tetikleyicisi ("Let's think step by step.") ve Du ve ark.'nın (ICML 2024) resmî GSM8K son-cevap biçimi
  (`\boxed{answer}`, `gsm/gen_gsm.py` satır 45). Debate kolları da aynı biçimi kullanıyor (§8.10 saman adam önlemi).
- **Zorunlu kontrol kolu:** hesaplama-eşleşmiş self-consistency (Wang ve ark., ICLR 2023). Aynı betik `--n-ornek N`
  ile problem başına N bağımsız örnek üretiyor. SC-k (k ≤ N) için ilk k örneğin çoğunluk oyu `predictions.jsonl`'dan
  sonradan hesaplanıyor (`ornek_i` alanı). Özet olarak `val_accuracy_sc1..scN` değerleri de yazılıyor.
- **Referans repo:** `rakip/llm_multiagent_debate` = https://github.com/composable-models/llm_multiagent_debate,
  commit **`9846749350eb917ae5bfaaff4c645fc705b8d3af`** (2025-04-24 14:49:03 −0700, "Update README.md"; etiket yok).
  Repo ağdan klonlandı ve checkout edildi. `git rev-parse HEAD` pin ile aynı, `git status` temiz (0 satır).
  Miras kopyasıyla karşılaştırıldı: `diff -rq --exclude=.git` fark yok. Repo yalnız prompt/protokol referansı olarak
  kullanılıyor; **çalıştırılmıyor ve değiştirilmiyor**, çünkü OpenAI 0.27 API'sine bağlı. Yama gerekmedi, bu yüzden
  `YAMALAR.md` yok.
- **Du repo'sundaki bilinen hatalar (bizde düzeltildi):** `eval_gsm.py::compute_accuracy` ayrıştırılamayan cevabı
  `return 1` ile DOĞRU sayıyor. Bizde bu cevap YANLIŞ sayılıyor ve `none_orani` olarak ayrıca raporlanıyor.
  Ayrıca `parse_answer` negatif sayıyı okuyamıyor; bizim çıkarıcımız okuyor.

## 2. Kurulum (kopyala-çalıştır; WS kökünden)
```bash
cd deney_workspace/11-1-debate-ministral8b
git clone https://github.com/composable-models/llm_multiagent_debate.git rakip/llm_multiagent_debate
git -C rakip/llm_multiagent_debate checkout 9846749350eb917ae5bfaaff4c645fc705b8d3af
git -C rakip/llm_multiagent_debate rev-parse HEAD        # → 9846749350eb917ae5bfaaff4c645fc705b8d3af
# Python ortamı env/KURULUM.md'de (uv venv, Python 3.11.17, httpx 0.28.1). Yeni paket EKLENMEDİ:
uv pip freeze -p env/.venv/bin/python | diff - env/requirements.lock   # → fark yok (2026-10-20)
env/.venv/bin/python -I scripts/test_degerlendir.py      # 22 çıkarma vakası + 4 test → başarısız: 0
# Anahtar: ~/.config/mistral/api_key (600) veya MISTRAL_API_KEY (workspace'e yazılmaz)
# Duman (foreground, ~10 s):
python3 ../../.claude/skills/konudan-makale/scripts/kosum.py --kok $PWD --varyant baseline-duman --seed 0 --asama 1 \
  --etiket "duman" --zaman-siniri-dk 4 -- $PWD/env/.venv/bin/python -I $PWD/scripts/rakip_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
```

## 3. Sürümler ve kimlikler
| Kalem | Değer |
|---|---|
| LLM | Mistral La Plateforme `https://api.mistral.ai/v1/chat/completions`, model **`ministral-8b-2512`** (pinli; `/v1/models`: `max_context_length` 262144, `created` 1792525106; her yanıtın `model` alanı denetleniyor → `n_model_uyumsuz`) |
| Örnekleme | T=0.7, top_p=0.95, max_tokens 4096, `random_seed`, sistem prompt'u yok, thinking yok (tüm kollar `llm_istemci.py` tek kaynaktan) |
| İstemci | bu makine, 2 CPU, GPU yok; Python 3.11.17, httpx 0.28.1; PARALEL 12; istemci içi hız sınırı 170 istek/dk (hesap 188/dk, 625k token/dk) |
| Prompt `cot` | sürüm **cot-v1**, sha1 **`73476251ec553eddd1f3168b26e8ae1c9b796520`** (miras qwen3 koluyla aynı) |
| Diğer şablonlar (bilgi) | critic-genel-v1 `642168c4…`, critic-genel-v2 `179a3ea7…`, solver-revizyon-v1 `ab6a05bd…`, judge-v1 `3a975126…` |
| Değerlendirici | **degerlendir-v1** |
| Veri | `data/splits/val300.jsonl` sha256 `4069142d…c9b4` (HF rev 740312a, seed 20261012); smoke20 = val300[:20] |

Betik sha256 değerleri (2026-10-20, kuyruk yazılırken):
`rakip_kos.py 4f64b6a3…` · `llm_istemci.py a11c033d…` · `degerlendir.py e2d97708…` · `promptlar.py 42ee7cf7…` ·
`kuyruk/k3-baseline.beklenti.json a95ee29c…`. Miras Ollama sürümü `scripts/_miras/rakip_kos_ollama.py` (`bd0dc5b8…`).

**cot-v1 prompt'unun tam metni** (tek user mesajı; `{soru}` = yalnız `question` alanı):
```
{soru}

Let's think step by step. Your final answer should be a single numerical number, in the form \boxed{answer}, at the end of your response.
```

**Cevap çıkarma (degerlendir-v1, ön-kayıtlı):** Kaynak yalnız `content`. Kurallar sırayla uygulanıyor:
(a) son `\boxed{…}` (dengeli süslü parantez; kutuda birden çok sayı varsa sonuncusu, kural adı `boxed_cok_sayi`);
(b) bu yoksa son "final answer / the answer / answer (is|:|=)" ifadesinden sonraki ilk sayı (`answer_is`);
(c) o da yoksa son sayı (`son_sayi`). Boş içerik ve sayısız içerik `pred=None` veriyor ve **YANLIŞ** sayılıyor
(`none_orani`). Normalizasyon: $, binlik virgül, %, `\text{}`, Unicode eksi, `\frac`. Doğruluk ölçütü
|pred − gold| < 1e-6. SC çoğunluk oyunda None oy sayılmıyor; eşitlikte ilk görülen kazanıyor (Du `most_frequent`).

**Sızıntı:** modele giden tek alan `question` (`rakip_kos.py` `model_girdisi`). Çalışma anında her prompt'ta `####`
ve altın çözüm metninin bulunmadığı `assert` ile denetleniyor.
**Test kilidi:** `--split test1319` için hem `--test-kilidi-ac` hem `sonuclar/K5_TEST_KILIDI_ACIK` gerekiyor.
2026-10-20'de iki durum da denendi; ikisi de rc=2 ile reddedildi. Test koşulursa tüm doğruluk türevleri
(acc, ornek_ort, sc-k, alt_grup) `test_kilitli.json`'a gidiyor ve `progress.json`'a doğruluk yazılmıyor.

## 4. Ollama (miras qwen3 kolu) → Mistral API farkları
| Kalem | Miras (qwen3:8b, Ollama) | Bu kol (ministral-8b-2512) | Etki |
|---|---|---|---|
| Arka uç | yerel ağ Ollama 0.40.3, GGUF Q4_K_M | Mistral bulut API, sağlayıcı ağırlıkları (kuantizasyon bilinmiyor) | `quantization` None; makalede beyan |
| Model kimliği | Ollama digest | pinli sürüm id (`model_digest` = `ministral-8b-2512`), yanıt `model` alanı denetleniyor | — |
| Thinking | açık (qwen3 think) | yok (`thinking` = "", `thinking_karakter` 0) | yanıtlar kısa: ort 239 çıktı token (qwen3: ~1180) |
| Bağlam/bütçe | num_ctx 8192, num_predict 7680 | bağlam 262144 (bilgi), max_tokens 4096 | kırpılma riski pratikte yok (duman maks 312 token) |
| Örnekleme | T=0.6, top_k 20, min_p 0 | T=0.7, top_p 0.95 (K1) | aşağıda R3 tablosu |
| Paralellik | 2 slot | 12 iş parçacığı, 170 istek/dk sınırlayıcı | hız sınırı bağlayıcı |
| Ollama'ya özgü metrikler | `vram_orani`, `/api/ps`, `load/eval_duration`, `ollama_surum` | None/0 (kırılmıyor). None değerler `metrics.json`'a yazılmıyor, `rakip_config.json`'da kayıtlı | — |
| Yeni alanlar | — | `none_orani`, `kirpildi_orani`, `ort_cikti_token`, `toplam_token`, `n_429`, `n_model_uyumsuz`, `cagri_per_dk`, `model`, `--offset` | sözleşme |
| Determinizm | aynı seed bit-bit tekrarlanmıyordu | API `random_seed` var ama bit-bit determinizm garanti değil | seed'ler bağımsız örnek etiketi sayılıyor; R5 aşama 3'te `farkli_seedler_farkli` ile sınanıyor |

## 5. Protokol eşleme (R3) ve farklar
| Kalem | Kojima ve ark. 2022 | Du ve ark. 2024 | Model kartı (Mistral) | **Bizim** | Etki / gerekçe |
|---|---|---|---|---|---|
| Prompt | 2 aşama: "Q: X. A: Let's think step by step." + ayrı çağrıda "Therefore, the answer (arabic numerals) is" | "Can you solve… Explain your reasoning." + `\boxed` | — | **Tek aşama:** soru + Kojima tetikleyicisi + Du `\boxed` talimatı, user mesajında | Sohbet API'sinde asistan önekleme yok. 2. aşama yerine biçim talimatı var; dumanda 20/20 yanıt `\boxed` ile çıkarıldı. Kırpılan yanıt YANLIŞ sayılıyor (oran 0). Debate kollarında da aynı kural → simetrik. |
| Çözümleme | açgözlü | API varsayılanı (gpt-3.5, T=1) | **"T < 0.1 önerilir"**, örneklerde T=0.15 | **T=0.7, top_p 0.95** (K1, tüm kollar) | **Olası zayıflatma (saman adam riski):** T=0.7 tek-örnek CoT'u açgözlü/T≈0.1'e göre birkaç puan düşürebilir. Gerekçe: SC ve debate örnek çeşitliliği ister; tüm kollarda tek örnekleme ayarı bu yüzden seçildi (K1). Öneri: K3.5/K4 öncesi teşhis kolu `baseline-t015` (T=0.15, val300 × 1 seed, ~300 çağrı, ~2 dk). Fark büyükse CoT rakibi düşük T ile de raporlanmalı. |
| Çıktı bütçesi | — | — | — | max_tokens 4096 | Duman maksimumu 312 token; kırpılma 0. |
| Cevap çıkarma | tetikleyiciden sonraki ilk sayı | son `{}` → son sayı; ayrıştırılamayan = DOĞRU (hata) | — | son `\boxed` → "answer is" → son sayı; ayrıştırılamayan = YANLIŞ | Du hatası düzeltildi; doğruluğu şişirmez. |
| Değerlendirme kümesi | test | test'ten 100 | — | kapı: **val300** (train'den); test1319 yalnız K5 | Test kilitli. val300'ün uzun-çözüm kuyruğu daha ince (≥6 adım %7.3, train'de %10.0) → hafif yukarı sapma beklenir. |
| Seed | — | — | — | CoT 0,1,2; SC havuzu 9 (örnek seed 9000–9009) | `random_seed` |
| Sistem prompt'u | — | yok | (kart örneklerinde sistem prompt'u var) | yok | Tüm kollarda aynı. |
| SC | — | — | — | N=10 örnek, tek seed (9) | konu.md Bütçe "her kol 3 seed" diyor. Tek havuzdan SC-k (k ≤ 10) alt-örneklenebilir; k=3 için 3 ayrık alt küme mümkün, ama k ≥ 4 için tek replika var. Gerekirse seed 10 ve 11 havuzları eklenebilir (+6000 çağrı, ~35 dk). Karar şefte. |

## 6. Duman sonucu (foreground, damgalı)
| run_id | ayar | sonuç |
|---|---|---|
| `20261020-153825_baseline-duman_s0` | smoke20 × seed 0, CoT | **acc 1.00 (20/20)**, none 0/20, kırpılma 0/20, n_hata 0, 429 yok, n_model_uyumsuz 0; çıktı token ort 239 / maks 312; girdi ort 94; toplam 6667 token; duvar **9.7 s** (20 çağrı, 123.7 çağrı/dk patlama; ort çağrı 3.09 s, maks 6.31 s) |
| `20261020-154055_teshis-sc-yol_s7` | val300[20:22] × N=3, seed 7 (SC + offset kod yolu sınaması) | 6/6 çağrı; seed 7000–7002; sc1–sc3 hesaplandı; 4.2 s. Leaderboard'a "teşhis" olarak düşer, sonuç sayılmaz. |

**Elle denetim (5 örnek: train-20, 6121, 1700, 5345, 6331):** Çıkarılan değer her örnekte modelin son satırındaki
`\boxed{…}` ile aynı ve altın cevaptan bağımsız; beşi de doğru. Yedek kurallar aynı gerçek yanıtlardan `\boxed` silinerek
sınandı: 5/5 `answer_is` ile doğru sayı; "Final Answer" başlığı da silinince 5/5 `son_sayi` ile doğru sayı;
"The answer is $1,234." eklenince 1234 (binlik virgül). Boş içerik → `bos_content`/None; sayısız içerik →
`ayristirilamadi`/None.
**Dikkat:** smoke20 = 1.00, K1 sondasının kaba tahmininden (~0.72, 32 train) belirgin yüksek. Miras qwen3 kolunda da
smoke20 0.95–1.00 çıkmıştı (kolay alt küme). K1 sondasının çıkarıcısı bu değerlendiriciyle aynı değildi; bu fark
val300 ön-uçuşunda (n=60) çözülecek.

## 7. Kuyruk `k3-baseline` (yazıldı, BAŞLATILMADI; şef `kos --kademeli` ile başlatır)
Beklenti dosyası: `kuyruk/k3-baseline.beklenti.json` (15:40:34'te, satırlardan önce yazıldı; sha256 `a95ee29c…`).
Kuyruk paralel = 1 (tek API hesabı, hız sınırı süreç içinde). `--gpu-zorunlu` yok: GPU gerekmiyor, istemci CPU.
`rakip_kos.py` ön kontrolü pinli model API'de yoksa veya kullanımdan kalkmışsa rc=3 döndürüyor.

| Aşama | Varyant | Seed | Komut özü | Çağrı | Süre sınırı | Tahmini süre |
|---|---|---|---|---|---|---|
| 1 duman | `baseline-duman` | 0 | `--split smoke20` | 20 | 5 dk | ~10 s |
| 2 ön-uçuş | `baseline-onucus` | 1, 2 | `--split val300 --offset 0 --limit 60` | 2×60 | 8 dk | ~25 s × 2 |
| 2 ön-uçuş | `sc-havuz-onucus` | 8 | `--split val300 --offset 0 --limit 20 --n-ornek 10` | 200 | 10 dk | ~1.3 dk |
| 3 tam | `baseline` | 0, 1, 2 | `--split val300` | 3×300 | 20 dk | ~2 dk × 3 |
| 3 tam | `sc-havuz` | 9 | `--split val300 --n-ornek 10` | 3000 | 60 dk | ~18–20 dk |

Canlı kural (her satırda): `{"nan_kes":true,"min_adim":20|30|50|100,"alt_sinir":{"val_accuracy":0.3},"sabit_sn":600,"ilerleme_zorunlu_sn":600}`.
`alt_sinir` 0.3 kaba bozulma dedektörü (beklenen ~0.85+; GSM8K'da şans ≈ 0). progress'teki `val_accuracy`, SC'de örnek düzeyinde koşan ortalama.

**Süre tahmini (R6):** toplam **4240 çağrı**. Ölçülen gecikme ort 3.1 s; 12 paralel → ~230 çağrı/dk kapasite, yani
170/dk istemci sınırlayıcısı bağlayıcı. 4240 / 170 ≈ **25 dk** saf hız sınırı; koşum başı açılış/kuyruk ve aşama kapıları
eklenince **~30–35 dk**. Token: çağrı başına ~333 (94 girdi + 239 çıktı) → toplam **~1.4 M token** (dakikada ~57k ≪ 625k
sınırı). Bütçe tavanının (120 000 çağrı / 300 M token) %3.5'i / %0.5'i.
İleriye dönük (bilgi): CoT test1319 × 3 seed ≈ 3957 çağrı ≈ 25 dk; SC N=10 test1319 ≈ 13 190 çağrı ≈ 80 dk.

**Ön-uçuş tasarım gerekçeleri:**
- val300[0:60] smoke20'nin tamamını ve bilinen iki uzun-kuyruk vakasını (train-1700, train-3557) içeriyor; 1/60 çözünürlük.
- İki CoT seed'i var (≥2 seed kuralı). `farkli_seedler_farkli` aşama 2'de yok: 60 problemde iki seed'in aynı doğruluğu
  vermesi şansla ~%10–15 olası, bu da yanlış İHLAL üretir. Kural aşama 3'te (3 × 300) uygulanıyor.
- SC ön-uçuşunda seed 8 kullanılıyor; tam havuzun seed'i (9) kısmen tekrarlanmasın diye.
- Varyant adları ayrı (`baseline-duman`, `baseline-onucus`, `sc-havuz-onucus`): `replikasyon_kapisi.py` yalnız `baseline`
  varyantını topluyor, kısmi kümeler kapıya karışmıyor.

## 8. Replikasyon kapısı için önerilen argümanlar
Literatür çıpası (`notlar/literatur-cipa.md`) bu yazım sırasında yoktu. Mistral model kartında GSM8K değeri yok;
bildirilen en yakın değer Ministral 3 8B Instruct MATH Maj@1 = 0.876. Çıpa ministral-8b için yayımlanmış bir GSM8K değeri
bulursa o kullanılmalı. Bulamazsa şefin K1 kararı uygulanır: kapı "yön/akıl sağlığı" kapısı olur ve makalede beyan edilir.
Bu durum için öneri:
```
python SK/replikasyon_kapisi.py --kok WS --metrik val_accuracy --yon max --lit 0.85 --lit-ust 0.95 --tolerans 0.041 \
  --kaynak "Yayımlanmış ministral-8b-2512 GSM8K değeri yok (Mistral model kartı 2026-10-20: yalnız MATH Maj@1 0.876). Katalog kuralı: tek-ajan CoT kendi ortamında sabitlenir. Aralık: alt 0.85 ≈ MATH 0.876'dan kolay GSM8K için muhafazakâr alt; üst 0.95 ≈ etiket gürültüsü altı (Vendrow ve ark. 2025, arXiv:2502.03461). Tolerans 2×√(0.85·0.15/300)=0.041 (val300 örnekleme SE'sinin 2 katı)"
```
Bu öneri bir "akıl sağlığı" aralığıdır; literatür replikasyonu değildir ve çıpa gelince yeniden yazılmalı.

## 9. Kuyruk sonrası
Kuyruk bitince bu bölüme gerçek toplam süre, seed başına doğruluk ve SC-k eğrisi eklenecek (`kosum.py durum`).


## Not (şef, 2026-10-20, K5 öncesi)
Bu dosyadaki betik sha256 değerleri K3 anına aittir. Sonradan `scripts/promptlar.py`'ye yalnız EKLEME yapıldı (`du_tartisma`, `inatcilik-du-v1`, `critic-blok-du-v1`; mevcut şablon sha1'leri değişmedi) ve `rakip_kos.py`'ye `--sicaklik` bayrağı eklendi (varsayılan davranış aynı). Test anının bağlayıcı sha256 listesi: `sonuclar/K5_TEST_KILIDI_ACIK`.
