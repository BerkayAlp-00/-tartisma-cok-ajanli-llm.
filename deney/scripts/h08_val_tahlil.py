#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
h08_val_tahlil.py — H08 (Solver + Critic + Judge) VAL ek tahlili, Aile E2 + mekanizma ekleri (on-kayit-ek §4–§7, val; keşifsel).
LLM çağrısı YOK. Ana sayılar `scripts/ek_analiz.py --split val300` çıktısından (sonuclar/ek-analiz-val.json; regresyon
513/513 orada). Bu betik ek_analiz/k5_analiz fonksiyonlarını DEĞİŞTİRMEDEN import eder ve yalnız ek_analiz'in vermediği
kartın "Yan etkiler" satırındaki kalemleri hesaplar:
  - kararlı-doğru 286 bozulma, kurtarılabilir 12 / kararsız 11 W→C/C→W (CoT'a karşı), temiz-val (n=293/298) R1/R4;
  - Judge: bölünme dilimine göre ezme/isabet (metrics.json), ezme vaka listesi (altın-şüpheli işaretiyle), yanlış onay havuzu;
  - Critic: yanlış alarm/duyarlılık/Critic-uyumu/yanlış-alarm kaynaklı ajan C→W havuzu (metrics.json; kaynak H04 kaydı);
  - H-ana-1/2/3 havuzları; maliyet (rol başına token, yeni çağrı, duvar).
GEÇERSİZ ek-val koşumları (20261021-181405_h08_s0, 20261021-181529_h08_s1; HTTP 402) DIŞLANIR; yalnız ek-val-v2 kullanılır.
Kullanım (WS kökünden): env/.venv/bin/python -I scripts/h08_val_tahlil.py
Çıktı: sonuclar/tahlil-ek-val-h08.json (md elle yazılır, sayılar bu json'dan ve ek-analiz-val.json'dan).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS / "scripts"))
import ek_analiz as EA  # noqa: E402
import tahlil_tur1 as T1  # noqa: E402

K, H = EA.K, EA.H
dogru_mu, SS, r4, ort = EA.dogru_mu, EA.SS, EA.r4, EA.ort

COT = ["runs/20261020-155536_baseline_s0", "runs/20261020-155711_baseline_s1", "runs/20261020-155855_baseline_s2"]
SC = ["runs/20261020-160044_sc-havuz_s9", "runs/20261020-161833_sc-havuz_s10", "runs/20261020-163633_sc-havuz_s11"]
H01 = ["runs/20261020-173927_h01_s0", "runs/20261020-175504_h01_s1", "runs/20261020-181112_h01_s2"]
H04 = ["runs/20261020-202502_h04_s0", "runs/20261020-203209_h04_s1", "runs/20261020-203914_h04_s2"]
H08 = ["runs/20261024-023037_h08_s0", "runs/20261024-023202_h08_s1", "runs/20261024-023333_h08_s2"]
GECERSIZ = ["runs/20261021-181405_h08_s0", "runs/20261021-181529_h08_s1"]


def oku(p):
    return {json.loads(s)["id"]: json.loads(s) for s in open(WS / p / "predictions.jsonl", encoding="utf-8") if s.strip()}


