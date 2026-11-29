#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
kayit_kaynak.py — H08 (ve H04-test sarmalı) için ebeveyn KAYIT yükleyicisi. tur2_ortak.h01_kaydi'nin AYNI sözleşmesi
(rel, split, S) → {id: satır}; ek olarak scripts/k5_birlestir.py çıktısı olan BİRLEŞİK dizinleri de kabul eder.

Neden gerekli: tur2_ortak.h01_kaydi (değiştirilmez) yalnız tek koşum dizini okur (`.done` rc=0 + debate_config.json).
K5 birleşik test kayıtlarında `.done` ve debate_config.json yoktur (birlesik_manifest.json + kaynak_config.json vardır).
on-kayit-K5 §1 T4 komut biçimi (`--h01-run <birleşik>`) bu yüzden mevcut kodla koşamaz; bu modül tur2_ortak'ı DEĞİŞTİRMEDEN,
yalnız çağıran süreçte `T.h01_kaydi` adını birleşik-farkında yükleyiciye bağlar (normal dizinde davranış birebir aynı:
aynı denetimler, aynı dönüş).

Birleşik dizin denetimi (biri tutmazsa ValueError): manifest kol ∈ beklenen, seed = S, split = split, n_problem = satır
sayısı, predictions_sha256 = dosyanın gerçek sha256'sı, tüm parçalar rc = 0; kaynak_config.json arglar split/seed;
her satırda seed_S = S ve split = split, id tekrar yok.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

WS = Path(__file__).resolve().parents[2]
SURUM = "h08-kayit-kaynak-v1"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dizin(rel: str) -> Path:
    p = Path(rel)
    return p if p.is_absolute() else WS / p


def birlesik_mi(rd: Path) -> bool:
    return (rd / "birlesik_manifest.json").exists()


def yapilandirma(rel: str) -> dict:
    """Koşum dizininde debate_config.json, birleşikte kaynak_config.json (= ilk parçanın debate_config.json'u)."""
    rd = dizin(rel)
    p = rd / ("kaynak_config.json" if birlesik_mi(rd) else "debate_config.json")
    return json.loads(p.read_text(encoding="utf-8"))


def kayit_meta(rel: str) -> dict:
    rd = dizin(rel)
    cfg = yapilandirma(rel)
    m = {"yol": str(rd.relative_to(WS)) if str(rd).startswith(str(WS)) else str(rd), "ad": rd.name,
         "tur": "birlesik" if birlesik_mi(rd) else "kosum", "predictions_sha256": sha256(rd / "predictions.jsonl"),
         "betik": cfg.get("betik"), "giris_betigi": cfg.get("giris_betigi"), "split": cfg["arglar"]["split"],
         "seed": int(cfg["arglar"]["seed"]), "ebeveyn_h01_run": cfg.get("ebeveyn_h01_run"),
         "ebeveyn_h01_predictions_sha256": cfg.get("ebeveyn_h01_predictions_sha256")}
    if birlesik_mi(rd):
        man = json.loads((rd / "birlesik_manifest.json").read_text(encoding="utf-8"))
        m["parcalar"] = [{"run_id": p["run_id"], "sha256": p["sha256"], "rc": p["rc"]} for p in man["parcalar"]]
    return m


