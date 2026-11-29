#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
kurgusal_hata_ek_test.py — EK TEST GÖRÜLDÜKTEN SONRA yazıldı (2026-10-24, deney-tahlilci; ek_analiz.py ve ek_analiz_h09.py
test kipinde koştuktan sonra). TANIM DEĞİŞİKLİĞİ YOK: scripts/kurgusal_hata.py (sha256 kilitli) ve scripts/kurgusal_hata_h09.py
(sha256 kilitli) DEĞİŞTİRİLMEZ; yalnız bir kayıt-şeması ADAPTÖRÜ eklenir, ardından kurgusal_hata.main() aynen çağrılır.

Neden: test H08 kayıtları PARÇALI H04-test koşumlarına dayanır ([0:40] ↔ [40:]; kayıt alanı `kaynak_run` = parça adı).
kurgusal_hata.ad_judge, `kaynak_run` = kaynak kolun TEK dizin adı iddiasını taşır; birleşik H04-test kaydında bu iddia
tanım gereği tutmaz. "judge_birlesik" adaptörü ad_judge'ın BİREBİR aynısıdır; tek fark iddiadır: her kaydın `kaynak_run`'ı,
kaynak birleşik H04-test kaydının `birlesik_manifest.json` parça listesinde olmalı ve H08 birleşik manifestindeki
`ek_sarmal.kaynak_h04_parcalari` ile aynı küme olmalı. İçerik, baglam, oracle ve karar hesapları ad_judge ile aynıdır.
Ayrıca "react" (kurgusal_hata_h09) adaptörü import ile kaydedilir.
Kullanım (WS kökünden):
  env/.venv/bin/python -I scripts/kurgusal_hata_ek_test.py --kol-json sonuclar/kol-ek-test.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import kurgusal_hata as KH  # noqa: E402
import kurgusal_hata_h09  # noqa: E402,F401  (ADAPTOR["react"] kaydı)


def _parcalar(rel: str) -> set[str]:
    m = json.loads((WS / rel / "birlesik_manifest.json").read_text(encoding="utf-8"))
    return {p["run_id"] for p in m["parcalar"]}


def ad_judge_birlesik(B, spec, S, kollar):
    K = {r["id"]: r for r in KH.oku(spec["runs"][S])}
    src = kollar[spec["kaynak"]]["runs"][S]
    Kd = B.du(src)
    assert sorted(K) == B.ids
    h04_parca = _parcalar(src)
    m08 = json.loads((WS / spec["runs"][S] / "birlesik_manifest.json").read_text(encoding="utf-8"))
    beyan = {Path(x["kaynak_h04_run"]).name for x in m08["ek_sarmal"]["kaynak_h04_parcalari"]}
    assert beyan == h04_parca, (beyan, h04_parca)
    out = {}
    for i in B.ids:
        r, rd = K[i], Kd[i]; g = r["gold"]  # noqa: E702
        assert r["kaynak_run"] in h04_parca, (i, r["kaynak_run"])
        ts = int(r.get("t_yildiz", 1))
        d = KH.dogru_mu(r["karar"], g)
        assert d == bool(r["dogru_hakem"]), i
        jd = KH.dogru_mu(r["judge"]["pred"], g)
        orc = jd or any(KH.dogru_mu(a["pred"], g) for t in range(ts + 1) for a in rd["turlar"][t]["ajanlar"])
        bag = "\n".join(a["content"] or "" for a in rd["turlar"][ts]["ajanlar"])
        out[i] = {"gold": g, "dogru": d, "ref0": KH.dogru_mu(rd["turlar"][0]["karar_cogunluk"], g), "oracle": orc,
                  "oracle_tum": orc, "icerik": [(r["judge"]["content"] or "", bag, jd)], "ajan": []}
    return out


KH.ADAPTOR["judge_birlesik"] = ad_judge_birlesik

if __name__ == "__main__":
    sys.exit(KH.main())
