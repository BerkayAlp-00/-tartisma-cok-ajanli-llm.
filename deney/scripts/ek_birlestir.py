#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ek_birlestir.py — on-kayit-ek §2.8: EK kolların (H07 ToT, H04-test, H08) parçalı test koşumlarını KOL × SEED başına tek
kayda birleştiren İNCE SARMAL. scripts/k5_birlestir.py DEĞİŞTİRİLMEZ; aynı birlestir()/yaz() fonksiyonları ve aynı
iddialar (id kümesi = split, tekrar yok, tamamlanmış kayıt çakışması yok, seed beklenen, parça kimliği aynı) kullanılır.
LLM çağrısı yok; DOĞRULUK HESAPLAMAZ, BASMAZ.

Kol eşlemesi:
  tot  → k5_birlestir kol "cot" (rakip_kos şeması). Beklenen satır seed'i = seed_tot(S) = 200000 + 1000·S: parçalar
         rakip_kos'a --seed seed_tot(S) ile koştuğundan birlestir(..., S=seed_tot(S)) çağrılır (kayıt seed'i ve arglar.seed
         aynı). Ek iddia: her parçanın rakip_config.tot alanı aynı (giriş betiği sha256, promptlar sha256, şablon sha1,
         README sha1) ve tot.seed_S = S.
  h04  → kol "tur2" aynen (H04-test parçaları; ebeveyn H01 test birleşik kaydı her parçada aynı).
  h08  → kol "tur2"; parça kimliğinden YALNIZ kaynak kayda bağlı iki alan çıkarılır: arglar.h01_run (= çözülen kaynak H04
         dizini) ve ebeveyn_h01_predictions_sha256 (= o dizinin sha256'sı); parçalar farklı H04 parçalarına dayanır
         ([0:40] ↔ [40:]). Yerine ek iddia: her parçanın kaynak_h04 dizini hâlâ aynı sha256'yı taşır ve aynı H04
         varyantına/seed'ine aittir; gerçek H01 kaydı (gercek_h01_predictions_sha256) bütün parçalarda aynıdır.
Parça keşfi: --varyant V (k5_birlestir.parca_kesfet: runs/*_V(-ek<n>)?_s<S>, config.varyant eşleşmeli, .done var) ya da
--parcalar. Çıktı: runs/<zaman>_<V>_s<S>_birlesik/ (k5_birlestir.yaz) + manifestte `ek_sarmal` alanı.

Kullanım (WS kökünden):
  env/.venv/bin/python -I scripts/ek_birlestir.py --kol tot --seed 0 --varyant h07-tot-test
  env/.venv/bin/python -I scripts/ek_birlestir.py --kol h04 --seed 0 --varyant h04-test
  env/.venv/bin/python -I scripts/ek_birlestir.py --kol h08 --seed 0 --varyant h08-test [--kuru]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_birlestir as K  # noqa: E402

EK_SURUM = "ek-birlestir-v1"
KOL = {"tot": "cot", "h04": "tur2", "h08": "tur2"}
BETIK = {"tot": "rakip_kos.py", "h04": "varyantlar/h04-critic-okuma/varyant_kos.py", "h08": "varyantlar/h08-tam-mimari/varyant_kos.py"}


def seed_tot(S: int) -> int:
    return 200000 + 1000 * S


def _cfg(rd: Path, kol: str) -> dict:
    return json.loads((rd / ("rakip_config.json" if KOL[kol] == "cot" else "debate_config.json")).read_text(encoding="utf-8"))


def ek_iddialar(parcalar: list[Path], kol: str, S: int) -> dict:
    """Kol-özel iddialar (biri tutmazsa BirlestirmeHatasi). Dönüş: manifest `ek_sarmal` alanı."""
    cf = [_cfg(Path(p), kol) for p in parcalar]
    for p, c in zip(parcalar, cf):
        if c.get("betik") != BETIK[kol]:
            raise K.BirlestirmeHatasi(f"{Path(p).name}: betik {c.get('betik')} ≠ {BETIK[kol]}")
    ek = {"surum": EK_SURUM, "kol": kol, "betik_sha256": K.sha256(Path(__file__).resolve()), "seed_S": S}
    if kol == "tot":
        kim = [{k: (c.get("tot") or {}).get(k) for k in ("giris_betigi_sha256", "promptlar_sha256", "sablon_sha1")}
               | {"readme_sha1": ((c.get("tot") or {}).get("kaynak") or {}).get("readme_sha1")} for c in cf]
        if any(None in x.values() for x in kim) or any(x != kim[0] for x in kim):
            raise K.BirlestirmeHatasi(f"ToT parça kimlikleri farklı/eksik: {kim}")
        if any(int(c["tot"]["seed_S"]) != S or int(c["tot"]["api_seed"]) != seed_tot(S) for c in cf):
            raise K.BirlestirmeHatasi("ToT seed_S/api_seed beklenen değil")
        ek["tot_kimlik"] = kim[0]
        ek["api_seed"] = seed_tot(S)
    if kol == "h08":
        kay = []
        for p, c in zip(parcalar, cf):
            src = WS / c["kaynak_h04_run"]
            if K.sha256(src / "predictions.jsonl") != c["kaynak_h04_predictions_sha256"]:
                raise K.BirlestirmeHatasi(f"{Path(p).name}: kaynak H04 kaydı ({src.name}) değişmiş (sha256)")
            kay.append({"parca": Path(p).name, "kaynak_h04_run": c["kaynak_h04_run"],
                        "kaynak_h04_predictions_sha256": c["kaynak_h04_predictions_sha256"],
                        "gercek_h01_predictions_sha256": c["gercek_h01_predictions_sha256"]})
        if len({x["gercek_h01_predictions_sha256"] for x in kay}) != 1:
            raise K.BirlestirmeHatasi("H08 parçaları farklı H01 kayıtlarına dayanıyor")
        if len({(c["kaynak_h04"]["seed"], c["kaynak_h04"]["split"]) for c in cf}) != 1:
            raise K.BirlestirmeHatasi("H08 parçalarının kaynak H04 split/seed'i farklı")
        ek["kaynak_h04_parcalari"] = kay
    return ek


def birlestir(parcalar: list[Path], kol: str, S: int, split: str, cakisma: str = "red"):
    ek = ek_iddialar(parcalar, kol, S)
    if kol == "tot":
        return (*K.birlestir(parcalar, "cot", seed_tot(S), split, cakisma), ek)
    if kol == "h04":
        return (*K.birlestir(parcalar, "tur2", S, split, cakisma), ek)
    orijinal = K._kimlik

    def kimlik_h08(k, bc):
        x = orijinal(k, bc)
        x.pop("ebeveyn_h01_predictions_sha256", None)
        x["arglar_sabit"] = {a: v for a, v in x["arglar_sabit"].items() if a != "h01_run"}
        return x
    K._kimlik = kimlik_h08
    try:
        return (*K.birlestir(parcalar, "tur2", S, split, cakisma), ek)
    finally:
        K._kimlik = orijinal


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kol", required=True, choices=sorted(KOL))
    ap.add_argument("--seed", type=int, required=True, help="S (ToT dahil; ToT'de API seed'i 200000+1000S beklenir)")
    ap.add_argument("--split", default="test1319")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--parcalar", nargs="+")
    g.add_argument("--varyant")
    ap.add_argument("--kuyruk", default=None)
    ap.add_argument("--cakisma", choices=("red", "ilk"), default="red")
    ap.add_argument("--cikti", default=None)
    ap.add_argument("--kuru", action="store_true", help="yalnız denetle, yazma")
    a = ap.parse_args()
    parcalar = [Path(p) if Path(p).is_absolute() else WS / p for p in a.parcalar] if a.parcalar else \
        K.parca_kesfet(a.varyant, a.seed, a.kuyruk)
    if not parcalar:
        print("[ek-birlestir] RED: parça bulunamadı", file=sys.stderr)
        return 2
    try:
        satirlar, man, ek = birlestir(parcalar, a.kol, a.seed, a.split, a.cakisma)
    except (K.BirlestirmeHatasi, KeyError, FileNotFoundError) as e:
        print(f"[ek-birlestir] RED: {e}", file=sys.stderr)
        return 2
    print(f"[ek-birlestir] {a.kol} s{a.seed} {man['split']}: {man['n_problem']} problem, {man['n_satir']} satır, "
          f"{len(man['parcalar'])} parça ({', '.join(p['run_id'] + ':' + str(p['n_birlesime_giren']) for p in man['parcalar'])}), "
          f"çakışan {len(man['cakisan'])}")
    if a.kuru:
        return 0
    ad = a.varyant or f"{a.kol}-test"
    cikti = Path(a.cikti) if a.cikti else WS / "runs" / f"{datetime.now():%Y%m%d-%H%M%S}_{ad}_s{a.seed}_birlesik"
    K.yaz(satirlar, man, cikti, KOL[a.kol])
    mp = cikti / "birlesik_manifest.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    m["ek_sarmal"] = ek
    m["seed_S"] = a.seed
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    assert hashlib.sha256((cikti / "predictions.jsonl").read_bytes()).hexdigest() == m["predictions_sha256"]
    print(f"[ek-birlestir] yazıldı → {cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
