#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
kurgusal_hata.py — Ön-kayıtlı kurgusal hata (hallucination) metriklerinin TÜM kollar için aynı tanımla hesabı.
LLM çağrısı YOK; yalnız mevcut koşum kayıtlarını (predictions.jsonl) OKUR.

Tanımlar (BAĞLAYICI kaynak: notlar/on-kayit-metrikler.md v1.0 §3.1 ve §3.7; çıpa notlar/literatur-cipa.md §5.2):
  H-ana  karar düzeyi C→W / W→C
         * CoT'a karşı (seed S ↔ CoT seed S): C→W = #{CoT_S doğru ∧ kol yanlış}, W→C = #{CoT_S yanlış ∧ kol doğru}.
           Oran = pay / #{CoT_S doğru} (C→W) ya da pay / #{CoT_S yanlış} (W→C); 3 seed havuzlanır (Σpay/Σpayda).
         * Kayıt içi (tur-0'a karşı): kolun kendi ilk kararı → ana karar. Du tipi kollar: karar_cogunluk^0;
           H02: tur-0 oybirliği cevabı / karar_cogunluk^0; H03: S_0^0 (tetiksizde karar = ilk cevap, geçiş yok);
           H05: H01 karar_cogunluk^0. CoT ve SC-k için tanımsız (--).
         * Ajan düzeyi t0 → t*: P(ajan_t* yanlış | ajan_t0 doğru), yalnız kolun t*'ı gerçekten koştuğu problemlerde.
         * Oracle gap = (kolun ana karara kadar ÜRETTİĞİ herhangi bir cevabın doğru olduğu problem oranı) − ana karar
           doğruluğu. "Ana karara kadar" = maliyete giren çağrılar (t ≤ t*; Judge dahil; H01 val kaydındaki keşifsel
           tur-2 hariç). Ek sütun `oracle_gap_tum_turlar`: kayıttaki tüm turlar (eski E-kayıtlarıyla çapraz denetim).
  H-1    dayanaksız sayısal öncül oranı = nihai content'lerinden en az bir dayanaksız işleneni olan `a op b = c`
         ifadesi içerenlerin oranı (scripts/metrikler.py `h1`, H1 v2.1, DONMUŞ; değiştirilmedi). Doğru/yanlış
         cevaplı content'lerde ayrıca. "Nihai content" = ana kararı oluşturan cevapların metinleri:
         CoT → tek yanıt; SC-k → kanonik dizinin ilk k örneği; Du tipi → t* Solver content'leri (baglam = kendi
         önceki content'leri + du_mesaji, tahlil_tur1/2 ve k5_analiz ile aynı); H02 → oybirliğinde tur-0 content'leri
         (baglam yok), tetikte t1 content'leri; H03 → tetiksizde S_0^0, tetikte t1 content'leri; H05 → Judge content'i
         (baglam = Judge'a gösterilen üç t1 çözümü; tahlil_tur2 `judge_H1` ile aynı).
  H-1b   aritmetik hata oranı = en az bir yuvarlama-dışı aritmetik hatası olan nihai content oranı
         (metrikler.py `h1b_aritmetik`; |c − gerçek| > 1e-6·max(1,|gerçek|)).

Kol listesi PARAMETREDİR (ek kollar, ör. H07 ToT, H08 tam mimari, koşulunca):
  env/.venv/bin/python -I scripts/kurgusal_hata.py                       # varsayılan: tüm KOLLAR
  env/.venv/bin/python -I scripts/kurgusal_hata.py --kol-json ek.json    # ek/override kollar
  env/.venv/bin/python -I scripts/kurgusal_hata.py --sec val300:H01,test1319:H02
  ek.json biçimi: {"test1319": {"H07": {"tip": "du", "t_yildiz": 1, "ad": "...", "runs": {"0": "runs/..", ...}}}}
  Desteklenen tipler: cot, sc, du (turlar[t].ajanlar şeması; t_yildiz ana karar turu), h02, h03 (kaynak Du kolu),
  judge (H05 şeması; kaynak Du kolu). Yeni kayıt şeması = ADAPTOR sözlüğüne bir fonksiyon.
Çıktı: sonuclar/kurgusal-hata.csv (seed başına + "toplam" satırı), sonuclar/kurgusal-hata.md, sonuclar/kurgusal-hata.json.
Test bölmesi: K5 kilidi kapandıktan sonra (sonuclar/K5_TEST_KILIDI_KAPANDI) hesaplanır; seçim/ayar YAPILMAZ —
ön-kayıtlı metriklerin uygulanmasıdır. k5-analiz.json'da bulunmayan test hücreleri `test_sonrasi=1` işaretlenir.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
from functools import lru_cache
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import metrikler as M  # noqa: E402
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402

_sp = importlib.util.spec_from_file_location("hesap", WS / "varyantlar/h02-h03-hesap/hesap.py")
H = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(H)  # noqa: E702

SURUM = "kurgusal-hata-v1"
SPLIT = {"val300": WS / "data/splits/val300.jsonl", "test1319": WS / "data/splits/test1319.jsonl"}

KOLLAR = {
    "val300": {
        "CoT": {"tip": "cot", "ad": "CoT (L0)", "runs": {0: "runs/20261020-155536_baseline_s0", 1: "runs/20261020-155711_baseline_s1",
                                                       2: "runs/20261020-155855_baseline_s2"}},
        "SC-6": {"tip": "sc", "k": 6, "ad": "SC-6 (kanonik; H01 çağrı-eşleşmiş)"},
        "SC-10": {"tip": "sc", "k": 10, "ad": "SC-10 (kanonik = kendi havuzu)"},
        "SC-13": {"tip": "sc", "k": 13, "ad": "SC-13 (kanonik; H01 token-eşleşmiş)"},
        "H01": {"tip": "du", "t_yildiz": 1, "ad": "H01 Du tartışması (L2)",
                "runs": {0: "runs/20261020-173927_h01_s0", 1: "runs/20261020-175504_h01_s1", 2: "runs/20261020-181112_h01_s2"}},
        "H02": {"tip": "h02", "kaynak": "H01", "ad": "H02 seçici tartışma"},
        "H03": {"tip": "h03", "kaynak": "H01", "ad": "H03 uzunluk-tetikli"},
        "H04": {"tip": "du", "t_yildiz": 1, "ad": "H04 okuma-Critic",
                "runs": {0: "runs/20261020-202502_h04_s0", 1: "runs/20261020-203209_h04_s1", 2: "runs/20261020-203914_h04_s2"}},
        "H05": {"tip": "judge", "kaynak": "H01", "ad": "H05 Judge",
                "runs": {0: "runs/20261020-200344_h05_s0", 1: "runs/20261020-200529_h05_s1", 2: "runs/20261020-200731_h05_s2"}},
        "H06": {"tip": "du", "t_yildiz": 1, "ad": "H06 inatçılık",
                "runs": {0: "runs/20261020-200905_h06_s0", 1: "runs/20261020-201417_h06_s1", 2: "runs/20261020-201935_h06_s2"}},
    },
    "test1319": {
        "CoT": {"tip": "cot", "ad": "CoT (L0)", "runs": {0: "runs/20261021-034140_cot-test_s0_birlesik",
                                                       1: "runs/20261021-034140_cot-test_s1_birlesik",
                                                       2: "runs/20261021-034140_cot-test_s2_birlesik"}},
        "SC-6": {"tip": "sc", "k": 6, "ad": "SC-6 (kanonik; P2)"},
        "SC-13": {"tip": "sc", "k": 13, "ad": "SC-13 (kanonik; P3)"},
        "H01": {"tip": "du", "t_yildiz": 1, "ad": "H01 Du tartışması (L2)",
                "runs": {0: "runs/20261021-034141_h01-test_s0_birlesik", 1: "runs/20261021-034142_h01-test_s1_birlesik",
                         2: "runs/20261021-034142_h01-test_s2_birlesik"}},
        "H02": {"tip": "h02", "kaynak": "H01", "ad": "H02 seçici tartışma"},
    },
}
SC_HAVUZ = {"val300": {9: "runs/20261020-160044_sc-havuz_s9", 10: "runs/20261020-161833_sc-havuz_s10",
                       11: "runs/20261020-163633_sc-havuz_s11"},
            "test1319": {9: "runs/20261021-034140_sc-havuz-test_s9_birlesik", 10: "runs/20261021-034141_sc-havuz-test_s10_birlesik",
                         11: "runs/20261021-034141_sc-havuz-test_s11_birlesik"}}
SS = (0, 1, 2)


def oku(rel):
    return [json.loads(s) for s in open(WS / rel / "predictions.jsonl", encoding="utf-8") if s.strip()]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@lru_cache(maxsize=None)
def h1_h1b(soru: str, content: str, baglam: str | None) -> tuple[bool, bool]:
    d = M.h1(soru, content, baglam=baglam)
    _, hat = M.h1b_aritmetik(content)
    return bool(d), any(not x["yuvarlama"] for x in hat)


def du_baglam(r, t, j):
    """t ≥ 1 Solver çağrısının prompt'ta gördüğü metin: kendi önceki content'leri + du_mesaji (tahlil_tur1 ile aynı)."""
    if t == 0:
        return None
    a = r["turlar"][t]["ajanlar"][j]
    return "\n".join([r["turlar"][u]["ajanlar"][j]["content"] or "" for u in range(t)] + [a.get("du_mesaji") or ""])


# ── Adaptörler: seed S için problem başına birim kayıt ─────────────────────────────────────────────
# birim: {"dogru": bool, "ref0": bool|None, "oracle": bool, "oracle_tum": bool,
#         "icerik": [(content, baglam, dogru)], "ajan": [(t0_dogru, tstar_dogru, oybirligi_t0)]}
class Baglam:
    def __init__(self, bolme):
        self.bolme = bolme
        self.veri = {json.loads(s)["id"]: json.loads(s) for s in open(SPLIT[bolme], encoding="utf-8") if s.strip()}
        self.ids = sorted(self.veri)
        self.gold = {i: self.veri[i]["answer_num"] if "answer_num" in self.veri[i] else None for i in self.ids}
        self._havuz = None
        self._du = {}

    def havuz(self):
        if self._havuz is None:
            out = {}
            for h, rel in SC_HAVUZ[self.bolme].items():
                d = {}
                for r in sorted(oku(rel), key=lambda r: (r["id"], r["ornek_i"])):
                    assert int(r["seed"]) == h * 1000 + int(r["ornek_i"]), (rel, r["seed"])
                    d.setdefault(r["id"], []).append(r)
                assert sorted(d) == self.ids and all(len(v) == 10 for v in d.values()), rel
                out[h] = d
            self._havuz = out
        return self._havuz

    def du(self, rel):
        if rel not in self._du:
            self._du[rel] = {r["id"]: r for r in oku(rel)}
            assert sorted(self._du[rel]) == self.ids, rel
        return self._du[rel]


def ad_cot(B, spec, S, kollar):
    K = {r["id"]: r for r in oku(spec["runs"][S])}
    assert sorted(K) == B.ids
    out = {}
    for i in B.ids:
        r = K[i]; g = r["gold"]  # noqa: E702
        d = dogru_mu(r["pred"], g)
        out[i] = {"gold": g, "dogru": d, "ref0": None, "oracle": d, "oracle_tum": d,
                  "icerik": [(r.get("content") or "", None, d)], "ajan": []}
    return out


def ad_sc(B, spec, S, kollar):
    hv = B.havuz(); k = spec["k"]  # noqa: E702
    sira = [9 + S, 9 + (S + 1) % 3, 9 + (S + 2) % 3]
    out = {}
    for i in B.ids:
        dz = [x for h in sira for x in hv[h][i]][:k]
        g = dz[0]["gold"]
        d = dogru_mu(cogunluk_oyu([x["pred"] for x in dz]), g)
        orc = any(dogru_mu(x["pred"], g) for x in dz)
        out[i] = {"gold": g, "dogru": d, "ref0": None, "oracle": orc, "oracle_tum": orc,
                  "icerik": [(x.get("content") or "", None, dogru_mu(x["pred"], g)) for x in dz], "ajan": []}
    return out


def _du_birim(r, ts, g):
    """Du tipi kayıtta t* ana karar turu; tüm turlar t ≤ ts koşulmuş."""
    d = dogru_mu(r["turlar"][ts]["karar_cogunluk"], g)
    orc = any(dogru_mu(a["pred"], g) for t in range(ts + 1) for a in r["turlar"][t]["ajanlar"])
    orc_tum = any(dogru_mu(a["pred"], g) for t in range(len(r["turlar"])) for a in r["turlar"][t]["ajanlar"])
    ic = [(a["content"] or "", du_baglam(r, ts, int(a["j"])), dogru_mu(a["pred"], g)) for a in r["turlar"][ts]["ajanlar"]]
    ob = bool(r["turlar"][0]["oybirligi"])
    aj = [(dogru_mu(a0["pred"], g), dogru_mu(a1["pred"], g), ob)
          for a0, a1 in zip(r["turlar"][0]["ajanlar"], r["turlar"][ts]["ajanlar"])]
    return {"gold": g, "dogru": d, "ref0": dogru_mu(r["turlar"][0]["karar_cogunluk"], g), "oracle": orc, "oracle_tum": orc_tum,
            "icerik": ic, "ajan": aj}


def ad_du(B, spec, S, kollar):
    K = B.du(spec["runs"][S]); ts = spec.get("t_yildiz", 1)  # noqa: E702
    return {i: _du_birim(K[i], ts, K[i]["gold"]) for i in B.ids}


def ad_h02(B, spec, S, kollar):
    K = B.du(kollar[spec["kaynak"]]["runs"][S])
    out = {}
    for i in B.ids:
        r = K[i]; g = r["gold"]  # noqa: E702
        ob, cev = H.oybirligi([a["pred"] for a in r["turlar"][0]["ajanlar"]])
        if ob:   # tartışma koşulmaz: karar = ortak cevap; nihai content = tur-0 Solver'ları
            d = dogru_mu(cev, g)
            ic = [(a["content"] or "", None, dogru_mu(a["pred"], g)) for a in r["turlar"][0]["ajanlar"]]
            out[i] = {"gold": g, "dogru": d, "ref0": d, "oracle": d, "oracle_tum": d, "icerik": ic, "ajan": []}
        else:
            out[i] = _du_birim(r, 1, g)
            out[i]["oracle_tum"] = out[i]["oracle"]
    return out


def ad_h03(B, spec, S, kollar):
    K = B.du(kollar[spec["kaynak"]]["runs"][S])
    out = {}
    for i in B.ids:
        r = K[i]; g = r["gold"]; a = r["turlar"][0]["ajanlar"][0]  # noqa: E702
        ilk = dogru_mu(a["pred"], g)
        if not H.h03_tetik(a, H.H03_ESIK):
            out[i] = {"gold": g, "dogru": ilk, "ref0": ilk, "oracle": ilk, "oracle_tum": ilk,
                      "icerik": [(a["content"] or "", None, ilk)], "ajan": []}
        else:
            u = _du_birim(r, 1, g)
            u["ref0"] = ilk; u["oracle_tum"] = u["oracle"]  # noqa: E702
            out[i] = u
    return out


def ad_judge(B, spec, S, kollar):
    K = {r["id"]: r for r in oku(spec["runs"][S])}
    Kd = B.du(kollar[spec["kaynak"]]["runs"][S])
    assert sorted(K) == B.ids
    out = {}
    for i in B.ids:
        r, rd = K[i], Kd[i]; g = r["gold"]  # noqa: E702
        assert r["kaynak_run"] == Path(kollar[spec["kaynak"]]["runs"][S]).name
        ts = int(r.get("t_yildiz", 1))
        d = dogru_mu(r["karar"], g)
        assert d == bool(r["dogru_hakem"]), i   # ana karar = yedekli hakem (tahlil_tur2 ile aynı)
        jd = dogru_mu(r["judge"]["pred"], g)
        orc = jd or any(dogru_mu(a["pred"], g) for t in range(ts + 1) for a in rd["turlar"][t]["ajanlar"])
        bag = "\n".join(a["content"] or "" for a in rd["turlar"][ts]["ajanlar"])
        out[i] = {"gold": g, "dogru": d, "ref0": dogru_mu(rd["turlar"][0]["karar_cogunluk"], g), "oracle": orc, "oracle_tum": orc,
                  "icerik": [(r["judge"]["content"] or "", bag, jd)], "ajan": []}
    return out


ADAPTOR = {"cot": ad_cot, "sc": ad_sc, "du": ad_du, "h02": ad_h02, "h03": ad_h03, "judge": ad_judge}


def r4(x):
    return None if x is None else round(float(x), 4)


def oran(p, q):
    return r4(p / q) if q else None


def metrikler(B, birim_s: dict, cot_s: dict | None) -> dict:
    """birim_s: id → birim (tek seed). cot_s: id → CoT doğru (aynı seed) ya da None."""
    ids = B.ids
    m = {"n": len(ids), "acc": r4(sum(birim_s[i]["dogru"] for i in ids) / len(ids))}
    if cot_s is not None:
        m["cw_cot_n"] = sum(cot_s[i] and not birim_s[i]["dogru"] for i in ids)
        m["cw_cot_payda"] = sum(bool(cot_s[i]) for i in ids)
        m["wc_cot_n"] = sum((not cot_s[i]) and birim_s[i]["dogru"] for i in ids)
        m["wc_cot_payda"] = sum(not cot_s[i] for i in ids)
    if all(birim_s[i]["ref0"] is not None for i in ids):
        m["cw_t0_n"] = sum(birim_s[i]["ref0"] and not birim_s[i]["dogru"] for i in ids)
        m["cw_t0_payda"] = sum(bool(birim_s[i]["ref0"]) for i in ids)
        m["wc_t0_n"] = sum((not birim_s[i]["ref0"]) and birim_s[i]["dogru"] for i in ids)
        m["wc_t0_payda"] = sum(not birim_s[i]["ref0"] for i in ids)
    aj = [x for i in ids for x in birim_s[i]["ajan"]]
    if aj:
        for dil, f in (("tum", lambda x: True), ("bol", lambda x: not x[2])):
            sec = [x for x in aj if f(x)]
            m[f"ajan_cw_{dil}_n"] = sum(x[0] and not x[1] for x in sec); m[f"ajan_cw_{dil}_payda"] = sum(x[0] for x in sec)  # noqa: E702
            m[f"ajan_wc_{dil}_n"] = sum((not x[0]) and x[1] for x in sec); m[f"ajan_wc_{dil}_payda"] = sum(not x[0] for x in sec)  # noqa: E702
    m["oracle_n"] = sum(birim_s[i]["oracle"] for i in ids)
    m["oracle_tum_n"] = sum(birim_s[i]["oracle_tum"] for i in ids)
    m["dogru_n"] = sum(birim_s[i]["dogru"] for i in ids)
    h = {"d": [0, 0], "y": [0, 0], "b": [0, 0], "bs": [0, 0]}
    for i in ids:
        soru = B.veri[i]["question"]
        for c, bag, dd in birim_s[i]["icerik"]:
            x1, x1b = h1_h1b(soru, c, bag)
            g = "d" if dd else "y"
            h[g][0] += int(x1); h[g][1] += 1  # noqa: E702
            h["b"][0] += int(x1b); h["b"][1] += 1  # noqa: E702
            # KEŞİFSEL duyarlılık (ön-kayıtta yok): aynı content, baglam dayanak sayılmadan (CoT/tur-0 koşulu)
            h["bs"][0] += int(h1_h1b(soru, c, None)[0] if bag else x1); h["bs"][1] += 1  # noqa: E702
    m.update({"h1_dogru_n": h["d"][0], "h1_dogru_payda": h["d"][1], "h1_yanlis_n": h["y"][0], "h1_yanlis_payda": h["y"][1],
              "h1_n": h["d"][0] + h["y"][0], "h1_payda": h["d"][1] + h["y"][1], "h1b_n": h["b"][0], "h1b_payda": h["b"][1],
              "h1_baglamsiz_kesifsel_n": h["bs"][0], "h1_baglamsiz_kesifsel_payda": h["bs"][1]})
    return m


def oranlar(m: dict) -> dict:
    o = dict(m)
    for a in ("cw_cot", "wc_cot", "cw_t0", "wc_t0", "ajan_cw_tum", "ajan_wc_tum", "ajan_cw_bol", "ajan_wc_bol",
              "h1", "h1_dogru", "h1_yanlis", "h1b", "h1_baglamsiz_kesifsel"):
        if f"{a}_n" in m:
            o[f"{a}_orani"] = oran(m[f"{a}_n"], m[f"{a}_payda"])
    o["oracle"] = oran(m["oracle_n"], m["n"])
    o["oracle_gap"] = r4((m["oracle_n"] - m["dogru_n"]) / m["n"])
    o["oracle_gap_tum_turlar"] = r4((m["oracle_tum_n"] - m["dogru_n"]) / m["n"])
    return o


def topla(ms: list[dict]) -> dict:
    t = {}
    for k in ms[0]:
        if k.endswith(("_n", "_payda")) or k == "n":
            t[k] = sum(m[k] for m in ms)
    t["acc"] = r4(sum(m["acc"] for m in ms) / len(ms))
    return t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kol-json", help="ek/override kol tanımları (JSON; bölme → kol → spec)")
    ap.add_argument("--sec", help="virgülle bolme:kol listesi (varsayılan: hepsi)")
    ap.add_argument("--out", default="sonuclar")
    a = ap.parse_args()
    kollar = json.loads(json.dumps(KOLLAR))
    if a.kol_json:
        for b, d in json.loads(Path(a.kol_json).read_text(encoding="utf-8")).items():
            kollar.setdefault(b, {}).update(d)
    for b in kollar:
        for spec in kollar[b].values():
            if "runs" in spec:
                spec["runs"] = {int(k): v for k, v in spec["runs"].items()}
    sec = None if not a.sec else {tuple(x.split(":")) for x in a.sec.split(",")}
    k5 = json.loads((WS / "sonuclar/k5-analiz.json").read_text(encoding="utf-8"))
    assert (WS / "sonuclar/K5_TEST_KILIDI_KAPANDI").exists(), "test kilidi kapanmadan test bölmesi okunmaz"

    satirlar, kaynaklar = [], {}
    for bolme, kd in kollar.items():
        B = Baglam(bolme)
        birim = {}
        for kol, spec in kd.items():
            if sec and (bolme, kol) not in sec and kol != "CoT":
                continue
            birim[kol] = {S: ADAPTOR[spec["tip"]](B, spec, S, kd) for S in SS}
            g0 = {i: birim[kol][0][i]["gold"] for i in B.ids}
            assert all(birim[kol][S][i]["gold"] == g0[i] for S in SS for i in B.ids)
            kaynaklar[f"{bolme}/{kol}"] = spec.get("runs") or (kd[spec["kaynak"]]["runs"] if "kaynak" in spec else SC_HAVUZ[bolme])
        cot = {S: {i: birim["CoT"][S][i]["dogru"] for i in B.ids} for S in SS}
        for kol in birim:
            if sec and (bolme, kol) not in sec:
                continue
            spec = kd[kol]
            ms = {S: metrikler(B, birim[kol][S], None if kol == "CoT" else cot[S]) for S in SS}
            # test bölmesinde k5-analiz.json'da karşılığı OLMAYAN hücreler test görüldükten sonra hesaplanmıştır
            k5_var = bolme == "test1319" and kol in ("CoT", "H01")
            for S in list(SS) + ["toplam"]:
                m = topla(list(ms.values())) if S == "toplam" else ms[S]
                o = oranlar(m)
                satirlar.append({"bolme": bolme, "kol": kol, "kol_ad": spec.get("ad", kol), "tip": spec["tip"], "seed": S,
                                 "test_sonrasi": int(bolme == "test1319"),
                                 "k5_analizde_var_h1": int(k5_var), **o})
            print(f"[kurgusal] {bolme:9s} {kol:6s} acc={oranlar(topla(list(ms.values())))['acc']} "
                  f"H1={oranlar(topla(list(ms.values()))).get('h1_orani')} cache={h1_h1b.cache_info().currsize}", flush=True)

    # ── çapraz denetim: önceki ön-kayıtlı çıktılarla aynı sayılar ──
    T1 = json.loads((WS / "sonuclar/tahlil-tur1-sayilar.json").read_text(encoding="utf-8"))
    T2 = json.loads((WS / "sonuclar/tahlil-tur2-sayilar.json").read_text(encoding="utf-8"))
    Z = json.loads((WS / "sonuclar/H02-H03-ozet.json").read_text(encoding="utf-8"))
    G = k5["gecis_mekanizma"]
    idx = {(r["bolme"], r["kol"], r["seed"]): r for r in satirlar}
    den = []

    def es(ad, a_, b_):
        den.append({"denetim": ad, "bu_betik": a_, "referans": b_, "esit": a_ == b_})

    for S in SS:
        r = idx.get(("val300", "H01", S))
        if r:
            es(f"val H01 s{S} acc", r["acc"], T1["seed"][str(S)]["acc"]["t1"])
            es(f"val H01 s{S} C→W vs CoT", r["cw_cot_n"], T1["seed"][str(S)]["mcnemar_vs_cot"]["t1"]["c_cw"])
            es(f"val H01 s{S} kayıt-içi C→W", r["cw_t0_n"], T1["seed"][str(S)]["karar_t0_t1"]["c_cw"])
            es(f"val H01 s{S} H-1 t1", r["h1_orani"], T1["seed"][str(S)]["H1"]["t1"]["h1_oran"])
            es(f"val H01 s{S} H-1b t1", r["h1b_orani"], T1["seed"][str(S)]["H1"]["t1"]["h1b_oran"])
            es(f"val H01 s{S} oracle (tüm turlar)", oran(r["oracle_tum_n"], r["n"]), T1["seed"][str(S)]["oracle"]["oran"])
            es(f"val H01 s{S} ajan C→W tum", r["ajan_cw_tum_n"], T1["seed"][str(S)]["ajan"]["tum"]["cw_n"])
        for kol in ("H04", "H06"):
            r = idx.get(("val300", kol, S))
            if r:
                es(f"val {kol} s{S} acc", r["acc"], T2["kart"][kol]["seed"][str(S)]["acc"])
                es(f"val {kol} s{S} H-1 t1", r["h1_orani"], T2["kart"][kol]["seed"][str(S)]["H1_t1"]["h1_oran"])
                es(f"val {kol} s{S} H-1b t1", r["h1b_orani"], T2["kart"][kol]["seed"][str(S)]["H1_t1"]["h1b_oran"])
        r = idx.get(("val300", "H05", S))
        if r:
            es(f"val H05 s{S} acc", r["acc"], T2["kart"]["H05"]["seed"][str(S)]["acc"])
            es(f"val H05 s{S} judge H-1", r["h1_orani"], T2["kart"]["H05"]["seed"][str(S)]["kart"]["judge_H1"])
        r = idx.get(("val300", "H02", S))
        if r:
            es(f"val H02 s{S} acc", r["acc"], Z["H02"][f"s{S}"]["acc_H02"])
        r = idx.get(("val300", "H03", S))
        if r:
            es(f"val H03 s{S} acc", r["acc"], Z["H03"][f"s{S}"]["acc_H03"])
        r = idx.get(("test1319", "H01", S))
        if r:
            es(f"test H01 s{S} H-1 t1", r["h1_orani"], G["H1"][str(S)]["t1"]["h1_oran"])
            es(f"test H01 s{S} H-1b t1", r["h1b_orani"], G["H1"][str(S)]["t1"]["h1b_oran"])
            es(f"test H01 s{S} oracle t≤1", oran(r["oracle_n"], r["n"]), G["oracle"][str(S)]["oracle_t_le1"])
    r = idx.get(("val300", "CoT", "toplam"))
    if r:
        es("val CoT H-1 taban", r["h1_orani"], T1["H1_cot_taban"]["h1_oran"])
        es("val CoT H-1b taban", r["h1b_orani"], T1["H1_cot_taban"]["h1b_oran"])
    r = idx.get(("test1319", "CoT", "toplam"))
    if r:
        es("test CoT H-1 taban", r["h1_orani"], G["H1_cot_taban"]["h1_oran"])
        es("test CoT H-1b taban", r["h1b_orani"], G["H1_cot_taban"]["h1b_oran"])
    r = idx.get(("test1319", "H01", "toplam"))
    if r:
        es("test H01 kayıt-içi C→W (3 seed)", r["cw_t0_n"], G["kayit_ici_toplam"]["cw"])
        es("test H01 kayıt-içi W→C (3 seed)", r["wc_t0_n"], G["kayit_ici_toplam"]["wc"])
        es("test H01 C→W vs CoT (3 seed)", r["cw_cot_n"], G["karar_gecisleri"]["vs_CoT"]["C→W_toplam"])
        es("test H01 W→C vs CoT (3 seed)", r["wc_cot_n"], G["karar_gecisleri"]["vs_CoT"]["W→C_toplam"])
        es("test H01 ajan C→W tum (3 seed)", r["ajan_cw_tum_n"], G["ajan_t0_t1"]["toplam"]["tum"]["cw_n"])
    r = idx.get(("test1319", "H02", "toplam"))
    if r:
        es("test H02 acc (3-seed ort.)", r["acc"], r4(k5["tam"]["acc"]["H02"]["ort"]))

    out = WS / a.out
    alanlar = []
    for r in satirlar:
        for k in r:
            if k not in alanlar:
                alanlar.append(k)
    with open(out / "kurgusal-hata.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=alanlar); w.writeheader(); w.writerows(satirlar)  # noqa: E702
    meta = {"surum": SURUM, "betik_sha256": sha256(Path(__file__)), "metrikler_sha256": sha256(WS / "scripts/metrikler.py"),
            "h1_surum": M.H1_DONMUS, "on_kayit": "notlar/on-kayit-metrikler.md v1.0 §3.1, §3.7",
            "on_kayit_sha256": sha256(WS / "notlar/on-kayit-metrikler.md"), "kaynaklar": kaynaklar,
            "sc_havuz": SC_HAVUZ, "denetim": den, "denetim_hepsi_esit": all(d["esit"] for d in den),
            "not_test": ("test1319 satırları K5 kilidi kapandıktan SONRA hesaplandı (ön-kayıtlı metriğin uygulanması; seçim/ayar yok). "
                         "k5-analiz.json'da H-1/H-1b yalnız CoT tabanı ve H01 (t0, t1) için vardı; SC-6/SC-13/H02 H-1/H-1b ve "
                         "SC-k/H02 geçişleri bu betikle ilk kez hesaplandı (test_sonrasi=1, k5_analizde_var_h1=0).")}
    (out / "kurgusal-hata.json").write_text(json.dumps({"meta": meta, "satirlar": satirlar}, ensure_ascii=False, indent=1), encoding="utf-8")

    def p(x, d=2):
        return "--" if x is None else f"{100 * x:.{d}f}"
    L = [f"# Kurgusal hata metrikleri — tüm kollar ({SURUM})", "",
         "*LLM çağrısı yok; `env/.venv/bin/python -I scripts/kurgusal_hata.py`. Tanımlar: on-kayit-metrikler v1.0 §3.1, §3.7; "
         f"H-1 = metrikler.py H1 {M.H1_DONMUS} (DONMUŞ). Çapraz denetim: {sum(d['esit'] for d in den)}/{len(den)} eşit.*", "",
         "Oranlar 3 seed havuzlu (Σpay/Σpayda), yüzde. Oracle gap yüzde puan (3-seed ort.). test1319 satırları test görüldükten sonra hesaplandı.", "",
         "| bölme | kol | acc | C→W vs CoT | W→C vs CoT | C→W vs tur-0 | W→C vs tur-0 | ajan C→W t0→t* (bölünmüş) | ajan C→W (tümü) | oracle gap | H-1 | H-1 (doğru) | H-1 (yanlış) | H-1b | H-1 baglamsız (keşifsel) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in satirlar:
        if r["seed"] != "toplam":
            continue

        def q(a_):
            return "--" if f"{a_}_n" not in r else f"{p(r[a_ + '_orani'])} ({r[a_ + '_n']}/{r[a_ + '_payda']})"
        L.append(f"| {r['bolme']} | {r['kol']} | {p(r['acc'])} | {q('cw_cot')} | {q('wc_cot')} | {q('cw_t0')} | {q('wc_t0')} | "
                 f"{q('ajan_cw_bol')} | {q('ajan_cw_tum')} | {p(r['oracle_gap'])} | {q('h1')} | {q('h1_dogru')} | {q('h1_yanlis')} | {q('h1b')} | "
                 f"{q('h1_baglamsiz_kesifsel')} |")
    L += ["", "## Çapraz denetim (önceki ön-kayıtlı çıktılar)", "", "| denetim | bu betik | referans | eşit |", "|---|---|---|---|"]
    L += [f"| {d['denetim']} | {d['bu_betik']} | {d['referans']} | {'EVET' if d['esit'] else '**HAYIR**'} |" for d in den]
    L += ["", "## Notlar", "",
          "- Oracle gap: ana karara kadar koşulan çağrılar (t ≤ t*; H05'te Judge dahil). H01 val kaydındaki keşifsel tur-2 dahil "
          "değerler `oracle_gap_tum_turlar` sütunundadır (tahlil-tur1 `oracle.oran` ile denetlenir).",
          "- CoT satırında C→W/W→C (kendine karşı) ve oracle gap (tek yanıt; tanım gereği 0) bilgilendirici değildir.",
          "- SC-k: kanonik dizi (havuz_{9+S}, havuz_{9+(S+1)%3}, havuz_{9+(S+2)%3}) ilk k örnek; H-1 bu k örneğin hepsinde.",
          "- Ajan düzeyi C→W: yalnız kolun t*'ı gerçekten koştuğu problemler. H02 yalnız bölünmüş tur-0'da, H03 yalnız uzunluk "
          "tetiğinde tartışır; bu yüzden kollar arası karşılaştırma **bölünmüş** dilimde yapılır (Bertalanič Vulnerability karşılığı).",
          "- H-1 t ≥ 1 content'lerinde prompt'ta görülen önceki çözüm metni (baglam) dayanak sayılır (metrikler.py tanımı). Bu, dayanak "
          "kümesini CoT/tur-0'a göre genişletir; `h1_baglamsiz_kesifsel` aynı content'leri baglamsız ölçer (ön-kayıtta YOK, keşifsel).",
          "- " + meta["not_test"]]
    (out / "kurgusal-hata.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"[kurgusal] denetim {sum(d['esit'] for d in den)}/{len(den)} eşit; yazıldı: {out}/kurgusal-hata.(csv|md|json)")
    for d in den:
        if not d["esit"]:
            print("  EŞİT DEĞİL:", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
