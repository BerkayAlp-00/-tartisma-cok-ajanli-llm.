# H09 — ReAct RAKİP kolu: tek ajan, sıfır-örnekli LangChain "zero-shot-react" şablonu + güvenli hesap makinesi aracı, en çok 6 iterasyon (konu kartı rakibi)

*Ön-kayıt tarihi: 2026-10-24 (saat = dosya mtime'ı; M1). EK KOL (a2), `konu.md` "EK KOLLAR" → "(a2) ReAct rakip kolu — kullanıcı 2026-10-24".*

***Bu kart TEST GÖRÜLDÜKTEN SONRA yazıldı.***
- *K5 test kilidi bir kez açıldı ve kapandı. CoT, SC ve H01 test sayıları (`sonuclar/k5-analiz.md`), H07/H08 val sonuçları ve `on-kayit-ek.md` §10 ek satırı yazarın önündeydi.*
- *İkinci test açılışı 2026-10-24T02:48:49'da yapıldı (`sonuclar/K5_TEST_KILIDI_ACIK`). Kilidin `kapsam` alanı H09'u önceden anar: "ardından H09 ReAct (kart koşumdan önce)". Bu kart açılıştan sonra, **hiçbir `h09-*` koşumundan önce** yazıldı.*
- *Yazar ek-test kollarının (H07/H08/H04-test) hiçbir test doğruluğunu görmedi. Gizlilik kuralı (`on-kayit-ek.md` §3) gereği bu değerler analiz anına kadar kapalıdır.*

*H07'deki üç kural aynen uygulanır:*
1. *İstem kaynaktan **harfiyen** alınır. Aday istemler arasında seçim yapılmaz. Duman/val sonucuna göre istem, araç açıklaması ya da adım sınırı düzeltilmez.*
2. *Beklenen etki **yalnız literatürden ve K3.5 val hata analizinden** yazılır. Bilinen test sayılarından, `hata-kirilim-test.md`'den ve H07/H08 val sonuçlarından sayısal girdi alınmaz.*
3. *Val sonucu, kolun test'e girip girmeyeceğini **belirlemez** (seçimsiz). Tek istisna aşağıdaki bütçe kuralıdır.*

*Kart sonradan değiştirilmez; düzeltme = H09b.*
*Bağlayıcı belgeler: `notlar/on-kayit-ek.md` v1.1 §11 (bu kolun ortak protokolü), `notlar/on-kayit-metrikler.md` v1.0, `notlar/on-kayit-K5.md` v1.0 (§0 sabitler, §6 kesinti/gizlilik).*

**Statü:** rakip kolu (manipülasyon değil).
- K4 durma sayacını ve **K5 kararını (B) değiştirmez**. Split, metrik ve veri değişmez.
- Makalede tek cümleyle "test görüldükten sonra eklenen, ön-kayıtlı, araç kullanan ek rakip kolu" diye beyan edilir.
- Test aşaması ikinci test açılışının **aynı penceresinde** koşar (`on-kayit-ek.md` §11.5).
- Kullanıcı onayı `konu.md` (a2) satırında kayıtlı. Şef bu kaydı kullanıcının kendi mesajına karşı doğrular; doğrulayamazsa test aşaması başlamaz.

**ARAÇ ASİMETRİSİ BEYANI (bağlayıcı, makaleye girer):**
- CoT, SC, H01/H02/H04, H07 ve H08 kollarının hepsi **araçsızdır**. H09 ise kesin aritmetik yapan bir hesap makinesi aracı kullanır. Bu nedenle H09 ile diğer kollar arasındaki karşılaştırma **adil bir eşit-koşul karşılaştırması değildir**.
- H09, `konu.md`'nin "araç kullanımı kapsam dışı" kuralına yalnız bu kol için ve kullanıcı kararıyla (2026-10-24) konan istisnadır. Amacı, konu kartının rakip listesini ("ReAct / sıfır-örnekli ToT / CoT") tamamlamaktır.
- Hiçbir H09 sonucu debate hakkındaki bir iddiayı güçlendirmek ya da zayıflatmak için kullanılmaz. K5 kararı ve tez cümlesi değişmez.
- Makale cümlesi (öneri): *"ReAct kolu, diğer kolların hiçbirinde olmayan bir hesap makinesi aracına erişir; rakip listesini tamamlamak için raporlanır ve araçsız kollarla karşılaştırması eşit koşullu değildir."*

| Alan | İçerik |
|---|---|
| Ebeveyn varyant | `baseline` = tek-ajan sıfır-örnekli CoT (`cot-v1`, sha1 `73476251…6520`), `ministral-8b-2512`, T=0.7 / top_p 0.95 / max_tokens 4096, sistem prompt'u yok. **val:** `runs/20261020-155536_baseline_s0`, `…155711_baseline_s1`, `…155855_baseline_s2` (0.9733 ± 0.0067). **test:** K5 birleşik CoT kayıtları (`runs/20261020-205620_cot-test_s0` + `…210045_cot-test_s0`, `…210808_cot-test_s1`, `…211550_cot-test_s2`; birleşik yollar `k5-analiz.json` girdi listesinden). Eşleştirme problem düzeyinde: ReAct seed S ↔ CoT seed S. CoT kayıtları **yeniden koşulmaz**. |
| Değişen tek şey | CoT'un tek çağrılı Kojima istemi yerine **LangChain sıfır-örnekli ReAct ajan döngüsü** kullanılır: §1 şablonu (harfiyen), §2 `Calculator` aracı, §3 döngüsü (en çok 6 iterasyon). Bu, kaynağın tanımladığı biçimde tek bir **yöntem paketi**dir ve bileşenlerine ayrılmaz. Soru metni ve `BICIM_TALIMATI` (CoT ile bayt eşit), model, örnekleme, max_tokens, sistem prompt'u (yok) ve çıkarıcı (`degerlendir.cevap_cikar`) CoT ile aynıdır. |
| Mekanizma (neden işlesin?) | ReAct (Yao ve ark. 2023) akıl yürütmeyi (Thought) dış eylemle (Action → Observation) iç içe yürütür. GSM8K'da tek anlamlı eylem hesaplamadır: model ara hesabı araca devreder ve kesin sonucu gözlem olarak geri alır.<br>**(1) Lehte:** saf aritmetik kaymalar (yanlış çarpım, ondalık) sıfırlanır. Wei ve ark.'nda post-hoc dış hesap makinesi GSM8K'da CoT'u +1.7 … +3.5 puan artırır.<br>**(2) Bizde hedef kütle neredeyse yok:** K3.5'te CoT'un 24 val hatasının yalnız 1'i "hesap" türündedir ve o da olurlu olmayan bir LP çözümüdür (train-3515 s1); saf aritmetik kayma görülmedi. Hata kütlesinin %62.5'i okuma/kurulum hatasıdır (Z1). Araç yanlış kurulmuş bir ifadeyi kesin hesaplar ama düzeltmez.<br>**(3) Aleyhte, biçim maliyeti:** 8B model sıfır-örnekli Thought / Action / Action Input / Final Answer biçimine uymak zorundadır. Ayrıştırma hataları, adım sınırına çarpma, araç gözleminin Final Answer'a yanlış kopyalanması ve ara gözlemden sonra erken bitirme yeni C→W üretebilir. ReWOO'da ReAct, GSM8K'da CoT'un 5.4 puan altındadır; ayrıca araç başarısızlığına karşı kırılgandır (ReWOO Tablo 3).<br>**(4) Doygunluk:** val'de CoT 0.9733; oracle@30 − CoT = +2.34 (K3.5). |
| Kaynak | **Yöntem:** Yao, Zhao, Yu, Du, Shafran, Narasimhan, Cao. *ReAct: Synergizing Reasoning and Acting in Language Models.* ICLR 2023, arXiv:2210.03629. Resmî repo `github.com/ysymyth/ReAct`: az-örnekli HotpotQA/FEVER/ALFWorld/WebShop istemleri ve `Search[]`/`Lookup[]`/`Finish[answer]` eylemleri içerir; GSM8K ve hesap makinesi istemi yoktur (`literatur-cipa.md` §1).<br>**İstem (harfiyen):** LangChain `ZeroShotAgent` (MRKL, "zero-shot-react-description"). Depo `github.com/langchain-ai/langchain`, MIT lisansı, **etiket `langchain==0.3.27`, pinli commit `bdf1cd383ce36dc18381a3bf3fb0a579337a32b5`** (GitHub API ile 2026-10-24'te alındı). Kullanılan dosyalar (hepsi 2026-10-24'te raw dosyadan doğrulandı):<br>• `libs/langchain/langchain/agents/mrkl/prompt.py`: `PREFIX`, `FORMAT_INSTRUCTIONS`, `SUFFIX`<br>• `…/mrkl/base.py`: `create_prompt` birleştirmesi `f"{prefix}\n\n{tool_strings}\n\n{format_instructions}\n\n{suffix}"`, `tool_names = ", ".join(...)`, `observation_prefix = "Observation: "`, `llm_prefix = "Thought:"`<br>• `…/mrkl/output_parser.py`: `MRKLOutputParser`, `FINAL_ANSWER_ACTION = "Final Answer:"`<br>• `…/agents/agent.py`: `Agent._stop`, `_construct_scratchpad`, `return_stopped_response` "generate" dalı, `AgentExecutor` `handle_parsing_errors`<br>• `…/agents/tools.py`: `InvalidTool`<br>**Araç adı/açıklaması:** LangChain "llm-math" aracı, `langchain-community` `libs/community/langchain_community/agent_toolkits/load_tools.py` `_get_llm_math`, pinli commit `dbbeccb50013354a74af43d8cb9eeb30eb0fb4f1`. Ad `Calculator`, açıklama `Useful for when you need to answer questions about math.` (harfiyen). `ZeroShotAgent` 0.1.0'dan beri "deprecated" (removal 1.0) işaretlidir; pinli sürümde kod ve metin mevcuttur.<br>**GSM8K etki çıpaları:**<br>(i) **ReWOO** (Xu, Peng, Lei, Mukherjee, Liu, Xu 2023, arXiv:2305.18323) **Tablo 2**: GSM8K n=1000, gpt-3.5-turbo; ReAct araçları LLM + WolframAlpha + Calculator, 1 örnek. CoT **67.4**, ReAct **62.0** (**Δ = −5.4**); Direct 26.8. Token 495.6 / 1874.3 (3.8×), adım 3.45 / 2.86. Koşu sayısı ve sıcaklık yazılmamış.<br>(ii) **Wei ve ark. 2022** (NeurIPS 35; arXiv:2201.11903v6) **Ek B, Tablo 1**: GSM8K'da CoT → CoT + post-hoc dış hesap makinesi (Python `eval`, yalnız aritmetik). UL2-20B 4.4 → 6.9 · LaMDA-137B 14.3 → 17.8 · GPT-3 175B 46.9 → 49.6 · Codex 63.1 → 65.4 · PaLM-540B 56.9 → 58.6, yani **+1.7 … +3.5**. Post-hoc kullanım biçim maliyeti taşımaz; bu yüzden aritmetik düzeltmenin **üst sınırıdır**. |
| Neden LangChain zero-shot-react, neden resmî ReAct repo değil (kapsam kararı; test ve val sonuçlarından bağımsız) | (i) Kullanıcının istediği biçim **sıfır-örneklidir**. Resmî repo yalnız az-örnekli, Wikipedia eylemli istemler içerir; onu GSM8K'ya sıfır-örnekli uyarlamak yeni talimat metni yazmak, yani istem tasarımı olurdu.<br>(ii) LangChain `ZeroShotAgent` keyfi araçlar için tasarlanmış, yaygın kullanılan (`initialize_agent(..., ZERO_SHOT_REACT_DESCRIPTION)` + `load_tools(["llm-math"])`), sürümü pinlenebilir sıfır-örnekli bir ReAct gerçeklemesidir. Yalnız araç adı ve açıklaması doldurulur.<br>(iii) Biçim eşlemesi: resmî `Finish[answer]` ↔ LangChain `Final Answer: <answer>`; `Action[input]` ↔ `Action: <ad>` + `Action Input: <girdi>`; Thought ve Observation aynıdır.<br>Sınırlılık olarak beyan edilir: "resmî az-örnekli ReAct istemleri ve Mistral API'nin yerel function-calling'i kullanılmadı". Başka ReAct istemleri (LangChain Hub varyantları, ReWOO, az-örnekli sürümler) **denenmez**; denemek istem araması olurdu. |
| Ana metrik + yön | `val_accuracy` (`max`), problem başına tek karar (§4 çıkarma kuralı). `degerlendir.py`: \|pred − gold\| < 1e-6; ayrıştırılamayan = yanlış. Split: **val300 × S∈{0,1,2}**, sonra (seçimsiz) **test1319 × S∈{0,1,2}** (`on-kayit-ek.md` §11). |
| Beklenen etki (yön + büyüklük) | **Δ(H09 − CoT), 3-seed ort.: [−6.0, +0.5] puan, nokta −1.5** (val ve test için aynı aralık).<br>• Üst uç: araçla düzeltilebilir saf aritmetik kütle val'de ≈ 0 (K3.5: 0/24 saf kayma). Wei'nin +1.7 … +3.5'i çok daha yüksek aritmetik hata kütlesi olan modellerden gelen bir post-hoc tavandır.<br>• Alt uç: tek doğrudan GSM8K ReAct ölçümü −5.4'tür (ReWOO; 1 örnekli, gpt-3.5). Sıfır-örnekli 8B'de biçim uyumu daha zayıf olabilir.<br>• Nokta: küçük, biçim/adım kaynaklı bir kayıp.<br>**Δ(H09 − SC-k_c^H09) ve Δ(H09 − SC-k_t^H09): [−6.5, +0.5], nokta −1.8.** Gerekçe: val'de SC-k eğrisi düz (SC-1 → SC-30 +0.4; K3.5) ve ReAct'te bağımsız örnek oyu yok.<br>**Mekanizma beklentileri (val):**<br>• çağrı/problem ortalaması **3.5 [2.0, 5.0]** (ReWOO adım 2.86 + Final Answer çağrısı)<br>• token/problem (girdi + çıktı) **≈ 2.8k [1.5k, 6k]**; buna göre k_t ∈ [4, 16], nokta ≈ 8; k_c ∈ [2, 5]<br>• en az bir geçerli `Calculator` gözlemi alan problem oranı ≥ %60 (nokta %85)<br>• araç hata oranı (hata gözlemi / araç çağrısı) ≤ %15<br>• adım sınırına çarpma (generate yolu) ≤ %5<br>• ayrıştırma hatası (çağrı düzeyi) ≤ %10<br>• son karar None ≤ %2<br>• çağrı düzeyinde `finish_reason=length` ≤ %1<br>• stop taklidiyle kesilen ("sanrı gözlem" üreten) çağrı oranı ≥ %50 (yalnız bilgi; API stop'u yok, §3)<br>• final çıktısında `\boxed` ≥ %70<br>**Bilinçli olarak yazılmayanlar:** Δ(H01 − H09), Δ(SC − H09), Δ(H07 − H09), Δ(H08 − H09) test beklentileri. Bunlar Δ(H09 − CoT) ile **bilinen** test/val değerlerinden türer; ayrı bir beklenti yazmak M1'i delerdi. |
| Literatürde görülmemiş kadar iyi eşiği | Aşağıdakilerin her biri → **İNCELE**.<br>**Literatür:**<br>• Δ(H09 − CoT) > **+3.5** puan. Gerekçe: GSM8K'da hesap makinesinin CoT'a bildirilen en büyük katkısı (Wei Ek B Tablo 1, LaMDA-137B, post-hoc); bildirilen tek ReAct ölçümü −5.4.<br>• Δ(H09 − SC-k_c ya da SC-k_t; kanonik ya da beklenen) > **+3.0** (çıpa §3.1; K5 F1 ile aynı).<br>**Yapısal:**<br>• val'de Δ(H09 − CoT) > **+2.34** (val oracle@30 tavanı, K3.5).<br>• test'te H09 ortalaması > **0.960** (K5 F3 eşiği).<br>• H09'un doğru olduğu, hiçbir CoT seed'inde ve 30 SC havuz örneğinin hiçbirinde doğru cevabın görülmediği problem sayısı val'de **≥ 3**, test'te **≥ 5** (K5 F5).<br>• test'te CoT'a karşı net W→C'nin **≥ %50**'si Platinum'un çıkardığı/yeniden etiketlediği 120 problemden geliyor (K5 F4).<br>**Denetim:**<br>• istemde `####`/altın metin = 0.<br>• araç yalnız modelin yazdığı ifadeyi görür; veriye, dosyaya ve ağa erişimi yoktur (§2, birim testi).<br>• vaka okuması (10 rastgele + tüm W→C): çıkarıcı bir gözlem sayısını değil Final Answer'ı mı alıyor; W→C araç gözleminden mi, model metninden mi geliyor. |
| Bütçe | **Problem-koşusu:**<br>• val: duman smoke20 × S0 = 20, ön-uçuş val300[0:40] × S0 = 40, tam val300 × 3 = 900<br>• test: duman (test komutu, `--split smoke20`) = 20, test1319 × 3 = 3 957<br>• **toplam 4 937 problem-koşusu**<br>**Çağrı:** problem başına 1–7 (6 iterasyon + en çok 1 "generate" çağrısı). **Tahmin 3.5 × 4 937 ≈ 17.3k; %2 yeniden denemeyle ≈ 17.6k; aralık 9.9k–24.7k; en kötü 34.6k.**<br>**Token:** ≈ 14 M (aralık 7–30 M). **Duvar:** ≈ 2–3 sa (170 istek/dk; problem içi çağrılar sıralı, problemler paralel).<br>**Bütçe uyarısı:** `konu.md`'nin ~15k tahmini, çağrı/problem ≈ 3.0'a karşılık gelir. `on-kayit-ek.md` §10 ek satırına göre zorunlu kalemlerle proje ≈ 123.7k; buna göre 140k tavanının başa baş noktası **≈ 3.2 çağrı/problem**. Nokta tahmini (3.5) bunun üstünde; P(aşım) ≈ 0.5.<br>**Bütçe kapısı (bağlayıcı):** ön-uçuştan (val300[0:40]) sonra ve tam val'den sonra projeksiyon hesaplanır:<br>`P = proje sayacı (butce_toplam.py) + bekleyen zorunlu ek-test çağrıları + c̄_ölçülen × kalan H09 problem-koşusu × 1.02`<br>**P > 140 000 → DUR ve kullanıcıya sor** (`konu.md`). İterasyon sınırı, araç ve istem maliyet nedeniyle **değiştirilmez**; değişiklik = H09b + kullanıcı onayı.<br>SC eşleşmesi için yeni çağrı gerekmez (val K3 havuzu, test K5 havuzu, k ≤ 30). |
| Öldürme kuralı (kill) | Rakip kolu **doğrulukla öldürülmez**: kol seçimsizdir ve zayıf bir rakibi düşürmek saman adam riskini tersine çevirirdi.<br>**Mekanik durdurma (kuyruk kapısı; duman, ön-uçuş ve test aşama 2'de).** Şunlardan biri tetiklenirse kuyruk durur:<br>• son karar None > %5<br>• çağrıların > %1'inde `finish_reason=length`<br>• adım sınırına çarpan (generate yoluna düşen) problem > %25<br>• araç hata oranı > %40<br>• ayrıştırma hatası > %30 (çağrı düzeyi)<br>• kalıcı API hatası > 0 (K5 §6.1 kurtarmasından sonra)<br>• istemde `####`/altın > 0<br>• seed çakışması<br>• şablon bayt denetimi başarısız (§1: kaynak parçaları pinli dosyalardan çıkarılıp assert edilir; `BICIM_TALIMATI` CoT ile bayt eşit)<br>• hesap makinesi birim testi başarısız (§2)<br>**Tetiklenirse teşhis:** önce başarısız araç girdileri başvuru değerlendiricisiyle (CPython `ast` + aynı izin listesi, bağımsız yazılmış) yeniden hesaplanır; ayrıştırma hataları elle okunur.<br>• Neden kod ise (ayrıştırıcı portu, stop taklidi, araç, istemci): düzeltilir, H09b açılır ve dumandan yeniden başlanır.<br>• Neden modelin bu biçimle davranışı ise: **istem, araç açıklaması ve adım sınırı değiştirilmez**. Kol koşmaya devam eder ve oran "ReAct biçim maliyeti" bulgusu olarak raporlanır.<br>**Beklenti kapısı (val ön-uçuş, E):** val300[0:40] doğruluğu ∈ [0.75, 1.00] ve çağrı/problem ∈ [1.5, 6.0]. İhlal kuyruğu durdurur ve teşhis ister; teşhis arıza bulmazsa kol devam eder (bütçe kapısına tabi).<br>**Raporlama sınıfları (test, `on-kayit-ek.md` §11.3 aile E3):**<br>• "ReAct CoT'tan güçlü" ⇔ S1 (H09 − CoT) ≥ 2/3 seed'de Holm-lehte anlamlı<br>• "ReAct CoT'tan zayıf" ⇔ ≥ 2/3 seed'de Holm-aleyhte anlamlı<br>• aksi hâlde "ayırt edilemez"<br>Sınıf ne çıkarsa çıksın kol, araç asimetrisi notuyla rakip tablosunda yer alır. |
| Yan etkiler / izlenecek ikincil metrikler | **Maliyet:** çağrı/problem (ort, medyan, p90, maks); girdi/çıktı token (medyan, p90); stop taklidiyle atılan çıktı token'ı (israf); duvar süresi. Maliyet-doğruluk düzleminde konum (CoT, SC-k k = 1..30, H01, H02, H07, H08).<br>**Eşit bütçe:** **k_c = round(val çağrı/problem)**, **k_t = round(val token/problem ÷ 371.5)**; ikisi de ∈ [1, 30]. Val H09 kaydından bir kez hesaplanır, **H09 test koşumundan önce** `on-kayit-ek.md` §10'a "H09 ek satırı" olarak ve kilit dosyasına ek alan olarak yazılır; test'te değişmez. Test token'ı val'den > %25 farklıysa SC-k′ satırı keşifseldir.<br>**Karar dönüşümleri:** C→W / W→C, CoT_S'ye karşı (vaka listesiyle) ve H01_S'ye karşı. Kararlı küme: val kararlı-doğru 286'da bozulma; test'te CoT 3/3 doğru kümesinde bozulma. Kurtarılabilir 12 / kararsız 11'de W→C (val). Temiz-val (n=293/298) ve Platinum (test).<br>**ReAct'e özgü:**<br>• araç kullanım oranı; problem başına araç çağrısı<br>• araç hata oranı ve hata türü (sözdizimi / izin dışı düğüm / sıfıra bölme / sınır); geçersiz araç adı oranı<br>• ayrıştırma hatası türleri (`Missing 'Action:'`, `Missing 'Action Input:'`, Final Answer + action birlikte)<br>• adım sınırı/generate oranı ve bu dilimde doğruluk<br>• çıkış yolu dağılımı (`parse_finish` / `generate_finish` / `generate_ham`)<br>• final çıktısında `\boxed` oranı<br>• "gözlem doğru ama karar yanlış" oranı: herhangi bir gözlem değeri = gold iken pred ≠ gold (transkripsiyon ya da erken bitirme)<br>**Kurgusal hata (`on-kayit-ek.md` §6, §11.6):** H-ana-1 C→W (karar düzeyi, CoT'a karşı); H-1 v2.1 `metrikler.h1(soru, model_metni, baglam=gözlemler)`; H-1b `h1b_aritmetik(model_metni)`. Oracle gap tek çıktılı kolda tanımsızdır ("—" yazılır). |
| Ablasyon planı | Rakip kolu tek bir yöntem paketidir; ek çağrılı ablasyon yoktur (araçsız ReAct, farklı adım sınırı ve az-örnekli istem **koşulmaz**). Keşifsel analizler ek çağrı gerektirmez:<br>(i) hiç `Calculator` gözlemi almadan Final Answer veren problemler (fiilen araçsız ReAct) ile araç kullananlar arasında doğruluk ve CoT'a karşı C→W<br>(ii) K3.5'te hata türü etiketlenmiş 14 val probleminde H09 sonucu<br>(iii) iterasyon sayısı dilimleri<br>(iv) H09 ile CoT'un aynı problemde aynı yanlış cevabı verme oranı (ortak okuma hatası)<br>(v) generate dilimi |

