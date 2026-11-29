#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ek_analiz_h09.py — notlar/on-kayit-ek.md v1.1 §11.3–§11.8: H09 ReAct (araçlı rakip kolu) için Aile E3 (m = 3) İNCE EKLENTİSİ.
scripts/ek_analiz.py (sha256 kilitli) DEĞİŞTİRİLMEZ; onun ve k5_analiz.py'nin fonksiyonları import edilir, aynı istatistikler
(McNemar χ²_cc, seed içinde Holm, problem-bootstrap B = 10 000 rng 20261020, iki düzeyli B = 2 000, Wilson) aynı rng ile hesaplanır.
LLM çağrısı yok.

Sıra (biri tutmazsa analiz KOŞMAZ, rc=3):
  (1) REGRESYON — ek_analiz.py adım 1'in aynısı: k5_analiz.calistir() + regresyon_karsilastir (val: _kuru-kosu/k5-analiz.json
      + tahlil-tur1 + tahlil-tur2 H04/H05; test: sonuclar/k5-analiz.json).
  (2) DOĞRULAMA (yalnız --dogrula, val): H07 ToT val kayıtları "kol" olarak verilir (k_c = 1, k_t = 2) ve E3 makinesi
      sonuclar/tahlil-ek-val-h07.json'daki Q1 (ToT − CoT) ↔ S1, ikincil ToT − SC-1 ↔ S2, Q3 (ToT − SC-2) ↔ S3 değerlerini
      (seed başına acc/Δ/b/c/p_cc/p_binom/W→C–C→W id'leri, Δ ort, bootstrap nokta+GA) 4 ondalığa kadar yeniden üretmelidir.
      p_Holm KARŞILAŞTIRILMAZ (aile farklı: E1 = {Q1, Q2, Q3}, E3 = {S1, S2, S3}).
  (3) E3 — S1 H09 − CoT · S2 H09 − SC-k_c^H09 (eşit çağrı) · S3 H09 − SC-k_t^H09 (eşit token); kanonik SC, seed içinde Holm.
      "Lehte anlamlı" = b > c ∧ p_Holm < 0.05. Sınıf (tanımlayıcı): S1 ≥ 2/3 seed lehte → "ReAct CoT'tan güçlü"; aleyhte → "zayıf";
      aksi "ayırt edilemez". İkincil (düzeltmesiz): H01 − H09, H02 − H09, H07 − H09 (--tot), H08 − H09 (--h08), H09 − SC-1,
      beklenen SC-k_c / SC-k_t; Platinum (test); val → test (--val-json). Her H09 satırı "araçlı" etiketi taşır.
  (4) Mekanizma (kart "Yan etkiler"), görülmemiş-iyi (§11.7: F1, F2, F4, F5, F6 + kart eşikleri), kurgusal hata (§11.6:
      H-1 = metrikler.h1(soru, model_metni, baglam=gözlem_metni), H-1b = h1b_aritmetik(model_metni); H-ana-1 = S1 C→W/W→C;
      oracle gap "—"), maliyet, bütçe kapısı 2 (val; --tavan).
k eşleşmesi (§11.2): k_c = round(val çağrı/problem), k_t = round(val token/problem ÷ 371.5), k ∈ [1, 30]; token = tüm çağrıların
girdi + çıktı token'ı (stop taklidiyle atılan çıktı dahil). Val kipinde kayıttan hesaplanır; test kipinde --kc/--kt ZORUNLU.

Kullanım (WS kökünden):
  KURU KOŞU (val300, SAHTE H09 kayıtları = CoT val kayıtlarından türetilmiş; gerçek sonuç DEĞİL) + doğrulama + birim testi:
    env/.venv/bin/python -I scripts/ek_analiz_h09.py --kuru-kosu
  VAL ek tahlili (h09-react val300 × 3 bittikten sonra):
    env/.venv/bin/python -I scripts/ek_analiz_h09.py --split val300 --h09 <3 run> [--tot <3>] [--h08 <3>] --cikti sonuclar
  GERÇEK (test1319; ek_analiz.py'den hemen sonra, aynı oturumda, BİR KEZ):
    env/.venv/bin/python -I scripts/ek_analiz_h09.py --split test1319 --cot <K5 birleşik ×3> --sc <..> --h01 <..> \\
      --h09 <h09-react-test birleşik ×3> --tot <..> --h08 <..> --kc K --kt K --val-json sonuclar/ek-analiz-h09-val.json --cikti sonuclar
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import statistics as st
import sys
import time
from datetime import datetime
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import ek_analiz as EA  # noqa: E402

K, M, H = EA.K, EA.M, EA.H
dogru_mu, r4, ort, SS = EA.dogru_mu, EA.r4, EA.ort, EA.SS
SURUM = "ek-analiz-h09-v1"
ON_KAYIT_EK = WS / "notlar/on-kayit-ek.md"
KART = WS / "hipotezler/H09-react.md"
KILIT = WS / "sonuclar/K5_TEST_KILIDI_ACIK"
ESIK = {"F1": 0.03, "F2": 0.08, "F4": 0.5, "F5_test": 5, "F5_val": 3, "alfa": 0.05, "none": 0.05, "length": 0.01,
        "H09_cot_lit": 0.035, "val_oracle": 0.0234, "test_ort": 0.960}
TAVAN = 160000
EK_TEST_PLAN = 23862          # on-kayit-ek §9 zorunlu E1/E2 test çağrısı planı (duman dahil)
VAL = {"cot": ["runs/20261020-155536_baseline_s0", "runs/20261020-155711_baseline_s1", "runs/20261020-155855_baseline_s2"],
       "sc": ["runs/20261020-160044_sc-havuz_s9", "runs/20261020-161833_sc-havuz_s10", "runs/20261020-163633_sc-havuz_s11"],
       "h01": ["runs/20261020-173927_h01_s0", "runs/20261020-175504_h01_s1", "runs/20261020-181112_h01_s2"],
       "tot": ["runs/20261021-180754_h07-tot_s0", "runs/20261021-180940_h07-tot_s1", "runs/20261021-181204_h07-tot_s2"],
       "h08": ["runs/20261024-023037_h08_s0", "runs/20261024-023202_h08_s1", "runs/20261024-023333_h08_s2"]}
KURU = "sonuclar/_kuru-kosu-ek/h09"


def seed_react(S: int, i: int) -> int:
    return 300000 + 1000 * S + i


# ───────────────────────────── kayıt yükleme ─────────────────────────────
def yukle_h09(d: Path, S: int) -> dict:
    out = {}
    for r in EA.oku(d):
        assert int(r["seed_S"]) == S, f"{d.name}: seed_S {r['seed_S']} ≠ {S}"
        cg = r["cagrilar"]
        for j, c in enumerate(cg):
            assert int(c["i"]) == j and int(c["seed"]) == seed_react(S, j), f"{d.name}/{r['id']}: çağrı {j} seed {c['seed']}"
        gir = sum(c.get("prompt_tokens") or 0 for c in cg)
        cik = sum(c.get("completion_tokens") or 0 for c in cg)
        arac = [c for c in cg if c["adim_turu"] == "arac"]
        out[r["id"]] = {
            "pred": r["pred"], "n_cagri": len(cg), "gir": gir, "cik": cik, "tok": gir + cik,
            "israf": sum(c.get("israf_cikti_token_tahmini") or 0 for c in cg),
            "kirp_n": sum(c.get("finish_reason") == "length" for c in cg), "hata": r.get("hata"),
            "kalici_hata_n": sum(c.get("hata") is not None for c in cg), "cikis": r["cikis_yolu"], "generate": bool(r["generate_kullanildi"]),
            "n_arac": len(arac), "n_arac_hata": sum(c["arac_hata_turu"] is not None for c in arac),
            "arac_hata_turleri": [c["arac_hata_turu"] for c in arac if c["arac_hata_turu"]],
            "n_gecerli_gozlem": sum(c["arac_hata_turu"] is None for c in arac),
            "n_gecersiz_arac": sum(c["adim_turu"] == "gecersiz_arac" for c in cg),
            "n_ayr": sum(c["adim_turu"] == "ayristirma_hatasi" for c in cg),
            "ayr_turleri": [c.get("ayristirma_hata_turu") for c in cg if c["adim_turu"] == "ayristirma_hatasi"],
            "obs_kesildi_n": sum(bool(c.get("obs_kesildi")) for c in cg),
            "gozlem_degerleri": [c["arac_deger"] for c in arac if c.get("arac_deger") is not None],
            "final": r.get("final_output") or "", "kural": r.get("cikarma_kurali"),
            "model_metni": "\n".join([c.get("log") or "" for c in cg] + [r.get("final_output") or ""]),
            "gozlem_metni": "\n".join(c.get("observation") or "" for c in cg if c.get("observation") is not None),
            "kayit_denetim_n": len(r.get("kayit_denetim") or [])}
    return out


def yukle_tot_kol(d: Path, S: int) -> dict:
    """Doğrulama (2): H07 ToT kaydı E3 'kolu' olarak (tek çağrı)."""
    out = {}
    for i, x in EA.yukle_tot(d, S).items():
        out[i] = {"pred": x["pred"], "n_cagri": 1, "gir": x["gir"], "cik": x["cik"], "tok": x["gir"] + x["cik"]}
    return out


def k_c(cagri_per_problem: float) -> int:
    return min(30, max(1, H.yuvarla(cagri_per_problem)))


# ───────────────────────────── E3 çekirdeği ─────────────────────────────
def cekirdek_e3(A, D: dict, ids, gold, kc: int, kt: int, etiket: str, ek: dict, ad: str = "H09") -> dict:
    boot = K.Boot(len(ids))
    cot = {S: A.dog(A.k_cot(S), gold, ids) for S in SS}
    h01 = {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS}
    h02 = {S: A.dog(A.k_h02(S)[0], gold, ids) for S in SS}
    h09 = {S: {i: dogru_mu(D[S][i]["pred"], gold[i]) for i in ids} for S in SS}
    ks = sorted({1, kc, kt})
    kan = {k: {S: A.sc_kan(S, k, gold, ids) for S in SS} for k in ks}
    bek = {k: A.sc_bek_problem(k, gold, ids) for k in ks}
    et = " [araçlı]" if ad == "H09" else ""
    E3 = {"S1": A.kiyas(f"{ad} − CoT{et}", h09, cot, ids, boot, "E3 birincil"),
          "S2": A.kiyas(f"{ad} − SC-{kc} kanonik (eşit çağrı){et}", h09, kan[kc], ids, boot, "E3 birincil"),
          "S3": A.kiyas(f"{ad} − SC-{kt} kanonik (eşit token){et}", h09, kan[kt], ids, boot, "E3 birincil")}
    EA.holm_uygula(E3, A)
    ik = {"H01_vs_H09": A.kiyas(f"H01 − {ad}{et}", h01, h09, ids, boot, "ikincil"),
          "H02_vs_H09": A.kiyas(f"H02 − {ad}{et}", h02, h09, ids, boot, "ikincil"),
          "H09_vs_SC1": A.kiyas(f"{ad} − SC-1 kanonik{et}", h09, kan[1], ids, boot, "ikincil"),
          "H09_vs_SCkc_beklenen": A.kiyas(f"{ad} − beklenen SC-{kc}{et}", h09, bek[kc], ids, boot, "ikincil"),
          "H09_vs_SCkt_beklenen": A.kiyas(f"{ad} − beklenen SC-{kt}{et}", h09, bek[kt], ids, boot, "ikincil")}
    acc = {"CoT": cot, "H01": h01, "H02": h02, ad: h09, **{f"SC-{k}": kan[k] for k in ks}}
    if ek.get("tot"):
        tot = {S: {i: dogru_mu(ek["tot"][S][i]["pred"], gold[i]) for i in ids} for S in SS}
        ik["H07_vs_H09"] = A.kiyas(f"H07 ToT − {ad}{et}", tot, h09, ids, boot, "ikincil")
        acc["H07 ToT"] = tot
    if ek.get("h08"):
        h08 = {S: {i: dogru_mu(ek["h08"][S][i]["karar"], gold[i]) for i in ids} for S in SS}
        ik["H08_vs_H09"] = A.kiyas(f"H08 − {ad}{et}", h08, h09, ids, boot, "ikincil")
        acc["H08"] = h08
    O = {"etiket": etiket, "n": len(ids), "E3": E3, "ikincil": ik,
         "acc": {k: {"seed": [r4(ort(int(v[S][i]) for i in ids)) for S in SS]} for k, v in acc.items()}}
    for v in O["acc"].values():
        v["ort"], v["std"] = r4(ort(v["seed"])), r4(K.std(v["seed"]))
    O["_ic"] = {"cot": cot, "h09": h09, "kan": kan, "bek": bek}
    return O


def mekanizma(A, D: dict, C: dict) -> dict:
    ids, gold, n = A.ids, A.gold, len(A.ids)
    out = {}
    for S in SS:
        X, cot = D[S], A.cot[S]
        cg = [X[i]["n_cagri"] for i in ids]
        nc = sum(cg)
        tok = [X[i]["tok"] for i in ids]
        gir = [X[i]["gir"] for i in ids]
        cik = [X[i]["cik"] for i in ids]
        n_arac = sum(X[i]["n_arac"] for i in ids)
        d = {i: dogru_mu(X[i]["pred"], gold[i]) for i in ids}
        dc = {i: dogru_mu(cot[i]["pred"], gold[i]) for i in ids}
        araclı = [i for i in ids if X[i]["n_gecerli_gozlem"] > 0]
        aracsiz = [i for i in ids if X[i]["n_gecerli_gozlem"] == 0]
        gen = [i for i in ids if X[i]["generate"]]
        gozlem_gold = [i for i in ids if any(abs(float(v) - float(gold[i])) < 1e-6 for v in X[i]["gozlem_degerleri"])]

        def bc(alt):
            return {"W→C": sum((not dc[i]) and d[i] for i in alt), "C→W": sum(dc[i] and not d[i] for i in alt),
                    "C→W_ids": sorted(i for i in alt if dc[i] and not d[i])}

        turler = {}
        for i in ids:
            for t in X[i]["arac_hata_turleri"]:
                turler[t] = turler.get(t, 0) + 1
        ayr = {}
        for i in ids:
            for t in X[i]["ayr_turleri"]:
                ayr[t] = ayr.get(t, 0) + 1
        out[S] = {
            "cagri_per_problem": {"ort": r4(nc / n), "medyan": st.median(cg), "p90": sorted(cg)[int(0.9 * n + 0.999999) - 1], "maks": max(cg)},
            "token_per_problem": {"ort": round(sum(tok) / n, 1), "girdi_medyan": st.median(gir), "girdi_p90": sorted(gir)[int(0.9 * n + 0.999999) - 1],
                                  "cikti_medyan": st.median(cik), "cikti_p90": sorted(cik)[int(0.9 * n + 0.999999) - 1],
                                  "israf_cikti_token_tahmini_toplam": round(sum(X[i]["israf"] for i in ids), 1)},
            "arac_kullanim_orani": r4(sum(X[i]["n_arac"] > 0 for i in ids) / n),
            "gecerli_gozlem_problem_orani": r4(len(araclı) / n), "arac_cagri_per_problem": r4(n_arac / n),
            "arac_hata_orani": r4(sum(X[i]["n_arac_hata"] for i in ids) / n_arac) if n_arac else 0.0, "arac_hata_turleri": turler,
            "gecersiz_arac_orani": r4(sum(X[i]["n_gecersiz_arac"] for i in ids) / nc),
            "ayristirma_hatasi_orani": r4(sum(X[i]["n_ayr"] for i in ids) / nc), "ayristirma_turleri": ayr,
            "adim_siniri_orani": r4(len(gen) / n), "acc_generate_dilimi": r4(ort(d[i] for i in gen)) if gen else None,
            "cikis_yolu": {y: sum(X[i]["cikis"] == y for i in ids) for y in ("parse_finish", "generate_finish", "generate_ham", "api_hatasi")},
            "obs_kesildi_orani": r4(sum(X[i]["obs_kesildi_n"] for i in ids) / nc),
            "boxed_final_orani": r4(sum("\\boxed" in X[i]["final"] for i in ids) / n),
            "none_orani": r4(sum(X[i]["pred"] is None for i in ids) / n),
            "kirpildi_orani_cagri": r4(sum(X[i]["kirp_n"] for i in ids) / nc), "kalici_hata": sum(X[i]["kalici_hata_n"] for i in ids),
            "kayit_denetim_hata": sum(X[i]["kayit_denetim_n"] for i in ids),
            "gozlem_gold_karar_yanlis": [sum(not d[i] for i in gozlem_gold), len(gozlem_gold)],
            "fiilen_aracsiz": {"n": len(aracsiz), "acc": r4(ort(d[i] for i in aracsiz)) if aracsiz else None, **bc(aracsiz)},
            "araclı": {"n": len(araclı), "acc": r4(ort(d[i] for i in araclı)) if araclı else None, **bc(araclı)},
            "iterasyon_dilimleri": {str(k): {"n": sum(X[i]["n_cagri"] == k for i in ids),
                                             "acc": r4(ort(d[i] for i in ids if X[i]["n_cagri"] == k)) if any(X[i]["n_cagri"] == k for i in ids) else None}
                                    for k in range(1, 8)},
            "ortak_yanlis_cevap_vs_cot": sum((not d[i]) and (not dc[i]) and X[i]["pred"] is not None and cot[i]["pred"] is not None
                                             and abs(float(X[i]["pred"]) - float(cot[i]["pred"])) < 1e-6 for i in ids)}
    return out


def kurgusal_hata(A, D: dict, C: dict, O5: dict) -> dict:
    ids, gold = A.ids, A.gold
    out = {"CoT_taban": O5["gecis_mekanizma"]["H1_cot_taban"], "H09": {}}
    top = {"h1": [0, 0], "h1b": [0, 0]}
    for S in SS:
        d, y, b = [0, 0], [0, 0], [0, 0]
        for i in ids:
            x = D[S][i]
            ok = dogru_mu(x["pred"], gold[i])
            h = bool(M.h1(A.veri[i]["question"], x["model_metni"], baglam=x["gozlem_metni"] or None))
            _, hat = M.h1b_aritmetik(x["model_metni"])
            g = d if ok else y
            g[0] += int(h); g[1] += 1  # noqa: E702
            b[0] += int(any(not z["yuvarlama"] for z in hat)); b[1] += 1  # noqa: E702
        h1 = [d[0] + y[0], d[1] + y[1]]
        out["H09"][S] = {"h1_dogru": d, "h1_yanlis": y, "h1": h1, "h1_oran": r4(h1[0] / h1[1]), "h1_wilson": EA.wilson(*h1),
                         "h1b": b, "h1b_oran": r4(b[0] / b[1]), "h1b_wilson": EA.wilson(*b)}
        top["h1"] = [top["h1"][k] + h1[k] for k in (0, 1)]
        top["h1b"] = [top["h1b"][k] + b[k] for k in (0, 1)]
    top.update({"h1_oran": r4(top["h1"][0] / top["h1"][1]), "h1b_oran": r4(top["h1b"][0] / top["h1b"][1]),
                "h1_wilson": EA.wilson(*top["h1"]), "h1b_wilson": EA.wilson(*top["h1b"])})
    out["H09_toplam"] = top
    S1 = C["E3"]["S1"]
    out["H_ana_1"] = {str(S): {"C→W": S1["seed"][S]["c_cw"], "W→C": S1["seed"][S]["b_wc"],
                               "C→W_payda_cot_dogru": sum(C["_ic"]["cot"][S].values()),
                               "W→C_payda_cot_yanlis": len(ids) - sum(C["_ic"]["cot"][S].values()),
                               "C→W_ids": S1["seed"][S]["c_w_ids"], "W→C_ids": S1["seed"][S]["w_c_ids"]} for S in SS}
    out["H_ana_2_3"] = "— (tek ajan; iterasyonlar karar basamağı değildir; §11.6)"
    out["oracle_gap"] = "— (tek çıktı)"
    out["not"] = ("§11.6 yorum kuralı (v): H09'un H-1 değeri araç gözlemleri baglam (dayanak) sayıldığı için baglam=None tabanıyla (CoT, ToT) "
                  "DOĞRUDAN KARŞILAŞTIRILAMAZ; H-1b de aracın sonucunu kopyalayan çözümlerde tanım gereği düşer. 'ReAct/araç kurgusal "
                  "hatayı azalttı' diye yazılmaz.")
    return out


def bayraklar(A, D, C: dict, MK: dict, test: bool, f4_kume, kc, kt) -> dict:
    ids, gold = A.ids, A.gold
    cot, h09 = C["_ic"]["cot"], C["_ic"]["h09"]
    c30 = {i: sum(dogru_mu(p, gold[i]) for p in H.kanonik_dizi(A.havuz, 0, i)) for i in ids}
    hic = [i for i in ids if c30[i] == 0 and not any(cot[S][i] for S in SS)]
    S1 = C["E3"]["S1"]
    scd = {r["ad"]: r["delta_ort"] for r in (C["E3"]["S2"], C["E3"]["S3"], C["ikincil"]["H09_vs_SCkc_beklenen"],
                                             C["ikincil"]["H09_vs_SCkt_beklenen"])}
    f = {"F1": {"var": any(v > ESIK["F1"] for v in scd.values()), "deger": scd, "esik": ESIK["F1"]},
         "F2": {"var": S1["delta_ort"] > ESIK["F2"], "deger": S1["delta_ort"], "esik": ESIK["F2"]}}
    net = S1["b_toplam"] - S1["c_toplam"]
    if f4_kume is None:
        f["F4"] = {"var": None, "durum": "yapılamadı (Platinum yok / val)"}
    else:
        b_ = sum(i in f4_kume for S in SS for i in S1["seed"][S]["w_c_ids"])
        c_ = sum(i in f4_kume for S in SS for i in S1["seed"][S]["c_w_ids"])
        pay = (b_ - c_) / net if net > 0 else None
        f["F4"] = {"var": bool(net > 0 and pay is not None and pay >= ESIK["F4"]), "net_wc": net, "net_wc_f4": b_ - c_, "pay": r4(pay)}
    f5 = sorted({i for i in hic for S in SS if h09[S][i]})
    e5 = ESIK["F5_test"] if test else ESIK["F5_val"]
    f["F5"] = {"var": len(f5) >= e5, "n_problem": len(f5), "ids": f5, "esik": e5, "n_havuz_ve_cot_disi": len(hic)}
    none_m = max(MK[S]["none_orani"] for S in SS)
    len_m = max(MK[S]["kirpildi_orani_cagri"] for S in SS)
    kal = sum(MK[S]["kalici_hata"] for S in SS)
    kd = sum(MK[S]["kayit_denetim_hata"] for S in SS)
    f["F6"] = {"son_karar_none_maks": none_m, "none_ihlal": none_m > ESIK["none"], "kirpildi_cagri_maks": len_m,
               "kirpildi_ihlal": len_m > ESIK["length"], "kalici_hata": kal, "kalici_ihlal": kal > 0,
               "kayit_denetim_hata": kd, "kayit_denetim_ihlal": kd > 0}
    f["F6"]["var"] = any(v for k, v in f["F6"].items() if k.endswith("_ihlal"))
    f["kart"] = {"H09_CoT_>+3.5": S1["delta_ort"] > ESIK["H09_cot_lit"]}
    if test:
        f["kart"]["test_H09_ort_>0.960"] = C["acc"]["H09"]["ort"] > ESIK["test_ort"] if "H09" in C["acc"] else None
    else:
        f["kart"]["val_H09_CoT_>+2.34"] = S1["delta_ort"] > ESIK["val_oracle"]
    f["var_listesi"] = [k for k in ("F1", "F2", "F4", "F5", "F6") if f[k].get("var")] + [k for k, v in f["kart"].items() if v is True]
    return f


def sinif(C: dict, F: dict) -> str:
    S1 = C["E3"]["S1"]
    s = ("ReAct CoT'tan güçlü" if S1["n_seed_lehte_anlamli"] >= 2 else
         "ReAct CoT'tan zayıf" if S1["n_seed_aleyhte_anlamli"] >= 2 else "ayırt edilemez")
    return s + (" (teşhisli: bayrak " + ", ".join(F["var_listesi"]) + ")" if F["var_listesi"] else "")


def butce_kapisi(tok_problem_h09: float, cagri_problem: float, kalan: int, tavan: int) -> dict:
    """Bütçe kapısı 2 (kart; §11.8(2)). Yalnız maliyet alanları okunur (doğruluk OKUNMAZ)."""
    base = ek_bitmis = tok = 0
    for d in sorted((WS / "runs").glob("2026*/")):
        if "_birlesik" in d.name or not (d / "metrics.json").exists():
            continue
        try:
            m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
            k = json.loads((d / "config.json").read_text(encoding="utf-8")).get("kuyruk") if (d / "config.json").exists() else None
        except Exception:  # noqa: BLE001
            continue
        n = m.get("n_cagri") or 0
        tok += m.get("toplam_token") or 0
        if k == "ek-test":
            ek_bitmis += n
        base += n
    disi = json.loads((WS / "sonuclar/butce-toplam.json").read_text(encoding="utf-8")).get("runs_disi_cagri", 0)
    bekleyen = max(0.0, EK_TEST_PLAN * 1.02 - ek_bitmis)
    P = base + disi + bekleyen + cagri_problem * kalan * 1.02
    Ptok = tok + tok_problem_h09 * kalan * 1.02
    return {"proje_sayaci": base + disi, "ek_test_bitmis_cagri": ek_bitmis, "bekleyen_ek_test_cagri": round(bekleyen),
            "c_olculen": cagri_problem, "kalan_h09_problem_kosusu": kalan, "P": round(P), "tavan": tavan,
            "P_token": round(Ptok), "token_tavani": 300_000_000,
            "karar": "GEÇTİ (P ≤ tavan)" if P <= tavan and Ptok <= 3e8 else "DUR — kullanıcıya sor (P > tavan)",
            "not": "(d) tur × rol ızgarası H09 testinden önce koşulacaksa çağrıları 'bekleyen'e eklenmeli (şef)."}


# ───────────────────────────── doğrulama (2) ─────────────────────────────
def h07_dogrula(A) -> list[dict]:
    R = json.loads((WS / "sonuclar/tahlil-ek-val-h07.json").read_text(encoding="utf-8"))
    D = {S: yukle_tot_kol(K.dizin(p), S) for S, p in enumerate(VAL["tot"])}
    C = cekirdek_e3(A, D, A.ids, A.gold, 1, 2, "doğrulama: H07 kolu", {}, ad="ToT")
    out = []

    def es(ad, a_, b_):
        a_, b_ = EA.jnorm(a_), EA.jnorm(b_)
        ok = (a_ is not None and b_ is not None and abs(float(a_) - float(b_)) < 5e-5) if isinstance(a_, float) or isinstance(b_, float) else a_ == b_
        out.append({"ad": ad, "yeni": a_, "referans": b_, "esit": bool(ok)})
    for s_ad, ref in (("S1", R["E1"]["Q1"]), ("S2", R["ikincil"]["ToT_vs_SC1"]), ("S3", R["E1"]["Q3"])):
        a_ = EA.jnorm(C["E3"][s_ad])
        es(f"{s_ad} ad", a_["ad"], ref["ad"])
        es(f"{s_ad} delta_ort", a_["delta_ort"], ref["delta_ort"])
        for S in ("0", "1", "2"):
            for x in ("acc_var", "acc_ref", "delta", "b_wc", "c_cw", "p_cc", "p_binom", "w_c_ids", "c_w_ids"):
                es(f"{s_ad} s{S} {x}", a_["seed"][S][x], ref["seed"][S][x])
        for x in ("nokta", "ci95_problem", "ci95_iki_duzey_B2000"):
            es(f"{s_ad} bootstrap {x}", a_["bootstrap"][x], ref["bootstrap"][x])
    es("k_t ToT (val token/problem 621.5)", EA.k_t(sum(D[S][i]["tok"] for S in SS for i in A.ids) / (3 * len(A.ids))), R["k"]["k_t"])
    return out


# ───────────────────────────── birim testi (3) ─────────────────────────────
def birim_test(A) -> list[str]:
    """Sahte H09 kayıtları: H09 := CoT seed S → S1 Δ = 0, b = c = 0, p = 1; k_c/k_t formülü; yükleyici seed iddiası."""
    hatalar = []
    D = {S: {i: {"pred": A.cot[S][i]["pred"], "n_cagri": 3, "gir": 900, "cik": 300, "tok": 1200} for i in A.ids} for S in SS}
    C = cekirdek_e3(A, D, A.ids, A.gold, 3, 3, "birim", {})
    for S in SS:
        x = C["E3"]["S1"]["seed"][S]
        if not (x["delta"] == 0 and x["b_wc"] == 0 and x["c_cw"] == 0 and x["p_cc"] == 1.0 and not x["lehte_anlamli"]):
            hatalar.append(f"H09 ≡ CoT s{S}: {x}")
    if C["E3"]["S1"]["bootstrap"]["nokta"] != 0.0:
        hatalar.append("H09 ≡ CoT bootstrap nokta ≠ 0")
    if not (k_c(3.49) == 3 and k_c(3.5) == 4 and k_c(0.2) == 1 and k_c(99) == 30 and EA.k_t(1200) == 3 and EA.k_t(2800) == 8):
        hatalar.append("k_c/k_t formülü")
    if set(C["E3"]) != {"S1", "S2", "S3"} or not all("p_holm" in C["E3"][s]["seed"][0] for s in C["E3"]):
        hatalar.append("E3 ailesi / Holm")
    # tersine çevrilmiş kol: H09 := not CoT doğru → b = #CoT yanlış, c = #CoT doğru
    ters = {S: {i: {"pred": (None if dogru_mu(A.cot[S][i]["pred"], A.gold[i]) else A.gold[i]), "n_cagri": 1, "gir": 1, "cik": 1, "tok": 2}
                for i in A.ids} for S in SS}
    C2 = cekirdek_e3(A, ters, A.ids, A.gold, 1, 1, "birim-ters", {})
    for S in SS:
        x, nd = C2["E3"]["S1"]["seed"][S], sum(dogru_mu(A.cot[S][i]["pred"], A.gold[i]) for i in A.ids)
        if (x["b_wc"], x["c_cw"]) != (len(A.ids) - nd, nd) or not x["aleyhte_anlamli"]:
            hatalar.append(f"ters kol s{S}: b/c {x['b_wc']}/{x['c_cw']}")
    if sinif(C2, {"var_listesi": []}) != "ReAct CoT'tan zayıf":
        hatalar.append("sınıf (zayıf) üretilmedi")
    # yükleyici seed iddiası
    sahte = WS / KURU / "sahte" / "h09_s0"
    if sahte.exists():
        try:
            yukle_h09(sahte, 1)
            hatalar.append("yükleyici yanlış seed_S'yi kabul etti")
        except AssertionError:
            pass
    return hatalar


# ───────────────────────────── sahte H09 kayıtları (kuru koşu) ─────────────────────────────
def sahte_h09() -> list[str]:
    """SAHTE: H09_s{S} = CoT val kaydı seed (S+1)%3'ün content'i tek 'finish' çağrısı olarak; birkaç problemde sahte araç adımı
    (gözlem = gold) ve generate yolu. Yalnız şema/akış sınaması; sayılar anlamsız."""
    out = []
    for S in SS:
        R = EA.oku(K.dizin(VAL["cot"][(S + 1) % 3]))
        sat = []
        for j, r in enumerate(R):
            cg = []
            if j % 4 == 0:
                cg.append({"i": 0, "seed": seed_react(S, 0), "log": "Action: Calculator\nAction Input: 1+1", "adim_turu": "arac",
                           "observation": str(r["gold"]), "arac_hata_turu": None, "arac_deger": float(r["gold"]), "prompt_tokens": 400,
                           "completion_tokens": 30, "finish_reason": "stop", "hata": None, "obs_kesildi": True, "israf_cikti_token_tahmini": 10})
            if j % 25 == 1:
                for k in range(6 - len(cg)):
                    cg.append({"i": len(cg), "seed": seed_react(S, len(cg)), "log": "x", "adim_turu": "ayristirma_hatasi",
                               "ayristirma_hata_turu": "eksik_action", "observation": "Invalid Format: Missing 'Action:' after 'Thought:",
                               "arac_hata_turu": None, "prompt_tokens": 400, "completion_tokens": 30, "finish_reason": "stop", "hata": None,
                               "obs_kesildi": False, "israf_cikti_token_tahmini": 0})
            tur = "generate" if len(cg) == 6 else "finish"
            cg.append({"i": len(cg), "seed": seed_react(S, len(cg)), "log": r["content"] or "", "adim_turu": tur, "observation": None,
                       "arac_hata_turu": None, "prompt_tokens": r.get("prompt_eval_count") or 0, "completion_tokens": r.get("eval_count") or 0,
                       "finish_reason": r.get("done_reason"), "hata": r.get("hata"), "obs_kesildi": False, "israf_cikti_token_tahmini": 0})
            sat.append({"id": r["id"], "gold": r["gold"], "split": "val300", "seed_S": S, "cagrilar": cg, "pred": r["pred"],
                        "cikis_yolu": "generate_finish" if tur == "generate" else "parse_finish", "generate_kullanildi": tur == "generate",
                        "final_output": r["content"], "cikarma_kurali": "parse_finish:" + str(r["cikarma_kurali"]), "hata": None,
                        "kayit_denetim": []})
        d = WS / KURU / "sahte" / f"h09_s{S}"
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "predictions.jsonl", "w", encoding="utf-8") as fp:
            for x in sat:
                fp.write(json.dumps(x, ensure_ascii=False) + "\n")
        (d / "SAHTE.txt").write_text("SAHTE kuru-koşu kaydı (scripts/ek_analiz_h09.py); gerçek sonuç DEĞİL.\n", encoding="utf-8")
        out.append(str(d.relative_to(WS)))
    return out


# ───────────────────────────── ana akış ─────────────────────────────
def calistir(a) -> dict:
    t0 = time.time()
    test = a.split == "test1319"
    O = {"surum": SURUM, "kip": ("KURU KOŞU (val300; SAHTE H09 kayıtları — gerçek sonuç DEĞİL)" if a.sahte_beyan else
                                "VAL ek tahlili H09 (keşifsel; Holm uygulanır ama karar vermez)") if not test else "GERÇEK (test1319, bir kez)",
         "split": a.split, "zaman": datetime.now().isoformat(timespec="seconds"), "betik_sha256": EA.sha256(Path(__file__).resolve()),
         "ek_analiz_sha256": EA.sha256(WS / "scripts/ek_analiz.py"), "k5_analiz_sha256": EA.sha256(WS / "scripts/k5_analiz.py"),
         "metrikler_sha256": EA.sha256(WS / "scripts/metrikler.py"), "on_kayit_ek_sha256": EA.sha256(ON_KAYIT_EK),
         "kart_sha256": EA.sha256(KART), "girdi": {"cot": a.cot, "sc": a.sc, "h01": a.h01, "h09": a.h09, "tot": a.tot, "h08": a.h08},
         "arac_asimetrisi": "H09 diğer kolların hiçbirinde olmayan bir hesap makinesi aracına erişir; karşılaştırma eşit koşullu değildir ve debate hakkında karar vermez."}
    # (1) regresyon
    ns = EA.k5_ns(a, str(WS / KURU))
    O5 = K.calistir(ns)
    ref = WS / ("sonuclar/k5-analiz.json" if test else "sonuclar/_kuru-kosu/k5-analiz.json")
    reg = EA.regresyon_karsilastir(O5, json.loads(ref.read_text(encoding="utf-8")))
    A = K.Analiz(ns)
    if not test:
        reg += [{"ad": "tahlil-tur1 " + x["ad"], "yeni": x["k5_analiz"], "referans": x["tahlil_tur1"], "esit": x["esit"]}
                for x in K.tahlil_dogrula(O5)]
        reg += EA.tur2_dogrula(A, {S: K.yukle_deb(WS / p, S) for S, p in enumerate(EA_TUR2["h04"])},
                               {S: K.yukle_deb(WS / p, S) for S, p in enumerate(EA_TUR2["h05"])})
    O["regresyon"] = {"referans": str(ref.relative_to(WS)), "n": len(reg), "esit": sum(x["esit"] for x in reg),
                      "esit_degil": [x for x in reg if not x["esit"]]}
    if O["regresyon"]["esit_degil"]:
        O["durum"] = "DURDU — regresyon tutmadı"
        return O
    # (2) doğrulama + (3) birim testi
    if a.dogrula:
        dv = h07_dogrula(A)
        O["dogrulama_h07"] = {"n": len(dv), "esit": sum(x["esit"] for x in dv), "esit_degil": [x for x in dv if not x["esit"]],
                              "not": "p_Holm karşılaştırılmaz (aile farklı)"}
        bt = birim_test(A)
        O["birim_test"] = {"hata": bt, "durum": "GEÇTİ" if not bt else "BAŞARISIZ"}
        if O["dogrulama_h07"]["esit_degil"] or bt:
            O["durum"] = "DURDU — doğrulama/birim test tutmadı"
            return O
    # (4) H09
    D = {S: yukle_h09(K.dizin(p), S) for S, p in enumerate(a.h09)}
    for S, d in D.items():
        assert sorted(d) == A.ids, f"h09[{S}]: id kümesi split ile aynı değil ({len(d)} ≠ {len(A.ids)})"
    ek = {}
    if a.tot:
        ek["tot"] = {S: EA.yukle_tot(K.dizin(p), S) for S, p in enumerate(a.tot)}
    if a.h08:
        ek["h08"] = {S: K.yukle_deb(K.dizin(p), S) for S, p in enumerate(a.h08)}
    O["kayitlar"] = {str(S): {x: v for x, v in K.kayit_meta(K.dizin(p)).items() if x != "cfg"} for S, p in enumerate(a.h09)}
    n = len(A.ids)
    cpp = [sum(D[S][i]["n_cagri"] for i in A.ids) / n for S in SS]
    tpp = [sum(D[S][i]["tok"] for i in A.ids) / n for S in SS]
    if test:
        kc, kt, kay = a.kc, a.kt, "§10 '(H09 ek satırı)' (val kaydından; CLI)"
    else:
        kc, kt, kay = k_c(ort(cpp)), EA.k_t(ort(tpp)), "bu val kaydından: k_c = round(çağrı/problem), k_t = round(token/problem ÷ 371.5)"
    O["k"] = {"k_c": kc, "k_t": kt, "kaynak": kay, "cagri_per_problem_seed": [r4(x) for x in cpp], "cagri_per_problem": r4(ort(cpp)),
              "token_per_problem_seed": [round(x, 1) for x in tpp], "token_per_problem": round(ort(tpp), 1), "sc_ornek_token": EA.TOK_SC}
    if test and a.val_tok:
        O["k"]["test_token_val_orani_kesifsel"] = {"oran": r4(ort(tpp) / a.val_tok), "kural": "> %25 fark → SC-k′ satırı keşifsel (kart)"}
    C = cekirdek_e3(A, D, A.ids, A.gold, kc, kt, "tam küme", ek)
    MK = mekanizma(A, D, C)
    plat, f4 = None, None
    if test and a.platinum_ids and K.dizin(a.platinum_ids).exists():
        pi = json.loads(K.dizin(a.platinum_ids).read_text(encoding="utf-8"))
        pg = json.loads(K.dizin(a.platinum_gold).read_text(encoding="utf-8")) if a.platinum_gold else {"gold": {}}
        p_ids = sorted(set(pi["ids"]) & set(A.ids))
        p_gold = {i: pg["gold"].get(i, A.gold[i]) for i in p_ids}
        plat = cekirdek_e3(A, D, p_ids, p_gold, kc, kt, "Platinum alt kümesi + Platinum etiketleri (ikincil)", ek)
        plat.pop("_ic")
        f4 = (set(A.ids) - set(p_ids)) | set(pg["gold"])
    F = bayraklar(A, D, C, MK, test, f4, kc, kt)
    KH = kurgusal_hata(A, D, C, O5)
    C.pop("_ic")
    O["tam"], O["platinum"], O["mekanizma"], O["bayraklar"], O["kurgusal_hata"] = C, plat or {"durum": "yapılamadı / val"}, MK, F, KH
    O["sinif"] = sinif(C, F) + (" [araçlı; K5 kararını değiştirmez]")
    mal = O5["maliyet"]
    O["maliyet_dogruluk_duzlemi"] = [
        {"kol": "CoT", "cagri": 1, "token": mal["CoT"]["token_per_problem"], "acc": O5["tam"]["cot_ort"]},
        {"kol": "H01", "cagri": mal["H01 (t≤1, ana)"]["cagri_per_problem"], "token": mal["H01 (t≤1, ana)"]["token_per_problem"], "acc": O5["tam"]["acc"]["H01"]["ort"]},
        {"kol": "H09 ReAct (araçlı)", "cagri": O["k"]["cagri_per_problem"], "token": O["k"]["token_per_problem"], "acc": C["acc"]["H09"]["ort"]}] + [
        {"kol": f"SC-{e['k']} (beklenen)", "cagri": e["k"], "token": round(e["k"] * mal["SC-havuz(10)"]["ornek_basina_token"], 1), "acc": e["beklenen"]}
        for e in O5["tam"]["sc_egrisi"]]
    if not test and not a.sahte_beyan:
        O["butce_kapisi_2"] = butce_kapisi(ort(tpp), ort(cpp), 20 + 3 * 1319, a.tavan)
    if test and a.val_json:
        V = json.loads(K.dizin(a.val_json).read_text(encoding="utf-8"))
        O["val_test"] = {x: {"val": V["tam"]["E3"][x]["delta_ort"], "test": C["E3"][x]["delta_ort"],
                             "isaret_ayni": (V["tam"]["E3"][x]["delta_ort"] == 0 or C["E3"][x]["delta_ort"] == 0 or
                                             math.copysign(1, V["tam"]["E3"][x]["delta_ort"]) == math.copysign(1, C["E3"][x]["delta_ort"])),
                             "fark": r4(C["E3"][x]["delta_ort"] - V["tam"]["E3"][x]["delta_ort"])} for x in ("S1", "S2", "S3")}
    O["durum"] = "TAMAM"
    O["sure_sn"] = round(time.time() - t0, 1)
    return O


EA_TUR2 = {"h04": ["runs/20261020-202502_h04_s0", "runs/20261020-203209_h04_s1", "runs/20261020-203914_h04_s2"],
           "h05": ["runs/20261020-200344_h05_s0", "runs/20261020-200529_h05_s1", "runs/20261020-200731_h05_s2"]}


def f_(x, nd=2, isaret=True):
    return EA.f(x, nd, isaret)


def md_yaz(O: dict) -> str:
    L = [f"# EK analiz — H09 ReAct (araçlı), Aile E3 — {O['kip']}", "",
         f"*{SURUM} · {O['zaman']} · split `{O['split']}` · betik `{O['betik_sha256'][:16]}…` · ek_analiz `{O['ek_analiz_sha256'][:16]}…`*", "",
         f"**Araç asimetrisi:** {O['arac_asimetrisi']}", "",
         f"## 1. Regresyon: **{O['regresyon']['esit']}/{O['regresyon']['n']} eşit** (`{O['regresyon']['referans']}`)"]
    if "dogrulama_h07" in O:
        L += [f"- Doğrulama (H07 kolu → E3 makinesi, tahlil-ek-val-h07.json): **{O['dogrulama_h07']['esit']}/{O['dogrulama_h07']['n']} eşit** "
              f"(p_Holm karşılaştırılmaz: aile farklı) · birim test: **{O['birim_test']['durum']}**"]
    if O.get("durum") != "TAMAM":
        L += ["", f"Durum: **{O.get('durum')}**"] + [f"- {x}" for x in (O["regresyon"]["esit_degil"] + O.get("dogrulama_h07", {}).get("esit_degil", []))[:30]]
        return "\n".join(L) + "\n"
    C, k = O["tam"], O["k"]
    L += ["", f"## 2. Doğruluk (3 seed; n = {C['n']})", "", "| kol | seed | ort ± std |", "|---|---|---|"]
    L += [f"| {a} | {', '.join(f_(x, 2, False) for x in v['seed'])} | {f_(v['ort'], 2, False)} ± {f_(v['std'], 2, False)} |" for a, v in C["acc"].items()]
    L += ["", f"k eşleşmesi: **k_c = {k['k_c']}, k_t = {k['k_t']}** ({k['kaynak']}); çağrı/problem {k['cagri_per_problem']} (seed {k['cagri_per_problem_seed']}), "
          f"token/problem {k['token_per_problem']} (seed {k['token_per_problem_seed']})."]
    hdr = ["| satır | kol acc (ort) | Δ ort (puan) | Δ seed | b/c (W→C/C→W) seed | p_Holm (aile) / p_cc seed | %95 GA (problem) | lehte/aleyhte anlamlı seed |",
           "|---|---|---|---|---|---|---|---|"]
    L += ["", "## 3. Aile E3 (m = 3, Holm seed içinde)", ""] + hdr + [EA.satir(C["E3"][x]) for x in ("S1", "S2", "S3")]
    L += ["", "## 4. İkincil satırlar (düzeltmesiz, keşifsel)", ""] + hdr + [EA.satir(v) for v in C["ikincil"].values()]
    L += ["", f"## 5. Sınıf (tanımlayıcı): **{O['sinif']}**", ""]
    b = O["bayraklar"]
    L += [f"## 6. Görülmemiş-iyi / mekanik: bayrak {b['var_listesi'] or 'yok'} · F1 {b['F1']['deger']} · F2 {f_(b['F2']['deger'])} · "
          f"F5 {b['F5']['n_problem']} (eşik {b['F5']['esik']}) · F6 {'İHLAL' if b['F6']['var'] else 'temiz'} · kart {b['kart']}", ""]
    L += ["## 7. Mekanizma (seed başına)", "", "| seed | çağrı/problem ort (medyan, p90, maks) | token/problem | araç kullanım | geçerli gözlem | araç hata | "
          "ayrıştırma hatası | adım sınırı (acc) | çıkış yolu | boxed | gözlem=gold ∧ yanlış | fiilen araçsız n (acc) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for S in SS:
        m = O["mekanizma"][str(S)]
        c = m["cagri_per_problem"]
        L.append(f"| {S} | {c['ort']} ({c['medyan']}, {c['p90']}, {c['maks']}) | {m['token_per_problem']['ort']} | {m['arac_kullanim_orani']} | "
                 f"{m['gecerli_gozlem_problem_orani']} | {m['arac_hata_orani']} | {m['ayristirma_hatasi_orani']} | {m['adim_siniri_orani']} ({m['acc_generate_dilimi']}) | "
                 f"{m['cikis_yolu']} | {m['boxed_final_orani']} | {m['gozlem_gold_karar_yanlis'][0]}/{m['gozlem_gold_karar_yanlis'][1]} | "
                 f"{m['fiilen_aracsiz']['n']} ({m['fiilen_aracsiz']['acc']}) |")
    kh = O["kurgusal_hata"]
    L += ["", f"## 8. Kurgusal hata (§11.6): H09 H-1 {f_(kh['H09_toplam']['h1_oran'], 2, False)} ({kh['H09_toplam']['h1'][0]}/{kh['H09_toplam']['h1'][1]}), "
          f"H-1b {f_(kh['H09_toplam']['h1b_oran'], 2, False)}; CoT tabanı H-1 {f_(kh['CoT_taban']['h1_oran'], 2, False)}. *{kh['not']}*"]
    if "butce_kapisi_2" in O:
        bk = O["butce_kapisi_2"]
        L += ["", f"## 9. Bütçe kapısı 2: P = {bk['P']} (tavan {bk['tavan']}) → **{bk['karar']}**; c̄ = {bk['c_olculen']:.3f}, "
              f"kalan {bk['kalan_h09_problem_kosusu']}, bekleyen ek-test {bk['bekleyen_ek_test_cagri']}. {bk['not']}"]
    if "val_test" in O:
        L += ["", "## 10. val → test", "", "| satır | val Δ | test Δ | fark |", "|---|---|---|---|"]
        L += [f"| {x} | {f_(v['val'])} | {f_(v['test'])} | {f_(v['fark'])} |" for x, v in O["val_test"].items()]
    L += ["", f"*Süre {O['sure_sn']} s. Hiçbir H09 sonucu K5 kararını, tez cümlesini ya da E1/E2 sınıflarını değiştirmez.*"]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=("val300", "test1319"), default="val300")
    ap.add_argument("--cot", nargs=3, default=VAL["cot"]); ap.add_argument("--sc", nargs=3, default=VAL["sc"])  # noqa: E702
    ap.add_argument("--h01", nargs=3, default=VAL["h01"])
    ap.add_argument("--h09", nargs=3); ap.add_argument("--tot", nargs=3); ap.add_argument("--h08", nargs=3)  # noqa: E702
    ap.add_argument("--kc", type=int); ap.add_argument("--kt", type=int); ap.add_argument("--val-tok", type=float)  # noqa: E702
    ap.add_argument("--val-json", default=None)
    ap.add_argument("--platinum-ids", default="data/splits/test_platinum_ids.json")
    ap.add_argument("--platinum-gold", default="data/splits/test_platinum_gold.json")
    ap.add_argument("--tavan", type=int, default=TAVAN)
    ap.add_argument("--cikti", default="sonuclar")
    ap.add_argument("--dogrula", action="store_true", help="H07 doğrulaması + birim testi (val)")
    ap.add_argument("--sahte-beyan", action="store_true")
    ap.add_argument("--kuru-kosu", action="store_true", help="sahte H09 kayıtları üret + doğrula + uçtan uca (val)")
    a = ap.parse_args()
    test = a.split == "test1319"
    if a.kuru_kosu:
        if test:
            print("[h09-analiz] RED: kuru koşu yalnız val300", file=sys.stderr); return 2  # noqa: E702
        if (WS / KURU / "sahte").exists():
            shutil.rmtree(WS / KURU / "sahte")
        a.h09, a.tot, a.h08 = sahte_h09(), VAL["tot"], VAL["h08"]
        a.dogrula, a.sahte_beyan, a.cikti = True, True, KURU
    cikti = K.dizin(a.cikti)
    if test:
        if not KILIT.exists():
            print(f"[h09-analiz] RED: test kilidi kapalı ({KILIT} yok)", file=sys.stderr); return 2  # noqa: E702
        if (cikti / "ek-analiz-h09.json").exists():
            print("[h09-analiz] RED: H09 test analizi zaten koşulmuş (bir kez)", file=sys.stderr); return 2  # noqa: E702
        if a.kc is None or a.kt is None:
            print("[h09-analiz] RED: test kipinde --kc ve --kt (val'den, §10 H09 ek satırı) zorunlu", file=sys.stderr); return 2  # noqa: E702
        if a.cot == VAL["cot"] or a.sc == VAL["sc"] or a.h01 == VAL["h01"]:
            print("[h09-analiz] RED: test kipinde --cot/--sc/--h01 K5 birleşik test kayıtları verilmeli", file=sys.stderr); return 2  # noqa: E702
        a.platinum_ids = a.platinum_ids if K.dizin(a.platinum_ids).exists() else None
    else:
        a.platinum_ids = None
        if a.sahte_beyan and "_kuru-kosu-ek" not in str(cikti):
            print("[h09-analiz] RED: sahte/kuru çıktı sonuclar/_kuru-kosu-ek altında olmalı", file=sys.stderr); return 2  # noqa: E702
    if not a.h09:
        print("[h09-analiz] RED: --h09 (3 dizin) gerekli (ya da --kuru-kosu)", file=sys.stderr); return 2  # noqa: E702
    cikti.mkdir(parents=True, exist_ok=True)
    O = EA.jnorm(calistir(a))
    on = "ek-analiz-h09" if test else ("ek-analiz-h09-kuru" if a.sahte_beyan else "ek-analiz-h09-val")
    (cikti / f"{on}.json").write_text(json.dumps(O, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (cikti / f"{on}.md").write_text(md_yaz(O), encoding="utf-8")
    print(f"[h09-analiz] {O['kip']} · regresyon {O['regresyon']['esit']}/{O['regresyon']['n']}"
          + (f" · H07 doğrulama {O['dogrulama_h07']['esit']}/{O['dogrulama_h07']['n']} · birim {O['birim_test']['durum']}" if "dogrulama_h07" in O else "")
          + f" · durum {O.get('durum')} → {cikti}/{on}.json")
    for x in (O["regresyon"]["esit_degil"] + O.get("dogrulama_h07", {}).get("esit_degil", []))[:20]:
        print(f"   ✗ {x['ad']}: yeni {x['yeni']} · referans {x['referans']}")
    if O.get("durum") == "TAMAM" and not test:
        print(f"[h09-analiz] k_c={O['k']['k_c']} k_t={O['k']['k_t']} · sınıf (val/kuru, karar değil): {O['sinif']}"
              + (f" · bütçe kapısı 2: P={O['butce_kapisi_2']['P']} → {O['butce_kapisi_2']['karar']}" if "butce_kapisi_2" in O else ""))
    return 0 if O.get("durum") == "TAMAM" else 3


if __name__ == "__main__":
    sys.exit(main())
