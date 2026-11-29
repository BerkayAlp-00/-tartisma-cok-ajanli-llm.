#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hata_kirilim.py — K3.5 rakip hata analizi (deney-tahlilci Mod 1), ministral-8b-2512 kolu. API'ye istek ATMAZ.

Kullanım (WS kökünden):
    env/.venv/bin/python -I scripts/hata_kirilim.py
    env/.venv/bin/python -I scripts/hata_kirilim.py --cot runs/A runs/B runs/C --etiket H03   # K5 "önce/sonra"
Girdi: CoT baseline koşumları (varsayılan k3-baseline-v2 seed 0/1/2) + SC havuzları (seed 9/10/11, N=10).
Çıktı (sonuclar/; etiket baseline değilse "<etiket>-" önekli):
  hata-kirilim.csv           uzun biçim: tablo, grup, seed, n, n_dogru, n_yanlis, dogruluk, deger, not
  hata-analizi-sayilar.json  raporun tüm sayıları (makine-okunur tek kaynak)
Test kümesi (test1319) OKUNMAZ.

Elle etiketler (MANUEL) yalnız k3-baseline-v2 CoT vakaları içindir (24 vaka / 14 problem; hepsi okundu:
soru + altın çözüm + model content). Yeni koşumlardaki etiketsiz vakalar "etiketsiz" olarak çıkar; otomatik
alanlar (kırpılma, çıkarma kuralı, çıktı token) her zaman hesaplanır.
"""
from __future__ import annotations

import argparse
import collections
import csv
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

WS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS / "scripts"))
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402

RNG = np.random.default_rng(20261020)
B_BOOT = 2000
M_PERM = 400

# ── Elle etiketler ────────────────────────────────────────────────────────────────────────────
# tur: hesap | okuma | birim | kirpilma | cikarma | altin   (birincil kök neden, tek)
# altin_suphe: guclu | orta | zayif | ""  (birincilden bağımsız işaret)
GEREKCE = {
    "train-1969": ("okuma", "", "‘Steve takes 4 … still has 7 less than Stacy started with’: ilişki yönü ters "
                   "kuruldu (25+4=29; doğrusu 25−4=21). SC 30/30 doğru → seyrek örnekleme kazası."),
    "train-201": ("okuma", "", "‘next three weeks … same number as the total of the first two weeks’ (=14 toplam) "
                  "s1'de 7/hafta, s2'de 14/hafta okundu. Metin açık; kurulum hatası. SC 15/30."),
    "train-2651": ("okuma", "", "‘at least how many trees’ aşırı yorumlandı: önce \\boxed{91}, sonra kendini "
                   "düzeltip 6·13+12=90. Çıkarıcı son kutuyu doğru aldı (modelin nihai kararı 90)."),
    "train-3515": ("kirpilma", "", "7 adımlı iş-bölüşümü optimizasyonu; s0/s2 4096 tokende LP çözerken kırpıldı "
                   "(son_sayi 0.83/1800), s1 kırpılmadı ama LP'yi yanlış çözdü (4320; Hugo 4320 sn'de en fazla "
                   "1440 kutu yapabilir → olurlu değil). Altın 7200 doğru."),
    "train-4834": ("okuma", "zayif", "Basamak sayısı çit direği: altın 600/6=100 basamak, model 600/6+1=101 → 151.5. "
                   "Altın okuması savunulabilir ama tek değil. SC çoğunluğu 151.5 (21/30)."),
    "train-5458": ("okuma", "orta", "‘If he has 4 barrels and a cask stores 20 gallons’: model ‘4 varil VE bir fıçı’ "
                   "diye ayrıştırıp fıçıyı ekledi (192). Sözdizimsel belirsizlik; SC çoğunluğu 192 (23/30)."),
    "train-5502": ("okuma", "", "‘80 novels, half as many as the number of writing books’: oran yönü ters "
                   "(40 yazma kitabı). Metin açık; SC 15/30 → model için gerçekten kırılgan ilişki."),
    "train-5515": ("altin", "guclu", "‘each kid waits 2 minutes … 15 seconds’: literal okuma kişi başı fark 120−15=105; "
                   "altın toplam kuyruk süresi (3·120 − 6·15 = 270). 3/3 CoT ve 30/30 SC örneği 105 → altına "
                   "ulaşılamaz."),
    "train-5520": ("altin", "orta", "‘upgrade the $300 video card … one that costs twice as much. How much did he spend?’: "
                   "altın eski kartı düşüyor (2100), model tam fiyat ekliyor (2400). SC çoğunluğu 2400 (26/30)."),
    "train-5599": ("altin", "guclu", "Soruda yazım hatası (‘walks … 3/5’ ama altın bunu ‘jogged’ sayıyor). Kötü kurulmuş; "
                   "model literal okuyup 264 buluyor ve belirsizliği açıkça not ediyor. s1 ayrıca kırpıldı ama "
                   "\\boxed{264} çıkarıldı."),
    "train-5776": ("okuma", "zayif", "‘re-apply after 2 hours … 16 hours’: model 0..16 → 9 uygulama (çit direği) → 3 şişe "
                   "(10.5). Altın 8 uygulama; altın okuması baskın. SC 15/30."),
    "train-6058": ("okuma", "", "Misafir sayısı = yenen parça (28) yerine 28+4=32 kuruldu. Metin açık; SC 29/30."),
    "train-6286": ("okuma", "zayif", "‘(including the queen) … the queen had 12500 bees’: model 12500'ü kraliçe dahil "
                   "sayıyor, +1 ihmal (27200). Altın niyeti açık (+1 tuzak). 3/3 CoT, 29/30 SC → sistematik."),
    "train-6998": ("okuma", "", "‘For how many hours will she be reading the book?’ kalan süre (4) doğru bulundu, sonra "
                   "toplam süreye (210/30=7) geçildi; 2555 token aşırı düşünme. SC 30/30 doğru."),
}
# Vaka düzeyi istisna (problem etiketinden farklı birincil tür)
VAKA_ISTISNA = {("train-3515", 1): "hesap"}

TURLER = ["hesap", "okuma", "birim", "kirpilma", "cikarma", "altin"]
TUR_AD = {"hesap": "hesap/cebir", "okuma": "okuma/yorum (kurulum)", "birim": "birim/yuvarlama",
          "kirpilma": "kırpılma (4096 tok)", "cikarma": "cevap çıkarma", "altin": "altın etiket şüphesi"}


def oku(p):
    return [json.loads(x) for x in open(p, encoding="utf-8")]


def run_bul(desen):
    g = sorted(glob.glob(str(WS / "runs" / desen)))
    return g[-1] if g else None


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return float(min(1.0, 2 * stats.binom.cdf(min(b, c), n, 0.5)))


# ── SC yardımcıları ───────────────────────────────────────────────────────────────────────────
def sc_beklenen(preds, gold, k, m=M_PERM):
    """Havuzdan rastgele k'lık alt kümelerin (rastgele sıra → ilk-görülen eşitlik kuralı) çoğunluk doğruluğu
    beklentisi (Monte Carlo, m permütasyon)."""
    n = len(preds)
    if k >= n:
        idx = [RNG.permutation(n) for _ in range(m)]
    else:
        idx = [RNG.permutation(n)[:k] for _ in range(m)]
    return float(np.mean([dogru_mu(cogunluk_oyu([preds[i] for i in ii]), gold) for ii in idx]))


def oracle_k(c, n, k):
    if k > n:
        return float(c > 0)
    if n - c < k:
        return 1.0
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def boot_ci(v):
    v = np.asarray(v, float)
    bs = [v[RNG.integers(0, len(v), len(v))].mean() for _ in range(B_BOOT)]
    return [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cot", nargs="*", default=None)
    ap.add_argument("--sc", nargs="*", default=None)
    ap.add_argument("--etiket", default="baseline")
    ap.add_argument("--out", default=str(WS / "sonuclar"))
    a = ap.parse_args()
    cot_dirs = a.cot or [run_bul(f"*_baseline_s{s}") for s in (0, 1, 2)]
    sc_dirs = a.sc if a.sc is not None else [run_bul(f"*_sc-havuz_s{s}") for s in (9, 10, 11)]
    onek = "" if a.etiket == "baseline" else f"{a.etiket}-"
    out = Path(a.out)

    val = {r["id"]: r for r in oku(WS / "data/splits/val300.jsonl")}
    ids = list(val)
    qlen = {i: len(val[i]["question"].split()) for i in ids}
    rows, S = [], {"girdi": {"cot": [str(Path(d).name) for d in cot_dirs],
                             "sc": [str(Path(d).name) for d in sc_dirs]}}

    def satir(tablo, grup, seed, n=None, nd=None, deger=None, not_=""):
        rows.append({"tablo": tablo, "grup": grup, "seed": seed, "n": n, "n_dogru": nd,
                     "n_yanlis": (n - nd) if (n is not None and nd is not None) else None,
                     "dogruluk": round(nd / n, 4) if (n and nd is not None) else None,
                     "deger": deger, "not": not_})

    # ── CoT ──
    cot = {}
    for d in cot_dirs:
        P = oku(Path(d) / "predictions.jsonl")
        s = P[0]["seed"]
        cot[s] = {r["id"]: r for r in P}
    seeds = sorted(cot)
    S["cot_seed_acc"] = {s: round(sum(r["dogru"] for r in cot[s].values()) / 300, 4) for s in seeds}
    S["cot_ort"] = round(float(np.mean(list(S["cot_seed_acc"].values()))), 4)
    S["cot_std"] = round(float(np.std(list(S["cot_seed_acc"].values()), ddof=1)), 5)

    # ── 1. Hata türleri ──
    vakalar = []
    for s in seeds:
        for i, r in cot[s].items():
            if r["dogru"]:
                continue
            g = GEREKCE.get(i)
            tur = VAKA_ISTISNA.get((i, s), g[0] if g else "etiketsiz")
            vakalar.append({"id": i, "seed": s, "gold": val[i]["gold"], "pred": r["pred"], "tur": tur,
                            "altin_suphe": g[1] if g else "", "kirpildi": r["kirpildi"],
                            "kural": r["cikarma_kurali"], "cikti_tok": r["eval_count"],
                            "n_steps": val[i]["n_steps"], "soru_kelime": qlen[i]})
    S["n_vaka"] = len(vakalar)
    S["n_problem_hatali"] = len({v["id"] for v in vakalar})
    tur_say = {s: collections.Counter(v["tur"] for v in vakalar if v["seed"] == s) for s in seeds}
    tur_bir = collections.Counter(v["tur"] for v in vakalar)
    S["tur_seed"] = {s: dict(tur_say[s]) for s in seeds}
    S["tur_birlesik"] = dict(tur_bir)
    for t in TURLER + (["etiketsiz"] if "etiketsiz" in tur_bir else []):
        for s in seeds:
            satir("hata_turu", TUR_AD.get(t, t), s, deger=tur_say[s].get(t, 0))
        satir("hata_turu", TUR_AD.get(t, t), "birlesik", deger=tur_bir.get(t, 0))
    ast = collections.Counter(v["altin_suphe"] for v in vakalar if v["altin_suphe"])
    S["altin_suphe_vaka"] = dict(ast)
    S["altin_suphe_problem"] = {k: sorted({i for i, g in GEREKCE.items() if g[1] == k}) for k in ("guclu", "orta", "zayif")}
    S["kirpilma_tum_cot"] = {s: sum(r["kirpildi"] for r in cot[s].values()) for s in seeds}
    S["kirpilma_yanlis"] = sum(v["kirpildi"] for v in vakalar)
    for v in vakalar:
        satir("vaka", v["id"], v["seed"], deger=v["tur"],
              not_=f"gold={v['gold']} pred={v['pred']} altin_suphe={v['altin_suphe'] or '-'} "
                   f"kirp={int(v['kirpildi'])} kural={v['kural']} tok={v['cikti_tok']} n_steps={v['n_steps']} "
                   f"kelime={v['soru_kelime']}")

    # n_steps / soru uzunluğu kırılımı
    def kirilim(ad, anahtar):
        gruplar = collections.defaultdict(list)
        for i in ids:
            gruplar[anahtar(i)].append(i)
        out_ = {}
        for g in sorted(gruplar):
            gi = gruplar[g]
            for s in seeds:
                nd = sum(cot[s][i]["dogru"] for i in gi)
                satir(ad, g, s, len(gi), nd)
            ndb = sum(cot[s][i]["dogru"] for s in seeds for i in gi)
            nb = len(gi) * len(seeds)
            satir(ad, g, "birlesik", nb, ndb, deger=str(wilson(ndb, nb)))
            out_[g] = {"n_problem": len(gi), "acc_birlesik": round(ndb / nb, 4), "ci95": wilson(ndb, nb),
                       "n_hatali_problem": sum(1 for i in gi if any(not cot[s][i]["dogru"] for s in seeds))}
        return out_

    S["kirilim_n_steps"] = kirilim("n_steps", lambda i: f"{min(val[i]['n_steps'], 6)}{'+' if val[i]['n_steps'] >= 6 else ''}")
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
    # eğilim: problem başına yanlış sayısı ~ n_steps / kelime (Spearman)
    nyan = np.array([sum(not cot[s][i]["dogru"] for s in seeds) for i in ids])
    ns = np.array([val[i]["n_steps"] for i in ids])
    ql = np.array([qlen[i] for i in ids])
    S["spearman_yanlis_nsteps"] = [round(float(x), 4) for x in stats.spearmanr(nyan, ns)]
    S["spearman_yanlis_kelime"] = [round(float(x), 4) for x in stats.spearmanr(nyan, ql)]
    # çıktı uzunluğu: yanlışlar vs doğrular
    tok_d = [cot[s][i]["eval_count"] for s in seeds for i in ids if cot[s][i]["dogru"]]
    tok_y = [cot[s][i]["eval_count"] for s in seeds for i in ids if not cot[s][i]["dogru"]]
    S["cikti_tok_medyan_dogru_yanlis"] = [float(np.median(tok_d)), float(np.median(tok_y))]
    S["cikti_tok_mannwhitney_p"] = float(stats.mannwhitneyu(tok_y, tok_d, alternative="greater").pvalue)
    y_lab = [0] * len(tok_d) + [1] * len(tok_y)
    S["cikti_tok_auroc_hata"] = round(float(stats.mannwhitneyu(tok_y, tok_d).statistic / (len(tok_y) * len(tok_d))), 4)
    for esik in (500, 1000):
        n_ust = sum(t > esik for t in tok_d + tok_y)
        n_ust_y = sum(t > esik for t in tok_y)
        S[f"cikti_tok_gt{esik}"] = {"n_cikti": n_ust, "n_yanlis": n_ust_y,
                                    "hata_orani": round(n_ust_y / n_ust, 4) if n_ust else None,
                                    "yanlislarin_payi": round(n_ust_y / len(tok_y), 4)}
        satir("cikti_uzunlugu", f">{esik} tok", "birlesik", n_ust, n_ust - n_ust_y)
    del y_lab

    # ── 2. Seed'ler arası tutarlılık ──
    ndog = {i: sum(cot[s][i]["dogru"] for s in seeds) for i in ids}
    dag = collections.Counter(ndog.values())
    S["tutarlilik_dagilim"] = {k: dag.get(k, 0) for k in range(len(seeds) + 1)}
    S["hep_yanlis"] = sorted(i for i in ids if ndog[i] == 0)
    S["kararsiz"] = sorted(i for i in ids if 0 < ndog[i] < len(seeds))
    for k in range(len(seeds) + 1):
        satir("tutarlilik", f"{k}/{len(seeds)} seed doğru", "birlesik", deger=dag.get(k, 0))
    # tüm seed'ler aynı hatayı mı yapıyor?
    S["hep_yanlis_ayni_pred"] = {i: len({round(float(cot[s][i]["pred"] or -1e9), 6) for s in seeds}) == 1
                                 for i in S["hep_yanlis"]}

    # ── 3. SC havuzları ──
    havuz = collections.defaultdict(dict)   # seed -> id -> list of records (ornek_i sırası)
    for d in sc_dirs:
        P = oku(Path(d) / "predictions.jsonl")
        tmp = collections.defaultdict(list)
        for r in P:
            tmp[r["id"]].append(r)
        hs = int(Path(d).name.rsplit("_s", 1)[1])
        for i in tmp:
            havuz[hs][i] = sorted(tmp[i], key=lambda r: r["ornek_i"])
    hseeds = sorted(havuz)
    birlesik = {i: [r for hs in hseeds for r in havuz[hs][i]] for i in ids}
    tok_ornek = float(np.mean([r["eval_count"] + r["prompt_eval_count"] for i in ids for r in birlesik[i]]))
    tok_cot = float(np.mean([cot[s][i]["eval_count"] + cot[s][i]["prompt_eval_count"] for s in seeds for i in ids]))
    S["token_per_ornek_sc"] = round(tok_ornek, 1)
    S["token_per_cagri_cot"] = round(tok_cot, 1)

    sc_egri = {}
    havuzlar = {f"havuz_s{hs}": {i: havuz[hs][i] for i in ids} for hs in hseeds}
    havuzlar["birlesik30"] = birlesik
    for ad, H in havuzlar.items():
        N = len(next(iter(H.values())))
        ks = list(range(1, 11)) + ([15, 20, 25, 30] if N >= 30 else [])
        eg = {}
        for k in ks:
            per = [sc_beklenen([r["pred"] for r in H[i]], val[i]["gold"], k) for i in ids]
            c_i = [sum(r["dogru"] for r in H[i]) for i in ids]
            orc = [oracle_k(c, N, k) for c in c_i]
            # kayıtlı sıra (ilk k örnek) — rakip_kos.py metrics ile aynı tanım
            kay = float(np.mean([dogru_mu(cogunluk_oyu([r["pred"] for r in H[i][:k]]), val[i]["gold"]) for i in ids])) \
                if k <= N else None
            eg[k] = {"sc_beklenen": round(float(np.mean(per)), 4), "ci95": boot_ci(per),
                     "oracle": round(float(np.mean(orc)), 4), "oracle_ci95": boot_ci(orc),
                     "sc_kayitli_sira": round(kay, 4) if kay is not None else None,
                     "cagri_per_problem": k, "token_per_problem": round(k * tok_ornek, 0),
                     "dogru_per_1k_token": round(float(np.mean(per)) / (k * tok_ornek) * 1000, 4)}
            satir("sc_egrisi", ad, f"k={k}", deger=eg[k]["sc_beklenen"],
                  not_=f"ci95={eg[k]['ci95']} oracle={eg[k]['oracle']} kayitli={eg[k]['sc_kayitli_sira']} "
                       f"token/problem={eg[k]['token_per_problem']}")
        sc_egri[ad] = eg
    S["sc_egrisi"] = sc_egri

    # havuz içi doğru sayısı dağılımı ve "çoğunluk yanlış ama havuzda doğru var"
    c30 = {i: sum(r["dogru"] for r in birlesik[i]) for i in ids}
    maj30 = {i: dogru_mu(cogunluk_oyu([r["pred"] for r in birlesik[i]]), val[i]["gold"]) for i in ids}
    S["havuz30_dogru_sayisi_dagilim"] = {
        "0": sum(c30[i] == 0 for i in ids), "1-5": sum(1 <= c30[i] <= 5 for i in ids),
        "6-14": sum(6 <= c30[i] <= 14 for i in ids), "15-24": sum(15 <= c30[i] <= 24 for i in ids),
        "25-29": sum(25 <= c30[i] <= 29 for i in ids), "30": sum(c30[i] == 30 for i in ids)}
    S["havuz30_oybirligi_dogru"] = sum(c30[i] == 30 for i in ids)
    S["cogunluk_yanlis_havuzda_dogru_30"] = sorted(
        [{"id": i, "c30": c30[i], "cot_dogru": ndog[i], "altin_suphe": GEREKCE.get(i, ("", "", ""))[1]}
         for i in ids if not maj30[i] and c30[i] > 0], key=lambda x: -x["c30"])
    S["havuzda_hic_dogru_yok_30"] = sorted(i for i in ids if c30[i] == 0)
    S["sc30_cogunluk_dogruluk"] = round(sum(maj30.values()) / 300, 4)
    per_havuz = {}
    for hs in hseeds:
        mj = {i: dogru_mu(cogunluk_oyu([r["pred"] for r in havuz[hs][i]]), val[i]["gold"]) for i in ids}
        cc = {i: sum(r["dogru"] for r in havuz[hs][i]) for i in ids}
        per_havuz[hs] = {"sc10": round(sum(mj.values()) / 300, 4),
                         "cogunluk_yanlis_havuzda_dogru": sorted(i for i in ids if not mj[i] and cc[i] > 0),
                         "oybirligi_yanlis": sorted(i for i in ids if cc[i] == 0)}
    S["havuz_basi"] = per_havuz
    for i in ids:
        if c30[i] < 30 or ndog[i] < len(seeds):
            satir("problem_zorluk", i, "birlesik", 30, c30[i], deger=f"cot {ndog[i]}/{len(seeds)}",
                  not_=f"sc30_cogunluk={'D' if maj30[i] else 'Y'} tur={GEREKCE.get(i, ('-',))[0]} "
                       f"altin_suphe={GEREKCE.get(i, ('', '-'))[1] or '-'} n_steps={val[i]['n_steps']}")

    # seçici-debate kapısı (k=3 örnek uyuşmazlığı) — hata kütlesinin ne kadarını yakalar?
    kapi = {}
    for k in (2, 3, 5):
        yak, bayrak, toplam_hata = 0.0, 0.0, 0.0
        for i in ids:
            pr = [r["pred"] for r in birlesik[i]]
            dg = [r["dogru"] for r in birlesik[i]]
            for _ in range(50):
                ii = RNG.permutation(30)[:k]
                uyusmaz = len({round(float(pr[j]), 6) if pr[j] is not None else None for j in ii}) > 1
                maj_ok = dogru_mu(cogunluk_oyu([pr[j] for j in ii]), val[i]["gold"])
                bayrak += uyusmaz
                if not maj_ok:
                    toplam_hata += 1
                    yak += uyusmaz
        kapi[k] = {"bayrak_orani": round(bayrak / (300 * 50), 4),
                   "sc_k_hatalarinin_bayrakli_payi": round(yak / toplam_hata, 4) if toplam_hata else None,
                   "oybirligi_ile_yanlis_payi": round(1 - yak / toplam_hata, 4) if toplam_hata else None}
        satir("secici_kapi", f"k={k} uyuşmazlık", "birlesik", deger=kapi[k]["bayrak_orani"],
              not_=f"SC-{k} hatalarının bayraklı payı={kapi[k]['sc_k_hatalarinin_bayrakli_payi']}")
    S["secici_kapi"] = kapi

    # ── 4. Tavan ──
    cot_ort = S["cot_ort"]
    sc10_ort = float(np.mean([per_havuz[hs]["sc10"] for hs in hseeds]))
    S["sc10_ort"] = round(sc10_ort, 4)
    orc30 = sum(c30[i] > 0 for i in ids) / 300
    altin_g = set(S["altin_suphe_problem"]["guclu"])
    altin_go = altin_g | set(S["altin_suphe_problem"]["orta"])
    tavan = {
        "oracle30": round(orc30, 4),
        "oracle30_eksi_cot": round(100 * (orc30 - cot_ort), 2),
        "oracle30_eksi_sc10": round(100 * (orc30 - sc10_ort), 2),
        "tavan_altin_guclu_haric": round((300 - len(altin_g)) / 300, 4),
        "tavan_altin_guclu_orta_haric": round((300 - len(altin_go)) / 300, 4),
    }
    tavan["maks_delta_cot_altin_guclu_haric"] = round(100 * (tavan["tavan_altin_guclu_haric"] - cot_ort), 2)
    tavan["maks_delta_sc10_altin_guclu_haric"] = round(100 * (tavan["tavan_altin_guclu_haric"] - sc10_ort), 2)
    tavan["maks_delta_cot_altin_guclu_orta_haric"] = round(100 * (tavan["tavan_altin_guclu_orta_haric"] - cot_ort), 2)
    tavan["maks_delta_sc10_altin_guclu_orta_haric"] = round(100 * (tavan["tavan_altin_guclu_orta_haric"] - sc10_ort), 2)
    tavan["gerekli_dogruluk_delta2_vs_sc10"] = round(sc10_ort + 0.02, 4)
    tavan["gerekli_dogruluk_delta2_vs_cot"] = round(cot_ort + 0.02, 4)
    # seed başına McNemar: CoT seed s'nin yanlışlarından kurtarılabilir (havuz30'da doğru var, altın-güçlü değil)
    mc = {}
    for s in seeds:
        yan = [i for i in ids if not cot[s][i]["dogru"]]
        kurt = [i for i in yan if c30[i] > 0 and i not in altin_g]
        bmax = len(kurt)
        mc[s] = {"cot_yanlis": len(yan), "kurtarilabilir_b_maks": bmax,
                 "maks_delta_puan": round(100 * bmax / 300, 2),
                 "p_c0": round(mcnemar_p(bmax, 0), 4), "p_c1": round(mcnemar_p(bmax, 1), 4),
                 "p_c2": round(mcnemar_p(bmax, 2), 4)}
    tavan["seed_basi_mcnemar"] = mc
    # gerekli (b, c) çiftleri: Δ ≥ +2 puan ⇔ b − c ≥ 6 (n=300)
    tablo_bc = []
    for c in range(0, 6):
        b = 6 + c
        tablo_bc.append({"c": c, "b_min": b, "p_exact": round(mcnemar_p(b, c), 4)})
    tavan["delta2_icin_bc"] = tablo_bc
    # Monte Carlo güç: debate = problem başına bağımsız Bernoulli(q_i)
    #   senaryo "iyimser": q_i = 1 (havuzda doğru var & altın-güçlü değil) / p_i (aksi), sonra q_i *= (1-f) C→W
    #   senaryo "çoğunluk+": q_i = 1 eğer havuz30 çoğunluğu doğru, aksi p_i = c30/30; ×(1-f)
    p_i = {i: c30[i] / 30 for i in ids}
    sc10_out = {hs: {i: dogru_mu(cogunluk_oyu([r["pred"] for r in havuz[hs][i]]), val[i]["gold"]) for i in ids}
                for hs in hseeds}
    guc = {}
    for sen in ("iyimser", "cogunluk+"):
        for f in (0.0, 0.005, 0.01, 0.02):
            q = np.array([(1.0 if (c30[i] > 0 and i not in altin_g) else p_i[i]) if sen == "iyimser"
                          else (1.0 if maj30[i] else p_i[i]) for i in ids]) * (1 - f)
            ok_cot, ok_sc, ok_iki, ok_val = 0, 0, 0, 0
            T = 2000
            for _ in range(T):
                seed_iki = 0
                seed_valkural = 0
                for j, s in enumerate(seeds):
                    d = RNG.random(300) < q
                    co = np.array([cot[s][i]["dogru"] for i in ids])
                    sc = np.array([sc10_out[hseeds[j % len(hseeds)]][i] for i in ids])
                    b1, c1 = int((d & ~co).sum()), int((~d & co).sum())
                    b2, c2 = int((d & ~sc).sum()), int((~d & sc).sum())
                    a1 = (b1 - c1) >= 6 and mcnemar_p(b1, c1) < 0.05
                    a2 = (b2 - c2) >= 6 and mcnemar_p(b2, c2) < 0.05
                    seed_iki += a1 and a2
                    seed_valkural += (b1 - c1) >= 6 and mcnemar_p(b1, c1) < 0.10
                ok_iki += seed_iki >= 2
                ok_val += seed_valkural >= 2
            guc[f"{sen}|f={f}"] = {"P(≥2/3 seed: Δ≥2 & p<.05 hem CoT hem SC10)": round(ok_iki / T, 4),
                                   "P(≥2/3 seed: Δ≥2 & p<.10 vs CoT) [durma kuralı]": round(ok_val / T, 4),
                                   "beklenen_dogruluk": round(float(q.mean()), 4)}
            satir("guc", f"{sen} f={f}", "birlesik", deger=round(ok_iki / T, 4),
                  not_=f"durma_kurali_P={round(ok_val / T, 4)} beklenen_acc={round(float(q.mean()), 4)}")
    tavan["guc_mc"] = guc
    S["tavan"] = tavan

    # ── 5. Kirlilik sondası + teşhis farkı ──
    kz = WS / "runs/kirlilik-sondasi/ozet.json"
    if kz.exists():
        S["kirlilik"] = json.load(open(kz))
        for k in ("val300", "train_rest300"):
            d = S["kirlilik"][k]
            satir("kirlilik", k, "T=0", d["n"], None, deger=d["rougeL_ort"],
                  not_=f"ci95={d['rougeL_ci95']} null={d['null_rougeL_ort']} tam={d['tam_eslesme']} "
                       f"ilk8={d['ilk8_eslesme']} rougeL>=0.75:{d['rougeL_ge_0.75']} yeni_sayi={d['yeni_sayi_geri_cagirma']}")
    tz = WS / "runs/teshis-sicaklik/ozet.json"
    if tz.exists():
        T_ = json.load(open(tz))
        tr07 = [T_["kollar"][k]["acc"] for k in ("T0.7_s0", "T0.7_s1")]
        nd_tr = int(round(sum(tr07) * 200))
        nd_val = sum(cot[s][i]["dogru"] for s in seeds for i in ids)
        tab = [[nd_val, 900 - nd_val], [nd_tr, 400 - nd_tr]]
        # n_steps kompozisyonu ile yeniden ağırlıklandırma (train_rest dağılımına)
        trd = collections.Counter(min(r["n_steps"], 6) for r in oku(WS / "data/splits/train_rest.jsonl"))
        tot = sum(trd.values())
        acc_bin = {}
        for i in ids:
            acc_bin.setdefault(min(val[i]["n_steps"], 6), []).append(ndog[i] / len(seeds))
        rw = sum(trd[b] / tot * np.mean(acc_bin[b]) for b in acc_bin)
        # problem düzeyi (küme içi bağımlılığı doğru ele alır): problem başına seed-ortalaması doğruluk
        TP = oku(WS / "runs/teshis-sicaklik/predictions.jsonl")
        trp = collections.defaultdict(list)
        for r in TP:
            if abs(r["T"] - 0.7) < 1e-9:
                trp[r["id"]].append(r["dogru"])
        trm = np.array([np.mean(v) for v in trp.values()])
        vam = np.array([ndog[i] / len(seeds) for i in ids])
        bs = [vam[RNG.integers(0, 300, 300)].mean() - trm[RNG.integers(0, len(trm), len(trm))].mean()
              for _ in range(B_BOOT)]
        tr_hep = int((trm == 0).sum())
        S["teshis_farki"] = {"val300_cot_T07": round(nd_val / 900, 4), "train_rest200_T07_ort": round(nd_tr / 400, 4),
                             "fark_puan": round(100 * (nd_val / 900 - nd_tr / 400), 2),
                             "fisher_p_naif_ornek_duzeyi": float(stats.fisher_exact(tab)[1]),
                             "problem_duzeyi_fark_ci95_puan": [round(100 * float(np.percentile(bs, 2.5)), 2),
                                                               round(100 * float(np.percentile(bs, 97.5)), 2)],
                             "problem_duzeyi_mannwhitney_p": float(stats.mannwhitneyu(vam, trm).pvalue),
                             "train_rest200_hep_yanlis_problem": tr_hep,
                             "val300_hep_yanlis_problem": int((vam == 0).sum()),
                             "val300_nsteps_yeniden_agirlikli": round(float(rw), 4),
                             "not": "train_rest200 farklı 200 problem (tohum 20261020), 2 seed; val 300×3 seed. "
                                    "Problem kümeleri farklı → fark problem örneklemesi + kompozisyon içerir."}
        satir("teshis_farki", "val300 − train_rest200 (T=0.7)", "birlesik", deger=S["teshis_farki"]["fark_puan"],
              not_=f"ci95_problem={S['teshis_farki']['problem_duzeyi_fark_ci95_puan']} reweighted_val={S['teshis_farki']['val300_nsteps_yeniden_agirlikli']}")

    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{onek}hata-kirilim.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tablo", "grup", "seed", "n", "n_dogru", "n_yanlis", "dogruluk", "deger", "not"])
        w.writeheader()
        w.writerows(rows)
    json.dump(S, open(out / f"{onek}hata-analizi-sayilar.json", "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(S, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