## 1. İstem (bağlayıcı metin)

Parçalar pinli LangChain commit'inden **harfiyen** alınır (`bdf1cd38…`, `libs/langchain/langchain/agents/mrkl/prompt.py`). Aşağıdakiler Python dizgelerinin değerleridir.

`PREFIX`:
```
Answer the following questions as best you can. You have access to the following tools:
```
`FORMAT_INSTRUCTIONS` (`{tool_names}` → `Calculator`):
```
Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question
```
`SUFFIX`:
```
Begin!

Question: {input}
Thought:{agent_scratchpad}
```
**Araç satırı** (`render_text_description` = `f"{tool.name}: {tool.description}"`): `Calculator: ` + `ARAC_ACIKLAMA`.
- `ARAC_ACIKLAMA`, LangChain llm-math açıklamasının **harfiyen** metni (`Useful for when you need to answer questions about math.`), bir boşluk ve **bu kartın eklediği tek kaynaksız cümleden** (`ARAC_GIRDI_TANIMI`) oluşur:
  `The input must be a single arithmetic expression that uses only numbers, parentheses and the operators +, -, *, / and **, for example (12 + 3) * 4 / 5.`
- **Gerekçe:** LangChain'in `Calculator`'ı doğal dil alır ve ikinci bir LLM çağrısı yapar (`LLMMathChain`). Bizim aracımız ifadeyi doğrudan değerlendirir (kullanıcı tanımı: "yalnız güvenli hesap makinesi"). Girdi tanımı olmadan açıklama yanlış olurdu.
- Bu cümle **dumandan önce sabittir ve sonra değişmez**; araç hata oranı yüksek çıksa da değiştirilmez.

