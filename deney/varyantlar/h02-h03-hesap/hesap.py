#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hesap.py — H02 (seçici tartışma: tur-0 3/3 oybirliğinde tartışma atlanır) ve H03 (uzunluk tetikli yükseltme)
kartlarının KAYITTAN hesabı. LLM çağrısı YOK; H01 kaydı (varyantlar/h01-du-debate predictions.jsonl), CoT baseline
kayıtları ve K3 SC havuzu yalnız OKUNUR. Tanımlar hipotezler/H02.md ve H03.md (+ notlar/on-kayit-metrikler.md v1.0)
metinlerinden birebir; karar VERMEZ (karar deney-tahlilci'nin) — kartın betikle denetlenen koşullarını yalnız
"kart_kosullari" altında mekanik bayrak olarak yazar.

Kullanım (WS kökünden):
  env/.venv/bin/python -I varyantlar/h02-h03-hesap/hesap.py --h01 runs/<..>_h01_s0 runs/<..>_h01_s1 runs/<..>_h01_s2 \
      --out sonuclar
  (duman sınaması: --h01 runs/<..>_h01-duman_s0 --out varyantlar/h02-h03-hesap/duman)
Yazılanlar ({out}): H02-secici-s{S}.csv, H03-uzunluk-s{S}.csv (problem başına), H02-H03-ozet.json (seed başına + toplam).

Tanımlar (kartlardan):
  H02  tetik ⇔ ¬oybirliği(tur-0) ; oybirliği = 3 geçerli (None değil) ve 1e-6'da eşit pred. Tetik yoksa karar = ortak
       cevap, token = tur-0'ın 3 çağrısı (girdi+çıktı), çağrı 3; tetik varsa karar = karar_cogunluk^1, token = H01 t≤1
       toplamı, çağrı 6. Tur-2 hiçbir zaman sayılmaz. Duyarlılık (keşifsel): 2-örnek kapı (S_0^0, S_1^0).
  H03  tetik ⇔ completion_tokens(S_0^0) > 1000 ∨ finish_reason(S_0^0) = length ∨ pred(S_0^0) = None. Tetik yoksa karar =
       pred(S_0^0), token = S_0^0 girdi+çıktı, çağrı 1; tetik varsa karar = karar_cogunluk^1, token = H01 t≤1 toplamı,
       çağrı 6. H03-sc (ablasyon): tetikte karar_cogunluk^0, token = tur-0 3 çağrı. Duyarlılık: eşik 500.
  SC kontrolü (on-kayit §3.4): k_c = round(çağrı/problem), k_t = round(token/problem ÷ 371.5), k ∈ [1, 30] (yarım
       yukarı yuvarlama). Kanonik SC-k (seed S): [havuz_{9+S}(0..9), havuz_{9+(S+1)%3}(0..9), havuz_{9+(S+2)%3}(0..9)]
       ilk k örneğin çoğunluk oyu. Beklenen SC-k: 30'luk havuzdan 400 rastgele k-alt küme (rng 20261020).
  McNemar χ²cc (on-kayit §4.1): b = W→C (referans yanlış, varyant doğru), c = C→W; b+c=0 → p=1.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import random
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WS / "scripts"))
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402

HESAP_SURUM = "h02-h03-hesap-v1"
COT_RUNS = {0: "runs/20261020-155536_baseline_s0", 1: "runs/20261020-155711_baseline_s1",
            2: "runs/20261020-155855_baseline_s2"}
SC_RUNS = {9: "runs/20261020-160044_sc-havuz_s9", 10: "runs/20261020-161833_sc-havuz_s10",
           11: "runs/20261020-163633_sc-havuz_s11"}
TOKEN_PER_ORNEK_SC = 371.5               # on-kayit §3.4 (K3 SC havuzu örnek başına ortalama token)
ALTIN_SUPHELI = ["train-5515", "train-5599", "train-5458", "train-5520", "train-4834", "train-5776", "train-6286"]
ALTIN_GUCLU = ["train-5515", "train-5599"]
H03_ESIK = 1000
H03_ESIK_DUYARLILIK = 500
RNG_TOHUM = 20261020
N_BEKLENEN = 400


