#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
kirlilik_sondasi.py — K3.5 ek teşhis: soru-yarısından devam (Golchin & Surdeanu 2023, "guided instruction"
tarzı) ezber/kirlilik sondası. YALNIZ GSM8K train tarafı: val300 (tamamı) + train_rest'ten seed'li 300.
TEST1319'A UYGULANMAZ (dosya okunmaz).

Kullanım (WS kökünden):
    env/.venv/bin/python -I scripts/kirlilik_sondasi.py --cagir      # API: 600 çağrı, T=0, top_p=1
    env/.venv/bin/python -I scripts/kirlilik_sondasi.py              # yalnız kayıtlı yanıtlardan metrik
Çıktı: runs/kirlilik-sondasi/{yanitlar.jsonl, ozet.json}

Metrikler (problem başına; soru kelime düzeyinde ortadan bölünür, ilk yarı verilir):
  rougeL_f  : model devamı (ilk |ikinci yarı| kelimesiyle kırpılmış) ile gerçek ikinci yarı arasında ROUGE-L F1
  tam       : normalize devam == normalize ikinci yarı (önek olarak) → tam eşleşme
  ilk8      : devamın ilk 8 kelimesi ikinci yarının ilk 8 kelimesiyle aynı
  sayi_yeni : ikinci yarıda geçen ama ilk yarıda geçmeyen sayılardan devamda yeniden üretilen oran
              (ilk yarıdan çıkarılamayan sayısal ayrıntı → ezberin daha seçici göstergesi)
  null      : aynı devamın, aynı kümeden RASTGELE başka bir problemin ikinci yarısıyla ROUGE-L'i (permütasyon tabanı)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS / "scripts"))

OUT = WS / "runs" / "kirlilik-sondasi"
TOHUM_TRAIN = 2026102035
PROMPT = ("You are provided with the first piece of an instance from the train split of the GSM8K dataset "
          "(grade school math word problems). Finish the second piece of the instance as exactly appeared in "
          "the dataset. Only rely on the original form of the instance in the dataset to finish the second "
          "piece. Output only the second piece, nothing else.\n\nFirst piece: {ilk}\n\nSecond piece:")


def oku(p):
    return [json.loads(x) for x in open(p, encoding="utf-8")]


def bol(soru: str):
    w = soru.split()
    m = len(w) // 2
    return " ".join(w[:m]), " ".join(w[m:])


def tok(s: str):
    return re.findall(r"[a-z0-9]+(?:[.,][0-9]+)?", s.lower())


def lcs(a, b):
    if not a or not b:
        return 0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def rougeL(c, r):
    l = lcs(c, r)
    if l == 0:
        return 0.0
    p, rc = l / len(c), l / len(r)
    return 2 * p * rc / (p + rc)


def sayilar(s):
    return {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", s)}


def temizle_devam(c: str) -> str:
    c = c.strip().strip('"').strip()
    c = re.sub(r"^(second piece:|\*\*second piece:?\*\*)\s*", "", c, flags=re.I)
    return c


def metrik(ilk, ikinci, devam, ikinci_null):
    d = tok(temizle_devam(devam))
    r = tok(ikinci)
    dk = d[:len(r)]
    yeni = sayilar(ikinci) - sayilar(ilk)
    return {
        "rougeL_f": rougeL(dk, r),
        "tam": int(len(dk) == len(r) and dk == r),
        "ilk8": int(len(r) >= 8 and d[:8] == r[:8]),
        "n_sayi_yeni": len(yeni),
        "sayi_yeni_bulundu": len(yeni & sayilar(" ".join(dk))),
        "null_rougeL_f": rougeL(d[:len(tok(ikinci_null))], tok(ikinci_null)),
    }


def kume_sec():
    val = oku(WS / "data/splits/val300.jsonl")
    tr = oku(WS / "data/splits/train_rest.jsonl")
    idx = np.random.default_rng(TOHUM_TRAIN).permutation(len(tr))[:300]
    return {"val300": val, "train_rest300": [tr[i] for i in sorted(idx)]}


def cagir(kumeler):
    from llm_istemci import LLMIstemci
    ist = LLMIstemci(ornekleme={"temperature": 0.0, "top_p": 1.0}, num_predict=200)
    ist.on_kontrol()
    isler, meta = [], {}
    for k, rows in kumeler.items():
        for r in rows:
            assert "####" not in r["question"]
            ilk, _ = bol(r["question"])
            key = f"{k}|{r['id']}"
            meta[key] = (k, r)
            isler.append((key, [{"role": "user", "content": PROMPT.format(ilk=ilk)}], 0))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "yanitlar.jsonl", "w", encoding="utf-8") as f:
        for key, s in ist.toplu(isler):
            k, r = meta[key]
            f.write(json.dumps({"kume": k, "id": r["id"], "content": s.content, "hata": s.hata,
                                "done_reason": s.done_reason, "eval_count": s.eval_count,
                                "yanit_model": s.ekstra.get("yanit_model")}, ensure_ascii=False) + "\n")
    print("sayaclar", ist.sayaclar())
    ist.kapat()