**Birleştirme** (`ZeroShotAgent.create_prompt` ile aynı):
`SABLON = PREFIX + "\n\n" + "Calculator: " + ARAC_ACIKLAMA + "\n\n" + FORMAT_INSTRUCTIONS.replace("{tool_names}", "Calculator") + "\n\n" + SUFFIX`
- **`{input}`** = `soru.strip() + "\n\n" + BICIM_TALIMATI`. `BICIM_TALIMATI`, `promptlar.py`'den import edilir ve CoT/ToT/debate ile **bayt eşittir** (tüm kollar aynı son-cevap biçim talimatını kullanır; saman adam kuralı, çıpa §8.10). Kojima tetikleyicisi eklenmez.
- **Doldurma:** `.replace` ile ve tek geçişte yapılır; `.format` kullanılmaz (`\boxed{answer}`). Önce `{input}` doldurulur; `{agent_scratchpad}` her çağrıda yeniden doldurulur. Model metnindeki süslü parantezler yeniden doldurulmaz.
- **Mesaj biçimi:** her çağrı tek bir `user` mesajıdır: doldurulmuş şablonun tamamı ve birikmiş scratchpad. Sistem prompt'u yoktur. Bu, LangChain'in eski (`LLMChain` + `PromptTemplate`) ajanının bir sohbet modeline gönderdiği biçimin aynısıdır. Asistan geçmişi ayrı mesaj olarak verilmez.
- **Kaynak denetimi:** uygulayıcı `PREFIX`, `FORMAT_INSTRUCTIONS`, `SUFFIX`, stop dizileri, hata iletileri ve araç açıklamasını pinli dosyaların yerel kopyalarından (`varyantlar/h09-react/kaynak/`) **programatik olarak** çıkarır ve yukarıdakiyle karşılaştırır (assert). Kaynak dosya sha1'leri ve şablon sha1'i `metrics.json`'a yazılır. Uyuşmazlık varsa koşum başlamaz ve şefe bildirilir; bağlayıcı olan bu kartın metni değil, kaynaktır.

