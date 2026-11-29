#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
izgara_analiz.py — H10 tur × rol ızgarasının (hipotezler/H10-izgara.md §3–§5) TEK analiz betiği. LLM çağrısı yok.
YALNIZ val300 (keşifsel). Test kayıtlarını OKUMAZ (yolunda '-test' / 'test1319' geçen dizin assert ile reddedilir).
İlk h10 tam koşumundan ÖNCE yazıldı; `--dogrula` ile (i) mevcut 4 hücrenin tahlil-tur1/tur2 sayılarını yeniden üretir ve
(ii) sahte hücre kayıtlarıyla birim testinden geçer. Biri tutmazsa gerçek analiz KOŞMAZ (rc=3).

Kullanılan ortak fonksiyonlar (import; DEĞİŞTİRİLMEZ): k5_analiz (Boot: B=10 000 + iki düzeyli B=2 000, rng 20261020 tek
akış, ortak indeksler — ek_analiz.py ile aynı; mcn: McNemar χ²cc + kesin binom; holm; Analiz.kiyas/sc_kan/sc_bek_problem),
ek_analiz (wilson, r4), metrikler (h1, h1b_aritmetik), hesap (SC havuzu, temiz_deltalar, sabit kümeler), izgara_kos
(ajan_gecis, critic_tur_metrikleri, critic_listesi, KAYNAK).