def kayit_yukle(rel: str, split: str, S: int, kollar: tuple = ("h01", "tur2")) -> dict:
    """{id: satır}. Normal koşum dizini: tur2_ortak.h01_kaydi ile aynı denetimler. Birleşik: modül belgesindeki denetimler."""
    rd = dizin(rel)
    if birlesik_mi(rd):
        man = json.loads((rd / "birlesik_manifest.json").read_text(encoding="utf-8"))
        if man.get("kol") not in kollar:
            raise ValueError(f"birleşik kayıt kolu {man.get('kol')} ∉ {kollar}: {rel}")
        if int(man["seed"]) != S or man["split"] != split:
            raise ValueError(f"birleşik kayıt split/seed uyuşmuyor: {rel} ({man['split']}, S={man['seed']})")
        if any(p.get("rc") != 0 for p in man["parcalar"]):
            raise ValueError(f"birleşik kaydın rc≠0 parçası var: {rel}")
        gercek = sha256(rd / "predictions.jsonl")
        if man.get("predictions_sha256") != gercek:
            raise ValueError(f"birleşik predictions.jsonl sha256 manifestle uyuşmuyor: {rel}")
    else:
        done = json.loads((rd / ".done").read_text(encoding="utf-8"))
        if done.get("rc") != 0:
            raise ValueError(f"kayıt damgası rc={done.get('rc')} ≠ 0: {rel}")
    cfg = yapilandirma(rel)
    if cfg["arglar"]["split"] != split or int(cfg["arglar"]["seed"]) != S:
        raise ValueError(f"kayıt split/seed uyuşmuyor: {rel} ({cfg['arglar']['split']}, S={cfg['arglar']['seed']})")
    d = {}
    for s in (rd / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if s.strip():
            r = json.loads(s)
            assert r["seed_S"] == S and r["split"] == split
            if r["id"] in d:
                raise ValueError(f"tekrarlı id {r['id']}: {rel}")
            d[r["id"]] = r
    if birlesik_mi(rd) and len(d) != int(man["n_problem"]):
        raise ValueError(f"birleşik satır sayısı {len(d)} ≠ manifest n_problem {man['n_problem']}")
    return d


def h01_kaydi_birlesik_farkinda(rel: str, split: str, S: int) -> dict:
    """tur2_ortak.h01_kaydi yerine bağlanacak fonksiyon (aynı imza, aynı dönüş)."""
    return kayit_yukle(rel, split, S)


def kaynak_coz(varyant: str, split: str, S: int, ids: list[str], runs: Path | None = None) -> str:
    """`--kaynak-varyant` çözümü: runs/ altında (a) <varyant>_s<S>_birlesik (en yeni) varsa o; yoksa (b) .done rc=0,
    config.varyant ∈ {varyant, varyant-ek<n>}, seed = S, split = split olan ve İSTENEN BÜTÜN id'leri içeren TEK koşum
    dizini. Birden çok aday ya da hiç aday yoksa ValueError (sessiz seçim yok)."""
    runs = runs or (WS / "runs")
    bir = sorted(d for d in runs.glob(f"*_{varyant}_s{S}_birlesik") if d.is_dir())
    if bir:
        return str(bir[-1].relative_to(WS))
    desen = re.compile(rf"^\d{{8}}-\d{{6}}_{re.escape(varyant)}(-ek\d+)?_s{S}(-\d+)?$")
    aday = []
    for d in sorted(runs.iterdir()):
        if not d.is_dir() or not desen.match(d.name) or not (d / ".done").exists() or not (d / "debate_config.json").exists():
            continue
        c = json.loads((d / "config.json").read_text(encoding="utf-8")) if (d / "config.json").exists() else {}
        if not re.fullmatch(rf"{re.escape(varyant)}(-ek\d+)?", str(c.get("varyant", ""))) or str(c.get("seed")) != str(S):
            continue
        if json.loads((d / ".done").read_text(encoding="utf-8")).get("rc") != 0:
            continue
        cfg = json.loads((d / "debate_config.json").read_text(encoding="utf-8"))
        if cfg["arglar"]["split"] != split:
            continue
        mevcut = {json.loads(s)["id"] for s in open(d / "predictions.jsonl", encoding="utf-8") if s.strip()}
        if set(ids) <= mevcut:
            aday.append(d)
    if len(aday) != 1:
        raise ValueError(f"--kaynak-varyant {varyant} s{S} {split}: istenen {len(ids)} id'yi kapsayan "
                         f"{len(aday)} koşum dizini ({[d.name for d in aday]}); tam olarak 1 olmalı (ya da birleşik)")
    return str(aday[0].relative_to(WS))


class h01_R_kisitli:
    """Bağlam yöneticisi: H04 metrikler_h04, H01 yan-yana satırları için DC.ozet_metrikler(h01, 2) çağırır (val H01 kaydında
    keşifsel tur-2 var). H01 TEST kaydı R=1'dir → IndexError. Bu süreçte, çağrı süresince, R kayıttaki en küçük tur sayısına
    kısıtlanır: R_etkin = min(R, min_s len(turlar) − 1). Val kayıtlarında (R=2 mevcut) davranış BİREBİR aynıdır; yalnız
    `h01_*` yan-yana alanları etkilenir (H04/H08 ana metrikleri DC.ozet_metrikler(..., 1) ile zaten R=1)."""

    def __init__(self, DC):
        self.DC, self.orijinal = DC, None

    def __enter__(self):
        self.orijinal = self.DC.ozet_metrikler
        orj = self.orijinal

        def kisitli(satirlar, R):
            rmax = min(len(s["turlar"]) for s in satirlar) - 1 if satirlar else R
            return orj(satirlar, min(R, rmax))
        self.DC.ozet_metrikler = kisitli
        return self

    def __exit__(self, *a):
        self.DC.ozet_metrikler = self.orijinal
        return False