## 2. Araç: güvenli hesap makinesi (`varyantlar/h09-react/hesap_makinesi.py`)
- **Ön işleme** (sabit, sırayla):
  1. `Action Input`'un ilk satırı alınır.
  2. Baştaki/sondaki boşluk, ters tırnak ve tırnak atılır; sondaki tek `=` atılır.
  3. Karakterler eşlenir: `×`→`*`, `÷`→`/`, `−`/`–`→`-`, `^`→`**`.
  4. `$` silinir. Binlik virgül `(?<=\d),(?=\d{3}(?!\d))` ile silinir (`degerlendir.py` `_BINLIK` ile aynı).
  
  Başka yeniden yazım yapılmaz. `%` Python mod işlecidir (numexpr ile aynı).
- **Değerlendirme:** `ast.parse(girdi, mode="eval")`.
  - İzinli düğümler yalnız şunlardır: `Expression`, `BinOp` (`Add, Sub, Mult, Div, FloorDiv, Mod, Pow`), `UnaryOp` (`UAdd, USub`), `Constant` (yalnız `int`/`float`, `bool` hariç).
  - İsim, çağrı, öznitelik, indeks, karşılaştırma, lambda, comprehension ve dizge **reddedilir**.
  - `eval`/`exec`/`compile` ile kod çalıştırılmaz; ağaç elle yürütülür.