def main() -> int:
    EV = json.loads((WS / "sonuclar/ek-analiz-val.json").read_text(encoding="utf-8"))
    assert EV["durum"] == "TAMAM" and not EV["regresyon"]["esit_degil"]
    assert [EV["kayitlar"]["h08"][str(S)]["parcalar"][0]["run_id"] for S in SS] == [Path(p).name for p in H08], "ek-analiz-val H08 girdisi farklı"
    a = argparse.Namespace(split="val300", cot=COT, sc=SC, h01=H01, platinum_ids=None, platinum_gold=None, cikti="sonuclar/_kuru-kosu-ek")
    A = K.Analiz(EA.k5_ns(a, a.cikti))
    ids, gold, n = A.ids, A.gold, len(A.ids)
    R8 = {S: oku(p) for S, p in enumerate(H08)}
    MJ = {S: json.loads((WS / p / "metrics.json").read_text(encoding="utf-8")) for S, p in enumerate(H08)}
    for S in SS:
        assert sorted(R8[S]) == ids and MJ[S]["n_hata"] == 0
    cot = {S: A.dog(A.k_cot(S), gold, ids) for S in SS}
    h01 = {S: A.dog(A.k_deb(A.h01, S, 1), gold, ids) for S in SS}
    h04 = {S: {i: dogru_mu(R8[S][i]["karar_cogunluk_t1"], gold[i]) for i in ids} for S in SS}
    h08 = {S: {i: dogru_mu(R8[S][i]["karar"], gold[i]) for i in ids} for S in SS}
    for S in SS:   # ek_analiz ile tutarlılık
        assert r4(ort(int(h08[S][i]) for i in ids)) == EV["tam"]["acc"]["H08"]["seed"][S]
    O = {"surum": "h08-val-tahlil-v1", "kip": "VAL ek tahlili, E2 ekleri (keşifsel)", "betik_sha256": EA.sha256(Path(__file__).resolve()),
         "ek_analiz_val_sha256": EA.sha256(WS / "sonuclar/ek-analiz-val.json"), "ek_analiz_sha256": EA.sha256(WS / "scripts/ek_analiz.py"),
         "girdi": {"cot": COT, "sc": SC, "h01": H01, "h04": H04, "h08": H08}, "dislanan_gecersiz_402": GECERSIZ}
    # kümeler
    kararli = [i for i in ids if all(cot[S][i] for S in SS)]
    kum = {"kararli_dogru_n": len(kararli)}
    for ad, D in (("H08", h08), ("H04", h04), ("H01", h01)):
        kum[f"kararli_bozulma_{ad}"] = [sum(not D[S][i] for i in kararli) for S in SS]
        kum[f"kararli_bozulma_{ad}_ids"] = {S: [i for i in kararli if not D[S][i]] for S in SS}
    for kad, kume in (("kurtarilabilir12", T1.KURTARILABILIR12), ("kararsiz11", T1.KARARSIZ11)):
        kum[f"{kad}_wc_vs_cot"] = [sum((not cot[S][i]) and h08[S][i] for i in kume) for S in SS]
        kum[f"{kad}_cw_vs_cot"] = [sum(cot[S][i] and not h08[S][i] for i in kume) for S in SS]
        kum[f"{kad}_h08_dogru"] = [sum(h08[S][i] for i in kume) for S in SS]
    kum["hata_3_3_h08"] = sorted(i for i in ids if not any(h08[S][i] for S in SS))
    for ad, haric in (("temiz_293_altin7_haric", T1.ALTIN7), ("temiz_298_guclu2_haric", T1.GUCLU2)):
        sub = [i for i in ids if i not in set(haric)]
        bt = K.Boot(len(sub))
        kum[ad] = {"R1_H08_vs_CoT": {k: v for k, v in A.kiyas("H08 − CoT", h08, cot, sub, bt, ad).items() if k != "seed"},
                   "R4_H08_vs_H01": {k: v for k, v in A.kiyas("H08 − H01", h08, h01, sub, K.Boot(len(sub)), ad).items() if k != "seed"}}
    O["kumeler"] = kum
    # Judge
    dil = {}
    for d in ("3_3", "2_1", "1_1_1", "none_lu"):
        dil[d] = {"n": sum(MJ[S][f"n_bolunme_{d}"] for S in SS), "ezme": sum(MJ[S][f"ezme_n_{d}"] for S in SS),
                  "ezme_dogru": sum(MJ[S][f"ezme_dogru_n_{d}"] for S in SS)}
    vakalar = []
    for S in SS:
        for i in ids:
            r = R8[S][i]
            if r["ezme"] or r["bolunme"] != "3/3":
                vakalar.append({"S": S, "id": i, "gold": gold[i], "bolunme": r["bolunme"], "t1_predler": r["predler"],
                                "cogunluk": r["karar_cogunluk"], "judge": r["judge"]["pred"], "ezme": r["ezme"], "azinlik_secti": r["azinlik_secti"],
                                "havuz_disi": r["havuz_disi"], "h08_dogru": h08[S][i], "h04_dogru": h04[S][i], "h01_dogru": h01[S][i],
                                "cot_dogru": cot[S][i], "altin_supheli": i in set(T1.ALTIN7), "altin_guclu": i in set(T1.GUCLU2),
                                "judge_cikti_token": r["judge"].get("completion_tokens")})
    yo = [sum(EV["mekanizma"]["H08"][str(S)]["judge_yanlis_onay"][k] for S in SS) for k in (0, 1)]
    O["judge"] = {"dilim": dil, "ezme_toplam": [sum(MJ[S]["ezme_n"] for S in SS), 3 * n],
                  "ezme_dogru_toplam": sum(MJ[S]["ezme_dogru_n"] for S in SS),
                  "ezme_wilson": EA.wilson(sum(MJ[S]["ezme_n"] for S in SS), 3 * n),
                  "oybirligi_ezme": sum(MJ[S]["oybirligi_ezme_n"] for S in SS),
                  "azinlik_secme": [sum(MJ[S]["azinlik_secme_n"] for S in SS), sum(MJ[S]["azinlik_secme_dogru_n"] for S in SS)],
                  "havuz_disi": [sum(MJ[S]["havuz_disi_n"] for S in SS), sum(MJ[S]["havuz_disi_dogru_n"] for S in SS)],
                  "judge_none": sum(MJ[S]["judge_none_n"] for S in SS), "judge_kirpildi": sum(MJ[S]["judge_kirpildi_n"] for S in SS),
                  "yedekli_eksi_kati": [MJ[S]["delta_yedekli_eksi_kati"] for S in SS],
                  "yanlis_onay_havuz": [yo[0], yo[1], r4(yo[0] / yo[1]), EA.wilson(*yo)],
                  "cikti_token_ort": [MJ[S]["judge_ort_cikti_token"] for S in SS], "cikti_token_maks": [MJ[S]["judge_maks_cikti_token"] for S in SS],
                  "girdi_token_ort": [MJ[S]["judge_ort_girdi_token"] for S in SS],
                  "secici_hakem_kesifsel_acc": [MJ[S]["val_accuracy_secici_hakem_kesifsel"] for S in SS],
                  "vakalar_bolunmus_veya_ezme": vakalar}
    # Critic (kaynak H04 kaydı; metrics.json H08 koşumunda yeniden hesaplandı)
    def top(k):
        return sum(MJ[S][k] for S in SS)
    O["critic"] = {"yanlis_alarm": [top("critic_yanlis_alarm_pay"), top("critic_yanlis_alarm_payda"),
                                    r4(top("critic_yanlis_alarm_pay") / top("critic_yanlis_alarm_payda")),
                                    EA.wilson(top("critic_yanlis_alarm_pay"), top("critic_yanlis_alarm_payda"))],
                   "yanlis_alarm_oybirligi": [top("critic_yanlis_alarm_oybirligi_pay"), top("critic_yanlis_alarm_oybirligi_payda")],
                   "yanlis_alarm_bolunmus": [top("critic_yanlis_alarm_bolunmus_pay"), top("critic_yanlis_alarm_bolunmus_payda")],
                   "duyarlilik": [top("critic_duyarlilik_pay"), top("critic_duyarlilik_payda"),
                                  r4(top("critic_duyarlilik_pay") / top("critic_duyarlilik_payda"))],
                   "verdict": {"CORRECT": top("verdict_correct_n"), "INCORRECT": top("verdict_incorrect_n"), "None": top("verdict_none_n")},
                   "uyum_incorrect_seed": [MJ[S]["critic_uyum_incorrect"] for S in SS],
                   "uyum_incorrect_havuz": r4(sum(MJ[S]["critic_uyum_incorrect"] * MJ[S]["critic_uyum_incorrect_payda"] for S in SS)
                                              / top("critic_uyum_incorrect_payda")),
                   "uyum_correct_havuz": r4(sum(MJ[S]["critic_uyum_correct"] * MJ[S]["critic_uyum_correct_payda"] for S in SS)
                                            / top("critic_uyum_correct_payda")),
                   "cw_yanlis_alarm_ajan": [MJ[S]["cw_yanlis_alarm_n"] for S in SS],
                   "M1_n": [MJ[S]["M1_n"] for S in SS], "M3": [MJ[S]["M3"] for S in SS], "K1_K2_K3": [[MJ[S]["K1"], MJ[S]["K2"], MJ[S]["K3"]] for S in SS],
                   "maske_kacak": top("maske_kacak_n")}
    # H-ana
    cw = sum(EV["tam"]["E2"]["R1"]["seed"][str(S)]["c_cw"] for S in SS)
    wc = sum(EV["tam"]["E2"]["R1"]["seed"][str(S)]["b_wc"] for S in SS)
    cd, wd = sum(sum(cot[S].values()) for S in SS), sum(n - sum(cot[S].values()) for S in SS)
    zin = EV["mekanizma"]["H08"]
    O["h_ana"] = {"H_ana_1_vs_CoT": {"C→W": [cw, cd, r4(cw / cd), EA.wilson(cw, cd)], "W→C": [wc, wd, r4(wc / wd), EA.wilson(wc, wd)]},
                  "H_ana_2_zincir_toplam": {k: [sum(zin[str(S)]["zincir_gecis"][k][x] for S in SS) for x in ("W→C", "C→W")]
                                            for k in ("L1→L2c", "L2c→L2cj", "L2→L2cj")},
                  "H_ana_3_ajan": {"cw_oybirligi": [top("cw_ajan_t0_t1_oybirligi_n"), top("cw_ajan_t0_t1_oybirligi_payda")],
                                   "cw_bolunmus": [top("cw_ajan_t0_t1_bolunmus_n"), top("cw_ajan_t0_t1_bolunmus_payda")],
                                   "wc_bolunmus": [top("wc_ajan_t0_t1_bolunmus_n"), top("wc_ajan_t0_t1_bolunmus_payda")],
                                   "uyum_t1": [MJ[S]["uyum_orani_t1"] for S in SS]}}
    O["h_ana"]["H_ana_3_ajan"]["cw_bolunmus_wilson"] = EA.wilson(*O["h_ana"]["H_ana_3_ajan"]["cw_bolunmus"])
    O["h_ana"]["H_ana_3_ajan"]["wc_bolunmus_wilson"] = EA.wilson(*O["h_ana"]["H_ana_3_ajan"]["wc_bolunmus"])
    # maliyet
    O["maliyet"] = {"token_per_problem_seed": [MJ[S]["token_per_problem"] for S in SS], "token_per_problem": r4(ort(MJ[S]["token_per_problem"] for S in SS) / 1) ,
                    "judge_token_per_problem": [MJ[S]["judge_token_per_problem"] for S in SS],
                    "critic_token_per_problem": [MJ[S]["critic_token_per_problem"] for S in SS],
                    "h04_kaynak_token_per_problem": [MJ[S]["h04_kaynak_token_per_problem"] for S in SS],
                    "cagri_per_problem": 8, "yeni_cagri": [MJ[S]["n_cagri"] for S in SS], "yeni_token": [MJ[S]["toplam_token"] for S in SS],
                    "n_429": [MJ[S]["n_429"] for S in SS], "duvar_sn": [MJ[S]["duvar_sure_sn"] for S in SS],
                    "duman_onucus": {p: json.loads((WS / p / "metrics.json").read_text(encoding="utf-8")).get("n_cagri")
                                     for p in ("runs/20261024-023024_h08-duman_s0", "runs/20261024-023029_h08-onucus_s0")},
                    "duman_onucus_token": {p: json.loads((WS / p / "metrics.json").read_text(encoding="utf-8")).get("toplam_token")
                                           for p in ("runs/20261024-023024_h08-duman_s0", "runs/20261024-023029_h08-onucus_s0")},
                    "gecersiz_402_cagri": {p: (json.loads((WS / p / "progress.json").read_text(encoding="utf-8")).get("n_cagri")
                                               if (WS / p / "progress.json").exists() else None) for p in GECERSIZ}}
    O["k"] = {"k_c": 8, "k_t": EV["k"]["k_t"]["H08"], "token_per_problem_ek_analiz": EV["k"]["token"]["H08"],
              "kural": "round(val H08 token/problem ÷ 371.5) ∈ [1,30]; H08 token = H04 kaynak t≤1 (+Critic) + Judge (on-kayit-ek §0)",
              "oran": r4(EV["k"]["token"]["H08"]["token_per_problem"] / EA.TOK_SC)}
    O["durum"] = "TAMAM"
    out = WS / "sonuclar/tahlil-ek-val-h08.json"
    out.write_text(json.dumps(EA.jnorm(O), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"[h08] → {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
