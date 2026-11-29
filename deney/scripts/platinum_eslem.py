#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
platinum_eslem.py — on-kayit-K5 §3.4 / §7 aşama 0: GSM8K-Platinum (madrylab/gsm8k-platinum) ↔ test1319 id eşlemesi.
KİLİT AÇILMADAN ÖNCE koşulur. Model çıktısı OKUNMAZ, hiçbir doğruluk HESAPLANMAZ; ekrana yalnız SAYILAR basılır
(test sorusu/cevabı metni basılmaz — "insan test içeriğini okumaz").

Kural (ön-kayıtlı, DEĞİŞTİRİLMEZ): soru metni normalize edilir = unicodedata NFC + tüm boşluk dizileri tek boşluk +
baş/son boşluk kırpma; sonra BİREBİR eşleşme aranır. Eşleşme sayısı 1209 değilse fark olduğu gibi raporlanır.
Yeniden etiket: eşleşen problemde Platinum altın sayısı (veri_hazirla.parse_gold ile aynı ayrıştırma) bizim gold'dan
|fark| ≥ 1e-6 ise "yeniden etiketlenmiş" sayılır; Platinum `cleaning_status` sayımı ayrıca raporlanır.

Kullanım (WS kökünden):
  HF_HOME=$PWD/data/hf_cache env/.venv/bin/python -I scripts/platinum_eslem.py
Çıktı:
  data/splits/test_platinum_ids.json    Platinum'da kalan test id'leri (sıra = test1319 sırası)
  data/splits/test_platinum_gold.json   yeniden etiketlenen problemlerin yeni altın değeri {id: gold}
  data/platinum_eslem.json              özet (revizyon, parquet sha256, sayılar, çıkarılan/yeniden etiketli id listeleri)
  data/data_manifest.json + .md         ek satır ("platinum")
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
REPO = "madrylab/gsm8k-platinum"
REVISION = "e762492455a1cf7967de89f05b6bef72fc713b66"   # HF commit sha (2026-10-20 dataset_info ile çözüldü; last_modified 2025-03-11)
PARQUET = "main/test-00000-of-00001.parquet"
PARQUET_LFS_SHA256 = "0c466762794c61ef364b7f72c3cb7e8bf9e5d8feca2c62e1bfce81eae7c7a1ea"
BEKLENEN = 1209
SURUM = "platinum-eslem-v1"


