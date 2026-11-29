#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_ek_birlestir.py — scripts/ek_birlestir.py birim testleri (LLM yok, test kümesine dokunulmaz). EK kolların smoke20
duman kayıtları (H07 ToT, H04-test, H08-test) geçici parçalara bölünür (asıl koşum dizinlerine YAZILMAZ) ve smoke20 id
kümesine birleştirilir. Ayrıca: ToT seed iddiası (200000+1000S), H08 kaynak-bağlı kimlik alanlarının yalnız sarmalda
serbest olduğu (k5_birlestir doğrudan RED), kaynak H04 sha256 değişince RED, tekrar/eksik id RED.
Kullanım (WS kökünden): env/.venv/bin/python -I scripts/test_ek_birlestir.py   (rc=0 ⇔ hepsi geçti)
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_birlestir as K  # noqa: E402
import ek_birlestir as E  # noqa: E402

TOT = sorted((WS / "runs").glob("*_h07-tot-duman-fg_s0"))
H04 = sorted((WS / "runs").glob("*_h04-test-duman-fg2_s0"))
H08 = sorted((WS / "runs").glob("*_h08-test-duman-fg2_s0"))
TMP = Path(tempfile.mkdtemp(prefix="_ek_birlestir_test_", dir=str(WS / "sonuclar")))


def oku(p):
    return [json.loads(s) for s in open(p, encoding="utf-8") if s.strip()]


def parca(kaynak: Path, ad: str, satirlar: list, baslangic: str, cfg_degis=None) -> Path:
    d = TMP / ad
    d.mkdir(parents=True)
    for f in ("config.json", ".done", "metrics.json", "rakip_config.json", "debate_config.json"):
        if (kaynak / f).exists():
            shutil.copy(kaynak / f, d / f)
    with open(d / "predictions.jsonl", "w", encoding="utf-8") as fp:
        for r in satirlar:
            fp.write(json.dumps(r, ensure_ascii=False) + "\n")
    for cn in ("config.json",):
        c = json.loads((d / cn).read_text(encoding="utf-8")); c["baslangic"] = baslangic  # noqa: E702
        (d / cn).write_text(json.dumps(c), encoding="utf-8")
    bcn = "rakip_config.json" if (d / "rakip_config.json").exists() else "debate_config.json"
    c = json.loads((d / bcn).read_text(encoding="utf-8"))
    c["baslangic"] = baslangic
    if cfg_degis:
        cfg_degis(c)
    (d / bcn).write_text(json.dumps(c), encoding="utf-8")
    return d


def red_mi(f) -> str:
    try:
        f()
    except K.BirlestirmeHatasi as e:
        return str(e)
    raise AssertionError("RED bekleniyordu")


def test_tot_iki_parca():
    R = oku(TOT[-1] / "predictions.jsonl")
    a = parca(TOT[-1], "tot_a", R[:8], "2026-01-01T00:00:00")
    b = parca(TOT[-1], "tot_b", R[8:], "2026-01-01T00:00:01")
    sat, man, ek = E.birlestir([a, b], "tot", 0, "smoke20")
    assert len(sat) == 20 and [r["id"] for r in sat] == K.split_ids("smoke20") and man["seed"] == 200000
    assert ek["api_seed"] == 200000 and ek["tot_kimlik"]["sablon_sha1"].startswith("d7e3d4b7")
    # S=1 beklenirse seed iddiası RED
    assert "seed" in red_mi(lambda: E.birlestir([a, b], "tot", 1, "smoke20"))
    # k5_birlestir doğrudan (cot, S=0) → seed RED (ToT seed ad alanı farklı)
    assert "seed" in red_mi(lambda: K.birlestir([a, b], "cot", 0, "smoke20"))
    # eksik id
    c = parca(TOT[-1], "tot_c", R[8:-1], "2026-01-01T00:00:02")
    assert "eksik" in red_mi(lambda: E.birlestir([a, c], "tot", 0, "smoke20"))
    # farklı şablon kimliği
    d = parca(TOT[-1], "tot_d", R[8:], "2026-01-01T00:00:03", lambda c_: c_["tot"].update(sablon_sha1="x"))
    assert "kimlik" in red_mi(lambda: E.birlestir([a, d], "tot", 0, "smoke20"))


def test_h04_iki_parca():
    R = oku(H04[-1] / "predictions.jsonl")
    a = parca(H04[-1], "h04_a", R[:5], "2026-01-01T00:00:00")
    b = parca(H04[-1], "h04_b", R[5:], "2026-01-01T00:00:01")
    sat, man, ek = E.birlestir([a, b], "h04", 0, "smoke20")
    assert len(sat) == 20 and man["kol"] == "tur2" and ek["kol"] == "h04"
    assert "çakışma" in red_mi(lambda: E.birlestir([a, b, parca(H04[-1], "h04_c", R[3:6], "2026-01-01T00:00:02")], "h04", 0, "smoke20"))


def test_h08_kaynaga_bagli_kimlik_yalniz_sarmalda_serbest():
    R = oku(H08[-1] / "predictions.jsonl")

    def farkli_kaynak(c):
        c["arglar"]["h01_run"] = "runs/BASKA_h04-test_s0"
        c["ebeveyn_h01_predictions_sha256"] = "f" * 64
    a = parca(H08[-1], "h08_a", R[:7], "2026-01-01T00:00:00")
    b = parca(H08[-1], "h08_b", R[7:], "2026-01-01T00:00:01", farkli_kaynak)
    assert "kimlik" in red_mi(lambda: K.birlestir([a, b], "tur2", 0, "smoke20"))       # k5_birlestir doğrudan: RED
    sat, man, ek = E.birlestir([a, b], "h08", 0, "smoke20")
    assert len(sat) == 20 and len(ek["kaynak_h04_parcalari"]) == 2
    assert K._kimlik.__name__ == "_kimlik"                                              # yama geri alındı
    # başka bir kimlik farkı (örn. judge şablonu) hâlâ RED
    c = parca(H08[-1], "h08_c", R[7:], "2026-01-01T00:00:02", lambda c_: c_["promptlar"]["judge"].update(sha1="x"))
    assert "kimlik" in red_mi(lambda: E.birlestir([a, c], "h08", 0, "smoke20"))
    # kaynak H04 sha256 uyuşmazlığı RED
    d = parca(H08[-1], "h08_d", R[7:], "2026-01-01T00:00:03", lambda c_: c_.update(kaynak_h04_predictions_sha256="0" * 64))
    assert "değişmiş" in red_mi(lambda: E.birlestir([a, d], "h08", 0, "smoke20"))
    # farklı gerçek H01 RED
    e = parca(H08[-1], "h08_e", R[7:], "2026-01-01T00:00:04", lambda c_: c_.update(gercek_h01_predictions_sha256="1" * 64))
    assert "H01" in red_mi(lambda: E.birlestir([a, e], "h08", 0, "smoke20"))


def main() -> int:
    if not (TOT and H04 and H08):
        print("duman kayıtları yok (h07-tot-duman-fg, h04-test-duman-fg2, h08-test-duman-fg2)")
        return 1
    testler = [(n, f) for n, f in globals().items() if n.startswith("test_") and callable(f)]
    hata = 0
    try:
        for n, f in testler:
            try:
                f()
                print(f"  OK   {n}")
            except Exception:  # noqa: BLE001
                hata += 1
                print(f"  FAIL {n}\n{traceback.format_exc()}")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"{len(testler)} test, başarısız: {hata}")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