# ───────────────────────────── yardımcılar ─────────────────────────────
def oku_jsonl(yol: Path) -> list[dict]:
    return [json.loads(s) for s in open(yol, encoding="utf-8") if s.strip()]


def _r6(p):
    return None if p is None else round(float(p), 6)


def yuvarla(x: float) -> int:
    return int(math.floor(x + 0.5))


def oran(pay, payda):
    return round(pay / payda, 4) if payda else None


def ort(x):
    x = list(x)
    return round(sum(x) / len(x), 4) if x else None


def wilson(k: int, n: int, z: float = 1.959964) -> list | None:
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    mrk = (p + z * z / (2 * n)) / d
    yar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, mrk - yar), 4), round(min(1.0, mrk + yar), 4)]


def mcnemar(ref: dict, var: dict) -> dict:
    """ref, var: id → doğru. b = ref yanlış ∧ var doğru (W→C), c = ref doğru ∧ var yanlış (C→W)."""
    ids = sorted(set(ref) & set(var))
    b = sum((not ref[i]) and bool(var[i]) for i in ids)
    c = sum(bool(ref[i]) and not var[i] for i in ids)
    if b + c == 0:
        p = 1.0
    else:
        chi = (abs(b - c) - 1) ** 2 / (b + c)
        p = math.erfc(math.sqrt(chi / 2))
    return {"n": len(ids), "b_wc": b, "c_cw": c, "p_cc": round(p, 6), "lehte": b > c,
            "w_c_ids": [i for i in ids if (not ref[i]) and var[i]], "c_w_ids": [i for i in ids if ref[i] and not var[i]]}


def auroc(skor: list[float], etiket: list[bool]) -> float | None:
    """P(skor_hatalı > skor_doğru) + 0.5·P(eşit); etiket True = hata."""
    poz = [s for s, e in zip(skor, etiket) if e]
    neg = [s for s, e in zip(skor, etiket) if not e]
    if not poz or not neg:
        return None
    t = sum((p > q) + 0.5 * (p == q) for p in poz for q in neg)
    return round(t / (len(poz) * len(neg)), 4)


def oybirligi(predler: list) -> tuple[bool, float | None]:
    if len(predler) != 3 or any(p is None for p in predler):
        return False, None
    s = {_r6(p) for p in predler}
    return len(s) == 1, (next(iter(s)) if len(s) == 1 else None)


def tok(a: dict) -> int:
    return (a.get("prompt_tokens") or 0) + (a.get("completion_tokens") or 0)


def tok_tur(k: dict, turlar) -> int:
    return sum(tok(a) for t in turlar for a in k["turlar"][t]["ajanlar"])


# ───────────────────────────── kaynak kayıtlar ─────────────────────────────
def cot_kayitlari() -> dict:
    """seed → id → {dogru, token}. Yoksa boş."""
    out = {}
    for S, rel in COT_RUNS.items():
        y = WS / rel / "predictions.jsonl"
        if y.exists():
            out[S] = {r["id"]: {"dogru": bool(r["dogru"]),
                                "token": (r.get("prompt_eval_count") or 0) + (r.get("eval_count") or 0)} for r in oku_jsonl(y)}
    return out


def sc_havuzu() -> dict:
    """havuz seed → id → [pred × 10] (ornek_i sırası)."""
    out = {}
    for h, rel in SC_RUNS.items():
        y = WS / rel / "predictions.jsonl"
        if not y.exists():
            continue
        d: dict = {}
        for r in sorted(oku_jsonl(y), key=lambda r: (r["id"], r["ornek_i"])):
            d.setdefault(r["id"], []).append(r["pred"])
        out[h] = d
    return out


def kanonik_dizi(havuz: dict, S: int, pid: str) -> list | None:
    sira = [9 + S, 9 + (S + 1) % 3, 9 + (S + 2) % 3]
    if any(h not in havuz or pid not in havuz[h] for h in sira):
        return None
    return [p for h in sira for p in havuz[h][pid]]


def sc_kanonik(havuz: dict, S: int, k: int, ids: list, gold: dict) -> dict:
    d = {}
    for i in ids:
        dz = kanonik_dizi(havuz, S, i)
        if dz is not None:
            d[i] = dogru_mu(cogunluk_oyu(dz[:k]), gold[i])
    return d


