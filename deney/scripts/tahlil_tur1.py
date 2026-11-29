#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
tahlil_tur1.py — K4c Tur 1 tahlili (deney-tahlilci): H01 ön-kayıtlı metrikleri (notlar/on-kayit-metrikler.md v1.0,
hipotezler/H01.md) KAYITTAN hesaplar. LLM çağrısı YOK. Karar VERMEZ; kartın betikle denetlenen koşullarını
"kosullar" altında yazar. Ayrıca sonuclar/ablasyon.csv'yi (L0..L3) başlatır.

Kullanım (WS kökünden):
  env/.venv/bin/python -I scripts/tahlil_tur1.py
Çıktı: sonuclar/tahlil-tur1-sayilar.json, sonuclar/ablasyon.csv
Yardımcılar varyantlar/h02-h03-hesap/hesap.py'den (aynı McNemar/Wilson/SC tanımları) içe alınır.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
_spec = importlib.util.spec_from_file_location("hesap", WS / "varyantlar/h02-h03-hesap/hesap.py")
H = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(H)  # noqa: E702
import metrikler as M  # noqa: E402

H01_RUNS = {0: "runs/20261020-173927_h01_s0", 1: "runs/20261020-175504_h01_s1", 2: "runs/20261020-181112_h01_s2"}
ALTIN7, GUCLU2 = H.ALTIN_SUPHELI, H.ALTIN_GUCLU
KARARSIZ11 = ["train-1969", "train-201", "train-2651", "train-4834", "train-5458", "train-5502", "train-5520",
              "train-5599", "train-5776", "train-6058", "train-6998"]
HEP_YANLIS3 = ["train-3515", "train-5515", "train-6286"]
KURTARILABILIR12 = sorted(set(KARARSIZ11 + HEP_YANLIS3) - set(GUCLU2))
B, RNG = 10000, 20261020


def binom_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return round(min(1.0, 2 * p), 6)


def mc(ref, var):
    m = H.mcnemar(ref, var)
    m["p_binom"] = binom_p(m["b_wc"], m["c_cw"])
    return m


def acc(d, ids=None):
    ids = ids if ids is not None else list(d)
    return sum(bool(d[i]) for i in ids) / len(ids)


