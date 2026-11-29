#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
kurgusal_hata_h09.py — scripts/kurgusal_hata.py (sha256 kilitli; DEĞİŞTİRİLMEZ) için İNCE SARMAL: ADAPTOR sözlüğüne
H09 ReAct kayıt şeması ("react") eklenir, ardından kurgusal_hata.main() aynen çağrılır. LLM çağrısı yok.
Tanım: notlar/on-kayit-ek.md v1.1 §11.6 (yeni tanım YOK):
  içerik     = model_metni = bütün çağrı `log`'ları + final çıktısı, "\n" ile (scripts/ek_analiz_h09.py yukle_h09 ile aynı)
  baglam     = gozlem_metni = bütün Observation metinleri (hata/ayrıştırma iletileri dahil); boşsa None
  karar      = pred (degerlendir.dogru_mu); ref0 yok (tek ajan; H-ana-2/3 "—"); oracle = karar (tek çıktı → oracle gap "—")
Kullanım (WS kökünden):
  env/.venv/bin/python -I scripts/kurgusal_hata_h09.py --kol-json sonuclar/kol-ek-val-h09.json
"""
from __future__ import annotations

import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import kurgusal_hata as KH  # noqa: E402


def ad_react(B, spec, S, kollar):
    K = {r["id"]: r for r in KH.oku(spec["runs"][S])}
    assert sorted(K) == B.ids
    out = {}
    for i in B.ids:
        r = K[i]; g = r["gold"]  # noqa: E702
        assert int(r["seed_S"]) == S
        cg = r["cagrilar"]
        d = KH.dogru_mu(r["pred"], g)
        model_metni = "\n".join([c.get("log") or "" for c in cg] + [r.get("final_output") or ""])
        gozlem = "\n".join(c.get("observation") or "" for c in cg if c.get("observation") is not None)
        out[i] = {"gold": g, "dogru": d, "ref0": None, "oracle": d, "oracle_tum": d,
                  "icerik": [(model_metni, gozlem or None, d)], "ajan": []}
    return out


KH.ADAPTOR["react"] = ad_react

if __name__ == "__main__":
    sys.exit(KH.main())