_BEKLENEN_ON = {}


def sc_beklenen(havuz: dict, k: int, ids: list, gold: dict) -> float | None:
    """30'luk havuzdan 400 rastgele k-alt küme; problem başına ortalama doğruluğun problem ortalaması."""
    anahtar = (k, tuple(ids))
    if anahtar in _BEKLENEN_ON:
        return _BEKLENEN_ON[anahtar]
    rng = random.Random(RNG_TOHUM + k)
    degerler = []
    for i in ids:
        dz = kanonik_dizi(havuz, 0, i)
        if dz is None:
            continue
        if k >= len(dz):
            degerler.append(float(dogru_mu(cogunluk_oyu(dz), gold[i])))
            continue
        degerler.append(sum(dogru_mu(cogunluk_oyu(rng.sample(dz, k)), gold[i]) for _ in range(N_BEKLENEN)) / N_BEKLENEN)
    v = round(sum(degerler) / len(degerler), 4) if degerler else None
    _BEKLENEN_ON[anahtar] = v
    return v


def havuz_c30(havuz: dict, pid: str, g) -> int | None:
    dz = kanonik_dizi(havuz, 0, pid)
    return None if dz is None else sum(dogru_mu(p, g) for p in dz)


def sc_kiyas(ad: str, var: dict, havuz: dict, S: int, k: int, ids: list, gold: dict) -> dict:
    kan = sc_kanonik(havuz, S, k, ids, gold)
    if not kan:
        return {"k": k, "veri": "SC havuzu yok"}
    ortak = [i for i in ids if i in kan]
    acc_var = ort(int(var[i]) for i in ortak)
    acc_kan = ort(int(kan[i]) for i in ortak)
    bek = sc_beklenen(havuz, k, ortak, gold)
    mc = mcnemar(kan, {i: var[i] for i in ortak})
    return {"k": k, "n": len(ortak), f"acc_{ad}": acc_var, "acc_sc_kanonik": acc_kan, "acc_sc_beklenen": bek,
            "delta_vs_kanonik": round(acc_var - acc_kan, 4), "delta_vs_beklenen": None if bek is None else round(acc_var - bek, 4),
            "mcnemar_vs_kanonik": {x: mc[x] for x in ("n", "b_wc", "c_cw", "p_cc", "lehte")}}


def temiz_deltalar(var: dict, ref: dict) -> dict:
    out = {}
    for ad, haric in (("tum", []), ("altin7_haric", ALTIN_SUPHELI), ("guclu2_haric", ALTIN_GUCLU)):
        ids = [i for i in var if i in ref and i not in haric]
        out[ad] = {"n": len(ids), "delta": round(ort(int(var[i]) for i in ids) - ort(int(ref[i]) for i in ids), 4) if ids else None}
    return out


def yaz_csv(yol: Path, satirlar: list[dict]):
    if not satirlar:
        return
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        w.writeheader()
        for r in satirlar:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


# ───────────────────────────── H02 ─────────────────────────────
def h02_satirlar(K: list[dict], cot: dict, kararli: set) -> list[dict]:
    rows = []
    for k in K:
        t0 = k["turlar"][0]["ajanlar"]
        pr = [a["pred"] for a in t0]
        ob, cev = oybirligi(pr)
        tetik = not ob
        tok_ana, tok_t0 = tok_tur(k, (0, 1)), tok_tur(k, (0,))
        karar = k["karar_cogunluk_t1"] if tetik else cev
        # 2-örnek duyarlılık (keşifsel): S_0^0, S_1^0 geçerli ve eşitse tartışma yok, karar ortak cevap, 2 çağrı
        iki_ob = pr[0] is not None and pr[1] is not None and _r6(pr[0]) == _r6(pr[1])
        karar2 = _r6(pr[0]) if iki_ob else k["karar_cogunluk_t1"]
        rows.append({
            "id": k["id"], "gold": k["gold"], "bolunme_t0": k["turlar"][0]["bolunme"], "tetik": int(tetik),
            "oybirligi_cevap": cev, "oybirligi_dogru": int(ob and dogru_mu(cev, k["gold"])),
            "karar_H01": k["karar_cogunluk_t1"], "dogru_H01": int(k["dogru_t1"]),
            "karar_H02": karar, "dogru_H02": int(dogru_mu(karar, k["gold"])),
            "token_H01_ana": tok_ana, "token_H02": tok_ana if tetik else tok_t0, "cagri_H02": 6 if tetik else 3,
            "tetik_2orn": int(not iki_ob), "karar_H02_2orn": karar2, "dogru_H02_2orn": int(dogru_mu(karar2, k["gold"])),
            "token_H02_2orn": tok_ana if not iki_ob else tok(t0[0]) + tok(t0[1]), "cagri_H02_2orn": 6 if not iki_ob else 2,
            "dogru_cot": None if k["id"] not in cot else int(cot[k["id"]]["dogru"]),
            "kararli_dogru": int(k["id"] in kararli), "altin_supheli": int(k["id"] in ALTIN_SUPHELI),
        })
    return rows


