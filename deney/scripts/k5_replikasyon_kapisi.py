#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
k5_replikasyon_kapisi.py — on-kayit-K5 §4.2 / §7 aşama 3 adım 2: T0 (CoT test1319 × S=0,1,2) bitince TEK istisna olarak
CoT test ortalamasını ve BANDINI hesaplar; `sonuclar/replikasyon.md`'ye EK bölüm yazar (dosyanın üstüne yazmaz —
SK replikasyon_kapisi.py dosyayı baştan yazar ve test_kilitli.json'daki doğruluğu okuyamaz, bu yüzden kullanılmaz).
Kuyruk `k5-test` aşama 4 satırıdır: ARIZA → rc=10 → kademeli kuyruğun aşama kapısı İHLAL görür → diğer kolların
(aşama 5) koşumu BAŞLAMAZ. YEŞİL/SARI/KIRMIZI → rc=0 (kollar ertelenmez; C kararı analiz anında).

Gizlilik: ekrana ve metrics.json'a doğruluk YAZILMAZ (yalnız `k5_ariza` 0/1). Ortalama ve bant yalnız replikasyon.md
ek bölümünde (on-kayıtta izin verilen tek okuma). Seed değerleri yazılmaz.
ARIZA: ort < 0.70 ∨ herhangi bir seed'de None > %2 ∨ kırpılma (length) > %1 (§4.2 tablosu).

Kullanım (kuyruk satırı; cwd = WS):
  env/.venv/bin/python -I scripts/k5_replikasyon_kapisi.py --out {RUN_DIR}
Sınama (val, kuru): ... --varyant baseline --split val300 --kuyruk k3-baseline-v2 --md <geçici>.md --out <geçici>
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
from degerlendir import dogru_mu  # noqa: E402
import k5_birlestir as KB  # noqa: E402

SURUM = "k5-replikasyon-kapisi-v1"


def bant(ort, none_maks, len_maks):
    if ort < 0.70 or none_maks > 0.02 or len_maks > 0.01:
        return "ARIZA"
    if 0.813 <= ort <= 0.960:
        return "YEŞİL"
    if 0.960 < ort <= 0.996:
        return "SARI-üst"
    if 0.777 <= ort < 0.813:
        return "SARI-alt"
    return "KIRMIZI"


SONUC = {"YEŞİL": "koşul sağlandı; diğer kollar devam", "SARI-üst": "F3 bayrağı; teşhis (i–iii) analiz anında; temizse C değil; kollar devam",
         "SARI-alt": "C koşulu sağlanır (karar analiz anında); kollar devam (§4.2 son paragraf)",
         "KIRMIZI": "C koşulu sağlanır (karar analiz anında); kollar devam", "ARIZA": "boru hattı arızası şüphesi: diğer kolların aşama 2/3'ü BAŞLAMAZ; teşhis; yeniden CoT = ikinci açılış → dur ve sor"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--varyant", default="cot-test")
    ap.add_argument("--kuyruk", default="k5-test")
    ap.add_argument("--split", default="test1319")
    ap.add_argument("--md", default=str(WS / "sonuclar/replikasyon.md"))
    a = ap.parse_args()
    rd = Path(a.out)
    rd = rd.parent if rd.suffix == ".json" else rd
    rd.mkdir(parents=True, exist_ok=True)
    gold = {json.loads(s)["id"]: json.loads(s)["gold"] for s in open(KB.SPLITLER[a.split], encoding="utf-8") if s.strip()}
    acc, none, kirp, parca = [], [], [], {}
    for S in (0, 1, 2):
        P = KB.parca_kesfet(a.varyant, S, a.kuyruk)
        try:
            sat, man = KB.birlestir(P, "cot", S, a.split)
        except KB.BirlestirmeHatasi as e:
            print(f"[k5-rep] CoT s{S} birleştirilemedi: {e}", file=sys.stderr)
            (rd / "metrics.json").write_text(json.dumps({"cagri_per_problem": 0, "n": 0, "n_hata": 1, "k5_ariza": 1,
                                                         "k5_neden": "birlestirme"}), encoding="utf-8")
            return 11
        parca[S] = [p["run_id"] for p in man["parcalar"]]
        acc.append(sum(dogru_mu(r["pred"], gold[r["id"]]) for r in sat) / len(sat))
        none.append(sum(r["pred"] is None for r in sat) / len(sat))
        kirp.append(sum(bool(r.get("kirpildi")) for r in sat) / len(sat))
    ort = sum(acc) / 3
    b = bant(ort, max(none), max(kirp))
    ikincil = 0.832 <= ort <= 0.941
    md = Path(a.md)
    ek = (f"\n\n## K5 {a.split} CoT replikasyon kapısı (on-kayit-K5 §4.2; `scripts/k5_replikasyon_kapisi.py`) — "
          f"{datetime.now():%Y-%m-%d %H:%M}\n"
          f"| | değer |\n|---|---|\n| CoT {a.split} 3-seed ortalaması | **{ort:.4f}** |\n| Bant | **{b}** — {SONUC[b]} |\n"
          f"| İkincil bant [0.832, 0.941] | {'içinde' if ikincil else 'dışında'} (karar vermez) |\n"
          f"| None maks / kırpılma maks (seed başına) | {max(none):.4f} / {max(kirp):.4f} |\n"
          f"| Parçalar | {json.dumps(parca, ensure_ascii=False)} |\n"
          f"*Yalnız ortalama ve bant yazılır (§6.2 tek istisna); seed değerleri ve diğer kollar analiz anına kadar açılmaz.*\n")
    md.write_text((md.read_text(encoding="utf-8").rstrip("\n") if md.exists() else "# Replikasyon") + ek, encoding="utf-8")
    ariza = int(b == "ARIZA")
    (rd / "metrics.json").write_text(json.dumps({"cagri_per_problem": 0, "n": 3, "n_hata": 0, "k5_ariza": ariza,
                                                 "k5_sarmal": SURUM}), encoding="utf-8")
    print(f"[k5-rep] bant={b} → {md} ({'ARIZA: kuyruk aşama kapısında durur' if ariza else 'devam'})")
    return 10 if ariza else 0


if __name__ == "__main__":
    sys.exit(main())