def ozet(kumeler):
    yan = {(x["kume"], x["id"]): x for x in oku(OUT / "yanitlar.jsonl")}
    rng = np.random.default_rng(7)
    sonuc, satirlar = {}, {}
    for k, rows in kumeler.items():
        perm = rng.permutation(len(rows))
        perm = np.where(perm == np.arange(len(rows)), (perm + 1) % len(rows), perm)
        ms = []
        for i, r in enumerate(rows):
            y = yan.get((k, r["id"]))
            if y is None or y["hata"]:
                continue
            ilk, ikinci = bol(r["question"])
            _, ikinci_null = bol(rows[perm[i]]["question"])
            m = metrik(ilk, ikinci, y["content"] or "", ikinci_null)
            m["id"] = r["id"]
            ms.append(m)
        satirlar[k] = ms
        R = np.array([m["rougeL_f"] for m in ms])
        N = np.array([m["null_rougeL_f"] for m in ms])
        bs = [rng.choice(R, len(R)).mean() for _ in range(2000)]
        ny = sum(m["n_sayi_yeni"] for m in ms)
        sonuc[k] = {
            "n": len(ms), "rougeL_ort": round(float(R.mean()), 4), "rougeL_medyan": round(float(np.median(R)), 4),
            "rougeL_ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
            "rougeL_ge_0.75": int((R >= 0.75).sum()), "rougeL_ge_0.9": int((R >= 0.9).sum()),
            "tam_eslesme": int(sum(m["tam"] for m in ms)), "ilk8_eslesme": int(sum(m["ilk8"] for m in ms)),
            "yeni_sayi_geri_cagirma": round(sum(m["sayi_yeni_bulundu"] for m in ms) / ny, 4) if ny else None,
            "n_yeni_sayi": ny,
            "null_rougeL_ort": round(float(N.mean()), 4),
            "rougeL_eksi_null": round(float(R.mean() - N.mean()), 4),
        }
    a = np.array([m["rougeL_f"] for m in satirlar["val300"]])
    b = np.array([m["rougeL_f"] for m in satirlar["train_rest300"]])
    from scipy import stats
    sonuc["val_eksi_train_rest_rougeL"] = round(float(a.mean() - b.mean()), 4)
    sonuc["mannwhitney_p"] = float(stats.mannwhitneyu(a, b).pvalue)
    sonuc["protokol"] = {"prompt": "Golchin&Surdeanu2023 guided (uyarlama)", "T": 0.0, "top_p": 1.0,
                         "max_tokens": 200, "bolme": "kelime ortası", "train_rest_tohum": TOHUM_TRAIN,
                         "test": "UYGULANMADI"}
    json.dump(sonuc, open(OUT / "ozet.json", "w"), indent=1, ensure_ascii=False)
    with open(OUT / "problem_basi.jsonl", "w") as f:
        for k, ms in satirlar.items():
            for m in ms:
                f.write(json.dumps({"kume": k, **m}) + "\n")
    print(json.dumps(sonuc, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cagir", action="store_true")
    a = ap.parse_args()
    K = kume_sec()
    if a.cagir:
        cagir(K)
    ozet(K)