def h02_ozet(rows: list[dict], S: int, cot: dict, havuz: dict) -> dict:
    n = len(rows)
    gold = {r["id"]: r["gold"] for r in rows}
    ids = [r["id"] for r in rows]
    d01 = {r["id"]: bool(r["dogru_H01"]) for r in rows}
    d02 = {r["id"]: bool(r["dogru_H02"]) for r in rows}
    tok01, tok02 = ort(r["token_H01_ana"] for r in rows), ort(r["token_H02"] for r in rows)
    cag = ort(r["cagri_H02"] for r in rows)
    ntet = sum(r["tetik"] for r in rows)
    m = {"n": n, "seed_S": S, "acc_H01": ort(map(int, d01.values())), "acc_H02": ort(map(int, d02.values())),
         "n_tetik": ntet, "tetik_orani": oran(ntet, n), "tetik_orani_wilson95": wilson(ntet, n),
         "token_H01_ana_per_problem": tok01, "token_H02_per_problem": tok02,
         "token_azalma": round(1 - tok02 / tok01, 4) if tok01 else None,
         "cagri_H02_per_problem": cag}
    m["delta_H02_H01"] = round(m["acc_H02"] - m["acc_H01"], 4)
    m["mcnemar_vs_H01"] = mcnemar(d01, d02)
    # dilimler
    dil = {}
    for b in ("3/3", "2/1", "1/1/1", "None'lu"):
        rr = [r for r in rows if r["bolunme_t0"] == b]
        dil[b] = {"n": len(rr), "acc_H01": ort(r["dogru_H01"] for r in rr), "acc_H02": ort(r["dogru_H02"] for r in rr)}
    m["dilimler"] = dil
    ob = [r for r in rows if not r["tetik"]]
    m["oybirligi_dilimi"] = {
        "n": len(ob),
        "H01_cw_ids": [r["id"] for r in ob if r["oybirligi_dogru"] and not r["dogru_H01"]],   # koruma mekanizması
        "H01_wc_ids": [r["id"] for r in ob if (not r["oybirligi_dogru"]) and r["dogru_H01"]],
        "oybirligi_yanlis_ids": [r["id"] for r in ob if not r["oybirligi_dogru"]],
    }
    m["oybirligi_dilimi"]["oybirligi_yanlis_altin_supheli_ortusme"] = [
        i for i in m["oybirligi_dilimi"]["oybirligi_yanlis_ids"] if i in ALTIN_SUPHELI]
    kd = [r for r in rows if r["kararli_dogru"]]
    m["kararli_dogru"] = {"n": len(kd), "bozulma_H01": [r["id"] for r in kd if not r["dogru_H01"]],
                          "bozulma_H02": [r["id"] for r in kd if not r["dogru_H02"]]}
    m["temiz_val_delta_H02_H01"] = temiz_deltalar(d02, d01)
    # SC kontrolleri (çağrı ve token eşleşmesi; H02'nin kendi maliyetiyle)
    k_c = min(30, max(1, yuvarla(cag)))
    k_t = min(30, max(1, yuvarla(tok02 / TOKEN_PER_ORNEK_SC)))
    m["sc_cagri_eslesik"] = sc_kiyas("H02", d02, havuz, S, k_c, ids, gold)
    m["sc_token_eslesik"] = sc_kiyas("H02", d02, havuz, S, k_t, ids, gold)
    # CoT seed S'ye karşı
    cotd = {i: v["dogru"] for i, v in cot.items() if i in d02}
    if cotd:
        m["vs_cot"] = {"acc_cot": ort(map(int, cotd.values())), "delta_H02_cot": round(ort(int(d02[i]) for i in cotd) - ort(map(int, cotd.values())), 4),
                       "mcnemar": mcnemar(cotd, {i: d02[i] for i in cotd}),
                       "temiz_val": temiz_deltalar({i: d02[i] for i in cotd}, cotd)}
    # 2-örnek duyarlılık (keşifsel)
    m["duyarlilik_2orn"] = {"acc": ort(r["dogru_H02_2orn"] for r in rows), "tetik_orani": oran(sum(r["tetik_2orn"] for r in rows), n),
                            "token_per_problem": ort(r["token_H02_2orn"] for r in rows),
                            "cagri_per_problem": ort(r["cagri_H02_2orn"] for r in rows)}
    return m


