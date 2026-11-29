#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
birlestir_h09.py — on-kayit-ek §2.8 / §11.4(5): H09 ReAct parçalı test koşumlarını (aşama 2 test1319[0:40] S0 + aşama 3
S0 --offset 40, S1, S2; kesinti `--ids` parçaları `-ek<n>`) seed başına TEK kayda birleştiren İNCE SARMAL.
scripts/k5_birlestir.py ve scripts/ek_birlestir.py DEĞİŞTİRİLMEZ (sha256 kilitli). k5_birlestir.birlestir() AYNEN çağrılır
(aynı iddialar: id kümesi = split, tekrar yok, tamamlanmış kayıt çakışması yok, seed beklenen, parça kimliği aynı); yalnız bu
süreçte H09 kayıt şemasını tanıyan dört ad bağlanır (parca_oku, kol_bul, seed_denetle, _ajanlar) ve çıkış yazımı burada
yapılır (kaynak_config.json = react_config.json). LLM çağrısı yok; DOĞRULUK HESAPLAMAZ, BASMAZ.

Tamamlanmış kayıt: kayıtta `hata` yok, hiçbir çağrıda `hata` yok ve çıkış yolu parse_finish/generate_finish/generate_ham.
Seed iddiası: seed_S = S ve her çağrının seed'i = 300000 + 1000·S + i (i = 0..n−1 sıralı).
Kullanım (WS kökünden):
  env/.venv/bin/python -I varyantlar/h09-react/birlestir_h09.py --seed 0 --varyant h09-react-test [--kuru]
  env/.venv/bin/python -I varyantlar/h09-react/birlestir_h09.py --seed 0 --split smoke20 --parcalar runs/<duman> --kuru
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_birlestir as K  # noqa: E402

SURUM = "birlestir-h09-v1"
BETIK = "varyantlar/h09-react/react_kos.py"
TAMAM_YOLLAR = ("parse_finish", "generate_finish", "generate_ham")


def seed_react(S: int, i: int) -> int:
    return 300000 + 1000 * S + i


def _kimlik(bc: dict) -> dict:
    a, ist = bc.get("arglar", {}), bc.get("istemci", {})
    return {"model": ist.get("model"), "model_digest": ist.get("model_digest"), "ornekleme": ist.get("ornekleme"),
            "num_predict": ist.get("num_predict"), "num_ctx": ist.get("num_ctx"), "think": ist.get("think"),
            "split": a.get("split"), "split_sha256": bc.get("split_sha256"), "seed": a.get("seed"),
            "degerlendirici": bc.get("degerlendirici"), "seed_kurali": bc.get("seed_kurali"), "betik": bc.get("betik"),
            "betik_sha256": bc.get("betik_sha256"), "betik_sha256_ek": bc.get("betik_sha256_ek"),
            "paylasilan_sha256": bc.get("paylasilan_sha256"), "prompt_sha1": (bc.get("prompt") or {}).get("sha1"),
            "kaynak_dosyalar": {k: v.get("sha1") for k, v in ((bc.get("kaynak") or {}).get("dosyalar") or {}).items()},
            "hesap_makinesi": bc.get("hesap_makinesi"), "max_iterasyon": bc.get("max_iterasyon"),
            "stop_taklidi": bc.get("stop_taklidi")}


def tamam_mi(r: dict) -> bool:
    return (r.get("hata") is None and bool(r.get("cagrilar")) and all(c.get("hata") is None for c in r["cagrilar"])
            and r.get("cikis_yolu") in TAMAM_YOLLAR)


def parca_oku(rd, kol):
    rd = Path(rd)
    bcp = rd / "react_config.json"
    if not bcp.exists():
        raise K.BirlestirmeHatasi(f"{rd.name}: react_config.json yok")
    bc = json.loads(bcp.read_text(encoding="utf-8"))
    if bc.get("betik") != BETIK:
        raise K.BirlestirmeHatasi(f"{rd.name}: betik {bc.get('betik')} ≠ {BETIK}")
    kc = json.loads((rd / "config.json").read_text(encoding="utf-8")) if (rd / "config.json").exists() else {}
    done = json.loads((rd / ".done").read_text(encoding="utf-8")) if (rd / ".done").exists() else {}
    pf, kaynak = rd / "predictions.jsonl", "predictions.jsonl"
    if not pf.exists():
        pf, kaynak = rd / "predictions.partial.jsonl", "predictions.partial.jsonl (çöken parça)"
        if not pf.exists():
            raise K.BirlestirmeHatasi(f"{rd.name}: predictions.jsonl/partial yok")
    tamam, eksik = {}, []
    for r in K.oku_jsonl(pf):
        if r["id"] in tamam:
            raise K.BirlestirmeHatasi(f"{rd.name}: parça içinde tekrarlı id {r['id']}")
        (tamam.__setitem__(r["id"], r) if tamam_mi(r) else eksik.append(r["id"]))
    mek = {}
    if (rd / "metrics.json").exists():
        m = json.loads((rd / "metrics.json").read_text(encoding="utf-8"))
        mek = {k: v for k, v in m.items() if K.mekanik_mi(k)}
    return {"rd": rd, "run_id": rd.name, "bc": bc, "kc": kc, "rc": done.get("rc"), "kaynak": kaynak, "sha256": K.sha256(pf),
            "tamam": tamam, "eksik": sorted(set(eksik) - set(tamam)),
            "baslangic": kc.get("baslangic") or bc.get("baslangic") or "", "kimlik": _kimlik(bc), "mekanik": mek}


