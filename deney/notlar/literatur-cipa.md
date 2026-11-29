# Literatür Çıpası (K1.5): 11.1 Çok-Ajanlı Tartışma (Debate), GSM8K, `ministral-8b-2512` (Ministral 3 8B Instruct)

*Hazırlayan: literatur-arastirmacisi (çıpa modu) · Erişim tarihi (tüm URL'ler): 2026-10-20*
*Kural: Her sayı kaynağın kendisinden (tablo/bölüm numarasıyla) alındı. Doğrulanamayanlar "DOĞRULANAMADI" ile
işaretlendi. Miras: `../11-1-debate-enhanced-multi-agent-consensus-improving/notlar/literatur-cipa.md` (2026-10-12).
Oradaki künyeler yeniden kontrol edilip devralındı. Qwen3'e özgü kısımlar (Qwen3 raporu, Q4_K_M, thinking)
çıkarıldı ve Ministral 3'e göre yeniden yazıldı. O workspace'teki deney sayıları burada kanıt olarak kullanılmadı.*

Terimler (Türkçe ↔ İngilizce): çok-ajanlı tartışma (multi-agent debate, MAD) · öz-tutarlılık (self-consistency, SC) ·
düşünce zinciri (chain-of-thought, CoT) · sıfır-örnekli (zero-shot) · çoğunluk oyu (majority/plurality vote) ·
hakem (judge) · eleştirmen (critic) · çözücü (solver) · uzlaşı (consensus) · uyumculuk/dalkavukluk (conformity/sycophancy) ·
kurgusal hata (hallucination) · doğru→yanlış dönüşüm (correct→wrong flip) · hesaplama-eşleşmiş (compute-matched) ·
test kirliliği (contamination) · seçici/koşullu tartışma (selective/conditional debate) · seyrek topoloji (sparse topology).

---

## 1. Rakip, yöntem ve protokol: orijinal makaleler ve resmî kod

| Çalışma | Künye (doğrulandı) | Kimlik | Bu çalışmadaki rolü |
|---|---|---|---|
| Sıfır-örnekli CoT (**otoriter rakip**) | Kojima, Gu, Reid, Matsuo, Iwasawa. *Large Language Models are Zero-Shot Reasoners.* NeurIPS 35 (2022), s. 22199–22213 | DOI 10.52202/068431-1613; arXiv:2205.11916 | Tetik: "Let's think step by step." İkinci aşama "Therefore, the answer (arabic numerals) is" (§3, Şekil 2). GSM8K'da zero-shot 10.4'ten zero-shot-CoT 40.7'ye (text-davinci-002; Tablo 1). Cevap temizleme kuralı: tetikleyiciden sonraki ilk sayı (§4). |
| CoT | Wei ve ark., NeurIPS 35 (2022), s. 24824–24837 | DOI 10.52202/068431-1800; arXiv:2201.11903 | Az-örnekli CoT'un atası. |
| Öz-tutarlılık (**zorunlu eşit-bütçe kontrolü**) | Wang, Wei, Schuurmans, Le, Chi, Narang, Chowdhery, Zhou. ICLR 2023 | arXiv:2203.11171 | GSM8K, 40 yol (Tablo 2): PaLM-540B 56.5'ten 74.4'e; code-davinci-002 60.1'den 78.0'a. Örneklenen yol arttıkça doğruluk tutarlı biçimde artıyor (Şekil 2). |
| **Çok-ajanlı tartışma (önerilen yöntemin atası)** | Du, Li, Torralba, Tenenbaum, Mordatch. *Improving Factuality and Reasoning in Language Models through Multiagent Debate.* ICML 2024, PMLR 235:11733–11763 | arXiv:2305.14325; https://proceedings.mlr.press/v235/du24e.html | §1.2'ye bakın. |
| ReAct / ToT | Yao ve ark. ICLR 2023 (arXiv:2210.03629) / NeurIPS 36 (2023) s. 11809–11822 (DOI 10.52202/075280-0517) | — | İkisi de GSM8K'da orijinal değer raporlamıyor. Bu konuda araç kullanmak yasak, bu yüzden araçsız ReAct pratikte CoT'a iner. Kullanılırsa "uyarlama" diye etiketlenmeli. |
| Veri seti | Cobbe ve ark. 2021, arXiv:2110.14168 | HF `openai/gsm8k` (main: train 7473 / test 1319) | Altın cevap son satırda `#### <sayı>` biçiminde. |

### 1.1 Resmî kod deposu (Du ve ark.)
- URL: https://github.com/composable-models/llm_multiagent_debate
- **Pinli commit: `9846749350eb917ae5bfaaff4c645fc705b8d3af`** (2025-04-24, "Update README.md"). GitHub API ile 2026-10-20'de yeniden alındı ve hâlâ `main` HEAD. Önceki iki commit (`28f9681e…` 2023-10-03, `64cf8346…` 2023-09-29) yalnız README değişikliği. Tag yok.
- `gsm/gen_gsm.py` (pinli commit'te doğrulandı): `agents = 3`, `rounds = 2`, `model="gpt-3.5-turbo-0301"`. Sorular `random.seed(0)` ile `random.shuffle` edilip test.jsonl'dan `questions[:100]` alınıyor. Sıcaklık parametresi verilmemiş (API varsayılanı, `n=1`).
  - Döngü `for round in range(rounds)` ve tartışma mesajı `if round != 0` koşuluyla ekleniyor. Yani **`rounds=2`, 1 başlangıç ve 1 tartışma turu demek; soru başına 3×2=6 çağrı**. Ajan yalnız diğer ajanların **son tur** cevabını görüyor (`construct_message(..., 2*round-1)`).
  - Bu sayım Huang ve ark.'nın "MAD tur-2 = 9 yanıt" okumasından farklı (§3.1). **Tuzak:** makalede "tur" sayısı tanımlanırken bütçe hem çağrı sayısı hem token olarak açık yazılmalı.
- `gsm/eval_gsm.py` (pinli commit'te doğrulandı):
  - `parse_answer`: regex `\{([0-9.,$]*)\}` ile son kutudaki içerik alınıyor, ardından `[^0-9.]` siliniyor. Bu adım **eksi işaretini ve kesir çizgisini atar**.
  - Kutu yoksa `solve_math_problems` devreye giriyor: `\d+\.?\d*` ile son sayı, yine işaretsiz.
  - Toplama: `most_frequent` ile çoğunluk oyu; eşitlikte ilk görülen kazanıyor.
  - **Bilinen hatalar:** (i) `compute_accuracy` içinde `if pred_answer is None: return 1` var, yani **ayrıştırılamayan cevap DOĞRU sayılıyor**. (ii) Liste dalında tanımsız `pred_solutions` değişkeni var (NameError). (iii) `__main__` içinde aktif bir `pdb.set_trace()` var.
  - Bizim değerlendiricimizde ayrıştırılamayan cevap **yanlış** sayılır ve oranı ayrıca raporlanır.

### 1.2 Du ve ark. protokolü ve sonuçları (arXiv v1, s. 4–8, 13–14; Tablo 1)
- Ana deneyler 3 ajan ve "2 tur" ile, sıfır-örnekli, gpt-3.5-turbo-0301 üzerinde, **100 GSM8K problemi** üzerinde yapılmış (Ek A.2).
- Başlangıç prompt'u: "Can you solve the following math problem? <Problem> Explain your reasoning. Your final answer should be a single numerical number, in the form \boxed{{answer}}, at the end of your response."
- Tartışma prompt'u: "These are the solutions to the problem from other agents: … Using the solutions from other agents as additional information, can you provide your answer to the math problem? …" (Şekil 15).
- **Tablo 1 (GSM8K, n=100):** Single Agent 77.0±4.2 · Single Agent (Reflection) 75.0±4.3 · Multi-Agent (Majority) 81.0±3.9 · Multi-Agent (Debate) 85.0±3.5.
  - "±" değeri ikiterimli standart hataya karşılık geliyor (√(0.77·0.23/100)=0.042).
  - +8 puanlık fark ≈2 SE; hesaplama eşleştirmesi yapılmamış.

### 1.3 GSM8K cevap çıkarma ve doğruluk protokolü (önerilen, ön-kayda girecek)
1. **Altın cevap:** `####` sonrasındaki sayı. Binlik `,` silinir, float'a çevrilir.
2. **Model cevabı** (yalnız nihai `content`):
   - Önce son `\boxed{...}`; boş değilse ve sayıya çevrilebiliyorsa kullanılır (Du Şekil 15; Zhang ve ark. Ek C.1 "Generate your final answer by the answer is $\boxed{ANSWER}$").
   - Yoksa "The answer is"/"Therefore, the answer" sonrasındaki ilk sayı (Kojima §4 / Wang 2023).
   - Yoksa metindeki son sayı (lm-eval "flexible-extract" eşdeğeri).
   - Eksi işareti, ondalık ve `a/b` kesirleri korunur (Du regex'inin tersine).
3. **Normalizasyon:** `$`, `,`, `%`, sondaki `.` ve birim sözcükleri silinir. Doğru sayılma koşulu |pred − gold| < 1e-6.
4. **Ayrıştırılamayan cevap = yanlış.** Oranı ve `finish_reason=length` oranı her kol için ayrıca raporlanır.
5. **Tek ajan CoT doğruluğu** = problem başına tek örnek (T=0.7) doğruluğu; seed başına raporlanır. **SC** = k örneğin çoğulluk oyu; eşitlikte ön-kayıtlı kural (ör. en erken örnek veya rastgele seed'li seçim).
6. Çıkarıcı hassasiyetinin kanıtı: vLLM tarifinde aynı model için lm-eval GSM8K 5-shot sonuçları flexible-extract **85.60** ve strict-match **84.91** (≈0.7 puan fark; §2.1). Değerlendirici sürümü hash'lenmeli.

## 2. Replikasyon çıpası: Ministral 3 8B Instruct (`ministral-8b-2512`) GSM8K doğruluğu

### 2.1 Bulunan değerler

| # | Kaynak | Model sürümü | GSM8K | Shot / CoT / toplama | Koşul | URL |
|---|---|---|---|---|---|---|
| R1 | **Mistral resmî** (Liu ve ark. 2026, *Ministral 3*, arXiv:2601.08584; HF model kartı) | Ministral 3 8B Base/Instruct/Reasoning | **YOK.** Raporda ve kartta GSM8K satırı yok. | — | Instruct için yalnız MATH maj@1 **87.6** (Tablo 4; kartta 0.876). Base için MATH CoT 2-shot 62.6 (Tablo 2/3). | https://arxiv.org/html/2601.08584v1 · https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512 |
| R2 | **Fu ve ark. 2026**, *Nemotron-Labs-Diffusion*, arXiv:2607.05722, **Tablo 5** (instruct modeller) | "Ministral3-8B Instruct-2512" | **92.42** | Shot sayısı, sıcaklık, örnek sayısı ve seed **belirtilmemiş**. "All models were evaluated in non-thinking mode", AR baseline'lar NeMo-Skills ile (§6.1). | Aynı tabloda Qwen3-8B 92.42, Qwen2.5-7B 91.89. Sütun eşlemesi HTML'den okundu: ilk üç AR sütunu Qwen2.5-7B / Qwen3-8B / Ministral3-8B. Eşleme ham metinde 7 model başlığına karşılık 11 mod etiketi olduğundan kısmen belirsiz, ama ilk üç AR sütunu tutarlı. | https://arxiv.org/html/2607.05722v1 |
| R3 | **vLLM Recipes** (Ministral-3 sayfası, "accuracy verification") | Ministral-3-8B-Instruct-2512 | **85.60 ± 0.97** (flexible-extract) / **84.91 ± 0.99** (strict-match) | **5-shot**, lm-eval `gsm8k` exact_match, CoT'suz (standart lm-eval şablonu). Örnekleme ayarı ve lm-eval sürümü belirtilmemiş. ± = lm-eval stderr (n=1319 ile uyumlu). | Aynı sayfada 3B 77.86/74.45, 14B 87.95/87.64. | https://recipes.vllm.ai/mistralai/Ministral-3-14B-Instruct-2512 |
| R4 | **Hu, Shen, Lakshmipathi 2026**, arXiv:2605.09618, **Tablo 1** | Bedrock `mistral.ministral-3-8b-instruct` | Greedy **90.7** · Vote3 **74.7** · Debate **79.3** · Oracle 95.3 | Greedy: T=0, en fazla 960 token. Vote3: T=0.7, zincir başına en fazla 320 token, 3 çağrı. Debate: 7 çağrı, toplam en fazla 960 token (Tablo 8). top-p=1.0. | **n=150** (GSM8K test, seed 42 ile karıştırılmış). GA verilmemiş, SE ≈ √(0.907·0.093/150)=0.024. Vote3'te 27 problem doğrudan yanlışa geçmiş, 3'ü düzelmiş. Yazarlar nedeni "temperature miscalibration on arithmetic" olabilir diyor, doğrulamamışlar (§4.1). | https://arxiv.org/html/2605.09618v1 |
| R5 | LiteRT Community HF kartı | Ministral-3-8B-Instruct-2512 (bf16 referans; int8/int4 dönüşümleri) | bf16 **95**, int8 97, int4 96 (yüzde, n=100) | Adım adım talimat ve `#### <sayı>` biçimi istenmiş; greedy; en fazla 1024 token; şablonun varsayılan sistem turu dahil. | Test 0–99, n=100 (SE≈2.2). Kart "yalnız tablo içinde karşılaştırılabilir" diyor. **Çıpa için zayıf, yalnız destekleyici.** | https://huggingface.co/litert-community/Ministral-3-8B-Instruct-2512 |
| R6 | Fu ve ark. 2026, **Tablo 8** (base modeller) | Ministral3-8B **Base** | 80.21 | Ayar belirtilmemiş | Instruct değil, bu yüzden çıpa olarak **kullanılmaz**. | aynı |
| — | Bertalanič & Fortuna 2026, arXiv:2605.00914 | "Ministral-3-8B-Instruct" | GSM8K **yok**. GSM-Hard'da tek ajan 24.7±4.9 | T=0.4, top-p=0.95, tur başına 350 token, n=100 | Farklı benchmark ve ağır token sınırı nedeniyle çıpa olarak **kullanılmaz** (§3, §4). | https://arxiv.org/html/2605.00914v1 |
| — | Mistral, *Ministral-8B-Instruct-2410* kartı | **Önceki nesil** Ministral 8B Base (2024-10) | GSM8K maj@8 **64.5** | Base model, maj@8, shot sayısı yok | **Farklı model.** `ministral-8b-2512` ile karıştırılmamalı. Bazı katalog sitelerindeki "GSM8K 64.5" değeri buradan geliyor. | https://huggingface.co/mistralai/Ministral-8B-Instruct-2410 |

**Sonuç:** Resmî (Mistral) GSM8K değeri **yok**. İki bağımsız tam-test değeri var: R2 = 92.42 (0-shot olduğu varsayılıyor ama yazılmamış; non-thinking) ve R3 = 84.91–85.60 (5-shot lm-eval). Küçük örneklemli bir greedy değer R4 = 90.7 (n=150) bu aralığın içinde kalıyor.

### 2.2 Bizim kurulumla protokol farkları (kapı yorumunu belirler)
1. **Sıcaklık.** Mistral model kartı "Use a **temperature below 0.1**" öneriyor. Bizde T=0.7, top-p=0.95. Literatür değerlerinin hepsi greedy ya da düşük sıcaklıkla alınmış (R3'te ayar belirtilmemiş). R4, Ministral'de T=0.7 örneklemenin greedy'ye göre belirgin kayıp verdiğini gösteriyor (Vote3 74.7, greedy 90.7). Ancak bu karşılaştırmada 320 token sınırı ve 3 oy karışıyor, T=0.7 tek-örnek doğruluğu raporlanmamış. Yani **T=0.7 tek-örnek CoT için literatür değeri yok.**
2. **Val kümesi train'den.** val300 GSM8K train'den çekiliyor, literatür değerleri ise test kümesinden. Train örneklerinin SFT verisine girmiş olma riski test kümesinden yüksek. Bu bir çıkarımdır, Ministral 3 raporundaki dekontaminasyon beyanı **DOĞRULANAMADI**. Bu yüzden val'de mutlak değer test literatürünün biraz üstünde çıkabilir.
3. Prompt farkı: sıfır-örnekli Kojima/Du tarzı prompt ile lm-eval 5-shot şablonu ve NeMo-Skills şablonu aynı değil.
4. Token sınırı: bizde max_tokens=4096, R4'te 960/320, R5'te 1024. Bizde kırpılma beklenmez, ama `finish_reason=length` oranı yine izlenmeli.
5. Bağlam (yalnız bağlam, kanıt değil): K1 sondasında train_rest'ten 32 problemde kaba CoT doğruluğu ~0.72 çıktı (konu.md). n=32'de 95% GA kabaca [0.56, 0.88] ve literatür aralığının altında. Aşağıdaki teşhis kuralı bu yüzden önemli.

### 2.3 Replikasyon kapısı: hazır argümanlar

**Birincil (val300 baseline, 3 seed ortalaması):**
```
python replikasyon_kapisi.py --kok <WS> --metrik accuracy --yon max \
  --lit 0.849 --lit-ust 0.924 --tolerans 0.036 \
  --kaynak "Ministral-3-8B-Instruct-2512 GSM8K: vLLM Recipes lm-eval 5-shot strict 84.91 / flexible 85.60 (n=1319; recipes.vllm.ai, erişim 2026-10-20); Fu ve ark. 2026 (arXiv:2607.05722) Tablo 5: 92.42 (NeMo-Skills, non-thinking); destekleyici: Hu ve ark. 2026 (arXiv:2605.09618) Tablo 1 greedy 90.7 (n=150). Mistral resmî GSM8K değeri yok."
```
- **Aralık [0.849, 0.924]:** alt sınır bağımsız tam-test değerlerinin en düşüğü (R3 strict), üst sınır en yükseği (R2).
- **Tolerans 0.036:** 2×√(p(1−p)/300), p = aralık ortası 0.887 için 2×√(0.887·0.113/300) = 2×0.0183 = **0.0366 ≈ 0.036** (val300'de tek koşunun ikiterimli SE'sinin 2 katı).
  - 3 seed aynı 300 problemi kullandığı için seed ortalaması problem-düzeyi varyansı azaltmaz, bu yüzden tek-koşu SE'si kullanıldı.
  - Bu tolerans R3'ün bildirdiği stderr'in (0.97–0.99 puan) yaklaşık 3.7 katı. Prompt, shot ve sıcaklık farkları için ek pay bırakılmadı, bunlar SARI bandına bırakıldı.
- Betik kuralına göre bantlar:
  - **YEŞİL:** [0.813, 0.960]
  - **SARI:** [0.777, 0.813) ∪ (0.960, 0.996]
  - **KIRMIZI:** < 0.777 veya > 0.996

**Test1319 (K5, bir kez) için aynı aralık, test tolerans değeriyle:** `--tolerans 0.017` (2×√(0.887·0.113/1319)=0.0175). YEŞİL bandı [0.832, 0.941] olur.

**Teşhis kuralı (öneri, ön-kayda yazılmalı):** Baseline KIRMIZI-alt ya da SARI-alt çıkarsa (<0.813), ilk olasılık T=0.7'nin bu modelde doğruluğu düşürmesidir (§2.2-1). Kurulum hatasıyla ayırmak için:
1. **train_rest'ten** (val'e dokunmadan) 300 problemde T=0 (greedy), aynı prompt ve aynı çıkarıcıyla 1 koşu yapılır. Bu yalnız teşhis koşusudur, rapora protokol değişikliği olarak girmez.
2. Greedy ≥ 0.849 ise ve T=0.7 daha düşükse kurulum sağlamdır. Fark "sıcaklık protokol farkı" olarak belgelenir. Şef SARI/KIRMIZI kararını bu belgeye dayanarak verir.
3. Greedy de < 0.813 ise çıkarıcı, prompt şablonu, sistem prompt'u ve ayrıştırılamayan/`length` oranı incelenir.

**"Literatürden belirgin iyi" (görülmemiş-iyi) baseline eşiği: > 0.960.** Gerekçe:
- (i) Tam-test bağımsız değerlerin en yükseği 92.42. 95/100 değeri n=100 ve greedy ile alınmış.
- (ii) GSM8K-Platinum dataset kartı: 1319 test sorusundan **110'u belirsiz/kötü kurulmuş diye çıkarılmış, 10'u yeniden etiketlenmiş** (≈%9 sorunlu). Orijinal etiketlerle ≥%96, 8B bir modelde T=0.7 altında beklenmez.
- (iii) Bu eşik aşılırsa önce sızıntı (altın `####` satırının prompt'a girmesi), split karışması (val/test), esnek eşleştirme hatası ve train-ezber etkisi (§2.2-2) aranır.

## 3. Eşit hesaplama bütçesinde tartışma ve SC literatürü (etki büyüklükleri)

Δ değerleri puan (pp) cinsinden ve kaynak tablolardan hesaplandı. "Eşit bütçe" kaynakta açıkça eşleştirildiyse belirtildi.

| Çalışma | Model (boyut) | Benchmark (n) | Debate − CoT/tek | Debate − SC/oy | Bütçe eşleşmesi | Kaynak yeri |
|---|---|---|---|---|---|---|
| **Huang ve ark. 2024** (ICLR; arXiv:2310.01798) | gpt-3.5-turbo-0301 | GSM8K | MAD tur-2 83.0 − Standart 76.7 = **+6.3** | 9 yanıtta 83.0 − SC-9 88.2 = **−5.2**; 6 yanıtta 83.2 − 85.3 = **−2.1** | Yanıt sayısı eşit | Tablo 7; §4 "Multi-Agent Debate does not Outperform Self-Consistency" |
| **Choi, Zhu, Li 2025** (NeurIPS spotlight; arXiv:2508.17536) | Llama3.1-8B-Instruct | GSM8K (300), N=5, T=1.0, top-p 0.9, 512 token | Merkeziyetsiz MAD (T=2) 0.7933 − tek 0.7393 = **+5.4** | 0.7933 − oy 0.8733 = **−8.0**; seyrek −6.0; merkezi −23.3 | Oy N=5 örnek kullanıyor, MAD daha fazla çağrı kullanıyor. Oy daha **ucuz** olduğu halde önde. | Tablo 1 |
| Choi ve ark. 2025 | Qwen2.5-7B-Instruct | GSM8K (300) | 0.8867 − 0.8713 = **+1.5** | 0.8867 − 0.9400 = **−5.3**; seyrek −3.7; merkezi −21.0 | aynı | Tablo 1. Teori: tartışma inançlar üzerinde martingale, "debate alone does not improve expected correctness". |
| **Zhang ve ark. 2025** (arXiv:2502.08788v3) | Llama3.1-8B-Instruct | GSM8K (1319), T=1, top-p=1, 3 tekrar | SoM (Du) 63.87 − CoT 80.13 = **−16.3**; ChatEval 81.13 − 80.13 = **+1.0**; MP 47.60 (**−32.5**); AgentVerse 5.47 | SoM − SC 79.53 = **−15.7**; ChatEval − SC = **+1.6** | MAD için 6 LLM çağrısı (§3.1). SC örnek sayısı tabloda yazmıyor (DOĞRULANAMADI). | Tablo 6 (Ek D) |
| Zhang ve ark. 2025 | GPT-4o-mini | GSM8K (1319) | SoM 94.93 − CoT 93.60 = +1.3 | SoM − SC 95.67 = **−0.7** | aynı | Tablo 3. Şekil 6: SC token başına daha verimli. |
| Zhang ve ark. 2025 | Llama3.1-70B / Claude-3.5-Haiku | GSM8K | 70B: SoM 88.27 − CoT 92.07 = −3.8 · Haiku: 86.87 − 85.84 = +1.0 | 70B: SoM − SC 83.20 = +5.1 (bu modelde SC CoT'un altında) · Haiku: 86.87 − 90.27 = −3.4 | aynı | Tablo 7, Tablo 8 |
| **Hu ve ark. 2026** (arXiv:2605.09618) | **Ministral 3 8B Instruct** | GSM8K (150) | Debate 79.3 − greedy 90.7 = **−11.4** | Debate − Vote3 74.7 = **+4.6** | Token sınırı eşit (960), çağrı sayısı 7'ye 3. Vote3 zincir başına 320 token ile kısıtlı. | Tablo 1, 8 |
| Hu ve ark. 2026 | Llama 3.1 8B Instruct | GSM8K (150) | 60.7 − 81.3 = **−20.6** | 60.7 − 83.3 = **−22.6** | aynı | Tablo 1 |
| **Wynn, Satija, Hadfield 2025** (arXiv:2509.05396) | 3×Llama-3.1-8B / 3×Mistral-7B-Instruct-v0.2 | GSM8K (100 × 5 seed), T=2 tur | — | Tartışma sonrası oy − tartışma öncesi oy: Llama **−3.4** (87.6→84.2); Mistral-7B **+2.8** (43.6→46.4); 2 Llama + 1 Mistral **−6.8** | Aynı ajanların ilk-tur oyu ile kıyas | Tablo 1 |
| **Bertalanič & Fortuna 2026** (arXiv:2605.00914) | **Ministral-3-8B-Instruct** | **GSM-Hard** (100), N=10, R=3, T=0.4 | Debate 20.7 − zero-shot 24.7 = **−4.0**. Turlara göre 27.7 → 18.3 → 20.7. | Öz-düzeltme 48.3: debate − öz-düzeltme = **−27.6** (p<0.001). Tur başına 1024 token ile fark 3.3 puana iniyor (Ek J). | Token: debate 23 816, öz-düzeltme 10 707 / problem | Tablo 1, Ek B, Ek J |
| **Wang ve ark. 2024** (ACL; s. 6106–6131) | ChatGPT-3.5 | GSM8K (100) | Gösterimsiz: Debate-3 78 − tek 69 = +9. Gösterimli: Debate-3 81 − tek 83 = **−2** | — | — | Tablo 2. Güçlü prompt'lu tek ajan MAD'e eşit. |
| **Smit ve ark. 2024** (ICML; PMLR 235:45883–45905) | GPT-3.5 (+GPT-4, Mixtral) | MedQA/PubMedQA/MMLU vb. (**GSM8K yok**) | — | MAD, SC/ensembling'i güvenilir biçimde geçmiyor; hiperparametreye duyarlı | — | Tablo 2 (MedQA: SC 0.60, SoM 0.64) |
| **Li ve ark. 2024** (Findings EMNLP; s. 7281–7294) | GPT-3.5 | GSM8K (100), 6 ajan | MAD 84.5 − CoT 77.5 = +7.0 | MAD 84.5 − SC 80.0 = **+4.5**; seyrek D=3/5 86.5 (+6.5) | SC örnek sayısı belirtilmemiş | Tablo 2 |
| **Yang ve ark. 2025** (arXiv:2505.22960) | Qwen2.5-3B | MATH500, 16 üretim eşit | — | MAD(2×8) 69.2, (4×4) 71.3, (8×2) 72.0; SC-16 72.1 → **−2.9 ile −0.1** | 16 üretim eşit | Tablo 1 |

**Özet etki aralığı (7–8B, GSM8K, eşit ya da daha düşük SC bütçesi):** debate − SC ∈ **[−8.0, +1.6]** puan (Choi Llama/Qwen, Zhang Llama-8B SoM/ChatEval, Wynn Llama). Merkezi değer yaklaşık −3 ile 0 arasında. Pozitif uç yalnız ChatEval/Llama-8B'de görülüyor (+1.6, 3 tekrar). İki istisna dışarıda tutuldu:
- Li 2024 (+4.5): GPT-3.5, n=100, SC örnek sayısı belirsiz.
- Hu 2026 (+4.6, Ministral): n=150; SC kolu 320 token sınırı ve T=0.7 nedeniyle greedy'nin 16 puan altında, yani bozulmuş bir SC.

debate − CoT (tek ajan) için 7–8B'de aralık **[−20.6, +5.4]**.

**Ministral'e özgü uyarı:** Elimizdeki iki Ministral 3 8B çalışmasında da (R4 GSM8K, Bertalanič GSM-Hard) tartışma **tek-ajan baseline'ın altında** kalıyor (−11.4 ve −4.0). Bertalanič'e göre Ministral "most severe case of peer-induced degradation" gösteriyor: GSM-Hard'da vulnerability %55.5'ten %70.0'e çıkıyor (Tablo 2), oracle gap 32.3 puan (Tablo 3). İki çalışmanın da token sınırı dar (320–350 token). Bizde max_tokens=4096 olduğundan bu kanıtın ne kadar aktarılabileceği belirsiz.

### 3.1 Hipotez kartları için "beklenen etki" ve "görülmemiş kadar iyi" eşiği önerisi
- **Beklenen etki** (Solver/Critic/Judge ve eşit bütçeli SC, test, 3 seed, eşleştirilmiş): **−5 ile +2 puan**, en olası değer ≈ −1 ile 0. Debate − CoT için beklenti **−3 ile +6 puan**. Bunun büyük kısmı örnekleme/oy etkisinden gelir, tartışmaya özgü katkı değildir.
- **Görülmemiş-iyi eşikleri** (`beklenti.json` `tavan`; aşılırsa zorunlu teşhis, otomatik ret değil):
  - `debate − sc_esit_butce` > **+3.0** puan. Gerekçe: 7–8B GSM8K'da eşit/kontrollü bütçede bildirilen en yüksek değer +1.6 (Zhang Tablo 6). +3, bunun yaklaşık 2 katı ve test1319 eşleştirilmiş farkta ≈2 SE. K5-A eşiği (+2) bu tavanın altında kalıyor, yani A sonucu teşhis gerektirmeden mümkün.
  - `debate − cot` > **+8.0** puan. Gerekçe: 7–8B'de bildirilen en yüksek değer +5.4 (Choi Llama-8B). Du'nun +8'i GPT-3.5 ile n=100'de. T=0.7'de SC−CoT büyük olabileceğinden (Choi'de oy − tek: Llama +13.4, Qwen +6.9) bu tavanı SC−CoT'tan bağımsız okumak yanlış olur. Bu yüzden asıl bağlayıcı kural yukarıdaki SC kuralıdır.
  - `sc − cot` > **+14** puan. Gerekçe: Choi Llama-8B'de 5 oy ile +13.4 (T=1.0).
  - `hakem − cogunluk_oyu` > **+1.5** puan (§4d).
  - Tur artışı başına > **+2.0** puan (§4a).

## 4. Strateji listesindeki manipülasyonlar: literatürde bildirilen etkiler

| Manipülasyon | Literatür (koşul) | Beklenti (bizim kurulum) | Tavan / denetim eşiği |
|---|---|---|---|
| **(a) Tur sayısı** | Choi Tablo 1, merkeziyetsiz MAD, T=2/3/5: Qwen2.5-7B 0.8867/0.8533/0.8333 (T=2'den 5'e −5.3); Llama-8B 0.7933/0.7933/0.7800 (−1.3). Bertalanič, Ministral GSM-Hard: R1 27.7 → R2 18.3 → R3 20.7. Zhang Şekil 3a: GSM8K'da SoM 2/3/4 turda CoT çevresinde küçük farklar (şekilden, sayı yok). Du s. 7: aritmetikte 4 turun üstünde benzer başarım (GSM8K değil). | 1 tartışma turu ≈ 0. Turlar arttıkça düz ya da negatif (uyum/yayılma). | Herhangi bir tur artışından > +2.0 puan (val) → denetim. |
| **(b) Rol prompt'ları / Critic** | Zhang Tablo 6 (Llama-8B): MP (melek/şeytan ve hakem) 47.60, CoT 80.13 (−32.5); AgentVerse (çözücü, eleştirmenler, değerlendirici) 5.47. ChatEval (General Public/Critic/Scientist) 81.13 (+1.0). iMAD (AAAI 2026, s. 29403–29411; Gemini 2.0 Flash, GSM8K) Tablo 2: MAD, tek ajanın yanlışlarının %19.1'ini düzeltiyor, doğrularının %14.0'ını bozuyor. Wang 2024: "Wrong Answer Propagation" en yaygın hata. Choi Tablo 2: çoğunluğa yönlendiren MAD-Conformist/Follower GSM8K'da vanilla'yı +3.3/+4.3 geçiyor (Qwen-7B, T=2) ama oyun (0.94) altında kalıyor. | Critic, C→W'yi artırma riski taşıyor (Ministral vulnerability yüksek). Net etki −3 ile +1. | Critic/Judge kolunun eşit-bütçe SC'yi > +3 geçmesi → denetim (§3.1). |
| **(c) Uzlaşı kuralı: çoğunluk oyu ve hakem** | Choi Tablo 1: merkezi MAD (tek hakem/toplayıcı) 7–8B'de oyun **21–23 puan** altında (Qwen 0.7300 / 0.9400; Llama 0.6400 / 0.8733). Zhang: hakemli MP ve AgentVerse en kötüler arasında. Kaesberg (Findings ACL 2025, s. 11640–11671): akıl yürütme görevlerinde oylama protokolleri uzlaşı protokollerine göre +%13.2, bilgi görevlerinde uzlaşı +%2.8 (özet; GSM8K yok). Wang 2024: "Judge Mistake". Liang 2024: hakem tarafsız olmayabilir. Hu 2026: tartışma kolunda moderatör T=0 ile karar veriyor. | Çoğunluk oyu ≥ hakem. Hakem −1 ile −10 puan zarar verebilir. | Hakem − oy > +1.5 puan → denetim (altın cevap sızıntısı, hakem prompt'unda ipucu). |
| **(d) Heterojen ajanlar** (aynı model, persona/rol çeşitliliği) | Choi Tablo 4 (Qwen2.5-7B, persona): oy 0.9367, MAD T=2 0.8033, seyrek T=2 0.8900. Persona çeşitliliği MAD'i oyun üstüne taşımıyor. Model çeşitliliği (kapsam dışı): Wynn "Diverse" +3.4 (86.8→90.2); Zhang Tablo 4 (heterojenlik) ve ReConcile (çeşitli LLM'ler) kazancı model çeşitliliğine bağlıyor. Yang 2025: matematikte çeşitlilik az fayda sağlıyor. | Tek model ve persona ile ≈0 ±1. | Persona-yalnız kazanç > +1.5 puan → denetim. |
| **(e) Seyrek topoloji** | Choi Tablo 1: seyrek − merkeziyetsiz (T=2) Qwen +1.7, Llama +2.0. Ama ikisi de oyun altında. Li 2024 Tablo 2 (GPT-3.5, n=100, 6 ajan): D=3/5 86.5 ve tam bağlı 84.5 (+2.0, maliyet −%29.1); D=2/5 84.5 (−%43.6 maliyet). | 3 ajanlı Solver/Critic/Judge'da topoloji ekseni dar. ±1 puan, asıl kazanç maliyette. | > +2.5 puan → denetim. |
| **(f) Seçici/koşullu tartışma** | Hu 2026 (Ministral 3 8B dahil): oy-entropisi eşiği tek başına en iyi sabit protokolün yalnız "directionally" önünde, GA'lar sıfırı içeriyor. Tartışmanın işe yaradığı 47 örneğin 31'i oyun oybirliğiyle **yanlış** olduğu durumlarda (özet), yani entropi kapısı bu durumları yakalayamaz. DOWN (Eo ve ark. 2025, arXiv:2504.05047): güven eşiği ile tartışmayı atlıyor; GSM8K yok. StrategyQA Llama-3.3-70B'de DOWN-Vote 82.53 / tek CoT 80.35 / Debate 80.35, ortalama 1.07 çağrı (Tablo 2). iMAD (GSM8K, Gemini 2.0 Flash): tek CoT 71.3, tam MAD 76.4, iMAD 84.8; token 618 / 3446 / 1025. | Maliyeti düşürür. Doğruluk etkisi ≈ SC'ye yakın, en fazla +1. Oybirliğiyle-yanlış durumlar ulaşılamaz kalır. | Seçici debate − SC > +3 → denetim. |
| **(g) SC k değeri** | Wang 2023 Şekil 2: yol sayısıyla tutarlı artış. Huang Tablo 7: SC-3/6/9 = 82.5/85.3/88.2 (GPT-3.5). Zhang Şekil 6: GSM8K'da SC token arttıkça doygunlaşıyor. Hu 2026: **Ministral'de T=0.7 Vote3 (320 token) 74.7, greedy 90.7**. | T=0.7 tek örnek CoT düşük çıkarsa SC kazancı büyük olabilir (+3 ile +10). Eşleştirme **token** bazında yapılmalı. | SC − CoT > +14 → denetim. |

## 5. Kurgusal hata (hallucination) oranı: GSM8K için ölçülebilir tanımlar

### 5.1 Literatürdeki operasyonelleştirmeler
- **ROSCOE** (Golovneva ve ark., ICLR 2023, arXiv:2212.07919) Tablo 2 hata tipolojisi:
  - *Hallucination*: "Information is not provided in the problem statement and is irrelevant or wrong".
  - *Factuality*: nicelik veya nesne bilgisinin girdiyle uyuşmaması.
  - *Arithmetic*: "Error in math calculations".
- **Huang ve ark. hallucination taksonomisi** (ACM TOIS, DOI 10.1145/3703155; arXiv:2311.05232 §2.3): *faithfulness* alt türleri olarak **context inconsistency** ve **logical inconsistency** ("internal logical contradictions, often observed in reasoning tasks").
- **ProcessBench** (Zheng ve ark., ACL 2025, arXiv:2412.06559): adım-düzeyi hata = "the earliest step that contains an error". Eleştirmen LLM'lerin bu tür hataları yakalaması sınırlı, bu yüzden LLM-hakemli hata ölçümü güvenilmez.
- **Tartışmaya özgü ölçüler:**
  - Bertalanič & Fortuna 2026 §3.5: *Vulnerability* = P(yanlış_t | doğru_{t−1}); *Recovery* = P(doğru_t | yanlış_{t−1}); *Modal Sycophancy*; *Oracle Gap* = havuzda doğru cevap var mı ile takım doğruluğu arasındaki fark.
  - iMAD Tablo 2: C→W %14.0, W→C %19.1 (GSM8K).
  - Bertalanič Tablo 7, Ministral debate R3 (GSM-Hard): ortalama güven 98.1, doğruluk %14.4. Yani **aşırı güven** ayrı bir ölçü olabilir.

### 5.2 Ön-kayıt için önerilen tanımlar
- **H-ana: Tartışma kaynaklı doğru→yanlış dönüşüm oranı (C→W).** Solver'ın ilk cevabı doğruyken nihai sistem cevabının yanlış olduğu problemlerin oranı. Eşleniği W→C. Ek ölçüler:
  - Oracle gap: herhangi bir ajan/turda doğru cevap üretildiği halde nihai kararın yanlış olduğu problemlerin oranı.
  - Critic yanlış alarmı: doğru çözümü "hatalı" diye işaretleme oranı.
  - Judge yanlış onayı: yanlış cevabı onaylama oranı.
  - Tamamen otomatik (altın cevapla hesaplanır), seed başına raporlanır, Bertalanič ve iMAD ile doğrudan karşılaştırılabilir.
- **H-1: Dayanaksız sayısal öncül oranı** (ROSCOE Hallucination/Factuality ile Huang context inconsistency'nin uyarlaması).
  - Nihai metindeki `a op b = c` ifadelerinin işlenenleri regex ile çıkarılır.
  - Bir işlenen dayanaklı sayılır eğer: (i) soruda geçiyorsa (rakam veya ön-kayıtlı sözcük-sayı sözlüğü), (ii) aynı çözümde daha önce hesaplanmışsa, ya da (iii) ön-kayıtlı sabit listesindeyse (0, 1, 2, 7, 10, 12, 24, 60, 100, 365, 52, %…).
  - Metrik: en az bir dayanaksız işlenen içeren çözümlerin oranı, doğru/yanlış cevaba göre ayrı.
  - Sözlük ve sabit listesi, K3 öncesinde train_rest'ten 30 örnekle elle kalibre edilip dondurulur. Elle denetlenen örneklemde kesinlik/duyarlılık raporlanır.
- **H-1b: Aritmetik hata oranı** (ROSCOE Arithmetic). `a op b = c` Python ile yeniden hesaplanır; |c − gerçek| > 1e-6·max(1,|gerçek|) ise hata sayılır.
- **H-2 (ek): Aşırı güven.** Yalnız ajanlardan güven skoru istenirse kullanılır. Yanlış cevaplardaki ortalama güven ve doğru/yanlış güven farkı raporlanır (Bertalanič Tablo 7–8 ile karşılaştırılır).
- LLM-hakemli adım doğrulama, aynı modelle **önerilmez** (ProcessBench, kendi-tercih yanlılığı). En fazla elle etiketlenmiş küçük bir alt kümede κ ile ek analiz olarak kullanılabilir.

## 6. Bilinen tuzaklar

1. **Örnekleme bütçesi eşitsizliği.** Alan-protokolleri §11 bunu zorunlu tutuyor. 3 ajanlı ve R turlu tartışma Du repo'sunda soru başına 3R çağrı (R=2 → 6). Judge eklenirse +1. SC kontrolü hem çağrı hem **toplam token** (girdi+çıktı) bazında eşleştirilmeli, çünkü tartışma girdi tokenı O(N×K) büyüyor (Bertalanič Tablo 4: Ministral'de 20 432 prompt + 3 384 çıktı token/problem).
2. **Tur tanımı belirsizliği.** Du kodunda `rounds=2` 1 tartışma turu demek. Huang ve ark. "round 2"yi 9 yanıt olarak sayıyor. Makalede tanım açık yazılmalı.
3. **Ministral ve sıcaklık.** Model kartı T<0.1 öneriyor. Hu 2026'da T=0.7 oylama greedy'nin 16 puan altında kaldı (320 token sınırıyla birlikte). T=0.7 tek-örnek CoT baseline'ı literatürün altında kalabilir; teşhis kuralı §2.3'te. Tüm kollar aynı T ile koşulur.
4. **Uyum ve peer-kaynaklı bozulma.** Ministral, Bertalanič'te en kötü peer-kaynaklı bozulmayı gösteren model (vulnerability %70, MMLU-Hard'da modal sycophancy %80.5). C→W ve W→C ayrı raporlanmalı.
5. **Format çöküşü ve token sınırı.** Bertalanič Ek J'de 350 token sınırında Ministral çıktılarının %82.2'si geçersiz oldu (MMLU-Hard), sınır 1024'e çıkınca debate–öz-düzeltme farkı 26.3'ten 3.3 puana indi. Bizde 4096 sınırı var, yine de `finish_reason=length` ve ayrıştırılamayan oranı kol başına raporlanmalı.
6. **Cevap ayrıştırma.** Du repo'su ayrıştırılamayanı doğru sayıyor ve eksi işaretini atıyor. lm-eval strict ve flexible arasında aynı modelde ≈0.7 puan fark var (vLLM Recipes). Çıkarıcı sürümü sabitlenmeli.
7. **Veri kirliliği.**
   - GSM1k (Zhang ve ark., NeurIPS 2024 D&B, arXiv:2405.00332): bazı model ailelerinde %8'e varan düşüş.
   - GSM-Symbolic (ICLR 2025, arXiv:2410.05229): sayı değişimine ve ilgisiz cümleye duyarlılık.
   - GSM-Plus (Li ve ark., ACL 2024, s. 2961–2984, DOI 10.18653/v1/2024.acl-long.163): 8 pertürbasyon tipi; GSM8K'da çözülen problemler pertürbasyonla bozuluyor.
   - Ministral 3 raporunda GSM8K dekontaminasyon beyanı **DOĞRULANAMADI**.
   - val300'ün train'den gelmesi ezber riskini artırır (§2.2-2). Kollar arası **göreli** karşılaştırma bundan daha az etkilenir, ama tavan etkisi büyür. İsteğe bağlı sağlamlık eki: GSM-Plus/GSM1k alt kümesi (kapsam onayı gerekir).
8. **Etiket hataları.** Vendrow ve ark. 2025 (arXiv:2502.03461) Tablo 2: 300 GSM8K sorusundan 26'sı kötü/belirsiz, 1'i yanlış etiketli. GSM8K-Platinum kartı: tam testten 110 soru çıkarılmış, 10'u yeniden etiketlenmiş (1209 soru kalmış). Öneri: K5'te test sonuçları ayrıca **Platinum alt kümesinde** raporlanabilir. Val (train) için böyle bir temizlik yok.
9. **API belirlenimsizliği ve sürüm.** Pinli `ministral-8b-2512` kullanılmalı, `-latest` kullanılmamalı. Bedrock'ta model kimliği `mistral.ministral-3-8b-instruct` (Hu 2026) farklı bir servis. Mistral API'de `random_seed` ile bit-bit tekrar üretilebilirlik garantisi **DOĞRULANAMADI**. Seed başına sonuçlar ve tekrar farkı ölçülmeli.
10. **Sistem prompt'u.** HF kartı/şablonu varsayılan bir sistem turu içeriyor (LiteRT kartı bunu kullandığını belirtiyor). API'nin varsayılan bir sistem prompt'u ekleyip eklemediği **DOĞRULANAMADI**. Tüm kollarda aynı, açık sistem mesajı kullanılmalı.
11. **Saman adam rakip.** Tek-ajan CoT, ajanlarla aynı prompt gövdesi, sıcaklık ve max_tokens ile koşulmalı (Wang 2024: güçlü prompt'lu tek ajan MAD'e eşit).
12. **Küçük örneklem.** Du, Li, Wang 2024, Wynn (n=100) ve Hu (n=150) değerlerinin SE'si 2.4–4.2 puan. Bizim val300'de 2×SE ≈ 3.6, test1319'da ≈ 1.75. Durma kuralındaki +2.0 eşiği val300'de 1 SE'nin biraz üstünde, bu yüzden eşleştirilmiş McNemar şartı gerekli.
13. **İstatistik.** Problem-düzeyi eşleştirilmiş McNemar ve bootstrap (Dror ve ark. 2018, ACL s. 1383–1392). Seed ve problemle iki-düzeyli bootstrap (Miller 2024, arXiv:2411.00640). Çoklu karşılaştırmada Holm.

---

## Kaynak listesi (URL + erişim tarihi 2026-10-20)
- Du ve ark.: https://arxiv.org/abs/2305.14325 · https://proceedings.mlr.press/v235/du24e.html
- Du repo: https://github.com/composable-models/llm_multiagent_debate · https://api.github.com/repos/composable-models/llm_multiagent_debate/commits?per_page=3 · https://raw.githubusercontent.com/composable-models/llm_multiagent_debate/9846749350eb917ae5bfaaff4c645fc705b8d3af/gsm/gen_gsm.py · https://raw.githubusercontent.com/composable-models/llm_multiagent_debate/9846749350eb917ae5bfaaff4c645fc705b8d3af/gsm/eval_gsm.py
- Kojima: https://arxiv.org/abs/2205.11916 · Wei: https://arxiv.org/abs/2201.11903 · Wang SC: https://arxiv.org/abs/2203.11171 · ReAct: https://arxiv.org/abs/2210.03629 · ToT: https://arxiv.org/abs/2305.10601
- GSM8K: https://arxiv.org/abs/2110.14168 · https://huggingface.co/datasets/openai/gsm8k
- Ministral 3 raporu: https://arxiv.org/abs/2601.08584 · https://arxiv.org/html/2601.08584v1
- Ministral 3 8B Instruct kartı: https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512
- Mistral API dokümanı: https://docs.mistral.ai/models/ministral-3-8b-25-12 · Duyuru: https://mistral.ai/news/mistral-3
- Önceki nesil Ministral 8B: https://huggingface.co/mistralai/Ministral-8B-Instruct-2410 · https://mistral.ai/news/ministraux
- Fu ve ark. 2026: https://arxiv.org/abs/2607.05722 · https://arxiv.org/html/2607.05722v1
- vLLM Recipes: https://recipes.vllm.ai/mistralai/Ministral-3-14B-Instruct-2512
- LiteRT kartı: https://huggingface.co/litert-community/Ministral-3-8B-Instruct-2512
- Hu ve ark. 2026: https://arxiv.org/abs/2605.09618 · https://arxiv.org/html/2605.09618v1
- Bertalanič & Fortuna 2026: https://arxiv.org/abs/2605.00914 · https://arxiv.org/html/2605.00914v1
- Huang ve ark.: https://arxiv.org/abs/2310.01798 · https://arxiv.org/html/2310.01798v2
- Choi ve ark.: https://arxiv.org/abs/2508.17536 · https://arxiv.org/html/2508.17536v2
- Zhang ve ark.: https://arxiv.org/abs/2502.08788 · https://arxiv.org/pdf/2502.08788v3
- Smit ve ark.: https://proceedings.mlr.press/v235/smit24a.html · https://arxiv.org/abs/2311.17371
- Wang ve ark. 2024: https://aclanthology.org/2024.acl-long.331/ · https://arxiv.org/abs/2402.18272
- Wynn ve ark.: https://arxiv.org/abs/2509.05396 · https://arxiv.org/html/2509.05396v2
- Li ve ark. (seyrek): https://arxiv.org/html/2406.11776v1 · https://aclanthology.org/2024.findings-emnlp.427/
- Yang ve ark.: https://arxiv.org/abs/2505.22960 · Yao ve ark. (Peacemaker): https://arxiv.org/abs/2509.23055
- Kaesberg ve ark.: https://aclanthology.org/2025.findings-acl.606/ · Liang ve ark.: https://aclanthology.org/2024.emnlp-main.992/ · ChatEval: https://arxiv.org/abs/2308.07201 · ReConcile: https://aclanthology.org/2024.acl-long.381
- DOWN: https://arxiv.org/abs/2504.05047 · https://arxiv.org/html/2504.05047v2
- iMAD: https://ojs.aaai.org/index.php/AAAI/article/view/40181 · https://arxiv.org/html/2511.11306v2
- GSM1k: https://arxiv.org/abs/2405.00332 · GSM-Symbolic: https://arxiv.org/abs/2410.05229 · GSM-IC: https://arxiv.org/abs/2302.00093 · GSM-Plus: https://aclanthology.org/2024.acl-long.163/
- Platinum: https://arxiv.org/html/2502.03461v1 · https://huggingface.co/datasets/madrylab/gsm8k-platinum
- ROSCOE: https://arxiv.org/abs/2212.07919 · ProcessBench: https://arxiv.org/abs/2412.06559 · Hallucination survey: https://arxiv.org/abs/2311.05232
- Dror ve ark. 2018: https://aclanthology.org/P18-1128/ · Miller 2024: https://arxiv.org/abs/2411.00640

**Doğrulanamayanlar:**
- Mistral resmî GSM8K değeri (yok).
- Fu 2026 GSM8K shot/sıcaklık ayarı.
- vLLM Recipes örnekleme ayarı ve lm-eval sürümü.
- Zhang ve ark.'nda SC örnek sayısı.
- Ministral 3 dekontaminasyon beyanı.
- Mistral API'nin seed belirlenimliliği ve varsayılan sistem prompt'u.
- TOIS cilt/sayfa bilgisi.
- Yao ve ark. (Peacemaker) sayıları.
- A-HMAD (Springer, s44443-025-00353-3) sayfası erişilemedi, bu yüzden kullanılmadı.
