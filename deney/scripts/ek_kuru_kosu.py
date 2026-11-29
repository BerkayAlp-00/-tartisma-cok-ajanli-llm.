#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ek_kuru_kosu.py — scripts/ek_analiz.py'nin VAL300 "kuru koşusu" (on-kayit-ek §8: (i) val'de tahlil-tur1/tur2 sayılarını,
(iii) sahte ek-kol kayıtlarıyla uçtan uca akışı doğrular) + scripts/kurgusal_hata.py --kol-json ile yeni kolların
eklenebildiğinin gösterimi. LLM çağrısı YOK, test kümesine dokunmaz (kurgusal_hata.py'nin K5-sonrası kendi test CoT
yüklemesi hariç; doğruluk basılmaz). Çıktı yalnız sonuclar/_kuru-kosu-ek/ altına (GERÇEK SONUÇ DEĞİL).

SAHTE kayıtlar (yalnız şema/akış sınaması; sayıları anlamsızdır):
  * ToT_s{S}  = CoT val kaydı seed (S+1)%3'ün satırları, seed alanı 200000+1000S, uzman_uyum = içerikte ≥2 "Expert" etiketi.
  * H08_s{S}  = H08 kodu (varyantlar/h08-tam-mimari/varyant_kos.py: KartH08.problem) H04 val kaydı h04_s{S} üzerinde,
                Judge yanıtı = H05 val kaydı h05_s{S}'nin aynı problemdeki Judge content'i (sahte LLM). kos_ana satır biçimi.
  * H04-test  = H04 val kaydı (h04_s{S}) — val'de H08'in kaynak kaydıdır (kart).
Kullanım (WS kökünden): env/.venv/bin/python -I scripts/ek_kuru_kosu.py
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

WS = Path(__file__).resolve().parents[1]
PY = str(WS / "env/.venv/bin/python")
OUT = WS / "sonuclar/_kuru-kosu-ek"
KB = "sonuclar/_kuru-kosu/birlesik"
COT = [f"{KB}/cot_s{S}" for S in (0, 1, 2)]
SC = [f"{KB}/sc_s{P}" for P in (9, 10, 11)]
H01 = [f"{KB}/h01_s{S}" for S in (0, 1, 2)]
COT_RUN = ["runs/20261020-155536_baseline_s0", "runs/20261020-155711_baseline_s1", "runs/20261020-155855_baseline_s2"]
H04 = ["runs/20261020-202502_h04_s0", "runs/20261020-203209_h04_s1", "runs/20261020-203914_h04_s2"]
H05 = ["runs/20261020-200344_h05_s0", "runs/20261020-200529_h05_s1", "runs/20261020-200731_h05_s2"]
UZMAN = re.compile(r"Expert\s*(1|2|3|A|B|C|One|Two|Three)", re.I)


def oku(rel):
    return [json.loads(s) for s in open(WS / rel / "predictions.jsonl", encoding="utf-8") if s.strip()]


def yaz(d: Path, satirlar):
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "predictions.jsonl", "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (d / "SAHTE.txt").write_text("SAHTE kuru-koşu kaydı (scripts/ek_kuru_kosu.py); gerçek sonuç DEĞİL.\n", encoding="utf-8")


def sahte_tot():
    out = []
    for S in (0, 1, 2):
        R = oku(COT_RUN[(S + 1) % 3])
        sat = []
        for r in R:
            r = dict(r)
            r["seed"] = 200000 + 1000 * S
            et = {m.group(1).lower() for m in UZMAN.finditer(r.get("content") or "")}
            r.update({"seed_S": S, "split": "val300", "uzman_uyum": len(et) >= 2, "uzman_etiketleri": sorted(et), "kayit_denetim": []})
            sat.append(r)
        d = OUT / "sahte" / f"tot_s{S}"
        yaz(d, sat)
        out.append(str(d.relative_to(WS)))
    return out