- **Sınırlar:** girdi ≤ 200 karakter; `**` için \|üs\| ≤ 64 ve \|taban\| ≤ 1e6; her ara sonuç \|x\| ≤ 1e15 ve sonlu olmalıdır.
- **Gözlem metni:**
  - Sonuç tamsayıysa (ya da `float.is_integer()`) `str(int(x))`, değilse `format(x, ".10g")`.
  - Hata durumunda iki sabit metinden biri: `Error: the input is not a valid arithmetic expression.` ya da `Error: division by zero.` LangChain'de `Tool` hatası yürütücüyü durdurur; bu iki metin bir uygulama kararıdır ve dumandan önce sabitlenir.
- **Birim testi** (koşumdan önce, `test_react.py`):
  - 1 000 rastgele izinli ifadede başvuru değerlendiricisiyle eşitlik.
  - Kaçış denemelerinin hepsi reddedilir: `__import__('os')`, `().__class__`, `open`, `x`, `1 if 1 else 2`, `[1]`, `'a'*3`, `9**9**9`, `10**100`.
  - Ön işleme örnekleri.

## 3. Döngü, stop taklidi ve ayrıştırma (LangChain `AgentExecutor` + `MRKLOutputParser` portu)
- **İterasyon:**
  - `max_iterations = 6`. Her iterasyon 1 LLM çağrısıdır; ayrıştırma hatası ve geçersiz araç da birer iterasyon sayılır (LangChain ile aynı).
  - 6 iterasyonda `AgentFinish` yoksa `early_stopping_method = "generate"`: scratchpad'e `"\n\nI now need to return a final answer based on the previous steps:"` eklenir ve **1 ek çağrı** yapılır (metin harfiyen, `agent.py`). Böylece problem başına en çok **7 çağrı** olur.
  - Neden 6: LangChain varsayılanı 15'tir; 6, kullanıcı önerisi ve bütçe kararıdır ve tasarım anında, veri görülmeden verildi.
  - Neden "generate": varsayılan "force" karar üretmez (None). "generate" aynı kaynağın tanımlı alternatifidir ve rakibe cevap verme şansı tanır.
