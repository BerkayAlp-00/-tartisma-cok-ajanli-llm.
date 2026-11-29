#!/usr/bin/env python3
"""Miras test500_ids.json'u YALNIZ indeks permutasyonuyla yeniden uretir (test icerigi OKUNMAZ).

Yontem (miras on-kayit, 2026-10-12): numpy.random.default_rng(20261012).permutation(1319)[:500],
sirali; id = 'test-<orijinal HF test indeksi>'. Bu workspace'te K5 test1319'un tamamini kullanir;
dosya yalniz miras izlenebilirligi icin tutulur.

Kullanim (WS kokunden):  env/.venv/bin/python -I scripts/test500_ids_uret.py --data-dir data
"""
import argparse
import json
import os
import tempfile

import numpy as np

SEED = 20261012
N_TEST = 1319
N = 500
ACIKLAMA = ("ÖN-KAYIT (2026-10-12, K3, plan C kullanıcı kararı): K5 test alt kümesi. YALNIZ indeks "
            "permütasyonuyla üretildi; test1319 içeriği OKUNMADI. Test kilidi K5'te açılınca bu id'ler "
            "test1319.jsonl'den süzülür.")
YONTEM = "numpy.random.default_rng(20261012).permutation(1319)[:500], sıralı; id = 'test-<orijinal HF test indeksi>'"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    a = ap.parse_args()
    idx = sorted(int(x) for x in np.random.default_rng(SEED).permutation(N_TEST)[:N])
    obj = {"_aciklama": ACIKLAMA, "yontem": YONTEM, "seed": SEED, "n": N, "ids": [f"test-{i}" for i in idx]}
    d = os.path.join(os.path.abspath(a.data_dir), "splits")
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")
    os.chmod(tmp, 0o444)
    os.replace(tmp, os.path.join(d, "test500_ids.json"))
    print(len(obj["ids"]), obj["ids"][:3])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
