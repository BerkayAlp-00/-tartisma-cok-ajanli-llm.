#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
teshis_sicaklik.py — K1/K3 öncesi protokol teşhisi (şef, 2026-10-20): örnekleme sıcaklığı seçimi.
YALNIZ train_rest (val300/test'e dokunmaz). Literatür çıpası: model kartı T<0.1 öneriyor; debate/SC çeşitlilik ister.
Ölçülen: T ∈ {0.0, 0.3, 0.7} için tek-örnek CoT doğruluğu; T>0 için iki seed arası cevap uyuşmazlığı (çeşitlilik)
ve 2 örnek arasında en az birinin doğru olması (oracle@2).
Çıktı: runs/teshis-sicaklik/{predictions.jsonl,ozet.json}
"""
import json
import random
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import degerlendir as D  # noqa: E402
import llm_istemci as LI  # noqa: E402
import promptlar as P  # noqa: E402

N, TOHUM = 200, 20261020
OUT = WS / "runs" / "teshis-sicaklik"
OUT.mkdir(parents=True, exist_ok=True)
probs = [json.loads(l) for l in (WS / "data/splits/train_rest.jsonl").open(encoding="utf-8")]
random.Random(TOHUM).shuffle(probs)
probs = probs[:N]
kollar = [(0.0, 0), (0.3, 0), (0.3, 1), (0.7, 0), (0.7, 1)]
sonuc = {}
with (OUT / "predictions.jsonl").open("w", encoding="utf-8") as f:
    for T, sd in kollar:
        ist = LI.LLMIstemci(ornekleme={"temperature": T, "top_p": 0.95 if T > 0 else 1.0})
        isler = [(p["id"], P.cot_mesajlari(p["question"]), sd) for p in probs]
        gold = {p["id"]: float(p["gold"]) for p in probs}
        for pid, s in ist.toplu(isler):
            pu = D.puanla(s.content, gold[pid])
            r = {"T": T, "seed": sd, "id": pid, "pred": pu.get("pred"), "dogru": pu.get("dogru"),
                 "out_tok": s.eval_count, "kirpildi": s.kirpildi, "hata": s.hata}
            sonuc[(T, sd, pid)] = r
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(T, sd, ist.sayaclar(), flush=True)
        ist.kapat()
ids = [p["id"] for p in probs]
oz = {"n": N, "tohum": TOHUM, "split": "train_rest", "kollar": {}}
for T, sd in kollar:
    rs = [sonuc[(T, sd, i)] for i in ids]
    oz["kollar"][f"T{T}_s{sd}"] = {"acc": round(sum(bool(r["dogru"]) for r in rs) / N, 4),
                                   "none": sum(r["pred"] is None for r in rs),
                                   "kirpildi": sum(bool(r["kirpildi"]) for r in rs),
                                   "ort_out_tok": round(sum(r["out_tok"] or 0 for r in rs) / N, 1)}
for T in (0.3, 0.7):
    a, b = [sonuc[(T, 0, i)] for i in ids], [sonuc[(T, 1, i)] for i in ids]
    oz[f"T{T}_uyusmazlik"] = round(sum(x["pred"] != y["pred"] for x, y in zip(a, b)) / N, 4)
    oz[f"T{T}_oracle2"] = round(sum(bool(x["dogru"]) or bool(y["dogru"]) for x, y in zip(a, b)) / N, 4)
(OUT / "ozet.json").write_text(json.dumps(oz, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(oz, ensure_ascii=False, indent=1))
