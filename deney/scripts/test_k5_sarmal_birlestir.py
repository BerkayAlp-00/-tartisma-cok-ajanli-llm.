#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_k5_sarmal_birlestir.py — k5_birlestir.py ve k5_test_sarmal.py birim testleri, VAL kayıtlarıyla (test kümesine
dokunulmaz, LLM çağrısı yok). Gerçek val koşumları (H01 s0, CoT s0, SC havuz s9) yapay parçalara bölünür; parça
dizinleri geçici bir klasöre kurulur, asıl koşum dizinlerine YAZILMAZ.

Kullanım (WS kökünden):  env/.venv/bin/python -I scripts/test_k5_sarmal_birlestir.py   (rc=0 ⇔ hepsi geçti)
Geçici dizin: $K5_TEST_TMP (yoksa sistem geçici dizini).
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_birlestir as B  # noqa: E402
import k5_test_sarmal as SR  # noqa: E402

H01 = WS / "runs/20261020-173927_h01_s0"
COT = WS / "runs/20261020-155536_baseline_s0"
SC9 = WS / "runs/20261020-160044_sc-havuz_s9"
PY = str(WS / "env/.venv/bin/python")
TMP = Path(tempfile.mkdtemp(prefix="k5test_", dir=os.environ.get("K5_TEST_TMP")))


def oku(p):
    return [json.loads(s) for s in open(p, encoding="utf-8") if s.strip()]