# ───────────────────────────── H03 ─────────────────────────────
def h03_tetik(a: dict, esik: int) -> list[str]:
    neden = []
    if (a.get("completion_tokens") or 0) > esik:
        neden.append(f"gt{esik}")
    if a.get("finish_reason") == "length":
        neden.append("length")
    if a.get("pred") is None:
        neden.append("none")
    return neden


def h03_satirlar(K: list[dict], cot: dict, kararli: set, havuz: dict) -> list[dict]:
    rows = []
    for k in K:
        t0 = k["turlar"][0]["ajanlar"]
        a = t0[0]
        g = k["gold"]
        neden = h03_tetik(a, H03_ESIK)
        tet = bool(neden)
        tok_ana, tok_t0, tok_s00 = tok_tur(k, (0, 1)), tok_tur(k, (0,)), tok(a)
        k3 = k["karar_cogunluk_t1"] if tet else a["pred"]
        k3sc = k["karar_cogunluk_t0"] if tet else a["pred"]
        n5 = h03_tetik(a, H03_ESIK_DUYARLILIK)
        k35 = k["karar_cogunluk_t1"] if n5 else a["pred"]
        rows.append({
            "id": k["id"], "gold": g, "tetik": int(tet), "tetik_nedeni": "+".join(neden),
            "completion_tokens_S00": a.get("completion_tokens"), "finish_reason_S00": a.get("finish_reason"),
            "pred_S00": a["pred"], "dogru_S00": int(bool(a["dogru"])),
            "karar_H03": k3, "dogru_H03": int(dogru_mu(k3, g)), "token_H03": tok_ana if tet else tok_s00,
            "cagri_H03": 6 if tet else 1,
            "karar_H03sc": k3sc, "dogru_H03sc": int(dogru_mu(k3sc, g)), "token_H03sc": tok_t0 if tet else tok_s00,
            "cagri_H03sc": 3 if tet else 1,
            "tetik_500": int(bool(n5)), "dogru_H03_500": int(dogru_mu(k35, g)), "token_H03_500": tok_ana if n5 else tok_s00,
            "kirpildi_t1_tetikte": (sum(bool(x["kirpildi"]) for x in k["turlar"][1]["ajanlar"]) if tet else None),
            "dogru_H01": int(k["dogru_t1"]), "dogru_cot": None if k["id"] not in cot else int(cot[k["id"]]["dogru"]),
            "token_cot": None if k["id"] not in cot else cot[k["id"]]["token"],
            "kararli_dogru": int(k["id"] in kararli), "altin_supheli": int(k["id"] in ALTIN_SUPHELI),
            "c30": havuz_c30(havuz, k["id"], g),
            "tur0_completion_tokens": [x.get("completion_tokens") for x in t0], "tur0_dogru": [int(bool(x["dogru"])) for x in t0],
        })
    return rows


