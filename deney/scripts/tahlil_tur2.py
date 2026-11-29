#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
tahlil_tur2.py — K4c Tur 2 tahlili (deney-tahlilci): H04/H05/H06 ön-kayıtlı metrikleri KAYITTAN hesaplar.
LLM çağrısı YOK, test kümesine dokunmaz. Kart kurallarının betikle denetlenen koşullarını "kosullar" altında yazar
(karar taslağı tahlil-tur2.md'de). Ayrıca sonuclar/ablasyon.csv'ye T2-H04/H05/H06 satırlarını ekler (idempotent).

Kullanım (WS kökünden):  env/.venv/bin/python -I scripts/tahlil_tur2.py
Çıktı: sonuclar/tahlil-tur2-sayilar.json, sonuclar/ablasyon.csv (ek satırlar)
Yardımcılar: varyantlar/h02-h03-hesap/hesap.py (McNemar/Wilson/SC), scripts/tahlil_tur1.py (binom_p, sabit kümeler).
"""
from __future__ import annotations

import csv
import importlib.util
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
_spec = importlib.util.spec_from_file_location("hesap", WS / "varyantlar/h02-h03-hesap/hesap.py")
H = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(H)  # noqa: E702
import metrikler as M  # noqa: E402
import tahlil_tur1 as T1  # noqa: E402

RUNS = {
    "H01": {0: "runs/20261020-173927_h01_s0", 1: "runs/20261020-175504_h01_s1", 2: "runs/20261020-181112_h01_s2"},
    "H04": {0: "runs/20261020-202502_h04_s0", 1: "runs/20261020-203209_h04_s1", 2: "runs/20261020-203914_h04_s2"},
    "H05": {0: "runs/20261020-200344_h05_s0", 1: "runs/20261020-200529_h05_s1", 2: "runs/20261020-200731_h05_s2"},
    "H06": {0: "runs/20261020-200905_h06_s0", 1: "runs/20261020-201417_h06_s1", 2: "runs/20261020-201935_h06_s2"},
}
# K3.5 elle etiket (sonuclar/hata-analizi.md §1.2; tür = okuma/yorum)
OKUMA = {"train-6286", "train-5458", "train-4834", "train-201", "train-5502", "train-5776", "train-2651", "train-6058",
         "train-1969", "train-6998"}
SS = (0, 1, 2)
B, RNG = 10000, 20261020
r4 = lambda x: None if x is None else round(x, 4)  # noqa: E731


def oku(rel):
    return {k["id"]: k for k in H.oku_jsonl(WS / rel / "predictions.jsonl")}


def acc(d, ids=None):
    ids = list(d) if ids is None else ids
    return sum(bool(d[i]) for i in ids) / len(ids)


def mc(ref, var, ids=None):
    if ids is not None:
        ref = {i: ref[i] for i in ids}; var = {i: var[i] for i in ids}  # noqa: E702
    return T1.mc(ref, var)


def bootstrap(V, R, ids):
    """Δ* = ort_S[acc_V(S) − acc_R(S)]; problem-bootstrap B=10000 ve iki düzeyli B=2000 (on-kayit §4.3)."""
    d = np.array([[int(V[S][i]) - int(R[S][i]) for i in ids] for S in SS], dtype=float)  # 3 × n
    n = d.shape[1]
    rng = np.random.default_rng(RNG)
    D = d.sum(0)
    p1 = np.sort(np.array([D[rng.integers(0, n, n)].sum() / (3 * n) for _ in range(B)]))
    p2 = []
    for _ in range(2000):
        ss = rng.integers(0, 3, 3); smp = rng.integers(0, n, n)  # noqa: E702
        p2.append(d[ss][:, smp].sum() / (3 * n))
    p2 = np.sort(np.array(p2))
    return {"nokta": r4(d.sum() / (3 * n)), "ci95_problem": [r4(p1[int(0.025 * B)]), r4(p1[int(0.975 * B) - 1])],
            "ci95_iki_duzey_B2000": [r4(p2[50]), r4(p2[1949])]}


def ajan_gecis(K, ids):
    """t0→t1 ajan geçişleri; dilim = tur-0 oybirliği / bölünmüş (on-kayit §3.1)."""
    out = {g: {"cw_n": 0, "cw_payda": 0, "wc_n": 0, "wc_payda": 0, "cw_olay": [], "wc_olay": []} for g in ("tum", "oybirligi", "bolunmus")}
    for i in ids:
        g = "oybirligi" if K[i]["turlar"][0]["oybirligi"] else "bolunmus"
        for j in range(3):
            a0, a1 = K[i]["turlar"][0]["ajanlar"][j], K[i]["turlar"][1]["ajanlar"][j]
            for gg in ("tum", g):
                o = out[gg]
                if a0["dogru"]:
                    o["cw_payda"] += 1
                    if not a1["dogru"]:
                        o["cw_n"] += 1; o["cw_olay"].append(f"{i}/j{j}")  # noqa: E702
                else:
                    o["wc_payda"] += 1
                    if a1["dogru"]:
                        o["wc_n"] += 1; o["wc_olay"].append(f"{i}/j{j}")  # noqa: E702
    for o in out.values():
        o["cw_olay"] = sorted(set(o["cw_olay"])); o["wc_olay"] = sorted(set(o["wc_olay"]))  # noqa: E702
    return out


def tur1_uzunluk(K, ids):
    v = sorted(a["completion_tokens"] for i in ids for a in K[i]["turlar"][1]["ajanlar"])
    return {"medyan": st.median(v), "p90": v[int(0.9 * len(v)) - 1], "gt1000": r4(sum(x > 1000 for x in v) / len(v)),
            "length_n": sum(a["finish_reason"] == "length" for i in ids for a in K[i]["turlar"][1]["ajanlar"])}


def h1_t1(K, ids, val):
    say = [0, 0]; h1b = [0, 0]  # noqa: E702
    for i in ids:
        for a in K[i]["turlar"][1]["ajanlar"]:
            j = int(a["j"])
            bag = "\n".join([K[i]["turlar"][0]["ajanlar"][j]["content"] or "", a.get("du_mesaji") or ""])
            say[0] += int(bool(M.h1(val[i], a["content"] or "", baglam=bag))); say[1] += 1  # noqa: E702
            _, hat = M.h1b_aritmetik(a["content"] or "")
            h1b[0] += int(any(not x["yuvarlama"] for x in hat)); h1b[1] += 1  # noqa: E702
    return {"h1": say, "h1_oran": r4(say[0] / say[1]), "h1b": h1b, "h1b_oran": r4(h1b[0] / h1b[1])}


def main():
    val = {}
    for s in open(WS / "data/splits/val300.jsonl", encoding="utf-8"):
        r = json.loads(s); val[r["id"]] = r["question"]  # noqa: E702
    cot_tum = H.cot_kayitlari()
    havuz = H.sc_havuzu()
    K = {c: {S: oku(rel) for S, rel in RUNS[c].items()} for c in RUNS}
    MJ = {c: {S: json.load(open(WS / rel / "metrics.json")) for S, rel in RUNS[c].items()} for c in RUNS}
    ids = sorted(K["H01"][0])
    assert len(ids) == 300 and all(sorted(K[c][S]) == ids for c in K for S in SS)
    for c in RUNS:
        for S in SS:
            assert MJ[c][S].get("n_hata", 0) == 0 and not any(k.startswith("test_") for k in MJ[c][S]), (c, S)
    gold = {i: K["H01"][0][i]["gold"] for i in ids}
    kararli = {i for i in ids if all(cot_tum[S][i]["dogru"] for S in cot_tum)}
    assert len(kararli) == 286
    cot = {S: {i: cot_tum[S][i]["dogru"] for i in ids} for S in SS}
    h01 = {S: {i: bool(K["H01"][S][i]["dogru_t1"]) for i in ids} for S in SS}
    h01t0 = {S: {i: bool(K["H01"][S][i]["dogru_t0"]) for i in ids} for S in SS}
    c30 = {i: H.havuz_c30(havuz, i, gold[i]) for i in ids}

    # ana karar doğruluk vektörleri
    dv = {"H01": h01}
    for c in ("H04", "H06"):
        dv[c] = {S: {i: bool(K[c][S][i]["dogru_t1"]) for i in ids} for S in SS}
    dv["H05"] = {S: {i: bool(K["H05"][S][i]["dogru_hakem"]) for i in ids} for S in SS}

    # tek-değişken / kaynak denetimi
    den = {}
    for c in ("H04", "H06"):
        den[c] = {"tur0_h01_ile_ayni_pred": all(
            [a["pred"] for a in K[c][S][i]["turlar"][0]["ajanlar"]] == [a["pred"] for a in K["H01"][S][i]["turlar"][0]["ajanlar"]]
            and [a["content"] for a in K[c][S][i]["turlar"][0]["ajanlar"]] == [a["content"] for a in K["H01"][S][i]["turlar"][0]["ajanlar"]]
            for S in SS for i in ids),
            "tur0_kaynak_run": {S: K[c][S][ids[0]]["tur0_kaynak_run"] for S in SS}}
    den["H05"] = {"cogunluk_h01_t1_ile_ayni": all(bool(K["H05"][S][i]["dogru_cogunluk"]) == h01[S][i] for S in SS for i in ids),
                  "judge_girdi_bayt_esit_degil": {S: MJ["H05"][S]["judge_girdi_bayt_esit_degil_n"] for S in SS}}
    den["H04"]["critic_blok_cikarilinca_h01_esit_degil"] = {S: MJ["H04"][S]["critic_blok_cikarilinca_h01_esit_degil_n"] for S in SS}
    den["H04"]["solver_mesaj_dayanaksiz_toplam"] = sum(int(bool(a.get("solver_mesaj_dayanaksiz"))) for S in SS for i in ids
                                                        for a in K["H04"][S][i]["turlar"][1]["ajanlar"])
    den["H06"]["karar_vektoru_h01_ile_ayni"] = {S: all(dv["H06"][S][i] == h01[S][i] for i in ids) for S in SS}
    den["H06"]["karar_degeri_h01_ile_ayni"] = {S: sum(K["H06"][S][i]["karar_cogunluk_t1"] == K["H01"][S][i]["karar_cogunluk_t1"] for i in ids) for S in SS}
    den["H06"]["tur1_content_h01_ile_ayni"] = {S: sum(a["content"] == b["content"] for i in ids for a, b in
                                                      zip(K["H06"][S][i]["turlar"][1]["ajanlar"], K["H01"][S][i]["turlar"][1]["ajanlar"])) for S in SS}
    den["H06"]["tur1_pred_h01_ile_ayni"] = {S: sum(a["pred"] == b["pred"] for i in ids for a, b in
                                                   zip(K["H06"][S][i]["turlar"][1]["ajanlar"], K["H01"][S][i]["turlar"][1]["ajanlar"])) for S in SS}
    den["H06"]["inatcilik_paragrafi_var"] = all("specific error in your own reasoning" in (a.get("du_mesaji") or "")
                                                for S in SS for i in ids for a in K["H06"][S][i]["turlar"][1]["ajanlar"])

    O = {"surum": "tahlil-tur2-v1", "kaynak": RUNS, "denetim": den, "kart": {}}
    h01_ajan = {S: ajan_gecis(K["H01"][S], ids) for S in SS}
    h01_uz = {S: tur1_uzunluk(K["H01"][S], ids) for S in SS}

    for c in ("H04", "H05", "H06"):
        R = {"seed": {}}
        V = dv[c]
        for S in SS:
            mj = MJ[c][S]
            r = {"acc": r4(acc(V[S])), "acc_h01": r4(acc(h01[S])), "acc_cot": r4(acc(cot[S])), "acc_sc3_t0": r4(acc(h01t0[S]))}
            r["delta_vs_h01"] = r4(acc(V[S]) - acc(h01[S]))
            r["delta_vs_cot"] = r4(acc(V[S]) - acc(cot[S]))
            r["delta_vs_sc3_t0"] = r4(acc(V[S]) - acc(h01t0[S]))
            r["mcnemar_vs_h01"] = mc(h01[S], V[S])
            r["mcnemar_vs_cot"] = mc(cot[S], V[S])
            r["mcnemar_vs_sc3_t0"] = mc(h01t0[S], V[S])
            boz = sorted(i for i in kararli if not V[S][i])
            r["kararli286_bozulma"] = {"n": len(boz), "wilson": H.wilson(len(boz), 286), "ids": boz,
                                       "h01_ids": sorted(i for i in kararli if not h01[S][i]),
                                       "yeni_vs_h01": sorted(set(boz) - {i for i in kararli if not h01[S][i]}),
                                       "giderilen_vs_h01": sorted({i for i in kararli if not h01[S][i]} - set(boz))}
            for ad, kume in (("kurtarilabilir12", T1.KURTARILABILIR12), ("kararsiz11", T1.KARARSIZ11)):
                r[ad] = {"wc_vs_cot": sum(not cot[S][i] and V[S][i] for i in kume), "cw_vs_cot": sum(cot[S][i] and not V[S][i] for i in kume),
                         "wc_vs_h01": sum(not h01[S][i] and V[S][i] for i in kume), "cw_vs_h01": sum(h01[S][i] and not V[S][i] for i in kume),
                         "dogru": sum(V[S][i] for i in kume), "h01_dogru": sum(h01[S][i] for i in kume)}
            kc = H.yuvarla(mj["cagri_per_problem"]); kt = min(30, H.yuvarla(mj["token_per_problem"] / H.TOKEN_PER_ORNEK_SC))  # noqa: E702
            r["k"] = {"k_c": kc, "k_t": kt, "cagri_per_problem": mj["cagri_per_problem"], "token_per_problem": mj["token_per_problem"]}
            r["sc"] = {"cagri": H.sc_kiyas(c, V[S], havuz, S, kc, ids, gold), "token": H.sc_kiyas(c, V[S], havuz, S, kt, ids, gold)}
            for kk in r["sc"].values():
                m_ = kk["mcnemar_vs_kanonik"]; m_["p_binom"] = T1.binom_p(m_["b_wc"], m_["c_cw"])  # noqa: E702
            r["temiz_val_vs_h01"] = H.temiz_deltalar(V[S], h01[S])
            r["temiz_val_vs_cot"] = H.temiz_deltalar(V[S], cot[S])
            mvh = r["mcnemar_vs_h01"]
            r["gorulmemis"] = {"wc_vs_h01_guclu2": [i for i in mvh["w_c_ids"] if i in T1.GUCLU2],
                               "dogru_c30_sifir": [i for i in ids if V[S][i] and c30[i] == 0],
                               "wc_vs_cot_altin7": [i for i in r["mcnemar_vs_cot"]["w_c_ids"] if i in T1.ALTIN7]}
            r["maliyet"] = {x: mj.get(x) for x in ("cagri_per_problem", "token_per_problem", "girdi_token_per_problem", "cikti_token_per_problem",
                                                   "sure_sn", "n_429", "n_cagri", "maks_girdi_token")}
            r["none_son_karar"] = mj.get("none_orani")
            if c in ("H04", "H06"):
                Kc = K[c][S]
                r["ajan"] = ajan_gecis(Kc, ids)
                r["ajan_h01"] = h01_ajan[S]
                r["karar_t0_t1"] = mc(h01t0[S], V[S])
                r["karar_t0_t1_h01"] = mc(h01t0[S], h01[S])
                r["uyum"] = {x: mj.get(x) for x in ("uyum_orani_t1", "azinlik_uyum_orani_t1", "azinlik_uyum_payda_t1")}
                r["uyum_h01"] = {x: MJ["H01"][S].get(x) for x in ("uyum_orani_t1", "azinlik_uyum_orani_t1", "azinlik_uyum_payda_t1")}
                r["uzunluk_t1"] = tur1_uzunluk(Kc, ids); r["uzunluk_t1_h01"] = h01_uz[S]  # noqa: E702
                r["H1_t1"] = h1_t1(Kc, ids, val)
                oyb = [i for i in ids if Kc[i]["turlar"][0]["oybirligi"]]; bol = [i for i in ids if i not in set(oyb)]  # noqa: E702
                r["dilim"] = {ad: {"n": len(kume), "delta_vs_h01": r4(acc(V[S], kume) - acc(h01[S], kume)),
                                   **{x: mc(h01[S], V[S], kume)[x] for x in ("b_wc", "c_cw", "w_c_ids", "c_w_ids")}}
                              for ad, kume in (("oybirligi", oyb), ("bolunmus", bol))}
                # koruma oranı (doğru/yanlış tur-0 ajan), H01 ile yan yana
                for ad, KK in (("koruma", Kc), ("koruma_h01", K["H01"][S])):
                    kd = [a1["pred"] == a0["pred"] for i in ids for a0, a1 in zip(KK[i]["turlar"][0]["ajanlar"], KK[i]["turlar"][1]["ajanlar"]) if a0["dogru"]]
                    ky = [a1["pred"] == a0["pred"] for i in ids for a0, a1 in zip(KK[i]["turlar"][0]["ajanlar"], KK[i]["turlar"][1]["ajanlar"]) if not a0["dogru"]]
                    r[ad] = {"dogru": r4(sum(kd) / len(kd)), "dogru_payda": len(kd), "yanlis": r4(sum(ky) / len(ky)), "yanlis_payda": len(ky)}
            if c == "H04":
                Kc = K[c][S]
                fa = [(i, j) for i in ids for j in range(3) if Kc[i]["critic"]["verdict"][j] == "INCORRECT"
                      and Kc[i]["turlar"][0]["ajanlar"][j]["dogru"] and not Kc[i]["turlar"][1]["ajanlar"][j]["dogru"]]
                maske = {i: Kc[i]["critic"]["maskelenen_sayilar"] for i in ids if Kc[i]["critic"]["n_maske"]}
                m3 = [i for i, ms in maske.items() if any(abs(float(x) - float(gold[i])) <= 1e-6 * max(1, abs(float(gold[i]))) for x in ms)]
                wc = mvh["w_c_ids"]
                r["kart"] = {x: mj[x] for x in mj if x.startswith(("critic_", "M1", "M2", "M3", "K1", "K2", "K3", "cw_yanlis_alarm"))}
                r["kart"]["cw_yanlis_alarm_yeniden"] = len(fa); r["kart"]["cw_yanlis_alarm_olay"] = [f"{i}/j{j}" for i, j in fa]  # noqa: E702
                r["kart"]["maskeli_problemler"] = maske; r["kart"]["M3_yeniden"] = len(m3)  # noqa: E702
                r["kart"]["wc_vs_h01_etiket"] = [{"id": i, "okuma": i in OKUMA, "bolunmus_t0": not Kc[i]["turlar"][0]["oybirligi"],
                                                  "maske_var": i in maske, "maske_altin": i in m3, "guclu2": i in T1.GUCLU2} for i in wc]
                r["kart"]["cw_vs_h01_ids"] = mvh["c_w_ids"]
            if c == "H05":
                Kc = K[c][S]
                ez = [i for i in ids if Kc[i]["ezme"]]
                r["kart"] = {x: mj[x] for x in mj if x.startswith(("ezme", "havuz_disi", "azinlik_secme", "judge_", "oybirligi_ezme", "n_bolunme",
                                                                   "val_accuracy_kati", "val_accuracy_cogunluk", "delta_yedekli",
                                                                   "val_accuracy_secici", "secici_hakem"))}
                r["kart"]["ezme_ids"] = [{"id": i, "bolunme": Kc[i]["bolunme"], "cogunluk": Kc[i]["karar_cogunluk"], "hakem": Kc[i]["karar_hakem"],
                                          "gold": gold[i], "hakem_dogru": bool(Kc[i]["dogru_hakem"]), "havuz_disi": bool(Kc[i]["havuz_disi"])} for i in ez]
                r["kart"]["ezme_yeniden_n"] = len(ez); r["kart"]["ezme_dogru_yeniden"] = sum(bool(Kc[i]["dogru_hakem"]) for i in ez)  # noqa: E702
                r["kart"]["havuz_disi_dogru_yeniden"] = sum(bool(Kc[i]["havuz_disi"]) and bool(Kc[i]["dogru_hakem"]) for i in ids)
                r["kart"]["kati_acc"] = r4(acc({i: bool(Kc[i]["dogru_hakem_kati"]) for i in ids}))
                jt = sorted(Kc[i]["judge"]["completion_tokens"] for i in ids)
                r["kart"]["judge_cikti_medyan"] = st.median(jt)
                r["kart"]["judge_H1"] = r4(sum(bool(M.h1(val[i], Kc[i]["judge"]["content"] or "", baglam="\n".join(
                    a["content"] or "" for a in K["H01"][S][i]["turlar"][1]["ajanlar"]))) for i in ids) / 300)
            R["seed"][S] = r
        # 3-seed özetleri ve bootstrap
        sd = R["seed"]
        R["ozet"] = {
            "acc_ort_std": [r4(st.mean(sd[S]["acc"] for S in SS)), r4(st.stdev(sd[S]["acc"] for S in SS))],
            "delta_vs_h01_ort": r4(st.mean(sd[S]["delta_vs_h01"] for S in SS)),
            "delta_vs_cot_ort": r4(st.mean(sd[S]["delta_vs_cot"] for S in SS)),
            "delta_vs_sc3_t0_ort": r4(st.mean(sd[S]["delta_vs_sc3_t0"] for S in SS)),
            "seed_delta_vs_h01": [sd[S]["delta_vs_h01"] for S in SS],
            "n_seed_lehte_p010_vs_h01": sum(sd[S]["mcnemar_vs_h01"]["lehte"] and sd[S]["mcnemar_vs_h01"]["p_cc"] < 0.10 for S in SS),
            "n_seed_lehte_p010_vs_cot": sum(sd[S]["mcnemar_vs_cot"]["lehte"] and sd[S]["mcnemar_vs_cot"]["p_cc"] < 0.10 for S in SS),
            "bc_vs_h01_toplam": [sum(sd[S]["mcnemar_vs_h01"]["b_wc"] for S in SS), sum(sd[S]["mcnemar_vs_h01"]["c_cw"] for S in SS)],
            "bc_vs_cot_toplam": [sum(sd[S]["mcnemar_vs_cot"]["b_wc"] for S in SS), sum(sd[S]["mcnemar_vs_cot"]["c_cw"] for S in SS)],
            "bc_vs_sc3_toplam": [sum(sd[S]["mcnemar_vs_sc3_t0"]["b_wc"] for S in SS), sum(sd[S]["mcnemar_vs_sc3_t0"]["c_cw"] for S in SS)],
            "bozulma_ort": r4(st.mean(sd[S]["kararli286_bozulma"]["n"] for S in SS)),
            "k_c_val": H.yuvarla(st.mean(sd[S]["k"]["cagri_per_problem"] for S in SS)),
            "k_t_val": min(30, H.yuvarla(st.mean(sd[S]["k"]["token_per_problem"] for S in SS) / H.TOKEN_PER_ORNEK_SC)),
            "token_per_problem_val": r4(st.mean(sd[S]["k"]["token_per_problem"] for S in SS)),
            "cagri_per_problem_val": st.mean(sd[S]["k"]["cagri_per_problem"] for S in SS),
            "sc_cagri_kanonik_ort": r4(st.mean(sd[S]["sc"]["cagri"]["delta_vs_kanonik"] for S in SS)),
            "sc_cagri_beklenen_ort": r4(st.mean(sd[S]["sc"]["cagri"]["delta_vs_beklenen"] for S in SS)),
            "sc_token_kanonik_ort": r4(st.mean(sd[S]["sc"]["token"]["delta_vs_kanonik"] for S in SS)),
            "sc_token_beklenen_ort": r4(st.mean(sd[S]["sc"]["token"]["delta_vs_beklenen"] for S in SS)),
            "temiz293_vs_h01_ort": r4(st.mean(sd[S]["temiz_val_vs_h01"]["altin7_haric"]["delta"] for S in SS)),
            "temiz298_vs_h01_ort": r4(st.mean(sd[S]["temiz_val_vs_h01"]["guclu2_haric"]["delta"] for S in SS)),
            "temiz293_vs_cot_ort": r4(st.mean(sd[S]["temiz_val_vs_cot"]["altin7_haric"]["delta"] for S in SS)),
        }
        ref_sc = {}
        for kt_ in ("cagri", "token"):
            ref_sc[kt_] = {S: H.sc_kanonik(havuz, S, sd[S]["sc"][kt_]["k"], ids, gold) for S in SS}
        R["bootstrap"] = {"vs_h01": bootstrap(V, h01, ids), "vs_cot": bootstrap(V, cot, ids), "vs_sc3_t0": bootstrap(V, h01t0, ids),
                          "vs_sc_kc": bootstrap(V, ref_sc["cagri"], ids), "vs_sc_kt": bootstrap(V, ref_sc["token"], ids)}
        if c in ("H04", "H06"):
            R["ozet"]["ajan_toplam"] = {g: {x: sum(sd[S]["ajan"][g][x] for S in SS) for x in ("cw_n", "cw_payda", "wc_n", "wc_payda")}
                                        for g in ("tum", "oybirligi", "bolunmus")}
            R["ozet"]["ajan_toplam_h01"] = {g: {x: sum(sd[S]["ajan_h01"][g][x] for S in SS) for x in ("cw_n", "cw_payda", "wc_n", "wc_payda")}
                                            for g in ("tum", "oybirligi", "bolunmus")}
            for key in ("ajan_toplam", "ajan_toplam_h01"):
                for t in R["ozet"][key].values():
                    t["cw_wilson"] = H.wilson(t["cw_n"], t["cw_payda"]); t["wc_wilson"] = H.wilson(t["wc_n"], t["wc_payda"])  # noqa: E702
            R["ozet"]["karar_t0_t1_toplam"] = [sum(sd[S]["karar_t0_t1"]["b_wc"] for S in SS), sum(sd[S]["karar_t0_t1"]["c_cw"] for S in SS)]
            R["ozet"]["karar_t0_t1_toplam_h01"] = [sum(sd[S]["karar_t0_t1_h01"]["b_wc"] for S in SS), sum(sd[S]["karar_t0_t1_h01"]["c_cw"] for S in SS)]
            m1, m0 = st.mean(sd[S]["uzunluk_t1"]["medyan"] for S in SS), st.mean(sd[S]["uzunluk_t1_h01"]["medyan"] for S in SS)
            R["ozet"]["tur1_medyan_cikti"] = [m1, m0, r4(m1 / m0 - 1)]
            R["ozet"]["uyum_ort"] = [r4(st.mean(sd[S]["uyum"]["uyum_orani_t1"] for S in SS)), r4(st.mean(sd[S]["uyum_h01"]["uyum_orani_t1"] for S in SS))]
            for nm, src in (("azinlik_uyum", "uyum"), ("azinlik_uyum_h01", "uyum_h01")):
                pay = sum(round(sd[S][src]["azinlik_uyum_orani_t1"] * sd[S][src]["azinlik_uyum_payda_t1"]) for S in SS)
                pd = sum(sd[S][src]["azinlik_uyum_payda_t1"] for S in SS)
                R["ozet"][nm] = [pay, pd, r4(pay / pd)]
        O["kart"][c] = R

    # ───── kart kuralları (birebir) ─────
    k4, k5, k6 = O["kart"]["H04"], O["kart"]["H05"], O["kart"]["H06"]
    d4, d5, d6 = k4["ozet"]["delta_vs_h01_ort"], k5["ozet"]["delta_vs_h01_ort"], k6["ozet"]["delta_vs_h01_ort"]
    fa4 = sum(k4["seed"][S]["kart"]["cw_yanlis_alarm_n"] for S in SS)
    wc4 = [e for S in SS for e in k4["seed"][S]["kart"]["wc_vs_h01_etiket"]]
    wc4_okb = sum(e["okuma"] or e["bolunmus_t0"] for e in wc4)
    wc4_m = sum(e["maske_var"] for e in wc4)
    wc4_sus = sum(e["guclu2"] or e["maske_altin"] for e in wc4)
    O["kosullar"] = {
        "H04": {
            "OLDUR_a: ort Δ(H04−H01) ≤ −0.0033": d4 <= -0.0033,
            "OLDUR_b: Δ ≤ 0 ∧ yanlış-alarm C→W (3 seed) ≥ 3": d4 <= 0 and fa4 >= 3, "yanlis_alarm_cw_toplam": fa4,
            "ILERLEME: Δ ≥ +0.02 ∧ ≥2/3 seed lehte p<0.10": d4 >= 0.02 and k4["ozet"]["n_seed_lehte_p010_vs_h01"] >= 2,
            "DESTEK: Δ ≥ +0.0033 ∧ W→C ≥%50 okuma|bölünmüş ∧ o problemlerde maske yok": d4 >= 0.0033 and wc4 and wc4_okb >= 0.5 * len(wc4) and wc4_m == 0,
            "delta_ort": d4, "wc_vs_h01_n": len(wc4), "wc_okuma_veya_bolunmus": wc4_okb, "wc_maskeli": wc4_m,
            "GORULMEMIS: Δ>+0.01 | Δcot>+0.0234 | SC>+0.03 | W→C≥%50 güçlü2/M3": d4 > 0.01 or k4["ozet"]["delta_vs_cot_ort"] > 0.0234
            or max(k4["ozet"]["sc_cagri_kanonik_ort"], k4["ozet"]["sc_token_kanonik_ort"]) > 0.03 or (wc4 and wc4_sus >= 0.5 * len(wc4)), "wc_guclu2_veya_maske_altin": wc4_sus,
        },
        "H05": {
            "OLDUR: ort Δ ≤ 0 ∨ ≥2/3 seed Δ<0": d5 <= 0 or sum(x < 0 for x in k5["ozet"]["seed_delta_vs_h01"]) >= 2,
            "delta_ort": d5, "seed_delta": k5["ozet"]["seed_delta_vs_h01"],
            "ILERLEME": d5 >= 0.02 and k5["ozet"]["n_seed_lehte_p010_vs_h01"] >= 2,
            "DESTEK: Δ ≥ +0.0067 ∧ isabet > %50 ∧ temiz293 Δ ≥ +0.0033": d5 >= 0.0067 and (sum(k5["seed"][S]["kart"]["ezme_dogru_yeniden"] for S in SS)
                                                                         > 0.5 * max(1, sum(k5["seed"][S]["kart"]["ezme_yeniden_n"] for S in SS))) and k5["ozet"]["temiz293_vs_h01_ort"] >= 0.0033,
            "ezme_toplam": sum(k5["seed"][S]["kart"]["ezme_yeniden_n"] for S in SS),
            "ezme_dogru_toplam": sum(k5["seed"][S]["kart"]["ezme_dogru_yeniden"] for S in SS),
            "havuz_disi_toplam": sum(k5["seed"][S]["kart"]["havuz_disi_n"] for S in SS),
            "havuz_disi_dogru_toplam": sum(k5["seed"][S]["kart"]["havuz_disi_dogru_yeniden"] for S in SS),
            "GORULMEMIS: Δ>+0.01 | havuz-dışı doğru ≥3 | Δcot>+0.0234": d5 > 0.01 or sum(k5["seed"][S]["kart"]["havuz_disi_dogru_yeniden"] for S in SS) >= 3
            or k5["ozet"]["delta_vs_cot_ort"] > 0.0234,
        },
        "H06": {
            "OLDUR_a: ort Δ ≤ −0.0033": d6 <= -0.0033,
            "OLDUR_b: bölünmüş ajan C→W H06 ≥ H01 (3 seed)": k6["ozet"]["ajan_toplam"]["bolunmus"]["cw_n"] >= k6["ozet"]["ajan_toplam_h01"]["bolunmus"]["cw_n"],
            "bolunmus_cw": [k6["ozet"]["ajan_toplam"]["bolunmus"]["cw_n"], k6["ozet"]["ajan_toplam_h01"]["bolunmus"]["cw_n"]],
            "bolunmus_wc": [k6["ozet"]["ajan_toplam"]["bolunmus"]["wc_n"], k6["ozet"]["ajan_toplam_h01"]["bolunmus"]["wc_n"]],
            "ILERLEME": d6 >= 0.02 and k6["ozet"]["n_seed_lehte_p010_vs_h01"] >= 2,
            "ONARIM: bölünmüş C→W ≤ 0.5×H01 ∧ Δ ≥ 0": k6["ozet"]["ajan_toplam"]["bolunmus"]["cw_n"] <= 0.5 * k6["ozet"]["ajan_toplam_h01"]["bolunmus"]["cw_n"] and d6 >= 0,
            "delta_ort": d6,
            "INCELE: Δ>+0.015 | Δcot>+0.0234 | (bölünmüş C→W=0 ∧ W→C↑) | uyum<0.70": d6 > 0.015 or k6["ozet"]["delta_vs_cot_ort"] > 0.0234
            or (k6["ozet"]["ajan_toplam"]["bolunmus"]["cw_n"] == 0 and k6["ozet"]["ajan_toplam"]["bolunmus"]["wc_n"] > k6["ozet"]["ajan_toplam_h01"]["bolunmus"]["wc_n"])
            or min(k6["seed"][S]["uyum"]["uyum_orani_t1"] for S in SS) < 0.70,
        },
    }
    (WS / "sonuclar/tahlil-tur2-sayilar.json").write_text(json.dumps(O, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    # ───── ablasyon.csv: T2 satırları (ebeveyn H01 = L2), idempotent ─────
    yol = WS / "sonuclar/ablasyon.csv"
    satir = [x for x in csv.reader(open(yol, encoding="utf-8")) if x and not x[0].startswith("T2-")]
    tanim = {"H04": "H01 + okuma-Critic (sayı-maskeli) tur-0→tur-1 arası; karar_cogunluk^1 (ebeveyn L2)",
             "H05": "H01 Solver'ları + Judge kararı (karar_hakem^1, None→çoğunluk) (ebeveyn L2)",
             "H06": "H01 + Du mesajına inatçılık paragrafı; karar_cogunluk^1 (ebeveyn L2)"}
    for c in ("H04", "H05", "H06"):
        R = O["kart"][c]; v = [R["seed"][S]["acc"] for S in SS]  # noqa: E702
        satir.append([f"T2-{c}", tanim[c], *v, r4(st.mean(v)), r4(st.stdev(v)), R["ozet"]["delta_vs_h01_ort"],
                      R["ozet"]["cagri_per_problem_val"], round(R["ozet"]["token_per_problem_val"], 1), f"runs/*_{c.lower()}_s{{0,1,2}}"])
    with open(yol, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(satir)

    for c in ("H04", "H05", "H06"):
        print(c, json.dumps({k: v for k, v in O["kart"][c]["ozet"].items() if not isinstance(v, dict)}, ensure_ascii=False))
        print("  boot", json.dumps(O["kart"][c]["bootstrap"]))
    print(json.dumps(O["kosullar"], ensure_ascii=False, indent=1, default=str))
    print(json.dumps(O["denetim"], ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