- **Scratchpad** (`_construct_scratchpad`): her adımdan sonra `log + "\nObservation: " + gözlem + "\nThought:"` eklenir. İlk çağrıda scratchpad boştur; istem `Thought:` ile biter.
- **Stop taklidi:**
  - LangChain'in stop dizileri `["\nObservation:", "\n\tObservation:"]`'dir (`Agent._stop`).
  - `llm_istemci.py` `stop` parametresi göndermez ve **değiştirilmez** (sha256 kilitli; tüm kollarda tek kaynak). Bu yüzden ham çıktı, iki dizinin **ilk** geçtiği konumda kesilir; dizinin kendisi dahil edilmez. `log` = kesilmiş metin.
  - Otoregresif örneklemede kesim noktasına kadarki metin, stop'lu çağrıyla aynı dağılımdan gelir. Fark yalnız maliyettedir: kesilen "sanrı gözlem" token'ları da faturalanır (ayrıca raporlanır).
  - `finish_reason=length` olan çağrı da aynı kesimden geçer ve sayılır.
- **Ayrıştırma** (`MRKLOutputParser.parse`; `log` üzerinde; pinli koddan port). Regex: `Action\s*\d*\s*:[\s]*(.*?)[\s]*Action\s*\d*\s*Input\s*\d*\s*:[\s]*(.*)` (DOTALL).
  - **(a) Eylem eşleşmesi ve `Final Answer:` birlikte:**
    - `Final Answer:` önce geliyorsa çıktı, `Final Answer:`'dan sonraki metindir ve ilk `"\n\n"`'e kadar alınır. **Sapma:** `"\n\n"` yoksa LangChain'in son karakteri düşüren `[: -1]` kusuru taşınmaz; metin sonuna kadar alınır.
    - Eylem önce geliyorsa ayrıştırma hatasıdır; gözlem `Invalid or incomplete response`.
  - **(b) Yalnız eylem:** eylem = grup 1 `.strip()`, girdi = grup 2 `.strip(" ").strip('"')`. Eylem `Calculator` değilse gözlem `"{eylem} is not a valid tool, try one of [Calculator]."` (`InvalidTool`).
  - **(c) Yalnız `Final Answer:`:** çıktı = `log.split("Final Answer:")[-1].strip()`.
  - **(d) Hiçbiri:** gözlem `Invalid Format: Missing 'Action:' after 'Thought:` ya da `Invalid Format: Missing 'Action Input:' after 'Action:'` (`send_to_llm=True` dalı, `handle_parsing_errors=True`). Diğer ayrıştırılamayan durumlarda `Invalid or incomplete response`. Hata iletileri pinli koddan harfiyen alınır (assert).