def h03_ozet(rows: list[dict], S: int, havuz: dict) -> dict:
    n = len(rows)
    gold = {r["id"]: r["gold"] for r in rows}
    ids = [r["id"] for r in rows]
    s00 = {r["id"]: bool(r["dogru_S00"]) for r in rows}
    d03 = {r["id"]: bool(r["dogru_H03"]) for r in rows}
    d03sc = {r["id"]: bool(r["dogru_H03sc"]) for r in rows}
    d01 = {r["id"]: bool(r["dogru_H01"]) for r in rows}
    tet = [r for r in rows if r["tetik"]]
    nedenler: dict = {}
    for r in tet:
        nedenler[r["tetik_nedeni"]] = nedenler.get(r["tetik_nedeni"], 0) + 1
    mc = mcnemar(s00, d03)
    tok03 = ort(r["token_H03"] for r in rows)
    tc = [r["token_cot"] for r in rows if r["token_cot"] is not None]
    tok_cot = ort(tc) if tc else None
    m = {"n": n, "seed_S": S, "n_tetik": len(tet), "tetik_orani": oran(len(tet), n), "tetik_orani_wilson95": wilson(len(tet), n),
         "tetik_nedenleri": nedenler,
         "tetiklenen_S00_hata_orani": oran(sum(1 - r["dogru_S00"] for r in tet), len(tet)),
         "tetiklenen_S00_hata_wilson95": wilson(sum(1 - r["dogru_S00"] for r in tet), len(tet)),
         "acc_S00": ort(map(int, s00.values())), "acc_H03": ort(map(int, d03.values())),
         "acc_H03sc": ort(map(int, d03sc.values())), "acc_H01": ort(map(int, d01.values())),
         "wc_vs_S00": mc["b_wc"], "cw_vs_S00": mc["c_cw"], "net_kurtarma_vs_S00": mc["b_wc"] - mc["c_cw"],
         "mcnemar_vs_S00": mc, "token_H03_per_problem": tok03, "token_cot_per_problem": tok_cot,
         "token_orani_H03_cot": round(tok03 / tok_cot, 4) if tok_cot else None,
         "cagri_H03_per_problem": ort(r["cagri_H03"] for r in rows),
         "token_H03sc_per_problem": ort(r["token_H03sc"] for r in rows),
         "auroc_uzunluk_hata_S00": auroc([r["completion_tokens_S00"] or 0 for r in rows], [not r["dogru_S00"] for r in rows]),
         "auroc_uzunluk_hata_tur0_tum": auroc([x or 0 for r in rows for x in r["tur0_completion_tokens"]],
                                             [not d for r in rows for d in r["tur0_dogru"]]),
         "kirpildi_t1_tetiklenenlerde": sum(r["kirpildi_t1_tetikte"] or 0 for r in tet),
         "tetiklenen_vakalar": [{"id": r["id"], "neden": r["tetik_nedeni"], "c30": r["c30"], "tok": r["completion_tokens_S00"],
                                 "dogru_S00": r["dogru_S00"], "dogru_H03": r["dogru_H03"], "dogru_H03sc": r["dogru_H03sc"]} for r in tet]}
    m["delta_H03_S00"] = round(m["acc_H03"] - m["acc_S00"], 4)
    m["delta_H03_H01"] = round(m["acc_H03"] - m["acc_H01"], 4)
    m["delta_H03_H03sc"] = round(m["acc_H03"] - m["acc_H03sc"], 4)
    m["mcnemar_vs_H01"] = {x: v for x, v in mcnemar(d01, d03).items()}
    kd = [r for r in rows if r["kararli_dogru"]]
    m["kararli_dogru"] = {"n": len(kd), "bozulma_H03": [r["id"] for r in kd if not r["dogru_H03"]],
                          "bozulma_S00": [r["id"] for r in kd if not r["dogru_S00"]],
                          "H03_vs_S00_cw": [r["id"] for r in kd if r["dogru_S00"] and not r["dogru_H03"]]}
    m["temiz_val_delta_H03_S00"] = temiz_deltalar(d03, s00)
    cotd = {r["id"]: bool(r["dogru_cot"]) for r in rows if r["dogru_cot"] is not None}
    if cotd:
        m["vs_cot"] = {"acc_cot": ort(map(int, cotd.values())),
                       "delta_H03_cot": round(ort(int(d03[i]) for i in cotd) - ort(map(int, cotd.values())), 4),
                       "mcnemar": mcnemar(cotd, {i: d03[i] for i in cotd})}
    k_t = min(30, max(1, yuvarla(tok03 / TOKEN_PER_ORNEK_SC)))
    k_c = min(30, max(1, yuvarla(m["cagri_H03_per_problem"])))
    m["sc_token_eslesik"] = sc_kiyas("H03", d03, havuz, S, k_t, ids, gold)
    m["sc_cagri_eslesik"] = sc_kiyas("H03", d03, havuz, S, k_c, ids, gold)
    t5 = [r for r in rows if r["tetik_500"]]
    m["duyarlilik_esik500"] = {"n_tetik": len(t5), "acc": ort(r["dogru_H03_500"] for r in rows),
                               "token_per_problem": ort(r["token_H03_500"] for r in rows),
                               "tetiklenen_S00_hata_orani": oran(sum(1 - r["dogru_S00"] for r in t5), len(t5))}
    return m


