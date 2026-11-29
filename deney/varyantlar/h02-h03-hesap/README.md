# h02-h03-hesap — H02 (seçici tartışma) ve H03 (uzunluk tetikli yükseltme): H01 kaydından hesap, 0 LLM çağrısı

**Ebeveynden farkı (tek cümle):** H02 = tur-0 3/3 oybirliğinde tartışma atlanır (karar ortak cevap, 3 çağrı), aksi hâlde H01 kararı; H03 = `S_0^0` > 1000 çıktı token'ı, kırpık ya da None ise H01 tur-0+tur-1'e yükseltilir, aksi hâlde karar `pred(S_0^0)` (1 çağrı). İkisi de H01 kaydının birebir alt kümesidir (`hipotezler/H02.md`, `H03.md`).

## Koşma (WS kökünden; koşum değil, CPU hesabı, saniyeler)
```bash
env/.venv/bin/python -I varyantlar/h02-h03-hesap/test_hesap.py     # rc=0 ⇔ 3/3 (sentetik tetik/karar/token vakaları)
env/.venv/bin/python -I varyantlar/h02-h03-hesap/hesap.py --h01 runs/<..>_h01_s0 runs/<..>_h01_s1 runs/<..>_h01_s2 --out sonuclar
```
Çıktı: `H02-secici-s{S}.csv`, `H03-uzunluk-s{S}.csv` (problem başına) ve `H02-H03-ozet.json` (seed başına: doğruluklar, Δ, McNemar χ²cc, tetik oranı + Wilson, token/çağrı, token azalması, dilim tablosu, oybirliği diliminde H01 C→W/W→C vaka listesi, kararlı-doğru 286 bozulma, temiz-val Δ (7 ve 2 hariç), çağrı ve token eşleşmiş kanonik/beklenen SC-k, CoT seed S kıyası, H03-sc ablasyonu, eşik-500 ve 2-örnek duyarlılıkları, AUROC; toplam: Jaccard ve kartların betikle denetlenen koşulları "mekanik bayrak" olarak; karar tahlilcinin).
Duman sınaması: `duman/` (smoke20 S=0; tetik yok, kod yolu ve kaynak birleştirme çalıştı; kararlı-doğru kümesi 286).