- **Generate çağrısı:** çıktı ayrıştırılır. `Final Answer` bulunursa (`generate_finish`) o metin kullanılır; bulunmazsa (`generate_ham`) LangChain'deki gibi kesilmiş tam çıktı kullanılır.

## 4. Son cevap çıkarma kuralı (bağlayıcı)
1. Final çıktısı `O`, §3'ün döndürdüğü metindir (`parse_finish` / `generate_finish` / `generate_ham`). Gözlemler ve önceki adımlar `O`'ya **girmez**.
2. `pred = degerlendir.cevap_cikar(O)`. Bu, CoT ile aynı fonksiyon ve aynı sıradır: son `\boxed{}` → "the answer is"/"answer:" → son sayı. Kural adı `<çıkış yolu>:<kural>` biçiminde kaydedilir.
3. `O` boşsa ya da sayı içermiyorsa `pred = None`, yani yanlış. Generate çağrısında kalıcı API hatası olursa da `None` (K5 §6.1).
4. Doğru ⇔ \|pred − gold\| < 1e-6 (`dogru_mu`). Çıkarıcıya ReAct'e özgü bir kural **eklenmez**.

## 5. Seed ad alanı
- `seed_react(S, i) = 300000 + 1000·S + i`; i = problem içi çağrı sırası, 0..6 (generate çağrısı ≤ 6).
- Problem kimliği API seed'ine eklenmez. Bu, CoT/ToT ile aynı uygulamadır: `rakip_kos.py` hangi biçimi kullanıyorsa aynısı kullanılır, yalnız taban farklıdır.
- CoT {0,1,2}, SC havuzu (9000+i, 10000+i, 11000+i), debate (100000 + …), ToT (200000 + 1000·S) ve teşhis seed'leriyle çakışmazlık betikle denetlenir (tüm `runs/*/config.json`).
- API belirlenimliliği doğrulanamadı; seed'ler yalnız etikettir.