def seed_denetle(kol, S, i, kayit):
    if int(kayit.get("seed_S", -1)) != S:
        raise K.BirlestirmeHatasi(f"{i}: seed_S {kayit.get('seed_S')} ≠ {S}")
    for j, c in enumerate(kayit["cagrilar"]):
        if int(c["i"]) != j or int(c["seed"]) != seed_react(S, j):
            raise K.BirlestirmeHatasi(f"{i}: çağrı {j} seed {c['seed']} ≠ {seed_react(S, j)}")


def _ajanlar(r):
    for c in r.get("cagrilar") or []:
        yield None, c


def birlestir(parcalar: list[Path], S: int, split: str, cakisma: str = "red"):
    eski = (K.parca_oku, K.kol_bul, K.seed_denetle, K._ajanlar)
    K.parca_oku = parca_oku
    K.kol_bul = lambda rd: "tur2" if (Path(rd) / "react_config.json").exists() else eski[1](rd)
    K.seed_denetle = seed_denetle
    K._ajanlar = _ajanlar
    try:
        satirlar, man = K.birlestir(parcalar, "tur2", S, split, cakisma)
    finally:
        K.parca_oku, K.kol_bul, K.seed_denetle, K._ajanlar = eski
    mt = man["mekanik_toplam"]
    mt.pop("none_orani_karar", None)
    mt.update({"none_orani_react": round(sum(r["pred"] is None for r in satirlar) / len(satirlar), 4),
               "cagri_per_problem": round(sum(r["n_cagri"] for r in satirlar) / len(satirlar), 4)})
    man["kol"] = "h09-react"
    man["ek_sarmal"] = {"surum": SURUM, "betik_sha256": K.sha256(Path(__file__).resolve()), "seed_S": S,
                        "k5_birlestir_sha256": K.sha256(WS / "scripts/k5_birlestir.py"),
                        "not": "k5_birlestir.birlestir() kol 'tur2' yolu; parca_oku/kol_bul/seed_denetle/_ajanlar H09 şemasına bağlandı"}
    return satirlar, man


def yaz(satirlar: list, man: dict, cikti: Path) -> Path:
    cikti.mkdir(parents=True, exist_ok=False)
    yedek = man.pop("_yedek_satirlar", [])
    tmp = cikti / "predictions.jsonl.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, cikti / "predictions.jsonl")
    if yedek:
        (cikti / "yedek").mkdir()
        with open(cikti / "yedek" / "cakisan_ikinci_kayitlar.jsonl", "w", encoding="utf-8") as f:
            for run_id, r in yedek:
                f.write(json.dumps({"_kaynak_run": run_id, **r}, ensure_ascii=False) + "\n")
    P0 = Path(man["parcalar"][0]["yol"])
    (cikti / "kaynak_config.json").write_text((P0 / "react_config.json").read_text(encoding="utf-8"), encoding="utf-8")
    man["predictions_sha256"] = K.sha256(cikti / "predictions.jsonl")
    man["seed_S"] = man["seed"]
    (cikti / "birlesik_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    assert hashlib.sha256((cikti / "predictions.jsonl").read_bytes()).hexdigest() == man["predictions_sha256"]
    return cikti


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True, help="S (0..2)")
    ap.add_argument("--split", default="test1319")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--parcalar", nargs="+")
    g.add_argument("--varyant")
    ap.add_argument("--kuyruk", default=None)
    ap.add_argument("--cakisma", choices=("red", "ilk"), default="red")
    ap.add_argument("--cikti", default=None)
    ap.add_argument("--kuru", action="store_true")
    a = ap.parse_args()
    parcalar = [Path(p) if Path(p).is_absolute() else WS / p for p in a.parcalar] if a.parcalar else \
        K.parca_kesfet(a.varyant, a.seed, a.kuyruk)
    if not parcalar:
        print("[birlestir-h09] RED: parça bulunamadı", file=sys.stderr)
        return 2
    try:
        satirlar, man = birlestir(parcalar, a.seed, a.split, a.cakisma)
    except (K.BirlestirmeHatasi, KeyError, FileNotFoundError) as e:
        print(f"[birlestir-h09] RED: {e}", file=sys.stderr)
        return 2
    print(f"[birlestir-h09] s{a.seed} {man['split']}: {man['n_problem']} problem, {man['n_satir']} satır, {len(man['parcalar'])} parça "
          f"({', '.join(p['run_id'] + ':' + str(p['n_birlesime_giren']) for p in man['parcalar'])}), çakışan {len(man['cakisan'])}, "
          f"çağrı/problem {man['mekanik_toplam']['cagri_per_problem']}")
    if a.kuru:
        return 0
    ad = a.varyant or "h09-react-test"
    cikti = Path(a.cikti) if a.cikti else WS / "runs" / f"{datetime.now():%Y%m%d-%H%M%S}_{ad}_s{a.seed}_birlesik"
    yaz(satirlar, man, cikti)
    print(f"[birlestir-h09] yazıldı → {cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
