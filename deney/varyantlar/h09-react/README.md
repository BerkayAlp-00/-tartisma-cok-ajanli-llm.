# h09-react — H09: tek ajan, sıfır-örnekli LangChain ReAct + güvenli hesap makinesi, EK RAKİP KOLU (araçlı)

**Ebeveynden farkı (tek cümle):** CoT'un (`scripts/rakip_kos.py`, `cot-v1`) tek çağrılı Kojima istemi yerine LangChain `ZeroShotAgent` ("zero-shot-react-description", `langchain==0.3.27`, commit `bdf1cd38…`) şablonu harfiyen + `Calculator` aracı + `AgentExecutor` döngüsü (≤ 6 iterasyon + 1 "generate") kullanılır; soru metni, `BICIM_TALIMATI` (CoT ile bayt eşit), model, örnekleme, max_tokens, sistem prompt'u (yok) ve çıkarıcı aynıdır (`hipotezler/H09-react.md`).

**Araç asimetrisi (bağlayıcı beyan):** diğer bütün kollar araçsızdır; H09 ile karşılaştırma eşit koşullu değildir ve debate hakkında karar vermez.

| Dosya | Görev |
|---|---|
| `react_istem.py` | Kart §1 sabitleri (`LC_PREFIX`, `LC_FORMAT_INSTRUCTIONS`, `LC_SUFFIX`, `ARAC_ACIKLAMA_LC`, `ARAC_GIRDI_TANIMI`, `REACT_SABLON`, sürüm `react-lc-0.3.27-bdf1cd3`, şablon sha1 `3d549ad5aa77…`), stop dizileri, hata iletileri, generate eki. `kaynak_denetle()` hepsini `kaynak/` kopyalarından **`ast` ile (çalıştırmadan)** çıkarıp assert eder; uyuşmazlık → rc=2. Doldurma tek geçiş (yer tutucularda bölme; `.format` yok). |
| `hesap_makinesi.py` | Kart §2: ön işleme (sıra harfiyen), `ast` izin listesi (Expression/BinOp/UnaryOp/Constant int-float), elle yürütme (eval/exec/compile yok), sınırlar (≤ 200 karakter, \|üs\| ≤ 64, \|taban\| ≤ 1e6, ara sonuç ≤ 1e15, sonlu), zaman sınırı 1 s (şef talimatı; savunma amaçlı), iki sabit hata metni. `oz_test()` her koşum başında. |
| `react_kos.py` | Kart §3–§5 döngüsü (MRKLOutputParser + AgentExecutor portu), stop taklidi, seed `300000 + 1000·S + i`, kayıt denetimi, metrikler, `progress.json`, test kilidi. `rakip_kos.py`'yi kullanmaz/değiştirmez; istemci, değerlendirici ve promptlar yalnız import edilir. |
| `test_react.py` | 17 test (sahte LLM; API yok). |
| `birlestir_h09.py` | Test parçalarını (S0 [0:40] + `--offset 40`, S1, S2; kesinti `-ek<n>`) kol × seed başına birleştiren ince sarmal; `k5_birlestir.py`/`ek_birlestir.py` DEĞİŞMEZ, onların yardımcıları ve iddiaları kullanılır. |
| `kaynak/` | Pinli LangChain/langchain-community dosyalarının yerel kopyaları (`KAYNAK.md`, `SHA1SUMS`). |

Analiz eklentisi: `scripts/ek_analiz_h09.py` (Aile E3, m = 3).

## Kart uygulama notları (beyan; kartın bıraktığı boşluklarda kaynağa/karta göre seçilen davranış)
1. **Ayrıştırma hatasında scratchpad `log`'u = kesilmiş ham metin** (kart §3 "log = kesilmiş metin"). LangChain `send_to_llm=False` dalında (Final Answer + eylem, eylem önce; "diğer") log'a `str(e)` koyar (hata öneki + `langchain_core` sürümüne bağlı ek metin); kart tanımı uygulandı.
2. **Generate çağrısında ayrıştırma istisnası** LangChain'de yürütücüyü düşürür; burada `generate_ham` (kesilmiş tam çıktı) sayılır (kart §3 "bulunmazsa").
3. Kart §3(a) sapması (kartta beyanlı): Final Answer önce + eylem, `"\n\n"` yoksa metin sonuna kadar alınır.
4. Kart §2 ön işleme sırası harfiyen: kırpma (boşluk/ters tırnak/tırnak) **sonra** sondaki tek `=`. Bu yüzden `` `4+4` = `` geçersiz sayılır (ters tırnak `=`'den önce olduğu için kalır); yeniden yazım eklenmedi.
5. Kalıcı API hatası: problem kaydı `hata` alanıyla yazılır (pred None); birleştirmede "tamamlanmamış" sayılır → K5 §6.1 kurtarması (`--ids`, aynı seed, `-ek<n>`).
6. Dosya adı: şef talimatı `hesap.py` diyordu; kart §2 ve "Uygulama notu" `hesap_makinesi.py` dediği için kartın adı kullanıldı.

## Mekanik takma adlar (test kipi)
`k5_test_sarmal.py` test kipinde `MEKANIK_DESEN` dışındaki anahtarları `test_kilitli.json`'a taşır. Kapı alanları sarmalın deseninde kalsın diye oranların `toplam_*` takma adları da yazılır: `toplam_arac_hata_orani`, `toplam_adim_siniri_orani`, `toplam_ayristirma_hatasi_orani`, `toplam_gecersiz_arac_orani`, `toplam_finish_yok_orani`, `toplam_obs_kesildi_orani`, `toplam_boxed_final_orani`, `toplam_arac_kullanim_orani`, `toplam_gecerli_gozlem_problem_orani` (değer = aynı adın `toplam_`'sız hâli). `none_orani` (problem düzeyi son karar None) ve `kirpildi_orani` (çağrı düzeyi `finish_reason=length`) zaten desende.

## Koşma (WS kökünden; hız: `MISTRAL_RPM=1200 DEBATE_PARALEL=32`, ek-test kuyruğuyla eşzamanlıysa toplam ≤ 1500/dk)
```bash
env/.venv/bin/python -I varyantlar/h09-react/test_react.py          # rc=0 ⇔ 17/17
env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h09-react/react_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
# val: kuyruk ek-val-react (aşama 1 duman · 2 val300[0:40] S0 · 3 val300 × S=0,1,2) — ŞEF başlatır
# test: kuyruk ek-test-react (aşama 1 test-dalı duman smoke20 · 2 test1319[0:40] S0 · 3 S0 --offset 40, S1, S2), --test-kilidi-ac
env/.venv/bin/python -I varyantlar/h09-react/birlestir_h09.py --seed 0 --varyant h09-react-test   # parçalar → birleşik
```