## Uygulama notu (kısa)
- **Kilitli dosyalara dokunulmaz.** İkinci test açılışı sırasında kilit dosyası `promptlar.py`, `llm_istemci.py`, `degerlendir.py`, `k5_test_sarmal.py`, `ek_birlestir.py`, `ek_analiz.py` ve `metrikler.py`'nin sha256'larını taşır ve H07/H08 test kolları bu dosyalarla koşar. Bu yüzden H09 bu dosyaların **hiçbirini değiştirmez**; yalnız import eder.
- **Yeni dizin `varyantlar/h09-react/`:**
  - `react_istem.py`: `LC_PREFIX`, `LC_FORMAT_INSTRUCTIONS`, `LC_SUFFIX`, `ARAC_ACIKLAMA_LC`, `ARAC_GIRDI_TANIMI`, `REACT_SABLON` (sürüm `react-lc-0.3.27-bdf1cd3`), `react_kimligi()` (sha1 + kaynak commit + kaynak dosya sha1'leri), `react_mesaji(soru, scratchpad)`. `BICIM_TALIMATI` ve `_mesajlar` `promptlar.py`'den import edilir.
  - `kaynak/`: pinli LangChain dosyalarının yerel kopyaları ve sha1 listesi.
  - `hesap_makinesi.py` (§2).
  - `react_kos.py`: `rakip_kos.py`'yi **değiştirmez**. İstemciyi, değerlendiriciyi, test kilidini ve `progress.json`/`metrics.json` akışını import eder; problem başına §3 döngüsünü yürütür. Yarım kalan problemde kayıt yazılmaz (kesinti kuralı `on-kayit-ek.md` §11.5).
  - `test_react.py` (sahte LLM). Sınananlar: pinli kaynaktan çıkarılan parçalarla şablon eşitliği; `BICIM_TALIMATI`'nın CoT ile bayt eşitliği; stop taklidi; ayrıştırıcının dört dalı ve hata iletileri; generate yolu; iterasyon sayımı; sızıntı (yalnız `question`); seed formülü; hesap makinesi güvenliği; test kilidi; `promptlar.py` sha256'sının kilit dosyasındakiyle aynı kalması.
  - `README.md`: ebeveynden farkı tek cümleyle.
- Rakip kodu (`rakip/`) ve `rakip_kos.py`'ye dokunulmaz.
- **Test koşumu:** `scripts/k5_test_sarmal.py` üzerinden yapılır; test doğruluğu `test_kilitli.json`'a yazılır (K5 §6.2). Sarmal çok çağrılı kolu tanımıyorsa `varyantlar/h09-react/` altında ince bir sarmal yazılır; `k5_test_sarmal.py` değiştirilmez.
- **Varyant adları:**
  - val: `h09-react-duman`, `h09-react-onucus`, `h09-react`
  - test: `h09-react-test-duman`, `h09-react-test` ([0:40] ve `--offset 40` parçaları birleştirilir)
- **Kayıt (problem başına):** `id, gold, n_steps, split, seed_S, cagrilar[{i, seed, ham_content, log, obs_kesildi, finish_reason, prompt_tokens, completion_tokens, adim_turu (arac/finish/ayristirma_hatasi/gecersiz_arac/generate), action, action_input, observation, arac_hata_turu}], n_cagri, n_arac, n_arac_hata, n_ayristirma_hatasi, generate_kullanildi, cikis_yolu, final_output, pred, dogru, cikarma_kurali, cot_eslesik_dogru, prompt_sha1`.
- **`metrics.json`:** `val_accuracy`, `none_orani`, `cagri_per_problem` (ort/medyan/p90/maks), `token_per_problem` (girdi/çıktı/toplam/israf), `arac_kullanim_orani`, `arac_hata_orani`, `gecersiz_arac_orani`, `ayristirma_hatasi_orani`, `adim_siniri_orani`, `obs_kesildi_orani`, `kirpildi_orani` (çağrı), `boxed_final_orani`, `val_delta_vs_cot_eslesik`, `mcnemar_b_wc_vs_cot`, `mcnemar_c_cw_vs_cot`, şablon ve kaynak sha1'leri. Test kipinde doğruluk anahtarları yalnız `test_kilitli.json`'a yazılır.
- **Kuyruk:**
  - val: `kuyruk/ek-val-react.jsonl` + `kuyruk/ek-val-react.beklenti.json`. Beklenti dosyası satırlardan ÖNCE yazılır ve E-kapısıyla bütçe kapısını içerir.
  - test: `kuyruk/ek-test-react.jsonl` + beklenti dosyası; yalnız mekanik alanlar ve bütçe kapısı.

## Sonuç (koşumdan SONRA doldurulur — kart üstü değiştirilmez)
- Koşumlar: val — duman `20261024-032032_h09-react-duman_s0`, ön-uçuş `…032100_h09-react-onucus_s0`, tam `…032130_h09-react_s0`, `…032227_h09-react_s1`, `…032320_h09-react_s2` (ek-val-react aşama 1–3 GEÇTİ). test — (bekliyor).
- Ölçülen (**val**, keşifsel, araçlı; `sonuclar/tahlil-ek-val-h09.md`): 0.9533 ± 0.0100 (94.33/96.33/95.33). S1 − CoT **−2.00** [−3.78, −0.33] (b/c 2/13, 6/7, 2/8); S2 − SC-3 −1.78; S3 − SC-5 −2.00. **k_c = 3, k_t = 5** (2.74 çağrı, 1 780 token/problem). Araç kullanımı %88–90, araç hata %0.4–0.8, ayrıştırma %0.9–2.1, generate %1.7–2.7, None 0, boxed %99+. H-1 %1.78 / H-1b %0.56 (baglam = gözlemler; CoT ile karşılaştırılamaz). Bayrak 0. Mekanizma beklentileri 14/14 aralıkta. Bütçe kapısı 2: P = 152 724 ≤ 160 000 → GEÇTİ.
- Karar/sınıf (val): **TUT** (rakip kolu); val sınıfı **"ayırt edilemez"** (S1 aleyhte anlamlı 1/3 seed; yön 3/3 aleyhte). Test'e girer (seçimsiz). Test sınıfı: —
- Öğrenilen (val): 8B model sıfır-örnekli ReAct biçimine sorunsuz uyuyor (biçim maliyeti ≈ 0). Kayıp, aracın kesin hesapladığı ama düzeltemediği kurulum/okuma hatalarından geliyor (tekrarlayan C→W: train-118, -2962, -3599).

- **Test (ikinci açılış penceresi; 2026-10-24, deney-tahlilci; `sonuclar/ek-analiz-h09-test.md`, `sonuclar/tahlil-ek-test.md`; analiz bir kez, regresyon 338/338):** koşumlar `20261024-074649`+`074749_h09-react-test_s0` ([0:40] + offset 40), `075508_s1`, `080049_s2` → `080656/080658/080700_h09-react-test_s*_birlesik` (id = 1319; çağrı/problem 2.63/2.61/2.59). H09 **94.36 ± 0.29** (94.16 / 94.69 / 94.24) [araçlı]. **S1 − CoT −0.10** [−0.96, +0.78], b/c 35/34 · 27/30 · 37/39, p_Holm 1 / 0.976 / 0.909 (0/0); S2 − SC-3 −0.78 [−1.67, +0.10]; S3 − SC-5 **−0.99** [−1.84, −0.13] (Holm 0/0). İkincil: H01 − H09 +0.94, H08 − H09 +0.73, H07 − H09 −2.22. Token/problem 1 860.9 (4.5× CoT). Araç kullanımı %83–84, araç hata ≤ %1.1, ayrıştırma ≤ %2.2, adım sınırı ≤ %1; fiilen araçsız ≈ 220/seed %87–91. **Bayrak F6** (çağrı kırpılma 1.21 / 0.73 / 1.14 % > %1; günlük 08:10 teşhisi: stop yok, tasarım sonucu, GEÇERLİ) ve **F5** (havuz dışı doğru 5 = eşik; teşhis: sızıntı yok, `####` yalnız markdown başlığı; 7 doğru problem-seed'in 4'ü araçsız; beşi de yorum-belirsizliği tipi problem) → arıza yok. H-1 1.52% / H-1b 0.91% (baglam = gözlemler; karşılaştırılamaz). Platinum aynı yön.
- **Sınıf (test): ayırt edilemez (teşhisli: F5, F6) [araçlı].** K5 kararı (B) ve E1/E2 sınıfları değişmez. Öğrenilen (test): "Val'deki −2.0 açığı test'te kapandı (−0.10); hesap makinesi %84 kullanımda bile doğruluk kazandırmıyor — 8B modelin GSM8K hataları aritmetik değil, kurulum/okuma."
