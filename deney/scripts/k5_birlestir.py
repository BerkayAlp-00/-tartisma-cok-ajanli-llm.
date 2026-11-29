#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
k5_birlestir.py — on-kayit-K5 §6.1(4): parçalı test koşumlarını (aşama 2 test1319[0:40] + aşama 3 --offset 40, kesinti
`--ids` tamamlama parçaları `-ek<n>`) KOL × SEED başına tek kayda birleştirir. KİLİT AÇILMADAN ÖNCE yazıldı ve val
kayıtlarında sınandı (scripts/test_k5_sarmal_birlestir.py). LLM çağrısı yok. DOĞRULUK HESAPLAMAZ, BASMAZ (yalnız
id/seed/kimlik/mekanik sayılar) — koşum sırasında da güvenle çağrılabilir.

İddialar (biri tutmazsa rc=2, hiçbir şey yazılmaz):
  * birleşik id kümesi = split'in id kümesi (test1319 → 1319), tekrar yok;
  * parçalar arasında TAMAMLANMIŞ kayıt çakışması yok (--cakisma red, varsayılan). §6.1(3) kuralı için
    --cakisma ilk: ilk (config.baslangic sırası) tamamlanmış kayıt geçerli, sonrakiler birleşik dizinin yedek/
    alt dizinine yazılır ve manifestte beyan edilir (asıl koşum dizinlerine DOKUNULMAZ);
  * her satırın seed'i beklenen değer: CoT seed=S · SC havuzu seed=P·1000+i (i=0..N−1) · debate seed_S=S ve Solver
    seed'leri 100000+1000S+100t+j (H01; tur2'de seed_S);
  * parçaların kimliği aynı: betik sha256, prompt sha1, model/model_digest, örnekleme (T, top_p), num_predict, num_ctx,
    split sha256, değerlendirici, çekirdek, seed/R/n_ornek/split argümanları (offset/limit/ids/out/paralel serbest).
Tamamlanmış kayıt: CoT/SC'de problemin N örneğinin hepsi var ve hiçbirinde `hata` yok; debate'te problemin bütün
ajan çağrılarında `hata` yok (problem kaydı atomik). Çöken parçada predictions.jsonl yoksa predictions.partial.jsonl
okunur (beyan edilir). Tamamlanmamış kayıtlar birleşime girmez; id'leri `eksik_ids` olarak raporlanır → `--ids` ile
aynı seed/betikle tamamlanır.