def sahte_h08():
    sys.path.insert(0, str(WS / "varyantlar/h08-tam-mimari"))
    sp = importlib.util.spec_from_file_location("h08_varyant_kos", WS / "varyantlar/h08-tam-mimari/varyant_kos.py")
    V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)  # noqa: E702
    T, DC = V.T, V.DC
    veri = {json.loads(s)["id"]: json.loads(s) for s in open(WS / "data/splits/val300.jsonl", encoding="utf-8") if s.strip()}
    out = []
    for S in (0, 1, 2):
        kart = V.KartH08()
        a = SimpleNamespace(split="val300", seed=S, offset=0, limit=None, ids=None, h01_run=None, kaynak_run=H04[S], kaynak_varyant=None)
        kart.hazirla(a)
        h04 = T.h01_kaydi(H04[S], "val300", S)
        h05 = {r["id"]: r for r in oku(H05[S])}
        sat = []
        for i in sorted(h04, key=lambda x: list(veri).index(x)):
            k = veri[i]
            jc = h05[i]["judge"]["content"]

            def llm(mesajlar, seed, jc=jc):
                return SimpleNamespace(content=jc, prompt_eval_count=700, eval_count=150, done_reason="stop", hata=None,
                                       sure_sn=0.0, n_yeniden_deneme=0, ekstra={"yanit_model": "sahte", "yanit_id": "sahte"})
            o = kart.problem(k, h04[i], a, llm, DC._sirali, DC.sizinti_denetleyici(k["answer"]))
            sat.append({"id": i, "gold": k["gold"], "n_steps": k.get("n_steps"), "split": "val300", "seed_S": S, **o,
                        "cot_eslesik_dogru": h04[i].get("cot_eslesik_dogru"), "kaynak_run": Path(H04[S]).name, "sure_sn": 0.0})
            assert kart.denetle(k["question"], json.loads(json.dumps(sat[-1])), h04[i]) == [], i
        d = OUT / "sahte" / f"h08_s{S}"
        yaz(d, sat)
        out.append(str(d.relative_to(WS)))
    return out


def main() -> int:
    if (OUT / "sahte").exists():
        shutil.rmtree(OUT / "sahte")
    OUT.mkdir(parents=True, exist_ok=True)
    tot, h08 = sahte_tot(), sahte_h08()
    print(f"[ek-kuru] sahte kayıtlar: {tot + h08}")
    r = subprocess.run([PY, "-I", str(WS / "scripts/ek_analiz.py"), "--split", "val300", "--kuru", "--sahte-beyan",
                        "--cikti", str(OUT.relative_to(WS)), "--cot", *COT, "--sc", *SC, "--h01", *H01,
                        "--tot", *tot, "--h04t", *H04, "--h08", *h08], cwd=str(WS))
    if r.returncode:
        return r.returncode
    kol = {"val300": {"H07": {"tip": "cot", "ad": "H07 ToT (SAHTE kuru koşu)", "runs": {str(S): tot[S] for S in range(3)}},
                      "H08": {"tip": "judge", "kaynak": "H04", "ad": "H08 tam mimari (SAHTE kuru koşu)",
                              "runs": {str(S): h08[S] for S in range(3)}}}}
    kj = OUT / "kol-ek-sahte.json"
    kj.write_text(json.dumps(kol, ensure_ascii=False, indent=1), encoding="utf-8")
    r = subprocess.run([PY, "-I", str(WS / "scripts/kurgusal_hata.py"), "--kol-json", str(kj.relative_to(WS)),
                        "--sec", "val300:CoT,val300:H01,val300:H04,val300:H05,val300:H07,val300:H08", "--out", str(OUT.relative_to(WS))],
                       cwd=str(WS), capture_output=True, text=True)
    print("\n".join(x for x in r.stdout.splitlines() if "val300" in x or "denetim" in x or "EŞİT" in x))
    if r.returncode:
        print(r.stderr[-2000:])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