def main():
    val = {}
    for s in open(WS / "data/splits/val300.jsonl", encoding="utf-8"):
        r = json.loads(s); val[r["id"]] = r["question"]
    cot_tum = H.cot_kayitlari()
    cot_raw = {S: {r["id"]: r for r in H.oku_jsonl(WS / rel / "predictions.jsonl")} for S, rel in H.COT_RUNS.items()}
    havuz = H.sc_havuzu()
    K = {S: {k["id"]: k for k in H.oku_jsonl(WS / rel / "predictions.jsonl")} for S, rel in H01_RUNS.items()}
    MJ = {S: json.load(open(WS / rel / "metrics.json")) for S, rel in H01_RUNS.items()}
    ids = sorted(K[0])
    assert all(sorted(K[S]) == ids for S in K) and len(ids) == 300
    gold = {i: K[0][i]["gold"] for i in ids}
    kararli = {i for i in ids if all(cot_tum[S][i]["dogru"] for S in cot_tum)}
    assert len(kararli) == 286
    c30 = {i: H.havuz_c30(havuz, i, gold[i]) for i in ids}

    O = {"surum": "tahlil-tur1-v1", "kaynak": {"h01": H01_RUNS, "cot": H.COT_RUNS, "sc": H.SC_RUNS}, "seed": {}}
    dt = {S: {t: {i: bool(K[S][i][f"dogru_t{t}"]) for i in ids} for t in range(3)} for S in K}
    cot = {S: {i: cot_tum[S][i]["dogru"] for i in ids} for S in K}

    for S in K:
        R = {}
        mj = MJ[S]
        R["acc"] = {f"t{t}": round(acc(dt[S][t]), 4) for t in range(3)}
        R["acc_ajan_ort"] = {f"t{t}": mj[f"val_accuracy_ajan_ort_tur{t}"] for t in range(3)}
        R["acc_cot"] = round(acc(cot[S]), 4)
        R["delta_vs_cot"] = {f"t{t}": round(acc(dt[S][t]) - acc(cot[S]), 4) for t in range(3)}
        R["mcnemar_vs_cot"] = {f"t{t}": mc(cot[S], dt[S][t]) for t in range(3)}
        R["karar_t0_t1"] = mc(dt[S][0], dt[S][1])
        R["karar_t1_t2"] = mc(dt[S][1], dt[S][2])
        # bölünme dilimine göre karar geçişleri t0→t1
        bol = {i: K[S][i]["turlar"][0]["bolunme"] for i in ids}
        R["bolunme_t0"] = {b: sum(v == b for v in bol.values()) for b in sorted(set(bol.values()))}
        R["dilim_acc"] = {}
        for ad, kume in (("oybirligi", [i for i in ids if K[S][i]["turlar"][0]["oybirligi"]]),
                         ("bolunmus", [i for i in ids if not K[S][i]["turlar"][0]["oybirligi"]])):
            R["dilim_acc"][ad] = {"n": len(kume), **{f"t{t}": round(acc(dt[S][t], kume), 4) for t in range(3)},
                                  "cot": round(acc(cot[S], kume), 4),
                                  "karar_t0_t1": {x: mc({i: dt[S][0][i] for i in kume}, {i: dt[S][1][i] for i in kume})[x]
                                                  for x in ("b_wc", "c_cw", "w_c_ids", "c_w_ids")}}
        R["ajan"] = {g: {f"{x}_{y}": mj[f"{x}_ajan_t0_t1_{g}_{y}"] for x in ("cw", "wc") for y in ("n", "payda")}
                     for g in ("tum", "oybirligi", "bolunmus")}
        R["ajan_t1_t2"] = {g: {f"{x}_{y}": mj[f"{x}_ajan_t1_t2_{g}_{y}"] for x in ("cw", "wc") for y in ("n", "payda")}
                           for g in ("tum", "oybirligi", "bolunmus")}
        # sabit kümeler
        boz = sorted(i for i in kararli if not dt[S][1][i])
        R["kararli286_bozulma"] = {"n": len(boz), "oran": round(len(boz) / 286, 4), "wilson": H.wilson(len(boz), 286), "ids": boz,
                                   "t0_ids": sorted(i for i in kararli if not dt[S][0][i]),
                                   "t2_ids": sorted(i for i in kararli if not dt[S][2][i])}
        for ad, kume in (("kurtarilabilir12", KURTARILABILIR12), ("kararsiz11", KARARSIZ11)):
            wc = [i for i in kume if not cot[S][i] and dt[S][1][i]]
            cw = [i for i in kume if cot[S][i] and not dt[S][1][i]]
            R[ad] = {"cot_yanlis": sum(not cot[S][i] for i in kume), "wc_vs_cot": len(wc), "wc_ids": wc,
                     "cw_vs_cot": len(cw), "cw_ids": cw, "h01_dogru": sum(dt[S][1][i] for i in kume),
                     "t0_dogru": sum(dt[S][0][i] for i in kume), "cot_dogru": sum(cot[S][i] for i in kume)}
        # maliyet-eşleşmiş SC
        kc = H.yuvarla(mj["cagri_per_problem_ana"]); kt = min(30, H.yuvarla(mj["token_per_problem_ana"] / H.TOKEN_PER_ORNEK_SC))
        kc2 = H.yuvarla(mj["cagri_per_problem"]); kt2 = min(30, H.yuvarla(mj["token_per_problem"] / H.TOKEN_PER_ORNEK_SC))
        R["sc"] = {"t1_cagri": H.sc_kiyas("h01", dt[S][1], havuz, S, kc, ids, gold),
                   "t1_token": H.sc_kiyas("h01", dt[S][1], havuz, S, kt, ids, gold),
                   "t2_cagri": H.sc_kiyas("h01", dt[S][2], havuz, S, kc2, ids, gold),
                   "t2_token": H.sc_kiyas("h01", dt[S][2], havuz, S, kt2, ids, gold),
                   "t0_sc3": H.sc_kiyas("h01t0", dt[S][0], havuz, S, 3, ids, gold)}
        for kk in R["sc"].values():
            kk["mcnemar_vs_kanonik"]["p_binom"] = binom_p(kk["mcnemar_vs_kanonik"]["b_wc"], kk["mcnemar_vs_kanonik"]["c_cw"])
        # kırpılma, None, uyum, oracle, maliyet
        R["kirpilma"] = {f"t{t}": sum(a["finish_reason"] == "length" for i in ids for a in K[S][i]["turlar"][t]["ajanlar"]) for t in range(3)}
        R["kirpilma_ids_t0"] = sorted({i for i in ids for a in K[S][i]["turlar"][0]["ajanlar"] if a["finish_reason"] == "length"})
        R["none_son_karar"] = sum(K[S][i]["karar_cogunluk_t1"] is None for i in ids)
        R["uyum"] = {x: mj.get(x) for x in ("uyum_orani_t1", "uyum_payda_t1", "azinlik_uyum_orani_t1", "azinlik_uyum_payda_t1",
                                         "uyum_orani_t2", "azinlik_uyum_orani_t2", "azinlik_uyum_payda_t2")}
        orc = [i for i in ids if any(a["dogru"] for t in range(3) for a in K[S][i]["turlar"][t]["ajanlar"])]
        R["oracle"] = {"oran": round(len(orc) / 300, 4), "gap_t1": round(len(orc) / 300 - acc(dt[S][1]), 4)}
        R["maliyet"] = {x: mj[x] for x in ("cagri_per_problem", "cagri_per_problem_ana", "token_per_problem", "token_per_problem_ana",
                                            "girdi_token_per_problem", "cikti_token_per_problem", "sure_sn", "n_429", "n_yeniden_deneme",
                                            "maks_girdi_token", "maks_cikti_token")}
        R["maliyet"]["cot_token_per_problem"] = round(sum(cot_tum[S][i]["token"] for i in ids) / 300, 2)
        R["k_eslesme"] = {"k_c_t1": kc, "k_t_t1": kt, "k_c_t2": kc2, "k_t_t2": kt2}
        # temiz-val
        R["temiz_val"] = {f"t{t}": H.temiz_deltalar(dt[S][t], cot[S]) for t in (0, 1)}
        # görülmemiş-iyi denetimi
        mvc = R["mcnemar_vs_cot"]["t1"]
        R["gorulmemis"] = {
            "wc_altin7": [i for i in mvc["w_c_ids"] if i in ALTIN7], "wc_guclu2": [i for i in mvc["w_c_ids"] if i in GUCLU2],
            "h01_dogru_c30_sifir": [i for i in ids if dt[S][1][i] and c30[i] == 0],
            "herhangi_ajan_dogru_c30_sifir": sorted({i for i in ids if c30[i] == 0 and any(a["dogru"] for t in range(3) for a in K[S][i]["turlar"][t]["ajanlar"])}),
            "du_mesaji_kare_isareti": sum("####" in (a.get("du_mesaji") or "") for i in ids for t in (1, 2) for a in K[S][i]["turlar"][t]["ajanlar"]),
        }
        # H-1 / H-1b (Solver content; t≥1'de baglam = kendi önceki content'leri + Du mesajı)
        h1 = {}
        for t in range(3):
            say = {"dogru": [0, 0], "yanlis": [0, 0]}; h1b = [0, 0]
            for i in ids:
                for a in K[S][i]["turlar"][t]["ajanlar"]:
                    j = int(a["j"])
                    bag = None
                    if t >= 1:
                        bag = "\n".join([K[S][i]["turlar"][u]["ajanlar"][j]["content"] or "" for u in range(t)] + [a.get("du_mesaji") or ""])
                    g = "dogru" if a["dogru"] else "yanlis"
                    say[g][0] += int(bool(M.h1(val[i], a["content"] or "", baglam=bag))); say[g][1] += 1
                    _, hat = M.h1b_aritmetik(a["content"] or "")
                    h1b[0] += int(any(not x["yuvarlama"] for x in hat)); h1b[1] += 1
            h1[f"t{t}"] = {"h1_dogru": say["dogru"], "h1_yanlis": say["yanlis"],
                           "h1_oran": round((say["dogru"][0] + say["yanlis"][0]) / (say["dogru"][1] + say["yanlis"][1]), 4),
                           "h1b": h1b, "h1b_oran": round(h1b[0] / h1b[1], 4)}
        R["H1"] = h1
        O["seed"][S] = R

    # bit-bit aynılık / seed çakışması
    ozdes = {}
    for S in K:
        ozdes[f"t0j0_vs_cot_s{S}"] = sum((K[S][i]["turlar"][0]["ajanlar"][0]["content"] or "") == (cot_raw[S][i].get("content") or "") for i in ids)
    for a_, b_ in ((0, 1), (0, 2), (1, 2)):
        ozdes[f"t0j0_s{a_}_vs_s{b_}"] = sum(K[a_][i]["turlar"][0]["ajanlar"][0]["content"] == K[b_][i]["turlar"][0]["ajanlar"][0]["content"] for i in ids)
        ozdes[f"dogru_vektor_t1_s{a_}_eq_s{b_}"] = all(dt[a_][1][i] == dt[b_][1][i] for i in ids)
    tum_seed = [int(a["seed"]) for S in K for i in ids for t in range(3) for a in K[S][i]["turlar"][t]["ajanlar"]]
    yasak = {0, 1, 2} | {h * 1000 + x for h in (9, 10, 11) for x in range(10)}
    O["denetim"] = {"ozdes_content": ozdes, "seed_cakisma": len(set(tum_seed) & yasak), "seed_tekil": len(set(tum_seed)),
                    "seed_beklenen_tekil": 27}
    # CoT H-1 tabanı (900 yanıt)
    s1, s1b = [0, 0], [0, 0]
    for S in cot_raw:
        for i in ids:
            c = cot_raw[S][i].get("content") or ""
            s1[0] += int(bool(M.h1(val[i], c))); s1[1] += 1
            _, hat = M.h1b_aritmetik(c); s1b[0] += int(any(not x["yuvarlama"] for x in hat)); s1b[1] += 1
    O["H1_cot_taban"] = {"h1": s1, "h1_oran": round(s1[0] / s1[1], 4), "h1b": s1b, "h1b_oran": round(s1b[0] / s1b[1], 4)}

    # bootstrap (problem; ve iki düzeyli) Δ = ort_S[acc_var − acc_ref]
    rng = random.Random(RNG)
    idx = list(range(300))
    def mat(dd):
        return {S: [int(dd[S][i]) for i in ids] for S in K}
    karsilastirmalar = {
        "t1_vs_cot": (mat({S: dt[S][1] for S in K}), mat(cot)),
        "t0_vs_cot": (mat({S: dt[S][0] for S in K}), mat(cot)),
        "t2_vs_cot": (mat({S: dt[S][2] for S in K}), mat(cot)),
        "t1_vs_t0": (mat({S: dt[S][1] for S in K}), mat({S: dt[S][0] for S in K})),
        "t2_vs_t1": (mat({S: dt[S][2] for S in K}), mat({S: dt[S][1] for S in K})),
    }
    for ad, kt in (("t1_vs_sc_cagri", "t1_cagri"), ("t1_vs_sc_token", "t1_token")):
        ref = {}
        for S in K:
            k = O["seed"][S]["sc"][kt]["k"]
            ref[S] = H.sc_kanonik(havuz, S, k, ids, gold)
        karsilastirmalar[ad] = (mat({S: dt[S][1] for S in K}), mat(ref))
    bs = {}
    for ad, (V, Rf) in karsilastirmalar.items():
        d = {S: [V[S][x] - Rf[S][x] for x in idx] for S in K}
        nokta = st.mean(sum(d[S]) / 300 for S in K)
        p1, p2 = [], []
        for _ in range(B):
            smp = [rng.randrange(300) for _ in idx]
            p1.append(st.mean(sum(d[S][x] for x in smp) / 300 for S in K))
        for _ in range(2000):
            ss = [rng.choice(list(K)) for _ in range(3)]
            smp = [rng.randrange(300) for _ in idx]
            p2.append(st.mean(sum(d[S][x] for x in smp) / 300 for S in ss))
        p1.sort(); p2.sort()
        bs[ad] = {"nokta": round(nokta, 4), "ci95_problem": [round(p1[int(0.025 * B)], 4), round(p1[int(0.975 * B) - 1], 4)],
                  "ci95_iki_duzey_B2000": [round(p2[50], 4), round(p2[1949], 4)]}
    O["bootstrap"] = bs

    # özet ve kart koşulları
    S3 = O["seed"]
    d1 = [S3[S]["delta_vs_cot"]["t1"] for S in K]
    boz = [S3[S]["kararli286_bozulma"]["n"] for S in K]
    lehte = [S3[S]["mcnemar_vs_cot"]["t1"]["lehte"] and S3[S]["mcnemar_vs_cot"]["t1"]["p_cc"] < 0.10 for S in K]
    sum_bol_cw = sum(S3[S]["ajan"]["bolunmus"]["cw_n"] for S in K)
    sum_karar_cw = sum(S3[S]["karar_t0_t1"]["c_cw"] for S in K)
    O["toplam"] = {
        "acc_ort_std": {f"t{t}": [round(st.mean(S3[S]["acc"][f"t{t}"] for S in K), 4), round(st.stdev(S3[S]["acc"][f"t{t}"] for S in K), 4)] for t in range(3)},
        "cot_ort_std": [round(st.mean(S3[S]["acc_cot"] for S in K), 4), round(st.stdev(S3[S]["acc_cot"] for S in K), 4)],
        "delta_t1_vs_cot_ort": round(st.mean(d1), 4), "bozulma_ort": round(st.mean(boz), 3),
        "wc_cot_toplam": sum(S3[S]["mcnemar_vs_cot"]["t1"]["b_wc"] for S in K),
        "cw_cot_toplam": sum(S3[S]["mcnemar_vs_cot"]["t1"]["c_cw"] for S in K),
        "karar_t0_t1_wc_toplam": sum(S3[S]["karar_t0_t1"]["b_wc"] for S in K), "karar_t0_t1_cw_toplam": sum_karar_cw,
        "ajan_toplam": {g: {x: sum(S3[S]["ajan"][g][x] for S in K) for x in ("cw_n", "cw_payda", "wc_n", "wc_payda")} for g in ("tum", "oybirligi", "bolunmus")},
        "kosullar": {
            "OLDUR_a: ort Δ ≤ −0.0067": st.mean(d1) <= -0.0067,
            "OLDUR_b: Δ ≤ 0 ∧ bozulma_ort ≥ 2": st.mean(d1) <= 0 and st.mean(boz) >= 2,
            "ILERLEME: Δ ≥ +0.02 ∧ ≥2/3 seed lehte p_cc<0.10": st.mean(d1) >= 0.02 and sum(lehte) >= 2,
            "n_seed_lehte_p010": sum(lehte),
            "GORULMEMIS: Δ > +0.0234": st.mean(d1) > 0.0234,
            "H06_kosul_a: bölünmüş ajan C→W(0→1) ≥ 3": sum_bol_cw >= 3, "H06_kosul_a_deger": sum_bol_cw,
            "H06_kosul_b: karar t0 doğru→t1 yanlış ≥ 2": sum_karar_cw >= 2, "H06_kosul_b_deger": sum_karar_cw,
        },
    }
    for t in O["toplam"]["ajan_toplam"].values():
        t["cw_wilson"] = H.wilson(t["cw_n"], t["cw_payda"]); t["wc_wilson"] = H.wilson(t["wc_n"], t["wc_payda"])
    (WS / "sonuclar/tahlil-tur1-sayilar.json").write_text(json.dumps(O, ensure_ascii=False, indent=1), encoding="utf-8")

    # ablasyon.csv
    L = [("L0", "CoT (baseline s0/s1/s2; tek örnek)", {S: S3[S]["acc_cot"] for S in K}, 1, {S: S3[S]["maliyet"]["cot_token_per_problem"] for S in K}),
         ("L0b", "CoT = H01 tur-0 ajan ortalaması (aynı kayıt; bilgi)", {S: S3[S]["acc_ajan_ort"]["t0"] for S in K}, 1,
          {S: MJ[S]["token_per_problem_t0"] / 3 for S in K}),
         ("L1", "SC-3 = karar_cogunluk^0 (3 bağımsız cot-v1 + çoğunluk oyu)", {S: S3[S]["acc"]["t0"] for S in K}, 3, {S: MJ[S]["token_per_problem_t0"] for S in K}),
         ("L2", "H01 = karar_cogunluk^1 (+1 Du tartışma turu; ANA)", {S: S3[S]["acc"]["t1"] for S in K}, 6, {S: MJ[S]["token_per_problem_ana"] for S in K}),
         ("L3", "karar_cogunluk^2 (+2. tartışma turu; keşifsel)", {S: S3[S]["acc"]["t2"] for S in K}, 9, {S: MJ[S]["token_per_problem"] for S in K})]
    with open(WS / "sonuclar/ablasyon.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["basamak", "tanim", "acc_s0", "acc_s1", "acc_s2", "ort", "std", "delta_vs_onceki_basamak", "cagri_per_problem",
                    "token_per_problem_ort", "kaynak"])
        onceki = None
        for ad, tanim, a, cg, tk in L:
            v = [a[S] for S in K]; m_ = round(st.mean(v), 4)
            dlt = "" if onceki is None or ad == "L0b" else round(m_ - onceki, 4)
            w.writerow([ad, tanim, *[round(x, 4) for x in v], m_, round(st.stdev(v), 4), dlt, cg, round(st.mean(tk.values()), 1),
                        "baseline runs" if ad == "L0" else "runs/*_h01_s{0,1,2} (aynı kayıt)"])
            if ad != "L0b":
                onceki = m_
    print(json.dumps(O["toplam"], ensure_ascii=False, indent=1))
    print(json.dumps(O["bootstrap"], ensure_ascii=False))
    print(json.dumps(O["denetim"], ensure_ascii=False), O["H1_cot_taban"])


if __name__ == "__main__":
    main()
