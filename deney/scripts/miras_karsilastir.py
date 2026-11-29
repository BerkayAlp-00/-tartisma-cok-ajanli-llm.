#!/usr/bin/env python3
"""K2: bu WS'nin data/raw + data/splits dosyalarinin sha256'larini miras (qwen3) workspace'iyle karsilastirir
ve sonucu data/data_manifest.json'a 'miras_eslesme' anahtari olarak ekler. Dosya ICERIGI okunmaz (yalniz bayt hash'i).

Kullanim (WS kokunden):
    env/.venv/bin/python -I scripts/miras_karsilastir.py --data-dir data \
        --miras-data-dir ../11-1-debate-enhanced-multi-agent-consensus-improving/data
"""
import argparse
import hashlib
import json
import os

DOSYALAR = ["raw/train.jsonl", "raw/test.jsonl", "splits/train_rest.jsonl", "splits/val300.jsonl",
            "splits/smoke20.jsonl", "splits/test1319.jsonl", "splits/val300_seed20261012.json",
            "splits/test500_ids.json"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--miras-data-dir", required=True)
    a = ap.parse_args()
    d, m = os.path.abspath(a.data_dir), os.path.abspath(a.miras_data_dir)
    out = {"miras_dizin": m, "dosyalar": {}}
    for rel in DOSYALAR:
        p, q = os.path.join(d, rel), os.path.join(m, rel)
        r = {"ws_sha256": sha(p), "ws_bayt": os.path.getsize(p),
             "miras_sha256": sha(q) if os.path.exists(q) else None,
             "miras_bayt": os.path.getsize(q) if os.path.exists(q) else None}
        r["eslesme"] = r["ws_sha256"] == r["miras_sha256"]
        out["dosyalar"][rel] = r
    out["eslesen"] = sum(v["eslesme"] for v in out["dosyalar"].values())
    out["toplam"] = len(DOSYALAR)
    mp = os.path.join(d, "data_manifest.json")
    man = json.load(open(mp, encoding="utf-8"))
    man["miras_eslesme"] = out
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    for k, v in out["dosyalar"].items():
        print(("ESIT  " if v["eslesme"] else "FARKLI"), v["ws_bayt"], v["miras_bayt"], k)
    print(f"eslesen {out['eslesen']}/{out['toplam']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