def parca(kaynak: Path, ad: str, satirlar: list, baslangic: str, arg_ek: dict | None = None, cfg_degis=None,
          partial: bool = False, rc: int = 0) -> Path:
    d = TMP / ad
    d.mkdir()
    bcn = "rakip_config.json" if (kaynak / "rakip_config.json").exists() else "debate_config.json"
    bc = json.loads((kaynak / bcn).read_text(encoding="utf-8"))
    bc["arglar"].update(arg_ek or {})
    bc["baslangic"] = baslangic
    if cfg_degis:
        cfg_degis(bc)
    (d / bcn).write_text(json.dumps(bc, ensure_ascii=False), encoding="utf-8")
    kc = json.loads((kaynak / "config.json").read_text(encoding="utf-8"))
    kc["baslangic"] = baslangic
    (d / "config.json").write_text(json.dumps(kc, ensure_ascii=False), encoding="utf-8")
    (d / ".done").write_text(json.dumps({"rc": rc}), encoding="utf-8")
    shutil.copy(kaynak / "metrics.json", d / "metrics.json")
    fn = "predictions.partial.jsonl" if partial else "predictions.jsonl"
    with open(d / fn, "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return d


def hata_bekle(fn, icerik: str):
    try:
        fn()
    except B.BirlestirmeHatasi as e:
        assert icerik in str(e), f"beklenen '{icerik}', gelen: {e}"
        return
    raise AssertionError(f"BirlestirmeHatasi bekleniyordu ('{icerik}')")


# ───────────────────────────── birleştirme ─────────────────────────────
def test_h01_parcali_kesinti_birlesir_ve_ozdes():
    R = oku(H01 / "predictions.jsonl")
    assert len(R) == 300
    A = parca(H01, "h01_A", R[:40], "2026-01-01T00:00:00", {"limit": 40})
    eksik = [R[50]["id"], R[51]["id"], R[120]["id"]]
    yarim = copy.deepcopy(R[200]); yarim["turlar"][1]["ajanlar"][2]["hata"] = "HTTP 500"      # tamamlanmamış problem
    Bp = [r for r in R[40:] if r["id"] not in eksik and r["id"] != R[200]["id"]] + [yarim]
    Bd = parca(H01, "h01_B", Bp, "2026-01-01T01:00:00", {"offset": 40}, partial=True, rc=1)   # çöken parça
    C = parca(H01, "h01_C", [r for r in R if r["id"] in eksik + [R[200]["id"]]], "2026-01-01T02:00:00",
              {"ids": ",".join(eksik + [R[200]["id"]])})
    sat, man = B.birlestir([C, A, Bd], "h01", 0, "val300")
    assert [json.dumps(r, sort_keys=True) for r in sat] == [json.dumps(r, sort_keys=True) for r in R], "birleşik ≠ orijinal"
    assert man["n_problem"] == 300 and not man["cakisan"]
    p = {x["run_id"]: x for x in man["parcalar"]}
    assert p["h01_B"]["tamamlanmamis_ids"] == [R[200]["id"]] and "partial" in p["h01_B"]["kaynak_dosya"]
    assert [x["run_id"] for x in man["parcalar"]] == ["h01_A", "h01_B", "h01_C"]                 # baslangic sırası
    assert "accuracy" not in json.dumps(man["mekanik_toplam"]) and "dogru" not in json.dumps(man["mekanik_toplam"])
    out = B.yaz(sat, man, TMP / "h01_birlesik", "h01")
    assert hashlib.sha256((out / "predictions.jsonl").read_bytes()).hexdigest() == \
        hashlib.sha256((H01 / "predictions.jsonl").read_bytes()).hexdigest(), "birleşik dosya bayt-eşit değil"


def test_h01_eksik_id_reddedilir():
    R = oku(H01 / "predictions.jsonl")
    A = parca(H01, "h01_eA", R[:40], "2026-01-01T00:00:00", {"limit": 40})
    Bd = parca(H01, "h01_eB", R[41:], "2026-01-01T01:00:00", {"offset": 40})
    hata_bekle(lambda: B.birlestir([A, Bd], "h01", 0, "val300"), "1 id eksik")


def test_h01_cakisma_red_ve_ilk_kurali():
    R = oku(H01 / "predictions.jsonl")
    A = parca(H01, "h01_cA", R[:40], "2026-01-01T00:00:00", {"limit": 40})
    ikinci = copy.deepcopy(R[5]); ikinci["turlar"][0]["ajanlar"][0]["content"] = "FARKLI"
    Bd = parca(H01, "h01_cB", R[40:] + [ikinci], "2026-01-01T01:00:00", {"offset": 40})
    hata_bekle(lambda: B.birlestir([A, Bd], "h01", 0, "val300"), "çakışması")
    sat, man = B.birlestir([Bd, A], "h01", 0, "val300", cakisma="ilk")
    assert sat[5] == R[5] and man["cakisan"] == [{"id": R[5]["id"], "gecerli": "h01_cA", "yedek": "h01_cB"}]
    out = B.yaz(sat, man, TMP / "h01_cakisma_birlesik", "h01")
    y = oku(out / "yedek" / "cakisan_ikinci_kayitlar.jsonl")
    assert len(y) == 1 and y[0]["_kaynak_run"] == "h01_cB"


def test_h01_seed_ihlali_reddedilir():
    R = oku(H01 / "predictions.jsonl")
    R2 = copy.deepcopy(R); R2[10]["seed_S"] = 1
    hata_bekle(lambda: B.birlestir([parca(H01, "h01_s1", R2, "2026-01-01T00:00:00")], "h01", 0, "val300"), "seed_S")
    R3 = copy.deepcopy(R); R3[11]["turlar"][1]["ajanlar"][1]["seed"] = 100000
    hata_bekle(lambda: B.birlestir([parca(H01, "h01_s2", R3, "2026-01-01T00:00:00")], "h01", 0, "val300"), "ajan seed")
    hata_bekle(lambda: B.birlestir([parca(H01, "h01_s3", R, "2026-01-01T00:00:00")], "h01", 1, "val300"), "seed")


def test_h01_kimlik_farki_reddedilir():
    R = oku(H01 / "predictions.jsonl")
    A = parca(H01, "h01_kA", R[:40], "2026-01-01T00:00:00", {"limit": 40})
    for ad, degis, ic in (
            ("betik", lambda c: c["betik_sha256"].__setitem__("varyantlar/h01-du-debate/varyant_kos.py", "0" * 64), "betik_sha256"),
            ("prompt", lambda c: c["promptlar"]["du_tartisma"].__setitem__("sha1", "x"), "promptlar"),
            ("model", lambda c: c["istemci"].__setitem__("model", "ministral-8b-latest"), "model"),
            ("ornek", lambda c: c["istemci"]["ornekleme"].__setitem__("temperature", 0.0), "ornekleme"),
            ("R", lambda c: c["arglar"].__setitem__("R", 1), "arglar_sabit")):
        Bd = parca(H01, f"h01_k_{ad}", R[40:], "2026-01-01T01:00:00", {"offset": 40}, cfg_degis=degis)
        hata_bekle(lambda: B.birlestir([A, Bd], "h01", 0, "val300"), ic)
    # serbest alanlar (offset/limit/ids/paralel) farkı kabul
    Bd = parca(H01, "h01_k_serbest", R[40:], "2026-01-01T01:00:00", {"offset": 40, "paralel": 4})
    B.birlestir([A, Bd], "h01", 0, "val300")


def test_split_uyusmazligi_reddedilir():
    R = oku(H01 / "predictions.jsonl")
    hata_bekle(lambda: B.birlestir([parca(H01, "h01_sp", R, "2026-01-01T00:00:00")], "h01", 0, "smoke20"), "split")


def test_cot_parcali_birlesir():
    R = oku(COT / "predictions.jsonl")
    A = parca(COT, "cot_A", R[:40], "2026-01-01T00:00:00", {"limit": 40})
    Bd = parca(COT, "cot_B", R[40:], "2026-01-01T01:00:00", {"offset": 40})
    sat, man = B.birlestir([A, Bd], "cot", 0, "val300")
    assert sat == R and man["n_satir"] == 300
    R2 = copy.deepcopy(R); R2[3]["seed"] = 1
    hata_bekle(lambda: B.birlestir([parca(COT, "cot_s", R2, "2026-01-01T00:00:00")], "cot", 0, "val300"), "CoT seed")


def test_sc_havuz_ornek_hatasi_ids_ile_tamamlanir():
    R = oku(SC9 / "predictions.jsonl")
    assert len(R) == 3000
    hedef = R[100]["id"]
    Rb = copy.deepcopy(R)
    for r in Rb:
        if r["id"] == hedef and r["ornek_i"] == 7:
            r["hata"] = "429 kalıcı"
    A = parca(SC9, "sc_A", Rb[:400], "2026-01-01T00:00:00", {"limit": 40})
    Bd = parca(SC9, "sc_B", Rb[400:], "2026-01-01T01:00:00", {"offset": 40}, rc=4)
    hata_bekle(lambda: B.birlestir([A, Bd], "sc", 9, "val300"), "1 id eksik")
    C = parca(SC9, "sc_C", [r for r in R if r["id"] == hedef], "2026-01-01T02:00:00", {"ids": hedef})
    sat, man = B.birlestir([A, Bd, C], "sc", 9, "val300")
    assert sat == R and man["n_satir"] == 3000
    R2 = copy.deepcopy(R); R2[0]["seed"] = 9001
    hata_bekle(lambda: B.birlestir([parca(SC9, "sc_s", R2, "2026-01-01T00:00:00")], "sc", 9, "val300"), "SC seed")


def test_kesif_deseni_yalniz_eslesen_dizinler():
    runs = TMP / "runs_kesif"
    runs.mkdir()
    for ad, v, s in (("20261021-010000_h01-test_s0", "h01-test", "0"), ("20261021-020000_h01-test-ek1_s0", "h01-test-ek1", "0"),
                     ("20261021-030000_h01-test_s1", "h01-test", "1"), ("20261021-040000_h01-test-duman_s0", "h01-test-duman", "0"),
                     ("20261021-050000_h01-test_s0_birlesik", "h01-test", "0")):
        d = runs / ad; d.mkdir()
        (d / "config.json").write_text(json.dumps({"varyant": v, "seed": s, "kuyruk": "k5-test"}), encoding="utf-8")
        (d / ".done").write_text("{}", encoding="utf-8")
    bul = [d.name for d in B.parca_kesfet("h01-test", 0, "k5-test", runs)]
    assert bul == ["20261021-010000_h01-test_s0", "20261021-020000_h01-test-ek1_s0"], bul


# ───────────────────────────── sarmal ─────────────────────────────
def test_sarmal_h01_val_metrikleri_test_kipinde_suzulur_kayipsiz():
    rd = TMP / "sarmal_h01"; rd.mkdir()
    m = json.loads((H01 / "metrics.json").read_text(encoding="utf-8"))
    t = {("test_" + k[4:] if k.startswith("val_") else k): v for k, v in m.items()}
    (rd / "metrics.json").write_text(json.dumps(t, ensure_ascii=False), encoding="utf-8")
    (rd / "progress.json").write_text(json.dumps({"adim": 300, "toplam": 300, "n_hata": 0}), encoding="utf-8")
    yeni = SR.son_isle(rd, True)
    kil = json.loads((rd / "test_kilitli.json").read_text(encoding="utf-8"))
    yasak = [k for k in yeni if any(s in k for s in ("acc", "dogru", "oracle", "delta", "mcnemar", "alt_grup", "cw_", "wc_"))
             or k.startswith(("test_", "val_"))]
    assert not yasak, yasak
    assert "test_accuracy" in kil and "alt_grup" in kil and "cw_karar_t0_t1" in kil
    birlesim = {**{k: v for k, v in yeni.items() if not k.startswith("k5_")}, **{k: v for k, v in kil.items() if k != "k5_sarmal_tasinan_anahtarlar"}}
    assert birlesim == t, "kayıp/değişen anahtar var"
    for k in ("n_hata", "none_orani", "kirpildi_orani_t1", "cagri_per_problem", "n", "token_per_problem_ana"):
        assert k in yeni, k
    assert yeni["k5_metrics_test_anahtar"] == 0 and yeni["k5_test_kilitli_var"] == 1 and yeni["k5_progress_skor_alani"] == 0
    assert list(yeni)[0] not in ("test_accuracy",)


def test_sarmal_rakip_test_kipi_mevcut_kilitli_dosyayla_birlesir():
    rd = TMP / "sarmal_cot"; rd.mkdir()
    m = json.loads((COT / "metrics.json").read_text(encoding="utf-8"))
    dog = {"test_accuracy": m.pop("val_accuracy"), "n": m["n"], "n_dogru": m.pop("n_dogru"), "split": "test1319",
           "alt_grup": m.pop("alt_grup")}
    (rd / "metrics.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    (rd / "test_kilitli.json").write_text(json.dumps(dog, ensure_ascii=False), encoding="utf-8")
    yeni = SR.son_isle(rd, True)
    assert yeni["k5_tasinan_anahtar"] == 0, [k for k in m if not SR.mekanik_mi(k)]
    assert yeni["cagri_per_problem"] == 1.0 and json.loads((rd / "test_kilitli.json").read_text()) == dog


def test_sarmal_test_disi_kipte_mevcut_anahtarlar_degismez():
    rd = TMP / "sarmal_val"; rd.mkdir()
    m = json.loads((H01 / "metrics.json").read_text(encoding="utf-8"))
    (rd / "metrics.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    yeni = SR.son_isle(rd, False)
    assert {k: v for k, v in yeni.items() if not k.startswith("k5_")} == m and not (rd / "test_kilitli.json").exists()
    m2 = json.loads((SC9 / "metrics.json").read_text(encoding="utf-8"))
    rd2 = TMP / "sarmal_val_sc"; rd2.mkdir()
    (rd2 / "metrics.json").write_text(json.dumps(m2, ensure_ascii=False), encoding="utf-8")
    y2 = SR.son_isle(rd2, False)
    assert {k: v for k, v in y2.items() if k not in m2} == {**{k: v for k, v in y2.items() if k.startswith("k5_")}, "cagri_per_problem": 10.0}


def test_sarmal_uctan_uca_sahte_betik_rc_ve_suzme():
    sahte = TMP / "sahte_betik"; sahte.mkdir()
    (sahte / "kos.py").write_text(
        "import argparse, json, sys\nfrom pathlib import Path\n"
        "ap = argparse.ArgumentParser(); ap.add_argument('--split'); ap.add_argument('--out'); ap.add_argument('--rc', type=int, default=0)\n"
        "a = ap.parse_args(); rd = Path(a.out); rd.mkdir(parents=True, exist_ok=True)\n"
        "on = 'test_' if a.split == 'test1319' else 'val_'\n"
        "(rd/'metrics.json').write_text(json.dumps({on+'accuracy': 0.5, 'n': 2, 'n_hata': 0, 'n_cagri': 12, 'cw_karar_t0_t1': 1}))\n"
        "(rd/'progress.json').write_text(json.dumps({'adim': 2, 'toplam': 2}))\n"
        "print('cocuk bitti')\nsys.exit(a.rc)\n", encoding="utf-8")
    for split, rc in (("test1319", 0), ("test1319", 4), ("smoke20", 0)):
        rd = TMP / f"uc_{split}_{rc}"
        r = subprocess.run([PY, "-I", str(WS / "scripts/k5_test_sarmal.py"), str(sahte / "kos.py"), "--split", split,
                            "--out", str(rd), "--rc", str(rc)], capture_output=True, text=True, cwd=str(WS))
        assert r.returncode == rc, (r.returncode, r.stdout, r.stderr)
        assert "0.5" not in r.stdout, "doğruluk ekrana basıldı"
        m = json.loads((rd / "metrics.json").read_text())
        if split == "test1319":
            assert set(m) >= {"n", "n_hata", "n_cagri", "cagri_per_problem"} and "test_accuracy" not in m and "cw_karar_t0_t1" not in m
            assert json.loads((rd / "test_kilitli.json").read_text())["test_accuracy"] == 0.5
        else:
            assert m["val_accuracy"] == 0.5 and m["cw_karar_t0_t1"] == 1 and m["k5_test_kipi"] == 0


def test_sarmal_gercek_betikler_kilitsiz_test_reddi():
    """Gerçek rakip_kos/H01 betikleri sarmal içinde: kilit dosyası yokken test1319 rc=2 ile reddedilir (API çağrısı yok)."""
    assert not (WS / "sonuclar/K5_TEST_KILIDI_ACIK").exists()
    for betik, ek in (("scripts/rakip_kos.py", []), ("varyantlar/h01-du-debate/varyant_kos.py", ["--R", "1"])):
        rd = TMP / ("red_" + Path(betik).parent.name)
        r = subprocess.run([PY, "-I", str(WS / "scripts/k5_test_sarmal.py"), str(WS / betik), "--split", "test1319",
                            "--seed", "0", *ek, "--test-kilidi-ac", "--out", str(rd)], capture_output=True, text=True, cwd=str(WS))
        assert r.returncode == 2 and "KİLİTLİ" in r.stderr, (betik, r.returncode, r.stderr[-300:])


def test_h01_betigi_degismedi_val_davranisi_bit_bit_ayni():
    """Sarmal yaklaşımı H01 varyant_kos.py'ye dokunmaz: dosya sha256'sı val koşumlarının kaydettiğiyle aynı."""
    for S, rd in ((0, H01), (1, WS / "runs/20261020-175504_h01_s1"), (2, WS / "runs/20261020-181112_h01_s2")):
        c = json.loads((rd / "debate_config.json").read_text(encoding="utf-8"))
        for p in ("varyantlar/h01-du-debate/varyant_kos.py", "varyantlar/h01-du-debate/du_cekirdek.py", "scripts/llm_istemci.py",
                  "scripts/degerlendir.py"):
            assert hashlib.sha256((WS / p).read_bytes()).hexdigest() == c["betik_sha256"][p], (S, p)
    c = json.loads((COT / "rakip_config.json").read_text(encoding="utf-8"))
    assert hashlib.sha256((WS / "scripts/rakip_kos.py").read_bytes()).hexdigest() == c["betik_sha256"]


def main() -> int:
    testler = [(k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)]
    bas = 0
    for ad, fn in testler:
        try:
            fn()
            print(f"  ✓ {ad}")
        except Exception:
            bas += 1
            print(f"  ✗ {ad}\n{traceback.format_exc()}")
    print(f"toplam {len(testler)} · başarısız: {bas} · geçici dizin {TMP}")
    shutil.rmtree(TMP, ignore_errors=True)
    return 1 if bas else 0


if __name__ == "__main__":
    sys.exit(main())
