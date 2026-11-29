#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
k5_kuru_kosu.py — k5_birlestir.py + k5_analiz.py'nin VAL300 kayıtlarıyla uçtan uca "kuru koşusu" (on-kayit-K5 §6.2:
"val300 kayıtlarında tahlil-tur1 sayılarını yeniden üreterek doğrulanır"). Test kümesine dokunmaz, LLM çağrısı yok.
Çıktı yalnız sonuclar/_kuru-kosu/ altına (GERÇEK SONUÇ DEĞİL):
  birlesik/<kol>_s<S>/ (k5_birlestir; her val koşumu tek parça), platinum_vekil_ids.json / _gold.json (val'de Platinum
  yok → vekil: altın-şüpheli 7 çıkarılmış), k5-analiz.md/.json, k5-test-sayilar.json, test-leaderboard.md/.csv.
Kullanım (WS kökünden): env/.venv/bin/python -I scripts/k5_kuru_kosu.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
PY = str(WS / "env/.venv/bin/python")
OUT = WS / "sonuclar/_kuru-kosu"
COT = ["runs/20261020-155536_baseline_s0", "runs/20261020-155711_baseline_s1", "runs/20261020-155855_baseline_s2"]
SC = ["runs/20261020-160044_sc-havuz_s9", "runs/20261020-161833_sc-havuz_s10", "runs/20261020-163633_sc-havuz_s11"]
H01 = ["runs/20261020-173927_h01_s0", "runs/20261020-175504_h01_s1", "runs/20261020-181112_h01_s2"]
ALTIN7 = ["train-5515", "train-5599", "train-5458", "train-5520", "train-4834", "train-5776", "train-6286"]


def main() -> int:
    if (OUT / "birlesik").exists():
        shutil.rmtree(OUT / "birlesik")
    (OUT / "birlesik").mkdir(parents=True)
    hedef = {"cot": [], "sc": [], "h01": []}
    for kol, L, seedler in (("cot", COT, (0, 1, 2)), ("sc", SC, (9, 10, 11)), ("h01", H01, (0, 1, 2))):
        for S, rd in zip(seedler, L):
            c = OUT / "birlesik" / f"{kol}_s{S}"
            r = subprocess.run([PY, "-I", str(WS / "scripts/k5_birlestir.py"), "--kol", kol, "--seed", str(S), "--split", "val300",
                                "--parcalar", rd, "--cikti", str(c)], cwd=str(WS), capture_output=True, text=True)
            print(r.stdout.strip() or r.stderr.strip())
            if r.returncode:
                return r.returncode
            hedef[kol].append(str(c.relative_to(WS)))
    ids = [json.loads(s)["id"] for s in open(WS / "data/splits/val300.jsonl", encoding="utf-8") if s.strip()]
    (OUT / "platinum_vekil_ids.json").write_text(json.dumps(
        {"etiket": "VEKİL (kuru koşu): val300 − altın-şüpheli 7; Platinum DEĞİL", "ids": [i for i in ids if i not in ALTIN7]},
        ensure_ascii=False), encoding="utf-8")
    (OUT / "platinum_vekil_gold.json").write_text(json.dumps({"gold": {}}), encoding="utf-8")
    r = subprocess.run([PY, "-I", str(WS / "scripts/k5_analiz.py"), "--split", "val300", "--kuru", "--dogrula-tahlil",
                        "--cikti", str(OUT.relative_to(WS)), "--cot", *hedef["cot"], "--sc", *hedef["sc"], "--h01", *hedef["h01"],
                        "--platinum-ids", str((OUT / "platinum_vekil_ids.json").relative_to(WS)),
                        "--platinum-gold", str((OUT / "platinum_vekil_gold.json").relative_to(WS))], cwd=str(WS))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