Hücre (rol, R) kararı = karar_cogunluk^R (rolün yörünge kaydından; R3 kaydı R2'nin, R2 kaydı R1'in bayt kopyasını içerir —
nested denetimi). Mevcut: H01 R1/R2 (h01_s*), H04 R1 (h04_s*), H06 R1 (h06_s*). Yeni: runs/*_h10-<rol>-R<R>[-onucus]_s<S>
(kuyruk izgara-val; S0 = onucus [0:40] ∪ tam --offset 40, ayrık ve tam 300).

Kullanım (WS kökünden):
  env/.venv/bin/python -I scripts/izgara_analiz.py --dogrula                 # (i) regresyon + (ii) sahte birim testi
  env/.venv/bin/python -I scripts/izgara_analiz.py [--kuyruk izgara-val ...] # GERÇEK, BİR KEZ (çıktı varsa reddeder)
Çıktı (sonuclar/): izgara-analiz.json, izgara-tablo.md/.csv, izgara-gecis.md, izgara-isi-haritasi.json, sekil-izgara.tex
(+ sekil-izgara.pdf, tectonic varsa). Kart §4: seçim yok, en iyi hücre vurgulanmaz.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import json
import math
import shutil
import statistics as st
import subprocess
import sys
from argparse import Namespace
from datetime import datetime
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import k5_analiz as K  # noqa: E402
import ek_analiz as E  # noqa: E402
import metrikler as M  # noqa: E402
import tahlil_tur1 as T1  # noqa: E402
from degerlendir import dogru_mu  # noqa: E402

_sp = importlib.util.spec_from_file_location("izgara_kos", WS / "varyantlar/h10-izgara/izgara_kos.py")
Z = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(Z)
H = K.H
DC = Z.DC

SURUM = "izgara-analiz-v1"
KART = "hipotezler/H10-izgara.md"
ROLLER = ("h01", "h04", "h06")
RS = (1, 2, 3)
SS = (0, 1, 2)
YENI = Z.HUCRELER
COT_VAL_ORT = 0.9733                         # kart §5 Panel A referansı (CoT val 3-seed ortalaması)
ALTIN_GUCLU = set(H.ALTIN_GUCLU)             # {train-5515, train-5599}
ESIK = {"artis": 0.67, "dusus": -0.67, "duz": 0.33, "p": 0.10, "seed_cogunluk": 2,
        "tur_basi_yapisal": 1.0, "tur_basi_lit": 2.0, "cot_yapisal": 2.34, "cot_lit": 8.0, "sc_lit": 3.0,
        "olcek": 1.0}
BOOT_TOL = 0.0023                            # ortak-indeks Boot ile tahlil akışları arası MC payı (k5_analiz §dogrula ±0.002)
# (i) regresyon referansları: tahlil-tur1.md §1.3/§1.6, tahlil-tur2.md §1, kart "Dürüstlük beyanı" ve §7
REF = {"acc": {("h01", 1): 0.9722, ("h01", 2): 0.9733, ("h04", 1): 0.9744, ("h06", 1): 0.9722},
       "h01_t0_t1_bolunmus": {"cw": (15, 46), "wc": (26, 44)},
       "h01_t1_t2_tum": {"cw": (7, 2629), "wc": (4, 71)},
       "h04_yanlis_alarm_t1": (21, 2620),
       "h06_t0_t1_bolunmus_cw": (16, 46)}


def r4(x):
    return E.r4(x)


def oku_jsonl(p: Path) -> list[dict]:
    return [json.loads(s) for s in p.read_text(encoding="utf-8").splitlines() if s.strip()]


def reddet_test(p) -> None:
    s = str(p)
    assert "-test" not in s and "test1319" not in s, f"izgara_analiz test kaydı OKUMAZ: {s}"


def sha256(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def normal(row: dict) -> dict:
    """Satırı analiz biçimine getirir: H04 critic → liste [None, c1, …] (yoksa yok)."""
    r = dict(row)
    if "critic" in r:
        r["critic"] = Z.critic_listesi(row)
    return r


# ───────────────────────────── yükleme ─────────────────────────────
def h10_kosumlari(kuyruklar: list[str]) -> dict:
    """(rol, R) → S → [run dizinleri] (rc=0). rc≠0 olanlar ayrıca döner."""
    out, bozuk = {}, []
    for d in sorted((WS / "runs").glob("*_h10-*_s*")):
        reddet_test(d)
        c = Z._json(d / "config.json") or {}
        if c.get("kuyruk") not in kuyruklar:
            continue
        v = str(c.get("varyant", ""))
        for rol, R in YENI:
            if v in (f"h10-{rol}-R{R}", f"h10-{rol}-R{R}-onucus"):
                dn = Z._json(d / ".done") or {}
                if dn.get("rc") != 0:
                    bozuk.append({"run": d.name, "rc": dn.get("rc")})
                else:
                    out.setdefault((rol, R), {}).setdefault(int(c["seed"]), []).append(d)
    return {"kosum": out, "bozuk": bozuk}


def birlestir(dizinler: list[Path], ids: list[str]) -> dict:
    d = {}
    for p in dizinler:
        for r in oku_jsonl(p / "predictions.jsonl"):
            assert r["split"] == "val300", f"{p.name}: split {r['split']}"
            assert r["id"] not in d, f"{p.name}: {r['id']} iki parçada (ayrık değil)"
            d[r["id"]] = normal(r)
    assert sorted(d) == ids, f"birleşik kapsama {len(d)} ≠ {len(ids)} ({[x.name for x in dizinler]})"
    return d


def yukle(kuyruklar: list[str]) -> dict:
    ids = sorted(json.loads(s)["id"] for s in (WS / "data/splits/val300.jsonl").read_text().splitlines() if s.strip())
    veri = {json.loads(s)["id"]: json.loads(s) for s in (WS / "data/splits/val300.jsonl").read_text().splitlines() if s.strip()}
    hk = h10_kosumlari(kuyruklar)
    kayit = {}                     # (rol, R) → S → id → row  (yalnız var olan hücreler)
    kaynak_dizin = {}
    for rol in ROLLER:
        for S in SS:
            rel = Z.KAYNAK[rol][("val300", S)]
            reddet_test(rel)
            d = {r["id"]: normal(r) for r in oku_jsonl(WS / rel / "predictions.jsonl")}
            assert sorted(d) == ids
            if rol == "h01":
                kayit.setdefault(("h01", 1), {})[S] = d
                kayit.setdefault(("h01", 2), {})[S] = d
            else:
                kayit.setdefault((rol, 1), {})[S] = d
            kaynak_dizin.setdefault(rol, {})[S] = rel
    meta = {}
    for (rol, R), sd in hk["kosum"].items():
        if sorted(sd) != list(SS):
            continue                                            # eksik seed → hücre "koşulmadı/eksik"
        kayit[(rol, R)] = {S: birlestir(sd[S], ids) for S in SS}
        meta[f"{rol}-R{R}"] = {S: [{"run": p.name, "predictions_sha256": sha256(p / "predictions.jsonl"),
                                     "metrics": Z._json(p / "metrics.json") or {}} for p in sd[S]] for S in SS}
    return {"ids": ids, "veri": veri, "kayit": kayit, "meta": meta, "bozuk": hk["bozuk"], "kaynak_dizin": kaynak_dizin}


def yorunge(V: dict) -> dict:
    """rol → S → id → en uzun kayıt (t ≤ Rmax). Nested denetimi: alt hücre kaydının turları (ve H04 Critic'leri)
    yörüngenin ilk turlarıyla bayt eşit."""
    Y, Rmax = {}, {}
    hata = []
    for rol in ROLLER:
        Rm = max(R for (r, R) in V["kayit"] if r == rol)
        Rmax[rol] = Rm
        Y[rol] = V["kayit"][(rol, Rm)]
        for R in range(1, Rm + 1):
            if (rol, R) not in V["kayit"]:
                continue
            for S in SS:
                for i, row in V["kayit"][(rol, R)][S].items():
                    y = Y[rol][S][i]
                    if any(Z.T.jdump(row["turlar"][u]) != Z.T.jdump(y["turlar"][u]) for u in range(min(R, Rm) + 1)
                           if u < len(row["turlar"])):
                        hata.append(f"{rol} R{R} s{S} {i}: yörünge turları bayt eşit değil")
                    if rol == "h04" and any(Z.T.jdump(row["critic"][u]) != Z.T.jdump(y["critic"][u])
                                            for u in range(1, min(R, len(row["critic"]) - 1) + 1)):
                        hata.append(f"{rol} R{R} s{S} {i}: Critic^u yörüngeyle bayt eşit değil")
    return {"Y": Y, "Rmax": Rmax, "hata": hata[:50], "n_hata": len(hata)}


# ───────────────────────────── analiz çekirdeği ─────────────────────────────
class _SS:
    SS = list(SS)


def kiyas(ad, var, ref, ids, boot, acik=""):
    return K.Analiz.kiyas(_SS(), ad, var, ref, ids, boot, acik)


def karar_dogru(Y, rol, R, gold, ids):
    return {S: {i: dogru_mu(Y[rol][S][i]["turlar"][R]["karar_cogunluk"], gold[i]) for i in ids} for S in SS}


def tok_problem(row: dict, R: int) -> int:
    t = sum((a["prompt_tokens"] or 0) + (a["completion_tokens"] or 0) for tur in row["turlar"][:R + 1] for a in tur["ajanlar"])
    t += sum((c["prompt_tokens"] or 0) + (c["completion_tokens"] or 0) for c in (row.get("critic") or [])[1:R + 1] if c)
    return t


def sinif(rol: str, hucre: dict) -> dict:
    """Kart §3 (betikle; eşikler sonradan değişmez). Δ puan cinsinden 2 ondalığa yuvarlanır (2/300 = 0.67, 1/300 = 0.33)."""
    d = {}
    for R in (2, 3):
        h = hucre.get((rol, R))
        if not h:
            continue
        dp = round(100 * h["vs_R1"]["delta_ort"], 2)
        sd = h["vs_R1"]["seed"]
        lehte = sum(sd[S]["b_wc"] > sd[S]["c_cw"] and sd[S]["p_cc"] < ESIK["p"] for S in SS)
        aleyh = sum(sd[S]["c_cw"] > sd[S]["b_wc"] and sd[S]["p_cc"] < ESIK["p"] for S in SS)
        d[R] = {"delta_puan": dp, "lehte_seed": lehte, "aleyhte_seed": aleyh,
                "artis": dp >= ESIK["artis"] and lehte >= ESIK["seed_cogunluk"],
                "dusus": dp <= ESIK["dusus"] and aleyh >= ESIK["seed_cogunluk"]}
    art = [R for R in d if d[R]["artis"]]
    dus = [R for R in d if d[R]["dusus"]]
    if art and dus:
        s = "AYIRT EDİLEMEDİ (zıt)"
    elif art:
        s = "TURLA ARTIŞ"
    elif dus:
        s = "TURLA DÜŞÜŞ"
    elif len(d) == 2 and all(abs(d[R]["delta_puan"]) <= ESIK["duz"] for R in d):
        s = "DÜZ"
    else:
        s = "AYIRT EDİLEMEDİ" + ("" if len(d) == 2 else " (eksik hücre)")
    return {"sinif": s, "R_star_artis": art, "R_star_dusus": dus, "R": d}


def analiz(V: dict, Yo: dict, h1_hesapla: bool = True) -> dict:
    ids, gold = V["ids"], {i: V["veri"][i]["gold"] for i in V["ids"]}
    sorular = {i: V["veri"][i]["question"] for i in ids}
    Y, Rmax = Yo["Y"], Yo["Rmax"]
    A = K.Analiz(Namespace(split="val300", cot=list(H.COT_RUNS.values()), sc=list(H.SC_RUNS.values()),
                           h01=[Z.KAYNAK["h01"][("val300", S)] for S in SS], t4=None, t5=None, t4_ad=None,
                           t4_kc=None, t4_kt=None))
    assert A.ids == ids
    boot = K.Boot(len(ids))
    cot = {S: A.dog(A.k_cot(S), gold, ids) for S in SS}
    sc3 = karar_dogru(Y, "h01", 0, gold, ids)
    for rol in ("h04", "h06"):                                         # tur-0 üç rolde ortak (bayt eşit)
        assert karar_dogru(Y, rol, 0, gold, ids) == sc3, f"{rol} tur-0 kararı H01 ile aynı değil"
    kararli = {i for i in ids if all(cot[S][i] for S in SS)}
    havuz_c30 = {i: H.havuz_c30(A.havuz, i, gold[i]) for i in ids}
    var = {(rol, R): karar_dogru(Y, rol, R, gold, ids) for rol in ROLLER for R in RS if R <= Rmax[rol]}
    O = {"hucre": {}, "satir_sinifi": {}, "rol_payi": {}, "etkilesim": {}, "gecis": {}, "isi_haritasi": {}}
    hucre = {}
    for rol in ROLLER:
        for R in RS:
            ad = f"{rol}-R{R}"
            if (rol, R) not in var:
                O["hucre"][ad] = {"durum": "koşulmadı (bütçe/eksik)"}
                continue
            v = var[(rol, R)]
            h = {"durum": "yeni" if (rol, R) in YENI else "mevcut", "rol": rol, "R": R}
            h["acc_seed"] = [r4(sum(v[S].values()) / len(ids)) for S in SS]
            h["acc_ort_std"] = [r4(st.mean(sum(v[S].values()) / len(ids) for S in SS)),
                                r4(K.std(sum(v[S].values()) / len(ids) for S in SS))]
            if R > 1:
                h["vs_R1"] = kiyas(f"{ad} − {rol}-R1", v, var[(rol, 1)], ids, boot, "birincil tanımlayıcı")
                h["vs_ebeveyn"] = kiyas(f"{ad} − {rol}-R{R - 1}", v, var[(rol, R - 1)], ids, boot, "tur başına")
            h["vs_cot"] = kiyas(f"{ad} − CoT", v, cot, ids, boot, "ikincil")
            h["vs_sc3"] = kiyas(f"{ad} − SC-3 (karar^0)", v, sc3, ids, boot, "ikincil")
            kc = Z.kart_cagri(rol, R)
            tok = st.mean(tok_problem(Y[rol][S][i], R) for S in SS for i in ids)
            kt_ham = H.yuvarla(tok / H.TOKEN_PER_ORNEK_SC)
            kt = min(30, max(1, kt_ham))
            h["k_c"], h["k_t"], h["k_t_ham"], h["k_t_ust_sinir"] = kc, kt, kt_ham, kt_ham > 30
            h["token_per_problem"] = round(tok, 1)
            for etk, k in (("c", kc), ("t", kt)):
                h[f"vs_sc_k{etk}_kanonik"] = kiyas(f"{ad} − SC-{k} kanonik", v, {S: A.sc_kan(S, k, gold, ids) for S in SS},
                                                   ids, boot, "maliyet-eşleşmiş" + (" (k_t>30 → SC-30: tartışma lehine yanlı üst sınır)"
                                                                                   if etk == "t" and kt_ham > 30 else ""))
                h[f"vs_sc_k{etk}_beklenen"] = kiyas(f"{ad} − beklenen SC-{k}", v, A.sc_bek_problem(k, gold, ids), ids, boot,
                                                    "maliyet-eşleşmiş beklenen")
            # sabit kümeler, temiz-val, oracle, kırpılma/None, maliyet
            h["kararli286_bozulma"] = {S: sorted(i for i in kararli if not v[S][i]) for S in SS}
            h["kararli286_bozulma_n"] = [len(h["kararli286_bozulma"][S]) for S in SS]
            h["kararli_n"] = len(kararli)
            for kad, kume in (("kurtarilabilir12", T1.KURTARILABILIR12), ("kararsiz11", T1.KARARSIZ11)):
                h[kad] = {S: {"wc_vs_cot": sum(not cot[S][i] and v[S][i] for i in kume),
                              "cw_vs_cot": sum(cot[S][i] and not v[S][i] for i in kume),
                              "wc_vs_R1": sum(not var[(rol, 1)][S][i] and v[S][i] for i in kume),
                              "dogru": sum(v[S][i] for i in kume)} for S in SS}
            h["temiz_val_vs_cot"] = {S: H.temiz_deltalar(v[S], cot[S]) for S in SS}
            h["temiz_val_vs_R1"] = {S: H.temiz_deltalar(v[S], var[(rol, 1)][S]) for S in SS}
            orc = {S: sum(any(a["dogru"] for tur in Y[rol][S][i]["turlar"][:R + 1] for a in tur["ajanlar"]) for i in ids) / len(ids)
                   for S in SS}
            h["oracle_gap"] = [r4(orc[S] - sum(v[S].values()) / len(ids)) for S in SS]
            h["none_son_karar"] = [sum(Y[rol][S][i]["turlar"][R]["karar_cogunluk"] is None for i in ids) for S in SS]
            yeni_aj = [a for S in SS for i in ids for a in Y[rol][S][i]["turlar"][R]["ajanlar"]]
            ct = sorted(a["completion_tokens"] or 0 for a in yeni_aj)
            h["tur_R_cikti_token_medyan_p90"] = [st.median(ct), ct[max(0, int(0.9 * len(ct)) - 1)]]
            h["tur_R_kirpilma_n"] = sum(a["finish_reason"] == "length" for a in yeni_aj)
            h["c30_sifir_dogru"] = {S: sorted(i for i in ids if havuz_c30[i] == 0 and v[S][i]) for S in SS}
            if R > 1:
                wc = [i for S in SS for i in h["vs_R1"]["seed"][S]["w_c_ids"]]
                h["wc_vs_R1_guclu_altin_orani"] = r4(sum(i in ALTIN_GUCLU for i in wc) / len(wc)) if wc else None
                h["tur_basi_artis_puan"] = round(100 * (h["vs_R1"]["delta_ort"] - (hucre[(rol, R - 1)]["vs_R1"]["delta_ort"]
                                                                                if R > 2 else 0.0)), 2)
            if rol == "h04":
                h["M3_maskelenen_altin"] = sum(any(Z.MK.esit(x, float(gold[i])) for x in (Y[rol][S][i]["critic"][t] or {}).get(
                    "maskelenen_sayilar", [])) for S in SS for i in ids for t in range(1, R + 1))
            if h1_hesapla and (rol, R) in YENI:
                h1 = [0, 0]; h1b = [0, 0]  # noqa: E702
                for S in SS:
                    for i in ids:
                        row = Y[rol][S][i]
                        for a in row["turlar"][R]["ajanlar"]:
                            j = int(a["j"])
                            bag = "\n".join([row["turlar"][u]["ajanlar"][j]["content"] or "" for u in range(R)] + [a.get("du_mesaji") or ""])
                            h1[0] += int(bool(M.h1(sorular[i], a["content"] or "", baglam=bag))); h1[1] += 1  # noqa: E702
                            _, hat = M.h1b_aritmetik(a["content"] or "")
                            h1b[0] += int(any(not x["yuvarlama"] for x in hat)); h1b[1] += 1  # noqa: E702
                h["H1_tur_R"] = {"h1": h1, "h1_oran": r4(h1[0] / h1[1]), "h1b": h1b, "h1b_oran": r4(h1b[0] / h1b[1])}
            hucre[(rol, R)] = h
            O["hucre"][ad] = h
    # satır sınıfları + Holm duyarlılığı (aile: 6 birincil Δ vs R1, seed içinde)
    for rol in ROLLER:
        O["satir_sinifi"][rol] = sinif(rol, hucre)
    aile = [(rol, R) for rol in ROLLER for R in (2, 3) if (rol, R) in hucre]
    O["holm_duyarlilik"] = {}
    for S in SS:
        adj = K.holm([hucre[x]["vs_R1"]["seed"][S]["p_cc"] for x in aile])
        for x, p in zip(aile, adj):
            O["holm_duyarlilik"].setdefault(f"{x[0]}-R{x[1]}", {})[S] = p
    O["coklu_karsilastirma_notu"] = ("düzeltmesiz (on-kayit-metrikler §4.5); tek karşılaştırmada ≥2/3 seed kuralıyla yanlış sınıf "
                                     "≈ 3·0.05² ≈ %0.75; 12 karşılaştırmada ≈ %9; Holm yalnız bilgi, sınıfı değiştirmez")
    # kart §0 'Kaynak' çıktı alanları
    O["delta_vs_R1"] = {rol: {R: hucre[(rol, R)]["vs_R1"]["delta_ort"] for R in (2, 3) if (rol, R) in hucre} for rol in ROLLER}
    O["mcnemar_b_c_vs_R1"] = {rol: {R: {S: [hucre[(rol, R)]["vs_R1"]["seed"][S]["b_wc"], hucre[(rol, R)]["vs_R1"]["seed"][S]["c_cw"]]
                                        for S in SS} for R in (2, 3) if (rol, R) in hucre} for rol in ROLLER}
    O["p_chi2cc"] = {rol: {R: {S: hucre[(rol, R)]["vs_R1"]["seed"][S]["p_cc"] for S in SS} for R in (2, 3) if (rol, R) in hucre}
                     for rol in ROLLER}
    # sütun içi rol payı ve etkileşim (keşifsel, düzeltmesiz)
    for R in RS:
        for rol in ("h04", "h06"):
            if (rol, R) in var and ("h01", R) in var:
                O["rol_payi"][f"{rol}-R{R} − h01-R{R}"] = kiyas(f"{rol} − h01 @R{R}", var[(rol, R)], var[("h01", R)], ids, boot,
                                                                 "sütun içi rol payı")
    for R in (2, 3):
        for rol in ("h04", "h06"):
            if all(x in var for x in ((rol, R), (rol, 1), ("h01", R), ("h01", 1))):
                D = np.array([[(int(var[(rol, R)][S][i]) - int(var[(rol, 1)][S][i]))
                               - (int(var[("h01", R)][S][i]) - int(var[("h01", 1)][S][i])) for i in ids] for S in SS], float)
                O["etkilesim"][f"Δ({rol},R{R}) − Δ(h01,R{R})"] = boot.ci(D)
    # dilim ayrıştırması: Δ(R − R1), t1 sonu oybirliği / bölünmüş
    O["dilim_t1"] = {}
    for (rol, R), h in hucre.items():
        if R == 1:
            continue
        dd = {}
        for g in ("oybirligi", "bolunmus"):
            dd[g] = {S: (lambda kume: {"n": len(kume), "b_wc": sum(not var[(rol, 1)][S][i] and var[(rol, R)][S][i] for i in kume),
                                       "c_cw": sum(var[(rol, 1)][S][i] and not var[(rol, R)][S][i] for i in kume)})(
                [i for i in ids if bool(Y[rol][S][i]["turlar"][1]["oybirligi"]) == (g == "oybirligi")]) for S in SS}
        O["dilim_t1"][f"{rol}-R{R}"] = dd
    # tur başına geçişler (karar ve ajan; dilim = tur t−1 birincil, tur-0 ikincil), uyum, oybirliği, rol sayaçları
    for rol in ROLLER:
        satirlar = {S: [Y[rol][S][i] for i in ids] for S in SS}
        g_rol = {}
        for t in range(1, Rmax[rol] + 1):
            gt = {"karar": {}, "ajan_dilim_t_eksi_1": {}, "ajan_dilim_t0": {}, "uyum": {}, "oybirligi_orani": {}}
            for S in SS:
                a_, b_ = karar_dogru(Y, rol, t - 1, gold, ids)[S], karar_dogru(Y, rol, t, gold, ids)[S]
                gt["karar"][S] = {"cw": sorted(i for i in ids if a_[i] and not b_[i]), "wc": sorted(i for i in ids if not a_[i] and b_[i])}
                for ad, dt in (("ajan_dilim_t_eksi_1", t - 1), ("ajan_dilim_t0", 0)):
                    gt[ad][S] = {d: {"cw": [cw, cp], "wc": [wc, wp]} for d, (cw, cp, wc, wp) in Z.ajan_gecis(satirlar[S], t, dt).items()}
                mm = DC.ozet_metrikler(satirlar[S], t)
                gt["uyum"][S] = {"uyum": [mm[f"uyum_orani_t{t}"], mm[f"uyum_payda_t{t}"]],
                                 "azinlik_uyum": [mm[f"azinlik_uyum_orani_t{t}"], mm[f"azinlik_uyum_payda_t{t}"]]}
                gt["oybirligi_orani"][S] = mm[f"oybirligi_orani_t{t}"]
                if rol == "h04":
                    cm = Z.critic_tur_metrikleri(satirlar[S], sorular, t)
                    gt.setdefault("critic", {})[S] = cm
                for ad, kosul in (("dogru", True), ("yanlis", False)):
                    pay = payda = 0
                    for s in satirlar[S]:
                        for x, y in zip(s["turlar"][t - 1]["ajanlar"], s["turlar"][t]["ajanlar"]):
                            if bool(x["dogru"]) == kosul:
                                payda += 1; pay += int(DC._r6(y["pred"]) == DC._r6(x["pred"]))  # noqa: E702
                    gt.setdefault("cevap_koruma", {}).setdefault(S, {})[ad] = [pay, payda]
            top = {}
            for ad in ("ajan_dilim_t_eksi_1", "ajan_dilim_t0"):
                top[ad] = {d: {x: [sum(gt[ad][S][d][x][0] for S in SS), sum(gt[ad][S][d][x][1] for S in SS)] for x in ("cw", "wc")}
                           for d in ("tum", "oybirligi", "bolunmus")}
                for d in top[ad].values():
                    for x in ("cw", "wc"):
                        d[x].append(E.wilson(*d[x]) if d[x][1] else None)
            top["karar"] = {x: sum(len(gt["karar"][S][x]) for S in SS) for x in ("cw", "wc")}
            gt["toplam"] = top
            g_rol[t] = gt
        O["gecis"][rol] = g_rol
    # ısı haritası verisi (kart §5; ölçek sabit [−1, +1] puan; en iyi hücre vurgulanmaz)
    for rol in ROLLER:
        for R in RS:
            h = hucre.get((rol, R))
            ad = f"{rol}-R{R}"
            if not h:
                O["isi_haritasi"][ad] = {"durum": "koşulmadı (bütçe)", "renk": "gri"}
                continue
            a_ = round(100 * (h["acc_ort_std"][0] - COT_VAL_ORT), 2)
            b_ = round(100 * h["vs_sc_kt_kanonik"]["delta_ort"], 2)
            O["isi_haritasi"][ad] = {
                "panelA_puan_vs_cot": a_, "panelA_kirpildi": abs(a_) > ESIK["olcek"],
                "panelB_puan_vs_sc_kt": b_, "panelB_kirpildi": abs(b_) > ESIK["olcek"], "panelB_k_t_ge30": h["k_t_ham"] >= 30,
                "metin_acc": f"{h['acc_ort_std'][0]:.4f} ± {h['acc_ort_std'][1]:.4f}",
                "metin_delta_R1": (None if R == 1 else f"{100 * h['vs_R1']['delta_ort']:+.2f} [{100 * h['vs_R1']['bootstrap']['ci95_problem'][0]:+.2f}, "
                                   f"{100 * h['vs_R1']['bootstrap']['ci95_problem'][1]:+.2f}]")}
    O["panelC"] = {rol: {"R": [0] + [R for R in RS if (rol, R) in var],
                         "seed": {S: [r4(sum(sc3[S].values()) / len(ids))] + [r4(sum(var[(rol, R)][S].values()) / len(ids))
                                                                              for R in RS if (rol, R) in var] for S in SS}}
                   for rol in ROLLER}
    O["panelC_ref"] = {"CoT": r4(st.mean(sum(cot[S].values()) / len(ids) for S in SS)), "SC-3": r4(st.mean(sum(sc3[S].values()) / len(ids) for S in SS))}
    O["olcek"] = {"panelA_B_puan": [-ESIK["olcek"], ESIK["olcek"]], "merkez": 0.0, "referans_cot": COT_VAL_ORT}
    # görülmemiş-iyi bayrakları (kart 'Literatürde görülmemiş kadar iyi'; aşılırsa hücre 'teşhisli', İNCELE)
    bay = []
    for (rol, R), h in hucre.items():
        ad = f"{rol}-R{R}"
        dcot = 100 * h["vs_cot"]["delta_ort"]
        if dcot > ESIK["cot_yapisal"]:
            bay.append(f"{ad}: hücre − CoT {dcot:+.2f} > +2.34 (oracle@30)")
        if dcot > ESIK["cot_lit"]:
            bay.append(f"{ad}: hücre − CoT > +8.0 (literatür)")
        for k in ("vs_sc_kc_kanonik", "vs_sc_kt_kanonik"):
            if 100 * h[k]["delta_ort"] > ESIK["sc_lit"]:
                bay.append(f"{ad}: {k} > +3.0 (literatür)")
        if R > 1:
            if h["tur_basi_artis_puan"] > ESIK["tur_basi_yapisal"]:
                bay.append(f"{ad}: Δ(R) − Δ(R−1) {h['tur_basi_artis_puan']:+.2f} > +1.0 (yapısal)")
            if h["tur_basi_artis_puan"] > ESIK["tur_basi_lit"]:
                bay.append(f"{ad}: tur başına > +2.0 (literatür)")
            if h["wc_vs_R1_guclu_altin_orani"] is not None and h["wc_vs_R1_guclu_altin_orani"] >= 0.5:
                bay.append(f"{ad}: W→C (vs R1) ≥ %50 güçlü altın-şüpheli")
        if any(h["c30_sifir_dogru"][S] for S in SS) and (rol, R) in YENI:
            bay.append(f"{ad}: c30 = 0 problemde doğru karar {h['c30_sifir_dogru']}")
        if rol == "h04" and (rol, R) in YENI and h.get("M3_maskelenen_altin", 0) >= 1:
            bay.append(f"{ad}: maskelenen sayı altına eşit (M3 ≥ 1)")
    O["gorulmemis_iyi_bayraklari"] = bay
    return O


# ───────────────────────────── (i) regresyon ─────────────────────────────
def regresyon(O: dict) -> list[dict]:
    out = []

    def ek(ad, bul, ref, tol=0.0):
        ok = (bul == ref) if tol == 0 else all(abs(x - y) <= tol for x, y in zip(bul, ref))
        out.append({"ad": ad, "bulunan": bul, "referans": ref, "tolerans": tol, "ok": bool(ok)})
    for (rol, R), v in REF["acc"].items():
        ek(f"acc {rol}-R{R}", O["hucre"][f"{rol}-R{R}"]["acc_ort_std"][0], v)
    g = O["gecis"]
    ek("H01 t0→t1 bölünmüş C→W", tuple(g["h01"][1]["toplam"]["ajan_dilim_t_eksi_1"]["bolunmus"]["cw"][:2]), REF["h01_t0_t1_bolunmus"]["cw"])
    ek("H01 t0→t1 bölünmüş W→C", tuple(g["h01"][1]["toplam"]["ajan_dilim_t_eksi_1"]["bolunmus"]["wc"][:2]), REF["h01_t0_t1_bolunmus"]["wc"])
    ek("H01 t1→t2 C→W (tüm)", tuple(g["h01"][2]["toplam"]["ajan_dilim_t_eksi_1"]["tum"]["cw"][:2]), REF["h01_t1_t2_tum"]["cw"])
    ek("H01 t1→t2 W→C (tüm)", tuple(g["h01"][2]["toplam"]["ajan_dilim_t_eksi_1"]["tum"]["wc"][:2]), REF["h01_t1_t2_tum"]["wc"])
    ya = [sum(g["h04"][1]["critic"][S]["critic_yanlis_alarm_t1_pay"] for S in SS),
          sum(g["h04"][1]["critic"][S]["critic_yanlis_alarm_t1_payda"] for S in SS)]
    ek("H04 Critic yanlış alarm t1", tuple(ya), REF["h04_yanlis_alarm_t1"])
    ek("H06 t0→t1 bölünmüş C→W", tuple(g["h06"][1]["toplam"]["ajan_dilim_t_eksi_1"]["bolunmus"]["cw"][:2]), REF["h06_t0_t1_bolunmus_cw"])
    t1 = json.loads((WS / "sonuclar/tahlil-tur1-sayilar.json").read_text(encoding="utf-8"))
    t2 = json.loads((WS / "sonuclar/tahlil-tur2-sayilar.json").read_text(encoding="utf-8"))
    h = O["hucre"]["h01-R2"]["vs_R1"]
    ek("H01 R2 vs R1 b/c seed", [[h["seed"][S]["b_wc"], h["seed"][S]["c_cw"]] for S in SS],
       [[t1["seed"][str(S)]["karar_t1_t2"]["b_wc"], t1["seed"][str(S)]["karar_t1_t2"]["c_cw"]] for S in SS])
    ek("H01 R2 vs R1 Δ", h["delta_ort"], t1["bootstrap"]["t2_vs_t1"]["nokta"])
    ek("H01 R2 vs R1 GA (problem)", h["bootstrap"]["ci95_problem"], t1["bootstrap"]["t2_vs_t1"]["ci95_problem"], BOOT_TOL)
    for rol, R_ in (("h04", "H04"), ("h06", "H06")):
        rp = O["rol_payi"][f"{rol}-R1 − h01-R1"]
        ek(f"{R_} R1 − H01 R1 b/c toplam", [rp["b_toplam"], rp["c_toplam"]], t2["kart"][R_]["ozet"]["bc_vs_h01_toplam"])
        ek(f"{R_} R1 − H01 R1 Δ", rp["delta_ort"], t2["kart"][R_]["bootstrap"]["vs_h01"]["nokta"])
        ek(f"{R_} R1 − H01 R1 GA (problem)", rp["bootstrap"]["ci95_problem"], t2["kart"][R_]["bootstrap"]["vs_h01"]["ci95_problem"], BOOT_TOL)
    ek("H01 R2 k_t (tahlil-tur1 §1.5)", O["hucre"]["h01-R2"]["k_t"], 27)
    return out


# ───────────────────────────── (ii) sahte hücre birim testi ─────────────────────────────
def sahte_tur(onceki: dict, t: int, gold, hedef: bool | None, S: int) -> dict:
    """Bir önceki turun kopyası; hedef True/False → üç ajanın pred'i gold / gold+1 (karar o yöne çevrilir)."""
    tur = copy.deepcopy(onceki)
    aj = []
    for j, a in enumerate(tur["ajanlar"]):
        a = dict(a, t=t, seed=100000 + 1000 * S + 100 * t + j, content=f"sahte t{t} j{j} {a['content'][:40]}",
                 du_mesaji="sahte", prompt_tokens=10, completion_tokens=5, finish_reason="stop")
        if hedef is not None:
            a["pred"] = float(gold) if hedef else float(gold) + 1.0
            a["dogru"] = bool(hedef)
        aj.append(a)
    return DC._tur_kaydi(t, aj, gold)


def sahte_veri(V: dict) -> dict:
    """Gerçek mevcut kayıtlar + bilinen etkili sahte yeni hücreler (yeni tur = tur-1'in kopyası + çevrilen problemler):
    h01 R3: seed başına 5 C→W (vs R1) → DÜŞÜŞ; h04 R2/R3: çevirme yok → DÜZ; h06 R2/R3: seed başına 5 W→C → ARTIŞ."""
    W = {**V, "kayit": dict(V["kayit"])}
    ids, gold = V["ids"], {i: V["veri"][i]["gold"] for i in V["ids"]}
    beklenen = {}
    for rol, R in YENI:
        kay = {}
        for S in SS:
            kaynak = W["kayit"][(rol, R - 1)][S]
            d = {}
            if rol == "h01":
                cevir = set([i for i in ids if kaynak[i]["turlar"][1]["dogru_karar"]][:5])
            elif rol == "h06":
                cevir = set([i for i in ids if not kaynak[i]["turlar"][1]["dogru_karar"]][:5])
            else:
                cevir = set()
            for i in ids:
                r = copy.deepcopy(kaynak[i])
                r["turlar"] = r["turlar"][:R]
                hedef = (not r["turlar"][1]["dogru_karar"]) if i in cevir else None
                r["turlar"].append(sahte_tur(r["turlar"][1], R, gold[i], hedef, S))   # etki R1'e göre bilinir
                for t in range(R + 1):
                    r[f"karar_cogunluk_t{t}"], r[f"dogru_t{t}"] = r["turlar"][t]["karar_cogunluk"], r["turlar"][t]["dogru_karar"]
                r["karar"], r["dogru"], r["R"] = r[f"karar_cogunluk_t{R}"], r[f"dogru_t{R}"], R
                if rol == "h04":
                    c = copy.deepcopy(r["critic"][R - 1])
                    c["seed"] = 100000 + 1000 * S + 100 * R + 10
                    r["critic"] = r["critic"][:R] + [c]
                d[i] = r
            kay[S] = d
        W["kayit"][(rol, R)] = kay
    beklenen = {"h01": "TURLA DÜŞÜŞ", "h04": "DÜZ", "h06": "TURLA ARTIŞ"}
    return W, beklenen


def birim_testi(V: dict) -> list[dict]:
    W, bek = sahte_veri(V)
    Yo = yorunge(W)
    out = [{"ad": "sahte: yörünge nested", "ok": Yo["n_hata"] == 0, "bulunan": Yo["hata"][:3]}]
    O = analiz(W, Yo, h1_hesapla=False)
    for rol, s in bek.items():
        out.append({"ad": f"sahte sınıf {rol}", "ok": O["satir_sinifi"][rol]["sinif"] == s, "bulunan": O["satir_sinifi"][rol]["sinif"],
                    "referans": s})
    bc = O["mcnemar_b_c_vs_R1"]
    out.append({"ad": "sahte h01-R3 b/c = [0,5]×3", "ok": all(bc["h01"][3][S] == [0, 5] for S in SS), "bulunan": bc["h01"][3]})
    out.append({"ad": "sahte h06-R2/R3 b/c = [5,0]×3", "ok": all(bc["h06"][R][S] == [5, 0] for R in (2, 3) for S in SS),
                "bulunan": bc["h06"]})
    out.append({"ad": "sahte h04 Δ = 0", "ok": O["delta_vs_R1"]["h04"] == {2: 0.0, 3: 0.0}, "bulunan": O["delta_vs_R1"]["h04"]})
    d = O["delta_vs_R1"]["h01"][3]
    out.append({"ad": "sahte h01-R3 Δ = −5/300", "ok": abs(d - (-5 / 300)) < 1e-4, "bulunan": d})
    g = O["gecis"]["h06"][2]["toplam"]["karar"]
    out.append({"ad": "sahte h06 t1→t2 karar W→C = 15", "ok": g["wc"] == 15 and g["cw"] == 0, "bulunan": g})
    out.append({"ad": "sahte etkileşim anahtarları", "ok": "Δ(h04,R3) − Δ(h01,R3)" in O["etkilesim"], "bulunan": list(O["etkilesim"])})
    out.append({"ad": "sahte ısı haritası 9 hücre", "ok": len(O["isi_haritasi"]) == 9, "bulunan": len(O["isi_haritasi"])})
    O["zaman"] = "sahte"
    md, rows = tablo_md(O)
    out.append({"ad": "sahte yazıcılar (tablo/geçiş/şekil/JSON)", "ok": len(rows) == 9 and "TURLA DÜŞÜŞ" in md
                and "h04" in gecis_md(O) and "tikzpicture" in sekil_tex(O) and bool(json.dumps(jd(O), ensure_ascii=False)),
                "bulunan": len(rows)})
    # eksik hücre (kısmi ızgara) gri gösterilir, sessizce atlanmaz
    W2 = {**W, "kayit": {k: v for k, v in W["kayit"].items() if k != ("h06", 3)}}
    O2 = analiz(W2, yorunge(W2), h1_hesapla=False)
    out.append({"ad": "kısmi ızgara: h06-R3 gri", "ok": O2["isi_haritasi"]["h06-R3"].get("renk") == "gri"
                and O2["satir_sinifi"]["h06"]["sinif"] == "TURLA ARTIŞ", "bulunan": O2["isi_haritasi"]["h06-R3"]})
    # test yolu reddi
    try:
        reddet_test("runs/x_h04-test_s0")
        out.append({"ad": "test yolu reddi", "ok": False})
    except AssertionError:
        out.append({"ad": "test yolu reddi", "ok": True})
    return out


# ───────────────────────────── mekanik kapı (gerçek analizden önce) ─────────────────────────────
KAPI = {"n_hata": (0, 0), "n_kayit_denetim_hata": (0, 0), "none_orani": (0, 0.02), "kirpildi_orani_yeni": (0, 0.01),
        "critic_kirpildi_orani_yeni": (0, 0.01), "critic_verdict_none_orani_yeni": (0, 0.05), "kopya_bayt_esit_degil_n": (0, 0),
        "tek_degisken_orani": (1.0, 1.0), "rol_blogu_hatali_n": (0, 0), "maske_kacak_n": (0, 0), "seed_hata_n": (0, 0),
        "girdi_token_32k_asan_n": (0, 0), "kart_cagri_sapma": (0, 0)}


def mekanik_kapi(V: dict) -> list[str]:
    h = [f"rc≠0 koşum: {b}" for b in V["bozuk"]]
    for ad, sd in V["meta"].items():
        for S, parcalar in sd.items():
            for p in parcalar:
                m = p["metrics"]
                if any(k.startswith("test_") for k in m):
                    h.append(f"{p['run']}: test_ anahtarı")
                for k, (a, b) in KAPI.items():
                    if k in m and not (a <= float(m[k]) <= b):
                        h.append(f"{p['run']}: {k}={m[k]} ∉ [{a},{b}]")
    return h


def jd(x):
    """JSON'a uygun (tuple anahtar → 'rol-R', numpy → python)."""
    if isinstance(x, dict):
        return {str(k) if not isinstance(k, tuple) else "-".join(map(str, k)): jd(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jd(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    return x


# ───────────────────────────── yazıcılar ─────────────────────────────
def pf(x, nd=2):
    return "—" if x is None else f"{100 * x:+.{nd}f}"


def tablo_md(O: dict) -> tuple[str, list[dict]]:
    L = ["# H10 ızgara — hücre tablosu (val300, keşifsel; seçim YOK, kart §4)", "",
         f"*{O['zaman']}* · `{SURUM}` · Δ'lar puan; GA = problem-bootstrap %95 (B=10 000, rng 20261020, ortak indeks).", "",
         "| hücre | durum | acc s0/s1/s2 | ort ± std | Δ vs R1 [GA] | b/c vs R1 (s0,s1,s2) | p_χ²cc | Δ vs CoT | Δ vs SC-3 | k_c / k_t | Δ vs SC-k_c | Δ vs SC-k_t | bozulma 286 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for rol in ROLLER:
        for R in RS:
            ad = f"{rol}-R{R}"
            h = O["hucre"][ad]
            if "acc_seed" not in h:
                L.append(f"| {ad} | {h['durum']} | — | — | — | — | — | — | — | — | — | — | — |")
                rows.append({"hucre": ad, "durum": h["durum"]})
                continue
            v1 = h.get("vs_R1")
            bc = "—" if not v1 else ", ".join(f"{v1['seed'][S]['b_wc']}/{v1['seed'][S]['c_cw']}" for S in SS)
            pp = "—" if not v1 else ", ".join(f"{v1['seed'][S]['p_cc']:.3g}" for S in SS)
            dR = "—" if not v1 else f"{pf(v1['delta_ort'])} [{pf(v1['bootstrap']['ci95_problem'][0])}, {pf(v1['bootstrap']['ci95_problem'][1])}]"
            kt = f"{h['k_c']} / {h['k_t']}" + (" (≥30: üst sınır)" if h["k_t_ust_sinir"] else "")
            L.append(f"| {ad} | {h['durum']} | {' / '.join(f'{x:.4f}' for x in h['acc_seed'])} | {h['acc_ort_std'][0]:.4f} ± {h['acc_ort_std'][1]:.4f} "
                     f"| {dR} | {bc} | {pp} | {pf(h['vs_cot']['delta_ort'])} | {pf(h['vs_sc3']['delta_ort'])} | {kt} "
                     f"| {pf(h['vs_sc_kc_kanonik']['delta_ort'])} (bek. {pf(h['vs_sc_kc_beklenen']['delta_ort'])}) "
                     f"| {pf(h['vs_sc_kt_kanonik']['delta_ort'])} (bek. {pf(h['vs_sc_kt_beklenen']['delta_ort'])}) "
                     f"| {'/'.join(map(str, h['kararli286_bozulma_n']))} |")
            rows.append({"hucre": ad, "durum": h["durum"], "acc_s0": h["acc_seed"][0], "acc_s1": h["acc_seed"][1], "acc_s2": h["acc_seed"][2],
                         "acc_ort": h["acc_ort_std"][0], "acc_std": h["acc_ort_std"][1],
                         "delta_vs_R1": v1["delta_ort"] if v1 else None,
                         "ga_vs_R1": v1["bootstrap"]["ci95_problem"] if v1 else None,
                         "bc_vs_R1": [[v1["seed"][S]["b_wc"], v1["seed"][S]["c_cw"]] for S in SS] if v1 else None,
                         "p_cc_vs_R1": [v1["seed"][S]["p_cc"] for S in SS] if v1 else None,
                         "p_binom_vs_R1": [v1["seed"][S]["p_binom"] for S in SS] if v1 else None,
                         "delta_vs_cot": h["vs_cot"]["delta_ort"], "delta_vs_sc3": h["vs_sc3"]["delta_ort"],
                         "k_c": h["k_c"], "k_t": h["k_t"], "k_t_ham": h["k_t_ham"],
                         "delta_vs_sc_kc_kanonik": h["vs_sc_kc_kanonik"]["delta_ort"], "delta_vs_sc_kt_kanonik": h["vs_sc_kt_kanonik"]["delta_ort"],
                         "delta_vs_sc_kc_beklenen": h["vs_sc_kc_beklenen"]["delta_ort"], "delta_vs_sc_kt_beklenen": h["vs_sc_kt_beklenen"]["delta_ort"],
                         "token_per_problem": h["token_per_problem"], "oracle_gap": h["oracle_gap"],
                         "kararli286_bozulma_n": h["kararli286_bozulma_n"], "none_son_karar": h["none_son_karar"]})
    L += ["", "## Satır sınıfları (kart §3; betikle)", "", "| rol | sınıf | R=2 Δ (puan) · lehte/aleyhte seed | R=3 Δ (puan) · lehte/aleyhte seed |", "|---|---|---|---|"]
    for rol in ROLLER:
        s = O["satir_sinifi"][rol]
        c = [f"{s['R'][R]['delta_puan']:+.2f} · {s['R'][R]['lehte_seed']}/{s['R'][R]['aleyhte_seed']}" if R in s["R"] else "—" for R in (2, 3)]
        L.append(f"| {rol} | **{s['sinif']}** | {c[0]} | {c[1]} |")
    L += ["", f"*Çoklu karşılaştırma:* {O['coklu_karsilastirma_notu']}.", "", "**Holm duyarlılığı (seed içinde, aile = 6 birincil; yalnız bilgi):**", ""]
    for k, v in O["holm_duyarlilik"].items():
        L.append(f"- {k}: " + ", ".join(f"s{S} {v[S]:.3g}" for S in SS))
    L += ["", "## Sütun içi rol payı ve etkileşim (keşifsel, düzeltmesiz)", ""]
    for k, v in O["rol_payi"].items():
        L.append(f"- {k}: Δ {pf(v['delta_ort'])} [{pf(v['bootstrap']['ci95_problem'][0])}, {pf(v['bootstrap']['ci95_problem'][1])}], b/c {v['b_toplam']}/{v['c_toplam']}")
    for k, v in O["etkilesim"].items():
        L.append(f"- {k}: {pf(v['nokta'])} [{pf(v['ci95_problem'][0])}, {pf(v['ci95_problem'][1])}]")
    L += ["", "## Görülmemiş-iyi bayrakları", ""] + ([f"- {b}" for b in O["gorulmemis_iyi_bayraklari"]] or ["- yok"])
    return "\n".join(L) + "\n", rows


def gecis_md(O: dict) -> str:
    L = ["# H10 ızgara — tur başına geçişler (kart §5; dilim = tur t−1 birincil, tur-0 ikincil; 3 seed toplamı)", ""]
    for rol in ROLLER:
        L += [f"## {rol}", "", "| t | karar C→W / W→C | ajan C→W tüm | ajan W→C tüm | C→W oybirliği | C→W bölünmüş | W→C bölünmüş | (tur-0 dilim) C→W böl. / W→C böl. | uyum s0/s1/s2 | azınlık uyumu s0/s1/s2 | oybirliği s0/s1/s2 |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for t, g in O["gecis"][rol].items():
            a, b = g["toplam"]["ajan_dilim_t_eksi_1"], g["toplam"]["ajan_dilim_t0"]

            def f(x):
                return f"{x[0]}/{x[1]}"
            L.append(f"| {t - 1}→{t} | {g['toplam']['karar']['cw']} / {g['toplam']['karar']['wc']} | {f(a['tum']['cw'])} | {f(a['tum']['wc'])} "
                     f"| {f(a['oybirligi']['cw'])} | {f(a['bolunmus']['cw'])} | {f(a['bolunmus']['wc'])} | {f(b['bolunmus']['cw'])} / {f(b['bolunmus']['wc'])} "
                     f"| {' / '.join(str(g['uyum'][S]['uyum'][0]) for S in SS)} | {' / '.join(str(g['uyum'][S]['azinlik_uyum'][0]) for S in SS)} "
                     f"| {' / '.join(str(g['oybirligi_orani'][S]) for S in SS)} |")
        if rol == "h04":
            L += ["", "| t | yanlış alarm (pay/payda, 3 seed) | duyarlılık | INCORRECT sonrası değiştirme | yanlış-alarm kaynaklı C→W | M3 |", "|---|---|---|---|---|---|"]
            for t, g in O["gecis"][rol].items():
                c = g["critic"]
                s_ = lambda k: sum(c[S].get(k) or 0 for S in SS)  # noqa: E731
                L.append(f"| {t} | {s_(f'critic_yanlis_alarm_t{t}_pay')}/{s_(f'critic_yanlis_alarm_t{t}_payda')} "
                         f"| {s_(f'critic_duyarlilik_t{t}_pay')}/{s_(f'critic_duyarlilik_t{t}_payda')} "
                         f"| {' / '.join(str(c[S].get(f'critic_uyum_incorrect_t{t}')) for S in SS)} | {s_(f'cw_yanlis_alarm_n_t{t}')} | {s_(f'M3_t{t}')} |")
        L.append("")
        L += ["| t | cevap koruma doğru (pay/payda) | cevap koruma yanlış |", "|---|---|---|"]
        for t, g in O["gecis"][rol].items():
            ck = g["cevap_koruma"]
            L.append(f"| {t} | {sum(ck[S]['dogru'][0] for S in SS)}/{sum(ck[S]['dogru'][1] for S in SS)} "
                     f"| {sum(ck[S]['yanlis'][0] for S in SS)}/{sum(ck[S]['yanlis'][1] for S in SS)} |")
        L.append("")
    return "\n".join(L) + "\n"


def renk(x: float) -> str:
    """Sıfır merkezli ayrışan ölçek [−1, +1] puan (kırpılır): mavi (−) → beyaz → kırmızı (+); TikZ xcolor karışımı."""
    y = max(-1.0, min(1.0, x))
    p = int(round(100 * abs(y)))
    return f"red!{p}!white" if y >= 0 else f"blue!{p}!white"


def sekil_tex(O: dict) -> str:
    L = [r"\documentclass[tikz,border=4pt]{standalone}", r"\usepackage{tikz}", r"\begin{document}", r"\begin{tikzpicture}[x=2.6cm,y=1.1cm,font=\scriptsize]"]
    for pi, (panel, anahtar) in enumerate((("A: acc − CoT (0.9733), puan", "panelA_puan_vs_cot"), ("B: acc − SC-$k_t$ kanonik, puan", "panelB_puan_vs_sc_kt"))):
        x0 = pi * 3.6
        L.append(rf"\node[anchor=west] at ({x0},0.8) {{\textbf{{Panel {panel}}}}};")
        for ri, rol in enumerate(ROLLER):
            L.append(rf"\node[anchor=east] at ({x0 - 0.05},{-ri - 0.5}) {{{rol.upper()}}};")
            for ci, R in enumerate(RS):
                d = O["isi_haritasi"][f"{rol}-R{R}"]
                if "renk" in d:
                    L.append(rf"\filldraw[fill=gray!40,draw=white] ({x0 + ci},{-ri}) rectangle ({x0 + ci + 1},{-ri - 1});")
                    L.append(rf"\node at ({x0 + ci + 0.5},{-ri - 0.5}) {{koşulmadı (bütçe)}};")
                    continue
                val = d[anahtar]
                yildiz = "*" if d["panelA_kirpildi" if pi == 0 else "panelB_kirpildi"] else ""
                ge = "$\\geq$ " if pi == 1 and d["panelB_k_t_ge30"] else ""
                L.append(rf"\filldraw[fill={renk(val)},draw=white] ({x0 + ci},{-ri}) rectangle ({x0 + ci + 1},{-ri - 1});")
                alt = d["metin_delta_R1"] or "R=1"
                L.append(rf"\node[align=center] at ({x0 + ci + 0.5},{-ri - 0.5}) {{{ge}{val:+.2f}{yildiz}\\{d['metin_acc']}\\$\Delta_{{R1}}$ {alt}}};")
        for ci, R in enumerate(RS):
            L.append(rf"\node at ({x0 + ci + 0.5},0.25) {{R = {R}}};")
    L.append(r"\node[anchor=west] at (0,-3.4) {Ölçek sabit [$-1$, $+1$] puan (sıfır merkezli; dışı kırpılır, *). En iyi hücre vurgulanmaz (kart §4).};")
    # Panel C (çizgi): R = 0..3
    y0, xs, ys = -5.0, 1.6, 25.0
    L.append(rf"\node[anchor=west] at (0,{y0 + 0.8}) {{\textbf{{Panel C: doğruluk, R = 0 (SC-3) … 3}}}};")
    lo = 0.95
    L.append(rf"\draw[->] (0,{y0 - 2.2}) -- ({3 * xs + 0.3},{y0 - 2.2});")
    for R in range(4):
        L.append(rf"\node[below] at ({R * xs},{y0 - 2.2}) {{{R}}};")
    stil = {"h01": "black", "h04": "red!70!black", "h06": "blue!70!black"}
    for rol in ROLLER:
        pc = O["panelC"][rol]
        for S in SS:
            pts = " -- ".join(f"({R * xs},{y0 - 2.2 + (v - lo) * ys})" for R, v in zip(pc["R"], pc["seed"][S]))
            L.append(rf"\draw[{stil[rol]},opacity=0.35] {pts};")
        ort = [st.mean(pc["seed"][S][k] for S in SS) for k in range(len(pc["R"]))]
        pts = " -- ".join(f"({R * xs},{y0 - 2.2 + (v - lo) * ys})" for R, v in zip(pc["R"], ort))
        L.append(rf"\draw[{stil[rol]},thick] {pts} node[right] {{{rol.upper()}}};")
    for ad, v in O["panelC_ref"].items():
        L.append(rf"\draw[dashed,gray] (0,{y0 - 2.2 + (v - lo) * ys}) -- ({3 * xs},{y0 - 2.2 + (v - lo) * ys}) node[right] {{{ad} {v:.4f}}};")
    L += [r"\end{tikzpicture}", r"\end{document}"]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dogrula", action="store_true", help="(i) regresyon + (ii) sahte birim testi; çıktı yazmaz")
    ap.add_argument("--kuyruk", nargs="+", default=["izgara-val"])
    ap.add_argument("--cikti", default="sonuclar")
    a = ap.parse_args()
    V = yukle(a.kuyruk)
    Yo = yorunge(V)
    # (i) regresyon her kipte önce: mevcut 4 hücre (yeni hücreler olsa da mevcut hücre sayıları değişmez)
    V0 = {**V, "kayit": {k: v for k, v in V["kayit"].items() if k not in YENI}}
    O0 = analiz(V0, yorunge(V0), h1_hesapla=False)
    reg = regresyon(O0)
    for r in reg:
        print(("  OK   " if r["ok"] else "  FAIL ") + f"{r['ad']}: {r['bulunan']} (ref {r['referans']}" +
              (f", tol {r['tolerans']}" if r["tolerans"] else "") + ")")
    if not all(r["ok"] for r in reg):
        print("REGRESYON TUTMADI → analiz koşmaz (kart §7 (i))")
        return 3
    if a.dogrula:
        bt = birim_testi(V0)
        for r in bt:
            print(("  OK   " if r["ok"] else "  FAIL ") + f"{r['ad']}: {r.get('bulunan')}")
        return 0 if all(r["ok"] for r in bt) else 3
    # GERÇEK — bir kez
    cikti = WS / a.cikti
    hedef = cikti / "izgara-analiz.json"
    if hedef.exists():
        print(f"RED: {hedef} zaten var — analiz bir kez koşar (kart §6.5); sonraki analizler 'ızgara görüldükten sonra' etiketiyle ayrı.")
        return 3
    kapi = mekanik_kapi(V)
    if Yo["n_hata"]:
        kapi.append(f"yörünge nested denetimi: {Yo['n_hata']} hata, ör. {Yo['hata'][:3]}")
    if kapi:
        print("MEKANİK KAPI GEÇİLMEDİ → analiz koşmaz:\n  " + "\n  ".join(kapi[:30]))
        return 3
    O = analiz(V, Yo)
    O.update({"surum": SURUM, "kart": KART, "zaman": datetime.now().isoformat(timespec="seconds"), "kuyruk": a.kuyruk,
              "regresyon": reg, "kosumlar": {k: {S: [p["run"] for p in v[S]] for S in v} for k, v in V["meta"].items()},
              "kaynak_kosumlar": V["kaynak_dizin"], "betik_sha256": sha256(Path(__file__)),
              "esikler": ESIK, "eksik_hucreler": [f"{r}-R{R}" for r, R in YENI if (r, R) not in V["kayit"]]})
    O["maliyet_kosum"] = {k: {S: {"egitim_sure_sn": sum(p["metrics"].get("egitim_sure_sn") or 0 for p in v[S]),
                                  "n_cagri": sum(p["metrics"].get("n_cagri") or 0 for p in v[S]),
                                  "toplam_token": sum(p["metrics"].get("toplam_token") or 0 for p in v[S])} for S in v}
                          for k, v in V["meta"].items()}
    cikti.mkdir(parents=True, exist_ok=True)

    hedef.write_text(json.dumps(jd(O), ensure_ascii=False, indent=1), encoding="utf-8")
    md, rows = tablo_md(O)
    (cikti / "izgara-tablo.md").write_text(md, encoding="utf-8")
    with open(cikti / "izgara-tablo.csv", "w", newline="", encoding="utf-8") as f:
        alan = sorted({k for r in rows for k in r}, key=lambda k: (k != "hucre", k))
        w = csv.DictWriter(f, fieldnames=alan)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    (cikti / "izgara-gecis.md").write_text(gecis_md(O), encoding="utf-8")
    (cikti / "izgara-isi-haritasi.json").write_text(json.dumps(jd({"isi_haritasi": O["isi_haritasi"], "panelC": O["panelC"],
                                                                   "panelC_ref": O["panelC_ref"], "olcek": O["olcek"]}),
                                                               ensure_ascii=False, indent=1), encoding="utf-8")
    tex = cikti / "sekil-izgara.tex"
    tex.write_text(sekil_tex(O), encoding="utf-8")
    tc = shutil.which("tectonic") or str(Path.home() / ".local/bin/tectonic")
    if Path(tc).exists():
        try:
            subprocess.run([tc, "-o", str(cikti), str(tex)], capture_output=True, timeout=180)
        except Exception as e:  # noqa: BLE001
            print(f"UYARI: sekil-izgara.pdf derlenemedi ({e}); .tex yazıldı")
    print(md)
    print(f"yazıldı: {hedef}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