# ───────────────────────────── ana ─────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--h01", nargs="+", required=True, help="H01 run dizinleri (seed başına bir)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out) if Path(a.out).is_absolute() else WS / a.out
    out.mkdir(parents=True, exist_ok=True)

    cot_tum = cot_kayitlari()
    kararli = set()
    if len(cot_tum) == 3:
        ortak = set.intersection(*(set(d) for d in cot_tum.values()))
        kararli = {i for i in ortak if all(cot_tum[S][i]["dogru"] for S in cot_tum)}
    havuz = sc_havuzu()

    ozet: dict = {"surum": HESAP_SURUM, "kaynak": {"h01": [], "cot": COT_RUNS, "sc_havuz": SC_RUNS,
                                                     "n_kararli_dogru": len(kararli)}, "H02": {}, "H03": {}}
    tetik_kumeleri: dict = {}
    for rd_ in a.h01:
        rd = Path(rd_) if Path(rd_).is_absolute() else WS / rd_
        K = oku_jsonl(rd / "predictions.jsonl")
        S = K[0]["seed_S"]
        assert all(k["seed_S"] == S for k in K) and all(len(k["turlar"]) >= 2 for k in K)
        cot = cot_tum.get(S, {})
        ozet["kaynak"]["h01"].append({"run": rd.name, "S": S, "n": len(K), "split": K[0].get("split")})
        r2 = h02_satirlar(K, cot, kararli)
        r3 = h03_satirlar(K, cot, kararli, havuz)
        yaz_csv(out / f"H02-secici-s{S}.csv", r2)
        yaz_csv(out / f"H03-uzunluk-s{S}.csv", r3)
        ozet["H02"][f"s{S}"] = h02_ozet(r2, S, cot, havuz)
        ozet["H03"][f"s{S}"] = h03_ozet(r3, S, havuz)
        tetik_kumeleri[S] = {r["id"] for r in r2 if r["tetik"]}

    s2 = list(ozet["H02"].values())
    s3 = list(ozet["H03"].values())
    jac = {f"s{x}-s{y}": (round(len(tetik_kumeleri[x] & tetik_kumeleri[y]) / len(tetik_kumeleri[x] | tetik_kumeleri[y]), 4)
                          if tetik_kumeleri[x] | tetik_kumeleri[y] else None)
           for x, y in itertools.combinations(sorted(tetik_kumeleri), 2)}
    d2 = [s["delta_H02_H01"] for s in s2]
    taz = [s["token_azalma"] for s in s2]
    ozet["H02"]["toplam"] = {
        "n_seed": len(s2), "delta_H02_H01_ort": ort(d2), "delta_H02_H01_min": min(d2), "token_azalma_ort": ort(taz),
        "tetik_orani_ort": ort(s["tetik_orani"] for s in s2), "jaccard_tetik": jac,
        "kart_kosullari (mekanik bayrak; karar tahlilcinin; 3 seed şartı)": {
            "OLDUR_a: ort Δ ≤ −0.0067": ort(d2) <= -0.0067, "OLDUR_b: token azalması < %50": ort(taz) < 0.5,
            "PARETO: |ort Δ| ≤ 0.0033 ∧ azalma ≥ %50 ∧ min seed Δ > −0.01":
                abs(ort(d2)) <= 0.0033 and ort(taz) >= 0.5 and min(d2) > -0.01,
            "KORUMA: +0.0033 < ort Δ ≤ +0.01": 0.0033 < ort(d2) <= 0.01,
            "INCELE: ort Δ > +0.01": ort(d2) > 0.01, "INCELE: token azalması > %90": ort(taz) > 0.9,
            "INCELE: H02 − CoT > +0.0234": (ort(s["vs_cot"]["delta_H02_cot"] for s in s2 if "vs_cot" in s) or 0) > 0.0234,
            "n_seed_yeterli (=3)": len(s2) == 3}}
    net = [s["net_kurtarma_vs_S00"] for s in s3]
    ntet = sum(s["n_tetik"] for s in s3)
    tet_hata = sum(round((s["tetiklenen_S00_hata_orani"] or 0) * s["n_tetik"]) for s in s3)
    tor = [s["token_orani_H03_cot"] for s in s3 if s["token_orani_H03_cot"] is not None]
    ozet["H03"]["toplam"] = {
        "n_seed": len(s3), "n_tetik_toplam": ntet, "net_kurtarma_toplam": sum(net), "net_kurtarma_min_seed": min(net),
        "delta_H03_S00_ort": ort(s["delta_H03_S00"] for s in s3), "tetik_orani_ort": ort(s["tetik_orani"] for s in s3),
        "tetiklenen_S00_hata_orani_toplam": oran(tet_hata, ntet), "token_orani_H03_cot_ort": ort(tor) if tor else None,
        "kart_kosullari (mekanik bayrak; karar tahlilcinin; 3 seed şartı)": {
            "SINANAMADI: tetik toplamı < 4": ntet < 4,
            "OLDUR_a: net kurtarma toplamı ≤ 0": sum(net) <= 0,
            "OLDUR_b: tetik oranı > %5 ∨ token > 1.5×CoT": (ort(s["tetik_orani"] for s in s3) > 0.05) or (bool(tor) and ort(tor) > 1.5),
            "OLDUR_c: tetiklenen S00 hata oranı < %20": (oran(tet_hata, ntet) or 0) < 0.20 if ntet else None,
            "PARETO: net toplam ≥ +2 ∧ min seed net ≥ 0 ∧ token ≤ 1.5×CoT": sum(net) >= 2 and min(net) >= 0 and bool(tor) and ort(tor) <= 1.5,
            "INCELE: ort Δ(H03−S00) > +0.01": (ort(s["delta_H03_S00"] for s in s3) or 0) > 0.01,
            "INCELE: tetiklenen hata > %90 ∧ tetik oranı > %3": ((oran(tet_hata, ntet) or 0) > 0.9) and ort(s["tetik_orani"] for s in s3) > 0.03,
            "INCELE: H03 − CoT > +0.0234": (ort(s["vs_cot"]["delta_H03_cot"] for s in s3 if "vs_cot" in s) or 0) > 0.0234,
            "n_seed_yeterli (=3)": len(s3) == 3}}
    tmp = out / "H02-H03-ozet.json.tmp"
    tmp.write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(out / "H02-H03-ozet.json")
    for S in sorted(tetik_kumeleri):
        h2, h3 = ozet["H02"][f"s{S}"], ozet["H03"][f"s{S}"]
        print(f"[hesap] s{S} n={h2['n']} | H02: acc {h2['acc_H02']} (H01 {h2['acc_H01']}, Δ {h2['delta_H02_H01']:+.4f}) "
              f"tetik {h2['n_tetik']} token {h2['token_H02_per_problem']} vs {h2['token_H01_ana_per_problem']} "
              f"(azalma {h2['token_azalma']}) SC-k_t k={h2['sc_token_eslesik'].get('k')} "
              f"| H03: acc {h3['acc_H03']} (S00 {h3['acc_S00']}, net {h3['net_kurtarma_vs_S00']:+d}) tetik {h3['n_tetik']} "
              f"token {h3['token_H03_per_problem']} (CoT {h3['token_cot_per_problem']}) AUROC {h3['auroc_uzunluk_hata_S00']}")
    print(f"[hesap] yazıldı → {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
