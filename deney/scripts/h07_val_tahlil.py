#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
h07_val_tahlil.py — H07 (ToT) VAL ek tahlili, YALNIZ Aile E1 (on-kayit-ek §4–§7, val karşılıkları; keşifsel).
LLM çağrısı YOK. Neden ayrı betik: ek_analiz.py val kipi --h04t ve --h08 kayıtlarını ZORUNLU ister; H08 val s0/s1
koşumları HTTP 402 (API bütçesi) nedeniyle GEÇERSİZ (deney-gunlugu arıza tablosu, 2026-10-21 18:15). Bu betik
ek_analiz.py / k5_analiz.py fonksiyonlarını DEĞİŞTİRMEDEN import eder ve yalnız E1 + ToT satırlarını hesaplar:
  (1) regresyon (ek_analiz adım 1 aynısı: K5 kuru referansı + tahlil-tur1 + tahlil-tur2) — tutmazsa rc=3;
  (2) Q1 ToT − CoT, Q2 H01 − ToT, Q3 ToT − SC-k_t kanonik (Holm seed içinde, m=3; val'de karar vermez);
      ikincil: ToT − SC-1 (kanonik/beklenen), ToT − beklenen SC-k_t, H02 − ToT, ToT − H01 (C→W/W→C ToT bakışıyla);
  (3) mekanizma (ek_analiz.mekanizma ToT dalı aynısı), bayraklar (ek_analiz.bayraklar ToT dalı aynısı), sınıf;
  (4) kararlı-doğru 286 bozulma, kurtarılabilir 12 / kararsız 11 W→C, temiz-val (n=293/298), çıkarıcı denetimi;
  (5) H-1/H-1b ToT (metrikler.py DONMUŞ; baglam=None), CoT tabanı regresyondan; maliyet.
Kullanım (WS kökünden): env/.venv/bin/python -I scripts/h07_val_tahlil.py
Çıktı: sonuclar/tahlil-ek-val-h07.json (md elle yazılır, sayılar bu json'dan).
"""
from __future__ import annotations

import argparse
import json
import random
import re
import statistics as st
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import ek_analiz as EA  # noqa: E402
import tahlil_tur1 as T1  # noqa: E402

K, M, H = EA.K, EA.M, EA.H
dogru_mu = EA.dogru_mu
SS = EA.SS
r4, ort = EA.r4, EA.ort

COT = ["runs/20261020-155536_baseline_s0", "runs/20261020-155711_baseline_s1", "runs/20261020-155855_baseline_s2"]
SC = ["runs/20261020-160044_sc-havuz_s9", "runs/20261020-161833_sc-havuz_s10", "runs/20261020-163633_sc-havuz_s11"]
H01 = ["runs/20261020-173927_h01_s0", "runs/20261020-175504_h01_s1", "runs/20261020-181112_h01_s2"]
TOT = ["runs/20261021-180754_h07-tot_s0", "runs/20261021-180940_h07-tot_s1", "runs/20261021-181204_h07-tot_s2"]


def main() -> int:
    a = argparse.Namespace(split="val300", cot=COT, sc=SC, h01=H01, platinum_ids=None, platinum_gold=None,
                           cikti="sonuclar/_kuru-kosu-ek", tur2_h04=["runs/20261020-202502_h04_s0", "runs/20261020-203209_h04_s1", "runs/20261020-203914_h04_s2"],
                           tur2_h05=["runs/20261020-200344_h05_s0", "runs/20261020-200529_h05_s1", "runs/20261020-200731_h05_s2"])
    O = {"surum": "h07-val-tahlil-v1", "kip": "VAL ek tahlili, yalnız E1 (keşifsel; Holm uygulanır ama karar vermez)",
         "betik_sha256": EA.sha256(Path(__file__).resolve()), "ek_analiz_sha256": EA.sha256(WS / "scripts/ek_analiz.py"),
         "k5_analiz_sha256": EA.sha256(WS / "scripts/k5_analiz.py"), "metrikler_sha256": EA.sha256(WS / "scripts/metrikler.py"),
         "girdi": {"cot": COT, "sc": SC, "h01": H01, "tot": TOT}}
    # (1) regresyon — ek_analiz.calistir adım 1 ile aynı
    ns = EA.k5_ns(a, a.cikti)
    O5 = K.calistir(ns)
    ref_yol = WS / "sonuclar/_kuru-kosu/k5-analiz.json"
    reg = EA.regresyon_karsilastir(O5, json.loads(ref_yol.read_text(encoding="utf-8")))
    reg += [{"ad": "tahlil-tur1 " + x["ad"], "yeni": x["k5_analiz"], "referans": x["tahlil_tur1"], "esit": x["esit"]}
            for x in K.tahlil_dogrula(O5)]
    A = K.Analiz(ns)
    h04v = {S: K.yukle_deb(WS / p, S) for S, p in enumerate(a.tur2_h04)}
    h05v = {S: K.yukle_deb(WS / p, S) for S, p in enumerate(a.tur2_h05)}
    reg += EA.tur2_dogrula(A, h04v, h05v)
    O["regresyon"] = {"n": len(reg), "esit": sum(x["esit"] for x in reg), "esit_degil": [x for x in reg if not x["esit"]]}
    print(f"[h07] regresyon {O['regresyon']['esit']}/{O['regresyon']['n']}")
    if O["regresyon"]["esit_degil"]:
        (WS / "sonuclar/tahlil-ek-val-h07.json").write_text(json.dumps(EA.jnorm(O), ensure_ascii=False, indent=1), encoding="utf-8")
        return 3
    ids, gold, n = A.ids, A.gold, len(A.ids)
    T = {S: EA.yukle_tot(WS / p, S) for S, p in enumerate(TOT)}
    for S in SS:
        assert sorted(T[S]) == ids
    O["kayitlar"] = {str(S): {x: v for x, v in K.kayit_meta(WS / p).items() if x != "cfg"} for S, p in enumerate(TOT)}
    # k
    tok_seed = [sum(x["gir"] + x["cik"] for x in T[S].values()) / n for S in SS]
    tok = ort(tok_seed)
    kt = EA.k_t(tok)
    O["k"] = {"k_c": 1, "k_t": kt, "token_per_problem": round(tok, 1), "token_seed": [round(x, 1) for x in tok_seed],
              "kural": "round(val ToT token/problem ÷ 371.5) ∈ [1,30] (on-kayit-ek §0)", "sc_ornek_token": EA.TOK_SC}
    boot = K.Boot(n)
    cot = {S: A.dog(A.k_cot(S), gold, ids) for S in SS}
    h01 = {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS}
    h02 = {S: A.dog(A.k_h02(S)[0], gold, ids) for S in SS}
    tot = {S: {i: dogru_mu(T[S][i]["pred"], gold[i]) for i in ids} for S in SS}
    ks = sorted({1, kt})
    kan = {k: {S: A.sc_kan(S, k, gold, ids) for S in SS} for k in ks}
    bek = {k: A.sc_bek_problem(k, gold, ids) for k in ks}
    E1 = {"Q1": A.kiyas("ToT − CoT", tot, cot, ids, boot, "E1 birincil"),
          "Q2": A.kiyas("H01 − ToT", h01, tot, ids, boot, "E1 birincil (lehte = H01 iyi)"),
          "Q3": A.kiyas(f"ToT − SC-{kt} kanonik (eşit token)", tot, kan[kt], ids, boot, "E1 birincil")}
    EA.holm_uygula(E1, A)
    ik = {"ToT_vs_SC1": A.kiyas("ToT − SC-1 kanonik (eşit çağrı)", tot, kan[1], ids, boot, "ikincil"),
          "ToT_vs_SC1_beklenen": A.kiyas("ToT − beklenen SC-1", tot, bek[1], ids, boot, "ikincil"),
          "ToT_vs_SCkt_beklenen": A.kiyas(f"ToT − beklenen SC-{kt}", tot, bek[kt], ids, boot, "ikincil"),
          "H02_vs_ToT": A.kiyas("H02 − ToT", h02, tot, ids, boot, "ikincil"),
          "ToT_vs_H01": A.kiyas("ToT − H01 (C→W/W→C ToT bakışıyla; Q2'nin aynası)", tot, h01, ids, boot, "ikincil")}
    acc = {ad: {"seed": [r4(ort(int(d[S][i]) for i in ids)) for S in SS]}
           for ad, d in (("CoT", cot), ("H01", h01), ("H02", h02), ("ToT", tot), *((f"SC-{k}", kan[k]) for k in ks))}
    for v in acc.values():
        v["ort"], v["std"] = r4(ort(v["seed"])), r4(K.std(v["seed"]))
    O["acc"], O["E1"], O["ikincil"] = acc, E1, ik
    # (3) mekanizma — ek_analiz.mekanizma ToT dalı aynısı (+ kural dağılımı, p90, duvar)
    MK = {}
    for S in SS:
        TS, cs = T[S], A.cot[S]
        u = [i for i in ids if TS[i]["uzman_uyum"]]
        d = [i for i in ids if not TS[i]["uzman_uyum"]]
        cm, tm = st.median(cs[i]["cik"] for i in ids), st.median(TS[i]["cik"] for i in ids)
        kur = {}
        for i in ids:
            kur[str(TS[i]["kural"])] = kur.get(str(TS[i]["kural"]), 0) + 1
        cik = sorted(TS[i]["cik"] for i in ids)
        MK[S] = {"uzman_uyum_orani": r4(len(u) / n), "n_uyumsuz": len(d),
                 "acc_uzman_uyumlu": r4(ort(dogru_mu(TS[i]["pred"], gold[i]) for i in u)),
                 "acc_uzman_uyumsuz": r4(ort(dogru_mu(TS[i]["pred"], gold[i]) for i in d)),
                 "boxed_orani": r4(sum(str(TS[i]["kural"]).startswith("boxed") for i in ids) / n), "kural_dagilim": kur,
                 "none_orani": r4(sum(TS[i]["pred"] is None for i in ids) / n),
                 "kirpildi_orani": r4(sum(TS[i]["kirp"] for i in ids) / n), "kirpildi_ids": [i for i in ids if TS[i]["kirp"]],
                 "kirpildi_dogru": [dogru_mu(TS[i]["pred"], gold[i]) for i in ids if TS[i]["kirp"]],
                 "kalici_hata": sum(TS[i]["hata"] is not None for i in ids),
                 "cikti_medyan": tm, "cot_cikti_medyan": cm, "cikti_medyan_orani_vs_cot": r4(tm / cm) if cm else None,
                 "cikti_p90": cik[int(0.9 * n) - 1], "cikti_gt1000_orani": r4(sum(x > 1000 for x in cik) / n),
                 "ayrilma_ifadesi_orani": r4(sum(bool(re.search(r"\b(leave|leaves|left the)\b", TS[i]["content"], re.I)) for i in ids) / n),
                 "ortak_yanlis_cevap_vs_cot": sum((not tot[S][i]) and (not cot[S][i]) and TS[i]["pred"] is not None
                                                  and cs[i]["pred"] is not None and abs(float(TS[i]["pred"]) - float(cs[i]["pred"])) < 1e-6
                                                  for i in ids),
                 "ikisi_yanlis_n": sum((not tot[S][i]) and (not cot[S][i]) for i in ids),
                 "duvar_sn": O["kayitlar"][str(S)].get("duvar")}
    O["mekanizma"] = MK
    # çıkarıcı denetimi: pred == son \boxed{} içeriği mi (tüm kayıtlar); W→C vaka listesi + 10 rastgele
    bx = re.compile(r"\\boxed\{([^{}]*)\}")
    uyusmaz = []
    for S in SS:
        for i in ids:
            m = bx.findall(T[S][i]["content"])
            if m and T[S][i]["pred"] is not None:
                try:
                    v = float(m[-1].replace(",", "").replace("$", "").strip())
                    if abs(v - float(T[S][i]["pred"])) > 1e-6:
                        uyusmaz.append((S, i, m[-1], T[S][i]["pred"]))
                except ValueError:
                    uyusmaz.append((S, i, m[-1], T[S][i]["pred"]))
    n_boxed_coklu = sum(len(bx.findall(T[S][i]["content"])) > 1 for S in SS for i in ids)
    rng = random.Random(20261023)
    ornek10 = [(S, i) for S, i in rng.sample([(S, i) for S in SS for i in ids], 10)]
    O["cikarici_denetimi"] = {"pred_ne_son_boxed_n": len(uyusmaz), "uyusmaz": uyusmaz[:20], "coklu_boxed_yanit_n": n_boxed_coklu,
                              "rastgele10": [{"S": S, "id": i, "gold": gold[i], "pred": T[S][i]["pred"],
                                              "son_boxed": (bx.findall(T[S][i]["content"]) or [None])[-1]} for S, i in ornek10],
                              "wc_vakalar": [{"S": S, "id": i, "gold": gold[i], "tot_pred": T[S][i]["pred"], "cot_pred": A.cot[S][i]["pred"],
                                              "son_boxed": (bx.findall(T[S][i]["content"]) or [None])[-1],
                                              "kuyruk": T[S][i]["content"][-240:]} for S in SS for i in E1["Q1"]["seed"][S]["w_c_ids"]],
                              "sizinti_hash4_icerik": sum("####" in T[S][i]["content"] for S in SS for i in ids)}
    # (3b) bayraklar — ek_analiz.bayraklar ToT dalı aynısı (val)
    c30 = {i: sum(dogru_mu(p, gold[i]) for p in H.kanonik_dizi(A.havuz, 0, i)) for i in ids}
    hic = [i for i in ids if c30[i] == 0 and not any(cot[S][i] for S in SS)]
    scd = {r["ad"]: r["delta_ort"] for r in (ik["ToT_vs_SC1"], E1["Q3"], ik["ToT_vs_SC1_beklenen"], ik["ToT_vs_SCkt_beklenen"])}
    P1 = E1["Q1"]
    f5 = sorted({i for i in hic for S in SS if tot[S][i]})
    F = {"F1": {"var": any(v > EA.ESIK["F1"] for v in scd.values()), "deger": scd, "esik": EA.ESIK["F1"]},
         "F2": {"var": P1["delta_ort"] > EA.ESIK["F2"], "deger": P1["delta_ort"], "esik": EA.ESIK["F2"]},
         "F4": {"var": None, "durum": "val'de yapılamaz (Platinum yalnız test)"},
         "F5": {"var": len(f5) >= EA.ESIK["H07_F5_val"], "n_problem": len(f5), "ids": f5, "esik": EA.ESIK["H07_F5_val"],
                "n_havuz_ve_cot_disi": len(hic), "havuz_ve_cot_disi_ids": hic}}
    none_m = max(MK[S]["none_orani"] for S in SS); len_m = max(MK[S]["kirpildi_orani"] for S in SS)  # noqa: E702
    kal = sum(MK[S]["kalici_hata"] for S in SS)
    F["F6"] = {"son_karar_none_maks": none_m, "none_ihlal": none_m > EA.ESIK["tot_none"], "kirpildi_maks": len_m,
               "kirpildi_ihlal": len_m > EA.ESIK["length"], "kalici_hata": kal, "kalici_ihlal": kal > 0,
               "sizinti_ihlal": O["cikarici_denetimi"]["sizinti_hash4_icerik"] > 0}
    F["F6"]["var"] = any(v for k, v in F["F6"].items() if k.endswith("_ihlal"))
    F["kart"] = {"ToT_CoT_>+4": P1["delta_ort"] > EA.ESIK["H07_tot_cot"], "val_ToT_CoT_>+2.34": P1["delta_ort"] > EA.ESIK["val_oracle"]}
    F["var_listesi"] = [k for k in ("F1", "F2", "F4", "F5", "F6") if F[k].get("var")] + [k for k, v in F["kart"].items() if v is True]
    O["bayraklar"] = F
    h07 = ("ToT CoT'tan güçlü" if P1["n_seed_lehte_anlamli"] >= 2 else
           "ToT CoT'tan zayıf" if P1["n_seed_aleyhte_anlamli"] >= 2 else "ayırt edilemez")
    O["sinif_val_kesifsel"] = h07 + (" (teşhisli: bayrak " + ", ".join(F["var_listesi"]) + ")" if F["var_listesi"] else "")
    # (4) kümeler
    kararli = [i for i in ids if all(cot[S][i] for S in SS)]
    O["kumeler"] = {
        "kararli_dogru_n": len(kararli),
        "kararli_bozulma_seed": [sum(not tot[S][i] for i in kararli) for S in SS],
        "kararli_bozulma_ids": {S: [i for i in kararli if not tot[S][i]] for S in SS},
        "kararli_bozulma_h01_seed": [sum(not h01[S][i] for i in kararli) for S in SS],
        "kurtarilabilir12_wc_vs_cot": [sum((not cot[S][i]) and tot[S][i] for i in T1.KURTARILABILIR12) for S in SS],
        "kurtarilabilir12_cw_vs_cot": [sum(cot[S][i] and not tot[S][i] for i in T1.KURTARILABILIR12) for S in SS],
        "kurtarilabilir12_tot_dogru": [sum(tot[S][i] for i in T1.KURTARILABILIR12) for S in SS],
        "kurtarilabilir12_cot_dogru": [sum(cot[S][i] for i in T1.KURTARILABILIR12) for S in SS],
        "kararsiz11_wc_vs_cot": [sum((not cot[S][i]) and tot[S][i] for i in T1.KARARSIZ11) for S in SS],
        "kararsiz11_cw_vs_cot": [sum(cot[S][i] and not tot[S][i] for i in T1.KARARSIZ11) for S in SS],
        "hata_problem_birlesik": sorted({i for S in SS for i in ids if not tot[S][i]}),
        "hata_3_3_tot": sorted(i for i in ids if not any(tot[S][i] for S in SS)),
        "cot_hic_yanlis_olmadigi_ama_tot_yanlis_n": len({i for S in SS for i in kararli if not tot[S][i]}),
    }
    for ad, haric in (("temiz_293_altin7_haric", T1.ALTIN7), ("temiz_298_guclu2_haric", T1.GUCLU2)):
        sub = [i for i in ids if i not in set(haric)]
        bt = K.Boot(len(sub))
        O["kumeler"][ad] = {k: v for k, v in A.kiyas("ToT − CoT", tot, cot, sub, bt, ad).items() if k != "seed"}
    # (5) kurgusal hata — ek_analiz.kurgusal_hata ToT dalı aynısı
    def h1_say(pairs):
        d_, y_, b_ = [0, 0], [0, 0], [0, 0]
        for soru, c, bag, ok in pairs:
            x = bool(M.h1(soru, c, baglam=bag))
            _, hat = M.h1b_aritmetik(c)
            g = d_ if ok else y_
            g[0] += int(x); g[1] += 1  # noqa: E702
            b_[0] += int(any(not z["yuvarlama"] for z in hat)); b_[1] += 1  # noqa: E702
        return {"h1_dogru": d_, "h1_yanlis": y_, "h1": [d_[0] + y_[0], d_[1] + y_[1]], "h1_oran": r4((d_[0] + y_[0]) / max(1, d_[1] + y_[1])),
                "h1_wilson": EA.wilson(d_[0] + y_[0], d_[1] + y_[1]), "h1b": b_, "h1b_oran": r4(b_[0] / max(1, b_[1])), "h1b_wilson": EA.wilson(*b_)}
    KH = {"CoT_taban": O5["gecis_mekanizma"]["H1_cot_taban"],
          "ToT": {str(S): h1_say([(A.veri[i]["question"], T[S][i]["content"], None, tot[S][i]) for i in ids]) for S in SS}}
    t_ = {"h1": [sum(KH["ToT"][str(S)]["h1"][k] for S in SS) for k in (0, 1)], "h1b": [sum(KH["ToT"][str(S)]["h1b"][k] for S in SS) for k in (0, 1)]}
    t_["h1_oran"], t_["h1b_oran"] = r4(t_["h1"][0] / t_["h1"][1]), r4(t_["h1b"][0] / t_["h1b"][1])
    t_["h1_wilson"], t_["h1b_wilson"] = EA.wilson(*t_["h1"]), EA.wilson(*t_["h1b"])
    KH["ToT_toplam"] = t_
    cw, cd = sum(P1["seed"][S]["c_cw"] for S in SS), sum(sum(cot[S].values()) for S in SS)
    wc, wd = sum(P1["seed"][S]["b_wc"] for S in SS), sum(n - sum(cot[S].values()) for S in SS)
    KH["H_ana_1_vs_CoT"] = {"C→W": [cw, cd, r4(cw / cd), EA.wilson(cw, cd)], "W→C": [wc, wd, r4(wc / wd), EA.wilson(wc, wd)]}
    KH["oracle_gap"] = "— (tek çıktı)"
    O["kurgusal_hata"] = KH
    # maliyet
    mal = O5["maliyet"]
    O["maliyet"] = {"ToT": {"cagri_per_problem": 1, "token_per_problem": round(tok, 1),
                            "girdi_per_problem": round(ort(sum(x["gir"] for x in T[S].values()) / n for S in SS), 1),
                            "cikti_per_problem": round(ort(sum(x["cik"] for x in T[S].values()) / n for S in SS), 1),
                            "duvar_sn_seed": [O["kayitlar"][str(S)].get("duvar") for S in SS]},
                    "CoT": mal["CoT"], "H01": mal["H01 (t≤1, ana)"], "H02": mal["H02"], "SC-havuz(10)": mal["SC-havuz(10)"]}
    O["maliyet"]["ToT"]["token_orani_vs_cot"] = r4(tok / mal["CoT"]["token_per_problem"])
    O["durum"] = "TAMAM"
    out = WS / "sonuclar/tahlil-ek-val-h07.json"
    out.write_text(json.dumps(EA.jnorm(O), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"[h07] {O['sinif_val_kesifsel']} → {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