def norm(q: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", q)).strip()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def atomik(p: Path, veri):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def main() -> int:
    os.environ.setdefault("HF_HOME", str(WS / "data/hf_cache"))
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    sp = importlib.util.spec_from_file_location("veri_hazirla", WS / "scripts/veri_hazirla.py")
    VH = importlib.util.module_from_spec(sp); sp.loader.exec_module(VH)  # noqa: E702

    info = HfApi().dataset_info(REPO, revision=REVISION, files_metadata=True)
    assert info.sha == REVISION, f"revizyon çözülemedi: {info.sha}"
    lfs = {s.rfilename: (s.lfs or {}) for s in info.siblings}
    lfs_sha = lfs.get(PARQUET, {}).get("sha256") if lfs.get(PARQUET) else None
    yol = Path(hf_hub_download(REPO, PARQUET, repo_type="dataset", revision=REVISION))
    olculen = sha256(yol)
    assert olculen == PARQUET_LFS_SHA256 == (lfs_sha or PARQUET_LFS_SHA256), "parquet sha256 uyuşmuyor"
    tab = pq.read_table(yol).to_pylist()
    lisans = (info.card_data or {}).get("license") if info.card_data else None

    test = [json.loads(s) for s in open(WS / "data/splits/test1319.jsonl", encoding="utf-8") if s.strip()]
    assert len(test) == 1319
    test_sha = sha256(WS / "data/splits/test1319.jsonl")
    by_norm: dict[str, list[str]] = {}
    for r in test:
        by_norm.setdefault(norm(r["question"]), []).append(r["id"])
    gold = {r["id"]: r["gold"] for r in test}
    sira = {r["id"]: n for n, r in enumerate(test)}

    eslesen: dict[str, dict] = {}
    eslesmeyen_plat, cok_eslesme, plat_tekrar = 0, 0, 0
    durum_tum = Counter(r.get("cleaning_status") for r in tab)
    for r in tab:
        ids = by_norm.get(norm(r["question"]), [])
        if not ids:
            eslesmeyen_plat += 1
            continue
        if len(ids) > 1:
            cok_eslesme += 1
        i = ids[0]
        if i in eslesen:
            plat_tekrar += 1
            continue
        pg, _ = VH.parse_gold(r["answer"])
        eslesen[i] = {"plat_gold": pg, "durum": r.get("cleaning_status")}
    kalan = sorted(eslesen, key=lambda i: sira[i])
    cikarilan = sorted((i for i in gold if i not in eslesen), key=lambda i: sira[i])
    yeni_gold, ayrisamayan = {}, []
    for i in kalan:
        pg = eslesen[i]["plat_gold"]
        if pg is None:
            ayrisamayan.append(i)
            continue
        if abs(float(pg) - float(gold[i])) >= 1e-6:
            yeni_gold[i] = pg
    durum_kalan = Counter(eslesen[i]["durum"] for i in kalan)
    durum_yeni = Counter(eslesen[i]["durum"] for i in yeni_gold)

    meta = {"surum": SURUM, "kaynak": REPO, "revizyon": REVISION, "parquet": PARQUET, "parquet_sha256": olculen,
            "test1319_sha256": test_sha, "kural": "NFC + \\s+→' ' + strip; birebir eşleşme (on-kayit-K5 §3.4)",
            "olusturma_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    atomik(WS / "data/splits/test_platinum_ids.json", {**meta, "n": len(kalan), "ids": kalan})
    atomik(WS / "data/splits/test_platinum_gold.json", {**meta, "n": len(yeni_gold), "gold": yeni_gold})
    ozet = {**meta, "lisans": lisans, "n_platinum": len(tab), "n_test": len(test), "n_eslesen": len(kalan),
            "beklenen_eslesen": BEKLENEN, "fark_beklenen": len(kalan) - BEKLENEN,
            "n_platinum_eslesmeyen": eslesmeyen_plat, "n_coklu_test_eslesmesi": cok_eslesme,
            "n_platinum_tekrar": plat_tekrar, "n_cikarilan": len(cikarilan), "cikarilan_ids": cikarilan,
            "n_yeniden_etiket": len(yeni_gold), "yeniden_etiket_ids": sorted(yeni_gold, key=lambda i: sira[i]),
            "n_platinum_altin_ayrisamayan": len(ayrisamayan), "platinum_altin_ayrisamayan_ids": ayrisamayan,
            "cleaning_status_platinum_tum": dict(durum_tum), "cleaning_status_eslesen": dict(durum_kalan),
            "cleaning_status_yeniden_etiket": dict(durum_yeni),
            "f4_kumesi_n": len(cikarilan) + len(yeni_gold),
            "not": "Yalnız id/etiket eşlemesi; model çıktısı okunmadı, doğruluk hesaplanmadı. F4 kümesi = çıkarılan ∪ yeniden etiketli.",
            "betik_sha256": sha256(Path(__file__).resolve())}
    atomik(WS / "data/platinum_eslem.json", ozet)

    # data_manifest ek satırı
    mp = WS / "data/data_manifest.json"
    man = json.loads(mp.read_text(encoding="utf-8"))
    man["platinum"] = {k: ozet[k] for k in ("kaynak", "revizyon", "parquet", "parquet_sha256", "lisans", "n_platinum",
                                            "n_eslesen", "n_cikarilan", "n_yeniden_etiket", "kural", "olusturma_utc")}
    man["platinum"]["dosyalar"] = {p: {"sha256": sha256(WS / "data" / p)} for p in
                                   ("splits/test_platinum_ids.json", "splits/test_platinum_gold.json", "platinum_eslem.json")}
    atomik(mp, man)
    md = WS / "data/data_manifest.md"
    satir = (f"\n## Ek: GSM8K-Platinum eşlemesi (on-kayit-K5 §3.4; {ozet['olusturma_utc']}, `scripts/platinum_eslem.py`)\n"
             f"- Kaynak `{REPO}` @ `{REVISION}` (parquet sha256 `{olculen[:12]}…`, LFS ile eşleşti; lisans {lisans}).\n"
             f"- Kural: NFC + boşluk normalizasyonu, birebir soru eşleşmesi. Platinum {len(tab)} satır → test1319'da eşleşen "
             f"**{len(kalan)}** (beklenen {BEKLENEN}, fark {len(kalan) - BEKLENEN:+d}); çıkarılan {len(cikarilan)}; "
             f"yeniden etiketli {len(yeni_gold)}; Platinum'da eşleşmeyen satır {eslesmeyen_plat}.\n"
             f"- Dosyalar: `splits/test_platinum_ids.json`, `splits/test_platinum_gold.json`, `platinum_eslem.json`. "
             f"Yalnız id/etiket eşlemesi; model çıktısı yok, doğruluk hesaplanmadı.\n")
    metin = md.read_text(encoding="utf-8")
    if "## Ek: GSM8K-Platinum eşlemesi" not in metin:
        md.write_text(metin.rstrip("\n") + "\n" + satir, encoding="utf-8")
    print(json.dumps({k: ozet[k] for k in ("n_platinum", "n_eslesen", "fark_beklenen", "n_platinum_eslesmeyen",
                                          "n_coklu_test_eslesmesi", "n_platinum_tekrar", "n_cikarilan", "n_yeniden_etiket",
                                          "n_platinum_altin_ayrisamayan", "cleaning_status_platinum_tum",
                                          "cleaning_status_eslesen", "cleaning_status_yeniden_etiket", "f4_kumesi_n")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
