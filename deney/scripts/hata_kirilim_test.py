#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hata_kirilim_test.py — K5 §3.3 ön-kayıtlı adım: "hata_kirilim.py test kayıtlarında koşulur (CoT ve D, önce/sonra)".
API'ye istek ATMAZ; yeni koşum/arama/eşik YOK. Test kilidi kapandıktan SONRA, birleşik test kayıtlarını okur.

Neden ayrı dosya: hata_kirilim.py val300'e (SC havuzu, elle tür etiketleri, train teşhisi) sabit kodludur. Val davranışını
değiştirmemek için o betiğe DOKUNULMADI; yalnız yardımcıları (wilson, mcnemar_p, oku) içe aktarılır. Kırılım tanımları
val betiğiyle aynıdır: n_steps kutusu min(n_steps,6) ("6+"), soru uzunluğu = boşlukla ayrılmış kelime sayısı, çeyrekler
o split'in kendisinden (val betiğindeki gibi), çıktı uzunluğu = eval_count (CoT) / completion_tokens (ajan), eşikler 500/1000.

ELLE TÜR ETİKETİ YOK (test'te ön-kayıtlı değil). Otomatik tür:
  kirpilma  : CoT yanıtı kırpıldı / H01 kararında t1 ajanlarının çoğunluğu kırpıldı
  cikarma   : pred None ya da çıkarma kuralı boxed dışı (answer_is, son_sayi, boxed_cok_sayi, ...)
  etiketsiz : diğer
Ek bayrak (KEŞİFSEL — test görüldükten sonra): Platinum'un çıkardığı / yeniden etiketlediği 120 problem
("altın şüpheli vekili"). Platinum eşlemesi kilit öncesi yapıldı ama hata kırılımında kullanımı ön-kayıtlı değildir.
Ayrıca "CoT çıktı uzunluğu üçte-birlikleri" kırılımı KEŞİFSEL'dir (val betiğinde yok).

Kullanım (WS kökünden):  env/.venv/bin/python -I scripts/hata_kirilim_test.py
Çıktı: sonuclar/hata-kirilim-test.csv (uzun biçim, val ile aynı sütunlar), sonuclar/hata-kirilim-test.md,
       sonuclar/hata-kirilim-test-sayilar.json
"""
from __future__ import annotations

import collections
import csv
import glob
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

WS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS / "scripts"))
from hata_kirilim import mcnemar_p, oku, wilson  # noqa: E402

SEEDS = (0, 1, 2)
KESIF = "test görüldükten sonra (keşifsel)"


def run_bul(desen):
    g = sorted(glob.glob(str(WS / "runs" / desen)))
    assert len(g) == 1, (desen, g)
    return Path(g[0])


def main():
    assert (WS / "sonuclar/K5_TEST_KILIDI_KAPANDI").exists(), "test kilidi kapanmadan koşulmaz"
    T = {r["id"]: r for r in oku(WS / "data/splits/test1319.jsonl")}
    ids = list(T)
    assert len(ids) == 1319
    plat = set(json.load(open(WS / "data/splits/test_platinum_ids.json"))["ids"])
    relab = set(json.load(open(WS / "data/splits/test_platinum_gold.json"))["gold"])
    plat_supheli = {i for i in ids if i not in plat} | relab   # 110 çıkarılan + 10 yeniden etiketli
    qlen = {i: len(T[i]["question"].split()) for i in ids}

    cot_dirs = {s: run_bul(f"*_cot-test_s{s}_birlesik") for s in SEEDS}
    h01_dirs = {s: run_bul(f"*_h01-test_s{s}_birlesik") for s in SEEDS}
    cot, h01 = {}, {}
    for s in SEEDS:
        cot[s] = {r["id"]: r for r in oku(cot_dirs[s] / "predictions.jsonl")}
        h01[s] = {r["id"]: r for r in oku(h01_dirs[s] / "predictions.jsonl")}
        assert set(cot[s]) == set(h01[s]) == set(ids)
        assert all(r["seed"] == s for r in cot[s].values()) and all(r["seed_S"] == s for r in h01[s].values())

    def cdog(s, i):
        return bool(cot[s][i]["dogru"])

    def hdog(s, i):
        return bool(h01[s][i]["dogru"])

    S = {"girdi": {"cot": [d.name for d in cot_dirs.values()], "h01": [d.name for d in h01_dirs.values()],
                   "split": "test1319", "n": len(ids)},
         "betik_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         "etiket_politikasi": "elle tür etiketi yok; otomatik tür (kirpilma/cikarma/etiketsiz)",
         "kesifsel_bolumler": ["platinum_supheli_bayragi", "kirilim_cot_cikti_ucte_bir"]}
    S["acc_seed"] = {"CoT": [round(float(np.mean([cdog(s, i) for i in ids])), 4) for s in SEEDS],
                     "H01": [round(float(np.mean([hdog(s, i) for i in ids])), 4) for s in SEEDS]}
    rows = []

    def satir(tablo, grup, kol, seed, n=None, nd=None, deger=None, not_=""):
        rows.append({"tablo": tablo, "grup": grup, "kol": kol, "seed": seed, "n": n, "n_dogru": nd,
                     "n_yanlis": (n - nd) if (n is not None and nd is not None) else None,
                     "dogruluk": round(nd / n, 4) if (n and nd is not None) else None, "deger": deger, "not": not_})

    # ── önce/sonra kırılımı: grup başına CoT vs H01 (aynı seed eşleşmeli) ──
    def kirilim(ad, anahtar, etiket=""):
        gruplar = collections.defaultdict(list)
        for i in ids:
            gruplar[anahtar(i)].append(i)
        out = {}
        for g in sorted(gruplar):
            gi = gruplar[g]
            for s in SEEDS:
                satir(ad, g, "CoT", s, len(gi), sum(cdog(s, i) for i in gi))
                satir(ad, g, "H01", s, len(gi), sum(hdog(s, i) for i in gi))
            nb = len(gi) * len(SEEDS)
            nc = sum(cdog(s, i) for s in SEEDS for i in gi)
            nh = sum(hdog(s, i) for s in SEEDS for i in gi)
            b = sum((not cdog(s, i)) and hdog(s, i) for s in SEEDS for i in gi)   # W→C (CoT yanlış, H01 doğru)
            c = sum(cdog(s, i) and not hdog(s, i) for s in SEEDS for i in gi)     # C→W
            d = {"n_problem": len(gi), "n_yanit": nb,
                 "cot_acc": round(nc / nb, 4), "cot_ci95": wilson(nc, nb), "cot_yanlis": nb - nc,
                 "h01_acc": round(nh / nb, 4), "h01_ci95": wilson(nh, nb), "h01_yanlis": nb - nh,
                 "delta_puan": round(100 * (nh - nc) / nb, 2), "W2C": b, "C2W": c,
                 "mcnemar_p_havuz": round(mcnemar_p(b, c), 4)}
            out[g] = d
            satir(ad, g, "CoT", "birlesik", nb, nc, deger=str(d["cot_ci95"]), not_=etiket)
            satir(ad, g, "H01", "birlesik", nb, nh, deger=str(d["h01_ci95"]), not_=etiket)
            satir(ad, g, "H01-CoT", "birlesik", nb, None, deger=d["delta_puan"],
                  not_=f"W2C={b} C2W={c} mcnemar_p_havuz={d['mcnemar_p_havuz']} (seed havuzlu, tanımlayıcı) {etiket}".strip())
        return out

    S["kirilim_n_steps"] = kirilim(
        "n_steps", lambda i: f"{min(T[i]['n_steps'], 6)}{'+' if T[i]['n_steps'] >= 6 else ''}")
    q = np.percentile(list(qlen.values()), [25, 50, 75])
    S["soru_kelime_ceyrekler"] = [float(x) for x in q]

    def qbin(i):
        L = qlen[i]
        if L <= q[0]:
            return f"Q1 (≤{int(q[0])} kel.)"
        if L <= q[1]:
            return f"Q2 ({int(q[0]) + 1}–{int(q[1])})"
        if L <= q[2]:
            return f"Q3 ({int(q[1]) + 1}–{int(q[2])})"
        return f"Q4 (>{int(q[2])})"
    S["kirilim_soru_uzunlugu"] = kirilim("soru_uzunlugu", qbin)

    # KEŞİFSEL: CoT ortalama çıktı uzunluğu (problem başına 3 seed ort.) üçte-birlikleri
    cot_tok_p = {i: float(np.mean([cot[s][i]["eval_count"] for s in SEEDS])) for i in ids}
    t3 = np.percentile(list(cot_tok_p.values()), [100 / 3, 200 / 3])
    S["cot_cikti_ucte_bir_esik"] = [float(x) for x in t3]

    def tbin(i):
        v = cot_tok_p[i]
        return f"T1 (≤{int(t3[0])} tok)" if v <= t3[0] else (f"T2 ({int(t3[0]) + 1}–{int(t3[1])})" if v <= t3[1]
                                                             else f"T3 (>{int(t3[1])})")
    S["kirilim_cot_cikti_ucte_bir"] = kirilim("cot_cikti_ucte_bir", tbin, KESIF)

    # eğilim: problem başına yanlış sayısı ~ n_steps / kelime (Spearman), iki kol için
    ns = np.array([T[i]["n_steps"] for i in ids])
    ql = np.array([qlen[i] for i in ids])
    for kol, f in (("CoT", cdog), ("H01", hdog)):
        ny = np.array([sum(not f(s, i) for s in SEEDS) for i in ids])
        S[f"spearman_yanlis_nsteps_{kol}"] = [round(float(x), 4) for x in stats.spearmanr(ny, ns)]
        S[f"spearman_yanlis_kelime_{kol}"] = [round(float(x), 4) for x in stats.spearmanr(ny, ql)]

    # ── çıktı uzunluğu ve kırpılma ──
    tok_d = [cot[s][i]["eval_count"] for s in SEEDS for i in ids if cdog(s, i)]
    tok_y = [cot[s][i]["eval_count"] for s in SEEDS for i in ids if not cdog(s, i)]
    S["cot_cikti_tok_medyan_dogru_yanlis"] = [float(np.median(tok_d)), float(np.median(tok_y))]
    S["cot_cikti_tok_mannwhitney_p"] = float(stats.mannwhitneyu(tok_y, tok_d, alternative="greater").pvalue)
    S["cot_cikti_tok_auroc_hata"] = round(float(stats.mannwhitneyu(tok_y, tok_d).statistic / (len(tok_y) * len(tok_d))), 4)
    for esik in (500, 1000):
        n_ust = sum(t > esik for t in tok_d + tok_y)
        n_ust_y = sum(t > esik for t in tok_y)
        S[f"cot_cikti_tok_gt{esik}"] = {"n_cikti": n_ust, "n_yanlis": n_ust_y,
                                        "hata_orani": round(n_ust_y / n_ust, 4) if n_ust else None,
                                        "yanlislarin_payi": round(n_ust_y / len(tok_y), 4)}
        satir("cikti_uzunlugu", f">{esik} tok", "CoT", "birlesik", n_ust, n_ust - n_ust_y)

    # H01: karar başına t1 ajanlarının ortalama completion_tokens'ı (CoT eval_count ile aynı birim: tek yanıt)
    def h01_t1_tok(s, i):
        return float(np.mean([a["completion_tokens"] for a in h01[s][i]["turlar"][-1]["ajanlar"]]))
    hd = [h01_t1_tok(s, i) for s in SEEDS for i in ids if hdog(s, i)]
    hy = [h01_t1_tok(s, i) for s in SEEDS for i in ids if not hdog(s, i)]
    S["h01_t1_ajan_tok_medyan_dogru_yanlis"] = [float(np.median(hd)), float(np.median(hy))]
    S["h01_t1_ajan_tok_auroc_hata"] = round(float(stats.mannwhitneyu(hy, hd).statistic / (len(hy) * len(hd))), 4)
    for esik in (500, 1000):
        hall = hd + hy
        n_ust = sum(t > esik for t in hall)
        n_ust_y = sum(t > esik for t in hy)
        S[f"h01_t1_ajan_tok_gt{esik}"] = {"n_karar": n_ust, "n_yanlis": n_ust_y,
                                          "hata_orani": round(n_ust_y / n_ust, 4) if n_ust else None,
                                          "yanlislarin_payi": round(n_ust_y / len(hy), 4)}
        satir("cikti_uzunlugu", f">{esik} tok (t1 ajan ort.)", "H01", "birlesik", n_ust, n_ust - n_ust_y)

    # ── otomatik hata türü (yanlış yanıt / yanlış karar düzeyinde) ──
    def tur_cot(r):
        if r["kirpildi"]:
            return "kirpilma"
        if r["pred"] is None or r["cikarma_kurali"] != "boxed":
            return "cikarma"
        return "etiketsiz"

    def tur_h01(r):
        aj = r["turlar"][-1]["ajanlar"]
        if sum(a["kirpildi"] for a in aj) * 2 > len(aj):
            return "kirpilma"
        if r["karar"] is None or sum(a["cikarma_kurali"] != "boxed" for a in aj) * 2 > len(aj):
            return "cikarma"
        return "etiketsiz"
    tur = {"CoT": collections.Counter(), "H01": collections.Counter()}
    tur_seed = {"CoT": {s: collections.Counter() for s in SEEDS}, "H01": {s: collections.Counter() for s in SEEDS}}
    plat_y = {"CoT": 0, "H01": 0}
    for s in SEEDS:
        for i in ids:
            if not cdog(s, i):
                t = tur_cot(cot[s][i]); tur["CoT"][t] += 1; tur_seed["CoT"][s][t] += 1; plat_y["CoT"] += i in plat_supheli
            if not hdog(s, i):
                t = tur_h01(h01[s][i]); tur["H01"][t] += 1; tur_seed["H01"][s][t] += 1; plat_y["H01"] += i in plat_supheli
    TURLER = ["kirpilma", "cikarma", "etiketsiz"]
    S["oto_tur_birlesik"] = {k: {t: tur[k].get(t, 0) for t in TURLER} for k in tur}
    S["oto_tur_seed"] = {k: {s: {t: tur_seed[k][s].get(t, 0) for t in TURLER} for s in SEEDS} for k in tur}
    S["n_yanlis"] = {k: sum(tur[k].values()) for k in tur}
    for k in tur:
        for t in TURLER:
            for s in SEEDS:
                satir("oto_hata_turu", t, k, s, deger=tur_seed[k][s].get(t, 0))
            satir("oto_hata_turu", t, k, "birlesik", deger=tur[k].get(t, 0))
    # KEŞİFSEL bayrak: Platinum'un çıkardığı/yeniden etiketlediği problemlerdeki yanlışlar
    S["platinum_supheli_bayragi"] = {"n_problem": len(plat_supheli), "not": KESIF,
                                     **{k: {"yanlis": plat_y[k], "pay": round(plat_y[k] / S["n_yanlis"][k], 4)} for k in plat_y}}
    for k in plat_y:
        satir("platinum_supheli_yanlis", "Platinum çıkarılan/yeniden etiketli (120)", k, "birlesik",
              deger=plat_y[k], not_=f"pay={S['platinum_supheli_bayragi'][k]['pay']} {KESIF}")
    S["kirpilma_yanit"] = {"CoT_yanit_kirpildi": sum(cot[s][i]["kirpildi"] for s in SEEDS for i in ids),
                           "H01_ajan_kirpildi_t0": sum(a["kirpildi"] for s in SEEDS for i in ids
                                                       for a in h01[s][i]["turlar"][0]["ajanlar"]),
                           "H01_ajan_kirpildi_t1": sum(a["kirpildi"] for s in SEEDS for i in ids
                                                       for a in h01[s][i]["turlar"][-1]["ajanlar"])}

    # ── seed tutarlılığı: k/3 seed doğru, CoT × H01 çapraz tablo ──
    nc = {i: sum(cdog(s, i) for s in SEEDS) for i in ids}
    nh = {i: sum(hdog(s, i) for s in SEEDS) for i in ids}
    S["tutarlilik"] = {"CoT": {k: sum(nc[i] == k for i in ids) for k in range(4)},
                       "H01": {k: sum(nh[i] == k for i in ids) for k in range(4)},
                       "capraz_cot_satir_h01_sutun": [[sum(nc[i] == a and nh[i] == b for i in ids) for b in range(4)]
                                                      for a in range(4)]}
    for k in range(4):
        satir("tutarlilik", f"{k}/3 seed doğru", "CoT", "birlesik", deger=S["tutarlilik"]["CoT"][k])
        satir("tutarlilik", f"{k}/3 seed doğru", "H01", "birlesik", deger=S["tutarlilik"]["H01"][k])
    S["hep_yanlis"] = {"CoT": sum(nc[i] == 0 for i in ids), "H01": sum(nh[i] == 0 for i in ids),
                       "ikisi_de": sum(nc[i] == 0 and nh[i] == 0 for i in ids)}

    # ── iç tutarlılık denetimleri ──
    tot_b = sum(v["W2C"] for v in S["kirilim_n_steps"].values())
    tot_c = sum(v["C2W"] for v in S["kirilim_n_steps"].values())
    S["toplam_W2C_C2W"] = [tot_b, tot_c]
    for ad in ("kirilim_soru_uzunlugu", "kirilim_cot_cikti_ucte_bir"):
        assert sum(v["W2C"] for v in S[ad].values()) == tot_b and sum(v["C2W"] for v in S[ad].values()) == tot_c
    assert S["n_yanlis"]["CoT"] == sum(v["cot_yanlis"] for v in S["kirilim_n_steps"].values())

    out = WS / "sonuclar"
    with open(out / "hata-kirilim-test.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tablo", "grup", "kol", "seed", "n", "n_dogru", "n_yanlis", "dogruluk", "deger", "not"])
        w.writeheader()
        w.writerows(rows)
    json.dump(S, open(out / "hata-kirilim-test-sayilar.json", "w"), indent=1, ensure_ascii=False, default=str)
    rapor(S, out / "hata-kirilim-test.md")
    print(json.dumps({k: S[k] for k in ("acc_seed", "n_yanlis", "oto_tur_birlesik", "toplam_W2C_C2W", "hep_yanlis")},
                     ensure_ascii=False, default=str))


def rapor(S, p):
    L = ["# Test hata kırılımı — CoT (önce) vs H01 Du tartışması (sonra), test1319 × 3 seed",
         "",
         "*Üretici: `scripts/hata_kirilim_test.py` (sha256 `" + S["betik_sha256"][:12] + "…`). K5 §3.3 ön-kayıtlı adım; test kilidi "
         "kapandıktan sonra birleşik kayıtlardan, API'siz. Yeni arama/eşik yok. Elle tür etiketi YOK (test'te ön-kayıtlı değil); "
         "yalnız otomatik türler. \"KEŞİFSEL\" işaretli satırlar test görüldükten sonra eklenmiştir ve karar etkilemez.*",
         "",
         f"Seed doğrulukları: CoT {S['acc_seed']['CoT']} · H01 {S['acc_seed']['H01']} (k5-analiz ile aynı olmalı). "
         f"Toplam yanlış yanıt (3 seed): CoT {S['n_yanlis']['CoT']}, H01 {S['n_yanlis']['H01']}. "
         f"Eşleşmiş geçiş (aynı seed): W→C {S['toplam_W2C_C2W'][0]}, C→W {S['toplam_W2C_C2W'][1]}.",
         ""]

    def tablo(baslik, d):
        L.extend([f"## {baslik}", "", "| grup | problem | CoT doğ. [GA] | H01 doğ. [GA] | Δ (puan) | W→C / C→W | McNemar p (havuz) |",
                  "|---|---|---|---|---|---|---|"])
        for g, v in d.items():
            L.append(f"| {g} | {v['n_problem']} | {v['cot_acc']:.4f} {v['cot_ci95']} | {v['h01_acc']:.4f} {v['h01_ci95']} | "
                     f"{v['delta_puan']:+.2f} | {v['W2C']} / {v['C2W']} | {v['mcnemar_p_havuz']} |")
        L.append("")
    tablo("1. n_steps (altın çözüm adım sayısı; 6+ birleşik)", S["kirilim_n_steps"])
    tablo(f"2. Soru uzunluğu (kelime; test1319 çeyrekleri {S['soru_kelime_ceyrekler']})", S["kirilim_soru_uzunlugu"])
    tablo(f"3. KEŞİFSEL — CoT problem-ortalama çıktı uzunluğu üçte-birlikleri (eşik {[round(x, 1) for x in S['cot_cikti_ucte_bir_esik']]})",
          S["kirilim_cot_cikti_ucte_bir"])
    L.append("Uyarı: tabakalama değişkeni CoT'un KENDİ çıktısından türetildi (içsel). CoT'un uzun ve yanlış olduğu problemler "
             "T3'te toplandığından, bağımsız yeniden örnekleme yapan her kol (SC dahil) burada ortalamaya dönüşle kazanır; "
             "T3'teki Δ tartışmaya özgü bir etki olarak okunmaz.")
    L.append("")
    L.append("McNemar p seed-havuzlu (3×n yanıt) ve tanımlayıcıdır; ön-kayıtlı çıkarım seed başına Holm'dur (k5-analiz). "
             "Kırılım grupları için anlamlılık iddia edilmez.")
    L.append("")
    L.extend(["## 4. Spearman (problem başına yanlış sayısı ~ zorluk)", "",
              f"- CoT: n_steps ρ={S['spearman_yanlis_nsteps_CoT']}, kelime ρ={S['spearman_yanlis_kelime_CoT']}",
              f"- H01: n_steps ρ={S['spearman_yanlis_nsteps_H01']}, kelime ρ={S['spearman_yanlis_kelime_H01']}", "",
              "## 5. Çıktı uzunluğu ve kırpılma", "",
              f"- CoT eval_count medyan doğru/yanlış: {S['cot_cikti_tok_medyan_dogru_yanlis']}; AUROC(hata) {S['cot_cikti_tok_auroc_hata']}; "
              f"MW p (yanlış>doğru) {S['cot_cikti_tok_mannwhitney_p']:.3g}",
              f"- CoT >500 tok: {S['cot_cikti_tok_gt500']}; >1000 tok: {S['cot_cikti_tok_gt1000']}",
              f"- H01 t1 ajan-ort. token medyan doğru/yanlış: {S['h01_t1_ajan_tok_medyan_dogru_yanlis']}; AUROC(hata) {S['h01_t1_ajan_tok_auroc_hata']}",
              f"- H01 >500: {S['h01_t1_ajan_tok_gt500']}; >1000: {S['h01_t1_ajan_tok_gt1000']}",
              f"- Kırpılma: {S['kirpilma_yanit']}", "",
              "## 6. Otomatik hata türü (yanlış yanıt / yanlış karar)", "",
              "| tür | CoT (3 seed) | H01 (3 seed) |", "|---|---|---|"])
    for t in ("kirpilma", "cikarma", "etiketsiz"):
        L.append(f"| {t} | {S['oto_tur_birlesik']['CoT'][t]} | {S['oto_tur_birlesik']['H01'][t]} |")
    pb = S["platinum_supheli_bayragi"]
    L.extend(["", f"KEŞİFSEL: Platinum'un çıkardığı/yeniden etiketlediği {pb['n_problem']} problemdeki yanlışlar — "
              f"CoT {pb['CoT']['yanlis']} (%{100 * pb['CoT']['pay']:.1f}), H01 {pb['H01']['yanlis']} (%{100 * pb['H01']['pay']:.1f}).",
              "", "## 7. Seed tutarlılığı (k/3 seed doğru)", "",
              f"- CoT {S['tutarlilik']['CoT']} · H01 {S['tutarlilik']['H01']}",
              f"- Çapraz (satır CoT k, sütun H01 k): {S['tutarlilik']['capraz_cot_satir_h01_sutun']}",
              f"- 3/3 yanlış: CoT {S['hep_yanlis']['CoT']}, H01 {S['hep_yanlis']['H01']}, ikisi de {S['hep_yanlis']['ikisi_de']}", ""])
    Path(p).write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