Kullanım (WS kökünden):
  env/.venv/bin/python -I scripts/k5_birlestir.py --kol h01 --seed 0 --split test1319 --varyant h01-test
  env/.venv/bin/python -I scripts/k5_birlestir.py --kol cot --seed 0 --split test1319 --parcalar runs/A runs/B
  (--varyant V: runs/*_V_s<S>* ve runs/*_V-ek<n>_s<S>* dizinleri, config.varyant eşleşmeli ve .done var)
Çıktı: runs/<zaman>_<varyant|kol>-test_s<S>_birlesik/ {predictions.jsonl, birlesik_manifest.json, kaynak_config.json}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
from k5_test_sarmal import mekanik_mi  # noqa: E402

BIRLESTIR_SURUM = "k5-birlestir-v1"
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
KOLLAR = ("cot", "sc", "h01", "tur2")


class BirlestirmeHatasi(Exception):
    pass


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def oku_jsonl(p: Path) -> list[dict]:
    out = []
    for s in open(p, encoding="utf-8"):
        s = s.strip()
        if s:
            try:
                out.append(json.loads(s))
            except json.JSONDecodeError:
                pass          # çökmüş partial dosyasında yarım son satır
    return out


def split_ids(split: str | Path) -> list[str]:
    p = SPLITLER.get(str(split), Path(split))
    return [json.loads(s)["id"] for s in open(p, encoding="utf-8") if s.strip()]


# ───────────────────────────── parça ─────────────────────────────
def _kimlik(kol: str, bc: dict) -> dict:
    a = bc.get("arglar", {})
    ist = bc.get("istemci", {})
    ortak = {"model": ist.get("model"), "model_digest": ist.get("model_digest"), "ornekleme": ist.get("ornekleme"),
             "num_predict": ist.get("num_predict"), "num_ctx": ist.get("num_ctx"), "think": ist.get("think"),
             "split": a.get("split"), "split_sha256": bc.get("split_sha256"), "seed": a.get("seed"),
             "degerlendirici": bc.get("degerlendirici"), "seed_kurali": bc.get("seed_kurali")}
    if kol in ("cot", "sc"):
        return {**ortak, "betik": bc.get("betik"), "betik_sha256": bc.get("betik_sha256"),
                "prompt_sha1": (bc.get("prompt") or {}).get("sha1"), "n_ornek": a.get("n_ornek"),
                "sicaklik": a.get("sicaklik"), "num_predict_arg": a.get("num_predict")}
    serbest = {"offset", "limit", "ids", "out", "paralel", "paralel_problem", "test_kilidi_ac", "h01_rel"}
    return {**ortak, "betik": bc.get("betik"), "betik_sha256": bc.get("betik_sha256"),
            "promptlar": {k: (v or {}).get("sha1") for k, v in (bc.get("promptlar") or {}).items()},
            "cekirdek": bc.get("cekirdek"), "ortak": bc.get("ortak"), "du_gen_gsm": (bc.get("du_gen_gsm") or {}).get("sha1"),
            "ebeveyn_h01_predictions_sha256": bc.get("ebeveyn_h01_predictions_sha256"),
            "arglar_sabit": {k: v for k, v in sorted(a.items()) if k not in serbest}}


def kol_bul(rd: Path) -> str:
    if (rd / "rakip_config.json").exists():
        bc = json.loads((rd / "rakip_config.json").read_text(encoding="utf-8"))
        return "sc" if int(bc["arglar"].get("n_ornek", 1)) > 1 else "cot"
    if (rd / "debate_config.json").exists():
        bc = json.loads((rd / "debate_config.json").read_text(encoding="utf-8"))
        return "h01" if bc.get("betik") == "varyantlar/h01-du-debate/varyant_kos.py" else "tur2"
    raise BirlestirmeHatasi(f"{rd}: rakip_config.json/debate_config.json yok")


def _ajanlar(r: dict):
    for tur in r.get("turlar") or []:
        for a in tur.get("ajanlar") or []:
            yield tur.get("t"), a
    for k in ("critic", "judge", "roller"):          # tur2 rol çağrıları (varsa)
        v = r.get(k)
        if isinstance(v, dict) and "hata" in v:
            yield None, v
        elif isinstance(v, list):
            for a in v:
                if isinstance(a, dict) and "hata" in a:
                    yield None, a


def parca_oku(rd: Path, kol: str) -> dict:
    rd = Path(rd)
    bcp = rd / ("rakip_config.json" if kol in ("cot", "sc") else "debate_config.json")
    if not bcp.exists():
        raise BirlestirmeHatasi(f"{rd.name}: {bcp.name} yok")
    bc = json.loads(bcp.read_text(encoding="utf-8"))
    kc = json.loads((rd / "config.json").read_text(encoding="utf-8")) if (rd / "config.json").exists() else {}
    done = json.loads((rd / ".done").read_text(encoding="utf-8")) if (rd / ".done").exists() else {}
    pf = rd / "predictions.jsonl"
    kaynak = "predictions.jsonl"
    if not pf.exists():
        pf = rd / "predictions.partial.jsonl"
        kaynak = "predictions.partial.jsonl (çöken parça)"
        if not pf.exists():
            raise BirlestirmeHatasi(f"{rd.name}: predictions.jsonl/partial yok")
    satir = oku_jsonl(pf)
    tamam, eksik = {}, []
    if kol in ("cot", "sc"):
        N = int(bc["arglar"].get("n_ornek", 1))
        by: dict = {}
        for r in satir:
            by.setdefault(r["id"], []).append(r)
        for i, rs in by.items():
            rs = sorted(rs, key=lambda r: r["ornek_i"])
            if [r["ornek_i"] for r in rs] == list(range(N)) and all(r.get("hata") is None for r in rs):
                tamam[i] = rs
            else:
                eksik.append(i)
    else:
        for r in satir:
            if r["id"] in tamam:
                raise BirlestirmeHatasi(f"{rd.name}: parça içinde tekrarlı id {r['id']}")
            if all(a.get("hata") is None for _, a in _ajanlar(r)) and r.get("turlar"):
                tamam[r["id"]] = r
            else:
                eksik.append(r["id"])
    mek = {}
    if (rd / "metrics.json").exists():
        m = json.loads((rd / "metrics.json").read_text(encoding="utf-8"))
        mek = {k: v for k, v in m.items() if mekanik_mi(k)}
    return {"rd": rd, "run_id": rd.name, "bc": bc, "kc": kc, "rc": done.get("rc"), "kaynak": kaynak,
            "sha256": sha256(pf), "tamam": tamam, "eksik": sorted(set(eksik) - set(tamam)),
            "baslangic": kc.get("baslangic") or bc.get("baslangic") or "", "kimlik": _kimlik(kol, bc), "mekanik": mek}


# ───────────────────────────── seed denetimi ─────────────────────────────
def seed_denetle(kol: str, S: int, i: str, kayit) -> None:
    if kol == "cot":
        r = kayit[0]
        if len(kayit) != 1 or int(r["seed"]) != S:
            raise BirlestirmeHatasi(f"{i}: CoT seed {r.get('seed')} ≠ {S}")
    elif kol == "sc":
        for r in kayit:
            if int(r["seed"]) != S * 1000 + int(r["ornek_i"]):
                raise BirlestirmeHatasi(f"{i}: SC seed {r['seed']} ≠ {S}·1000+{r['ornek_i']}")
    else:
        if int(kayit.get("seed_S", -1)) != S:
            raise BirlestirmeHatasi(f"{i}: seed_S {kayit.get('seed_S')} ≠ {S}")
        if kol == "h01":
            for t, a in _ajanlar(kayit):
                bek = 100000 + 1000 * S + 100 * int(t) + int(a["j"])
                if int(a["seed"]) != bek:
                    raise BirlestirmeHatasi(f"{i}: ajan seed {a['seed']} ≠ {bek} (t={t}, j={a['j']})")


# ───────────────────────────── birleştir ─────────────────────────────
def birlestir(parca_yollari: list, kol: str, S: int, split: str, cakisma: str = "red") -> tuple[list, dict]:
    """Dönüş: (sıralı satırlar [jsonl satırları], manifest). İddia ihlalinde BirlestirmeHatasi."""
    if kol not in KOLLAR:
        raise BirlestirmeHatasi(f"bilinmeyen kol {kol}")
    if not parca_yollari:
        raise BirlestirmeHatasi("parça yok")
    sp = SPLITLER.get(split, Path(split))
    ids = split_ids(sp)
    if len(set(ids)) != len(ids):
        raise BirlestirmeHatasi("split içinde tekrarlı id")
    sira = {i: n for n, i in enumerate(ids)}
    sp_sha = sha256(sp)
    P = sorted((parca_oku(Path(p), kol) for p in parca_yollari), key=lambda p: (p["baslangic"], p["run_id"]))
    for p in P:
        if kol_bul(p["rd"]) != kol:
            raise BirlestirmeHatasi(f"{p['run_id']}: kol {kol_bul(p['rd'])} ≠ {kol}")
    k0 = P[0]["kimlik"]
    for p in P[1:]:
        fark = sorted(k for k in set(k0) | set(p["kimlik"]) if k0.get(k) != p["kimlik"].get(k))
        if fark:
            raise BirlestirmeHatasi(f"{p['run_id']}: kimlik farkı {fark} (betik/prompt/model/örnekleme aynı olmalı)")
    if k0.get("split_sha256") != sp_sha or k0.get("split") != Path(sp).stem:
        raise BirlestirmeHatasi(f"split uyuşmuyor: parça {k0.get('split')}/{str(k0.get('split_sha256'))[:12]} ≠ "
                                f"{Path(sp).stem}/{sp_sha[:12]}")
    if int(k0.get("seed")) != S:
        raise BirlestirmeHatasi(f"argüman seed {k0.get('seed')} ≠ beklenen {S}")
    secilen, kaynak, yedek, cakisan = {}, {}, [], []
    for p in P:
        for i, kayit in p["tamam"].items():
            if i not in sira:
                raise BirlestirmeHatasi(f"{p['run_id']}: split dışı id {i}")
            seed_denetle(kol, S, i, kayit)
            if i in secilen:
                cakisan.append({"id": i, "gecerli": kaynak[i], "yedek": p["run_id"]})
                yedek.append((p["run_id"], kayit))
                continue
            secilen[i] = kayit
            kaynak[i] = p["run_id"]
    if cakisan and cakisma != "ilk":
        raise BirlestirmeHatasi(f"{len(cakisan)} tamamlanmış kayıt çakışması (ör. {cakisan[0]}); "
                                f"§6.1(3) ilk-kayıt kuralı için --cakisma ilk")
    eksik = [i for i in ids if i not in secilen]
    if eksik:
        bilinen = sorted({i for p in P for i in p["eksik"]} & set(eksik), key=sira.get)
        raise BirlestirmeHatasi(f"{len(eksik)} id eksik (tamamlanmamış/koşulmamış), ilk 10: {eksik[:10]}; "
                                f"tamamlanmamış kayıtlı: {len(bilinen)} → aynı seed/betikle --ids ile tamamla")
    if set(secilen) != set(ids) or len(secilen) != len(ids):
        raise BirlestirmeHatasi("id kümesi split ile aynı değil")
    satirlar = []
    for i in ids:
        k = secilen[i]
        satirlar.extend(k if isinstance(k, list) else [k])
    # mekanik özet (doğruluk YOK)
    mek_top = {}
    for p in P:
        for a in ("n_cagri", "toplam_token", "toplam_girdi_token", "toplam_cikti_token", "duvar_sure_sn", "n_429",
                  "n_yeniden_deneme", "n_hata", "n_model_uyumsuz", "n_kayit_denetim_hata"):
            if isinstance(p["mekanik"].get(a), (int, float)):
                mek_top[a] = round(mek_top.get(a, 0) + p["mekanik"][a], 1)
    if kol in ("cot", "sc"):
        none = sum(r["pred"] is None for r in satirlar)
        kirp = sum(bool(r.get("kirpildi")) for r in satirlar)
        mek_top.update({"n_cikti": len(satirlar), "none_orani_ornek": round(none / len(satirlar), 4),
                        "kirpildi_orani_ornek": round(kirp / len(satirlar), 4),
                        "token_kayit": sum((r.get("prompt_eval_count") or 0) + (r.get("eval_count") or 0) for r in satirlar)})
    else:
        aj = [a for r in satirlar for _, a in _ajanlar(r)]
        mek_top.update({"n_ajan_cagri_kayit": len(aj),
                        "none_orani_karar": round(sum(r.get("karar") is None for r in satirlar) / len(satirlar), 4),
                        "kirpildi_orani_ajan": round(sum(a.get("finish_reason") == "length" for a in aj) / len(aj), 4) if aj else None,
                        "token_kayit": sum((a.get("prompt_tokens") or 0) + (a.get("completion_tokens") or 0) for a in aj)})
    manifest = {
        "surum": BIRLESTIR_SURUM, "betik_sha256": sha256(Path(__file__).resolve()), "kol": kol, "seed": S,
        "split": Path(sp).stem, "split_sha256": sp_sha, "n_problem": len(ids), "n_satir": len(satirlar),
        "kimlik": k0, "cakisma_kurali": cakisma, "cakisan": cakisan,
        "parcalar": [{"run_id": p["run_id"], "yol": str(p["rd"]), "kaynak_dosya": p["kaynak"], "sha256": p["sha256"],
                      "rc": p["rc"], "baslangic": p["baslangic"], "n_tamam": len(p["tamam"]),
                      "n_birlesime_giren": sum(1 for i in kaynak.values() if i == p["run_id"]),
                      "n_tamamlanmamis": len(p["eksik"]), "tamamlanmamis_ids": p["eksik"],
                      "arglar": {k: p["bc"].get("arglar", {}).get(k) for k in ("offset", "limit", "ids")},
                      "ebeveyn_kosum": p["kc"].get("ebeveyn"), "mekanik": p["mekanik"]} for p in P],
        "mekanik_toplam": mek_top, "olusturma": datetime.now().isoformat(timespec="seconds"),
        "not": "Doğruluk hesaplanmadı. Parça koşum dizinlerine dokunulmadı.",
    }
    manifest["_yedek_satirlar"] = yedek
    return satirlar, manifest


def yaz(satirlar: list, manifest: dict, cikti: Path, kol: str) -> Path:
    cikti.mkdir(parents=True, exist_ok=False)
    P0_dir = Path(manifest["parcalar"][0]["yol"])
    yedek = manifest.pop("_yedek_satirlar", [])
    tmp = cikti / "predictions.jsonl.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, cikti / "predictions.jsonl")
    if yedek:
        (cikti / "yedek").mkdir()
        with open(cikti / "yedek" / "cakisan_ikinci_kayitlar.jsonl", "w", encoding="utf-8") as f:
            for run_id, k in yedek:
                for r in (k if isinstance(k, list) else [k]):
                    f.write(json.dumps({"_kaynak_run": run_id, **r}, ensure_ascii=False) + "\n")
    bcn = "rakip_config.json" if kol in ("cot", "sc") else "debate_config.json"
    (cikti / "kaynak_config.json").write_text((P0_dir / bcn).read_text(encoding="utf-8"), encoding="utf-8")
    manifest["predictions_sha256"] = sha256(cikti / "predictions.jsonl")
    (cikti / "birlesik_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return cikti


def parca_kesfet(varyant: str, S: int, kuyruk: str | None = None, runs: Path | None = None) -> list[Path]:
    """runs/*_<varyant>(-ek<n>)?_s<S>(-k)? dizinleri; config.varyant eşleşmeli ve .done olmalı. Başka koşumların
    dosyaları AÇILMAZ (önce dizin adı süzülür)."""
    runs = runs or (WS / "runs")
    desen = re.compile(rf"^\d{{8}}-\d{{6}}_{re.escape(varyant)}(-ek\d+)?_s{S}(-\d+)?$")
    out = []
    for d in sorted(runs.iterdir()):
        if not d.is_dir() or not desen.match(d.name):
            continue
        c = json.loads((d / "config.json").read_text(encoding="utf-8")) if (d / "config.json").exists() else {}
        if not re.fullmatch(rf"{re.escape(varyant)}(-ek\d+)?", str(c.get("varyant", ""))) or str(c.get("seed")) != str(S):
            continue
        if kuyruk and c.get("kuyruk") != kuyruk and not str(c.get("varyant", "")).startswith(varyant + "-ek"):
            continue
        if not (d / ".done").exists():
            continue
        out.append(d)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kol", required=True, choices=KOLLAR)
    ap.add_argument("--seed", type=int, required=True, help="CoT/debate: S; SC havuzu: P (9/10/11)")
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
        parca_kesfet(a.varyant, a.seed, a.kuyruk)
    try:
        satirlar, man = birlestir(parcalar, a.kol, a.seed, a.split, a.cakisma)
    except BirlestirmeHatasi as e:
        print(f"[birlestir] RED: {e}", file=sys.stderr)
        return 2
    print(f"[birlestir] {a.kol} s{a.seed} {man['split']}: {man['n_problem']} problem, {man['n_satir']} satır, "
          f"{len(man['parcalar'])} parça ({', '.join(p['run_id'] + ':' + str(p['n_birlesime_giren']) for p in man['parcalar'])}), "
          f"çakışan {len(man['cakisan'])}")
    if a.kuru:
        return 0
    ad = a.varyant or f"{a.kol}-test"
    cikti = Path(a.cikti) if a.cikti else WS / "runs" / f"{datetime.now():%Y%m%d-%H%M%S}_{ad}_s{a.seed}_birlesik"
    yaz(satirlar, man, cikti, a.kol)
    print(f"[birlestir] yazıldı → {cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
