#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hata_analizi.py — K3.5 hata analizi (deney-tahlilci Mod 1). Sunucuya istek ATMAZ; yalnız kayıtları okur.

Kullanım (WS kökünden):
    env/.venv/bin/python -I scripts/hata_analizi.py                       # varsayılan: K3 baseline 3 seed
    env/.venv/bin/python -I scripts/hata_analizi.py --runs runs/A runs/B runs/C --etiket H03 --out sonuclar
K5'te kazanan varyantın koşumlarıyla aynı betik koşulur ("önce/sonra"); elle etiketler (MANUEL) yalnız
baseline vakaları içindir, yeni vakalar "elle_etiket=YOK" olarak çıkar (otomatik etiket her zaman üretilir).

Çıktılar (--out dizini, varsayılan sonuclar/; --etiket baseline değilse dosya adları "<etiket>-" önekli):
  hata-kirilim.csv          kırılım tablosu (uzun biçim)
  hata-vakalar.csv          her yanlış (problem × seed) satırı: otomatik + elle etiket
  h1-kalibrasyon.csv        H1 dedektörünün 30 örneklik kalibrasyon kümesindeki işaretlemeleri
  hata-analizi-sayilar.json md raporundaki tüm sayılar (makine-okunur kaynak)

Tanımlar ön-kayıttan: notlar/on-kayit-metrikler.md §2 (n_steps kutuları, tur-0 marjı proxy'si),
notlar/literatur-cipa.md §6.2 (H1, H1b). H1b toleransı ön-kayıtlı: |c − gerçek| > 1e-6·max(1,|gerçek|).
"""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import json
import math
import operator
import re
import statistics as st
import sys
from pathlib import Path

import numpy as np
from scipy import stats

WS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS / "scripts"))
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402

VARSAYILAN_RUNS = ["runs/20261012-151527_baseline_s0", "runs/20261012-164638_baseline_s1",
                   "runs/20261012-175856_baseline_s2"]

# ---------------------------------------------------------------------------------------------
# ELLE ETİKETLER (36 vakanın tamamı okundu: soru + altın çözüm + content + thinking kuyruğu).
# kategori: a=kırpılma, b=hesap, c=kurulum/anlama, d=altın etiket şüphesi, e=çıkarma/biçim
# alt: a-dongu (dejenere tekrar), a-kararsiz (yorumlar arası gidip gelme), a-zor (uzun ama ilerleyen çözüm)
#      d-guclu (altın büyük olasılıkla hatalı/kötü kurulmuş), d-zayif (belirsiz; altın okuması baskın)
# d_bayrak: kırpılma vakalarında kök nedenin soru belirsizliği olduğu (ikincil etiket)
# ---------------------------------------------------------------------------------------------
GEREKCE = {
    "train-118": "‘starts out juggling 3 … practices for 5 weeks’: altın 3+2·5=13, model a5=3+4·2=11 (1. hafta=3). Hafta sayımı belirsiz (çit direği).",
    "train-1182": "Kolay problem (6+10=16 lb ×16=256). İz ‘Wait, 6 + 10 is 16? Wait, no!’ döngüsünde 856 ‘Wait’ ile kilitlenmiş.",
    "train-1700": "Kredi vadesi/faiz türü verilmemiş; altın tek dönem basit faiz (35000+3000). Model 38000 ↔ 23000 ↔ bileşik faiz arasında gidip geliyor.",
    "train-1755": "Altın 150+2·50 mil → 5 sa. Model ‘out of the way’ okumaları (50 vs 100 ek mil) arasında gidip geliyor.",
    "train-2025": "‘every half-hour for 12 hours a day’: altın 24/gün (120); model 24 vs 25/gün (125) çit direği ikilemi.",
    "train-2706": "Model ‘her gust ileri 5 VEYA geri 2, dönüşümlü’ diye okudu (20); metin her gust için 5 ileri+2 geri diyor (33). Açık yanlış okuma.",
    "train-3439": "Kolay problem (4·4+4=20). İz ‘Wait, 4 times 4 is 16? Wait, no!’ döngüsünde 938 ‘Wait’ ile kilitlenmiş.",
    "train-3515": "7 adımlı zamanlama optimizasyonu; iz LP kurup kısıtları çözerken (T≥7200 bulmuşken) bütçe bitiyor. Döngü yok.",
    "train-4834": "Basamak sayısı: altın 2 basamak/ft → 100; model 600/6+1=101 (çit direği) → 151.5. Altın okuması savunulabilir ama tek değil.",
    "train-487": "‘He sold 4 pineapple rings for $5 each’: literal okuma 4 halka × $5 → kâr 2 (model). Altın ‘4 halkalık takım $5’ okuyor (72). Altın kuşkulu.",
    "train-5232": "Dolambaçlı ifade (koku oranı → mum sayısı); iz 30'a varıp ‘ran out after making ten candles’ yorumunu tekrar sorguluyor.",
    "train-5466": "‘If Gage had 10 red … 12 blue’ (önceki durum) model tarafından ‘aldıktan sonra’ okunmuş → 22; altın 35. Kurulum hatası.",
    "train-5515": "‘each kid waits 2 minutes … 15 seconds’: altın toplam kuyruk süresi (360−90=270), model kişi başı (120−15=105). İki okuma da makul.",
    "train-5520": "‘upgrade the $300 video card … one that costs twice as much’: altın eski kartı düşüyor (+300), model tam fiyat (+600 → 2400). Altın kuşkulu.",
    "train-5599": "Soruda yazım hatası: ‘walks … 3/5’ ve ‘walks five times … she jogged’ (altın çözüm 1.'yi ‘jogged’ sayıyor). Kötü kurulmuş; model literal okuyor (68.8).",
    "train-5776": "‘re-apply after 2 hours … 16 hours’: altın 8 uygulama; model 0..16 → 9 uygulama → 3 şişe (10.5). Çit direği; altın okuması baskın.",
    "train-6286": "‘total bees … (including the queen) … the queen had 12500 bees’: model 12500'ü kraliçe dahil sayıyor (27200), altın +1 (27201). Belirsiz.",
    "train-6314": "‘three are eaten’: olgun mu olgunlaşmamış mı belirtilmemiş; model 7 ↔ 13 arasında karar veremiyor (s0 iz 13'te karar verdi, content kırpıldı).",
    "train-7283": "Kolay problem (28 sıra/2=14). İz ‘Wait, 8+12 is 20? Wait, no!’ döngüsünde 905 ‘Wait’ ile kilitlenmiş.",
}
# (id, seed) -> (kategori, alt, d_bayrak)
MANUEL = {
    ("train-1182", 1): ("a", "a-dongu", ""), ("train-3439", 0): ("a", "a-dongu", ""),
    ("train-7283", 0): ("a", "a-dongu", ""),
    ("train-1700", 2): ("a", "a-kararsiz", "d-guclu"), ("train-1755", 2): ("a", "a-kararsiz", "d-zayif"),
    ("train-2025", 0): ("a", "a-kararsiz", "d-zayif"), ("train-2025", 1): ("a", "a-kararsiz", "d-zayif"),
    ("train-5232", 2): ("a", "a-kararsiz", ""), ("train-5776", 0): ("a", "a-kararsiz", "d-zayif"),
    ("train-6314", 0): ("a", "a-kararsiz", "d-zayif"), ("train-6314", 1): ("a", "a-kararsiz", "d-zayif"),
    ("train-6314", 2): ("a", "a-kararsiz", "d-zayif"),
    ("train-3515", 0): ("a", "a-zor", ""), ("train-3515", 1): ("a", "a-zor", ""), ("train-3515", 2): ("a", "a-zor", ""),
    ("train-2706", 0): ("c", "c", ""), ("train-5466", 0): ("c", "c", ""),
    ("train-487", 1): ("d", "d-guclu", ""), ("train-487", 2): ("d", "d-guclu", ""),
    ("train-5520", 0): ("d", "d-guclu", ""), ("train-5520", 1): ("d", "d-guclu", ""), ("train-5520", 2): ("d", "d-guclu", ""),
    ("train-5599", 0): ("d", "d-guclu", ""), ("train-5599", 1): ("d", "d-guclu", ""), ("train-5599", 2): ("d", "d-guclu", ""),
    ("train-118", 0): ("d", "d-zayif", ""), ("train-118", 1): ("d", "d-zayif", ""),
    ("train-4834", 0): ("d", "d-zayif", ""), ("train-4834", 1): ("d", "d-zayif", ""), ("train-4834", 2): ("d", "d-zayif", ""),
    ("train-5515", 0): ("d", "d-zayif", ""),
    ("train-5776", 1): ("d", "d-zayif", ""), ("train-5776", 2): ("d", "d-zayif", ""),
    ("train-6286", 0): ("d", "d-zayif", ""), ("train-6286", 1): ("d", "d-zayif", ""), ("train-6286", 2): ("d", "d-zayif", ""),
}

# ---------------------------------------------------------------------------------------------
# Aritmetik ifade ayrıştırma (H1b) ve sayısal öncül dedektörü (H1) — TASLAK, dondurulmadı
# ---------------------------------------------------------------------------------------------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow}


def _deg(node, alt_degerler):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _deg(node.operand, alt_degerler)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        a, b = _deg(node.left, alt_degerler), _deg(node.right, alt_degerler)
        if isinstance(node.op, ast.Pow) and abs(b) > 10:
            raise ValueError("üs")
        v = _OPS[type(node.op)](a, b)
        alt_degerler.append(v)
        return v
    raise ValueError("desteklenmeyen")


def ifade_degerlendir(s: str):
    """(değer, işlenen literalleri, alt-ifade değerleri) ya da None."""
    s = s.strip()
    if not s or not re.search(r"\d", s):
        return None
    try:
        agac = ast.parse(s, mode="eval").body
    except SyntaxError:
        return None
    lit = [float(n.value) for n in ast.walk(agac) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float))]
    alt = []
    try:
        v = _deg(agac, alt)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return v, lit, alt


def latex_normalize(t: str) -> str:
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    t = t.replace("\u2009", "").replace("\u00a0", " ")
    for _ in range(3):
        t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", t)
    # \text{Plant 2} gibi etiketlerdeki sayılar işlenen sayılmasın: harf içeren etiket → "ETIKET"
    t = re.sub(r"\\(?:text|mathrm|textbf|mathbf|operatorname)\w*\s*\{([^{}]*)\}",
               lambda m: f" {m.group(1)} " if (m.group(1).strip().lower() in _CARPIM_SOZ
                                               or not re.search(r"[A-Za-z]", m.group(1))) else " ETIKET ", t)
    t = re.sub(r"\\(?:times|cdot|ast)", "*", t)
    t = re.sub(r"\\(?:boxed|fbox)", " ", t)
    t = t.replace("\\div", "/").replace("\\left", "").replace("\\right", "")
    t = t.replace("\\$", " ").replace("$", " ").replace("**", " ").replace("\\,", "").replace("{,}", ",")
    t = re.sub(r"(\d+(?:\.\d+)?)\s*\\?%", r"(\1/100)", t)
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    t = re.sub(r"(?<=\d)\s+[xX]\s+(?=[\d(])", " * ", t)          # 2 x 3
    t = re.sub(r"(?<=\d)\s*\(", " * (", t)                          # 2(3)
    t = t.replace("{", "(").replace("}", ")").replace("^", "**")
    return t


_IFADE_KUYRUK = re.compile(r"[\d.\s+\-*/()]*$")
_IFADE_BAS = re.compile(r"^[\d.\s+\-*/()]*")


def _temizle(e: str) -> str:
    e = e.strip().rstrip(".").strip()
    while e.count("(") > e.count(")") and e.startswith("("):
        e = e[1:].strip()
    while e.count(")") > e.count("(") and e.endswith(")"):
        e = e[:-1].strip()
    return e


_CARPIM_SOZ = {"of", "times", "by", "per", "x", "each", "every"}


def _sag_ifade(p: str) -> str:
    """'=' işaretinin SAĞINDAKİ parçanın başındaki sayısal ifade (sembolikse boş)."""
    e = _IFADE_BAS.match(p).group(0).rstrip()
    sonra = p[len(e):]
    if e.strip() and sonra[:1].isalpha():                      # 8S, 3W → sembolik
        return ""
    if e.strip() and e.strip()[-1] in "+-*/" and sonra.lstrip()[:1].isalpha():   # 2 * x → sembolik
        return ""
    return _temizle(e)


def _sol_ifade(p: str, satir_basi: bool) -> str:
    """'=' işaretinin SOLUNDAKİ parçanın sonundaki sayısal ifade (sembolikse boş)."""
    e = _IFADE_KUYRUK.search(p).group(0)
    once = p[:len(p) - len(e)].rstrip()
    son_tok = re.split(r"\s+", once)[-1] if once else ""
    if once and (once[-1].isdigit() or once[-1] in "_)]" or re.fullmatch(r"[A-Za-z]", son_tok)
                 or re.search(r"[A-Za-z]_\w*$", son_tok) or son_tok.lower() in _CARPIM_SOZ):
        return ""                                               # a_5 = …, x + 7 = …, '10% of 30 = …' → sembolik
    if once and once[-1].isalpha() and e.strip()[:1] in "+-*/":
        return ""                                               # 'Total - 2*10 = …' → sembolik
    e = e.strip()
    if not once and satir_basi and e.startswith("-"):          # markdown madde imi "- 2 × 50 = 100"
        e = e[1:].strip()
    e = e.lstrip("+*/").strip()
    if e.startswith("-") and once:
        return ""
    return _temizle(e)


def denklem_zincirleri(metin: str):
    """Her satırda bitişik (sol, sağ) ifade çiftleri: E_k = E_{k+1}. Sayısal olmayan ara parça zinciri böler."""
    out = []
    for satir in latex_normalize(metin).split("\n"):
        if "=" not in satir:
            continue
        parca = re.split(r"(?<![<>!=])=(?!=)", satir)
        ciftler = []
        for k in range(len(parca) - 1):
            sol = _sol_ifade(parca[k], k == 0)
            sag = _sag_ifade(parca[k + 1])
            ciftler.append((sol, sag))
        out.append(ciftler)
    return out


def h1b_aritmetik(metin: str):
    """Ön-kayıtlı H1b: bitişik iki ifadeden en az biri işlem içeriyorsa değerleri karşılaştırılır."""
    n_ifade, hatalar = 0, []
    for ciftler in denklem_zincirleri(metin):
        for sol, sag in ciftler:
            a, b = ifade_degerlendir(sol), ifade_degerlendir(sag)
            if a is None or b is None:
                continue
            if not (re.search(r"\d\s*[+\-*/]", sol) or re.search(r"\d\s*[+\-*/]", sag)):
                continue
            n_ifade += 1
            gercek, iddia = a[0], b[0]
            yuzde = "/100)" in sol or "/100)" in sag
            if yuzde and (abs(iddia * 100 - gercek) <= 1e-6 * max(1.0, abs(gercek)) or abs(iddia - gercek * 100) <= 1e-6 * max(1.0, abs(iddia))):
                continue  # 0.14·100 = 14% gösterimi (yüzde birimi), hata değil
            if abs(iddia - gercek) > 1e-6 * max(1.0, abs(gercek)):
                hane = len(sag.split(".")[1]) if re.fullmatch(r"-?\d+\.\d+", sag) else 0
                yuvarlama = abs(round(gercek, hane) - iddia) < 1e-9 if hane else False
                hatalar.append({"sol": sol, "sag": sag, "gercek": gercek, "iddia": iddia, "yuvarlama": yuvarlama})
    return n_ifade, hatalar


# H1 sözlüğü ve sabit listesi — TASLAK (öneri; şef dondurur)
SOZCUK_SAYI = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000,
    "million": 1e6, "dozen": 12, "dozens": 12, "half": 0.5, "halves": 2, "twice": 2, "double": 2,
    "doubled": 2, "triple": 3, "tripled": 3, "thrice": 3, "quadruple": 4, "quarter": 0.25, "quarters": 4,
    "third": 3, "thirds": 3, "fourth": 4, "fifth": 5, "pair": 2, "pairs": 2, "both": 2, "single": 1,
    "once": 1, "score": 20, "week": 7, "weekly": 7,
}
# v0 = literatur-cipa §6.2'deki liste; v1 = kalibrasyondan önerilen ekler (gerekçeleri raporda)
SABIT_V0 = {0, 1, 2, 10, 100, 12, 7, 24, 60, 52, 365}
# v1 eki = yalnız BİRİM sabitleri (kalibrasyonda görülen yanlış pozitif sınıfları; küçük tamsayılar 5/8/20 bilerek
# EKLENMEDİ: duyarlılığı düşürürler). 1000 g/kg·mL/L, 16 oz/lb, 30 gün/ay, 5280 ft/mil, 3600 sn/sa, 0.5 yarım,
# 4 hafta/ay·çeyrek/dolar, 3 ft/yd.
SABIT_V1_EK = {1000, 16, 30, 5280, 3600, 0.5, 4, 3}


def soru_sayilari(soru: str, sozluk=True):
    s = latex_normalize(soru.replace("$", " "))
    vals = set()
    for m in re.finditer(r"\d+(?:\.\d+)?", s):
        v = float(m.group(0)); vals |= {v, v / 100}
    for m in re.finditer(r"(\d+)\s*/\s*(\d+)", soru):
        a, b = float(m.group(1)), float(m.group(2))
        if b:
            vals.add(a / b)
    if sozluk:
        for w in re.findall(r"[a-z]+", soru.lower()):
            if w in SOZCUK_SAYI:
                vals.add(float(SOZCUK_SAYI[w]))
        if "one and a half" in soru.lower():
            vals.add(1.5)
    return vals


def _icinde(v, kume):
    return any(abs(v - k) <= 1e-6 * max(1.0, abs(k)) for k in kume)


SIRA_SOZ = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7,
            "eighth": 8, "ninth": 9, "tenth": 10}


def h1_dayanaksiz(soru: str, metin: str, sabit: set, sozluk=True, genis=False):
    """Ön-kayıt §6.2 H1: işlenen dayanaklı ⇔ soru sayısı ∪ önceki hesap sonucu ∪ sabit.
    genis=True (v2 önerisi): + soru oran/yüzdelerinin tümleyenleri (1−p, 100−p, 1+p, 100+p),
    + sıra sözcükleri (sixth → 6), + çözümde ÖNCEKİ satırlarda düzyazıyla geçmiş sayılar."""
    q = soru_sayilari(soru, sozluk)
    if genis:
        ek = set()
        for v in q:
            if 0 < v < 1:
                ek |= {1 - v, 1 + v}
            if 0 < v <= 100:
                ek |= {100 - v, 100 + v, (100 - v) / 100, (100 + v) / 100}
        q |= ek
        for w in re.findall(r"[a-z]+", soru.lower()):
            if w in SIRA_SOZ:
                q.add(float(SIRA_SOZ[w]))
    hesaplanan: set = set()
    dayanaksiz = []
    for satir in metin.split("\n"):
        for ciftler in denklem_zincirleri(satir):
            for e in [x for c in ciftler for x in c]:
                d = ifade_degerlendir(e)
                if d is None:
                    continue
                v, lit, alt = d
                if re.search(r"\d\s*[+\-*/]", e):
                    for x in lit:
                        if not (_icinde(x, q) or _icinde(x, hesaplanan) or _icinde(x, sabit)):
                            dayanaksiz.append((x, e))
                hesaplanan |= set(alt) | {v} | set(lit)  # ara sonuçlar sonraki ifadelere dayanak
        if genis:
            for m in re.finditer(r"\d+(?:\.\d+)?", latex_normalize(satir)):
                hesaplanan.add(float(m.group(0)))
    return dayanaksiz


H1_SURUMLER = {"v0_sozluksuz": (SABIT_V0, False, False), "v0": (SABIT_V0, True, False),
               "v1": (SABIT_V0 | SABIT_V1_EK, True, False), "v2": (SABIT_V0 | SABIT_V1_EK, True, True)}


def h1_enjeksiyon(soru: str, metin: str, rng):
    """Sentetik duyarlılık testi: soru sayısı olan ilk işlenenin metindeki yazımını uydurma bir sayıyla değiştirir.
    Dönüş: (yeni_metin, uydurma_sayi) ya da None."""
    q = soru_sayilari(soru)
    satirlar = metin.split("\n")
    for k, satir in enumerate(satirlar):
        for ciftler in denklem_zincirleri(satir):
            for e in [x for c in ciftler for x in c]:
                d = ifade_degerlendir(e)
                if d is None or not re.search(r"\d\s*[+\-*/]", e):
                    continue
                for x in d[1]:
                    if _icinde(x, q) and float(x).is_integer() and x >= 2:
                        tok = str(int(x))
                        m = re.search(r"(?<![\d.,])" + tok + r"(?![\d.,])", satir)
                        if not m:
                            continue
                        onceki = "\n".join(satirlar[:k])
                        for _ in range(50):
                            f = int(rng.integers(13, 997))
                            if (not _icinde(float(f), q) and str(f) not in onceki and str(f) not in satir
                                    and f not in SABIT_V0 | SABIT_V1_EK):
                                break
                        yeni = satir[:m.start()] + str(f) + satir[m.end():]
                        return "\n".join(satirlar[:k] + [yeni] + satirlar[k + 1:]), float(f)
    return None


# ---------------------------------------------------------------------------------------------
def ngram_tekrar(t: str, n=8, kuyruk=None):
    w = re.findall(r"\S+", t or "")
    if kuyruk:
        w = w[int(len(w) * (1 - kuyruk)):]
    g = [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]
    return (1 - len(set(g)) / len(g)) if g else 0.0


def ozet(x):
    x = np.asarray(x, float)
    return {"n": int(len(x)), "ort": round(float(x.mean()), 1), "medyan": round(float(np.median(x)), 1),
            "p90": round(float(np.percentile(x, 90)), 1), "p99": round(float(np.percentile(x, 99)), 1),
            "maks": round(float(x.max()), 1), "min": round(float(x.min()), 1)}


def oto_etiket(p):
    if p["done_reason"] == "length":
        return "a"
    if p["pred"] is None:
        return "e"
    n, h = h1b_aritmetik(p["content"] or "")
    if any(not x["yuvarlama"] for x in h):
        return "b"
    return "c"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=VARSAYILAN_RUNS)
    ap.add_argument("--out", default="sonuclar", help="çıktı dizini")
    ap.add_argument("--etiket", default="baseline")
    a = ap.parse_args()
    out = WS / a.out
    out.mkdir(parents=True, exist_ok=True)
    pre = str(out) + "/" + ("" if a.etiket == "baseline" else a.etiket + "-")

    val = {json.loads(l)["id"]: json.loads(l) for l in open(WS / "data/splits/val300.jsonl")}
    ids = list(val)
    P = []
    for r in a.runs:
        P.append({json.loads(l)["id"]: json.loads(l) for l in open(WS / r / "predictions.jsonl")})
    S = len(P)
    assert all(set(p) == set(ids) for p in P), "koşumlar val300'ün tamamını içermiyor"
    R = {}  # makine-okunur sayılar
    D = np.array([[int(P[s][i]["dogru"]) for s in range(S)] for i in ids])  # 300 × S
    R["seed_acc"] = [round(float(x), 4) for x in D.mean(0)]
    R["ort_acc"] = round(float(D.mean()), 4)
    R["std_acc"] = round(float(D.mean(0).std(ddof=1)), 4)

    # ---------- 1. vakalar ----------
    vakalar = []
    for s in range(S):
        for i in ids:
            p = P[s][i]
            if p["dogru"]:
                continue
            n_if, hat = h1b_aritmetik(p["content"] or "")
            m = MANUEL.get((i, s))
            vakalar.append({
                "id": i, "seed_sira": s, "gold": p["gold"], "pred": p["pred"], "done_reason": p["done_reason"],
                "cikarma_kurali": p["cikarma_kurali"], "eval_count": p["eval_count"], "n_steps": p["n_steps"],
                "dogru_seed_sayisi": int(D[ids.index(i)].sum()),
                "oto_etiket": oto_etiket(p), "elle_kategori": m[0] if m else "YOK", "elle_alt": m[1] if m else "YOK",
                "d_bayrak": m[2] if m else "", "h1b_ifade": n_if, "h1b_hata": sum(not x["yuvarlama"] for x in hat),
                "tekrar8": round(ngram_tekrar(p["thinking"]), 3), "wait_sayisi": (p["thinking"] or "").count("Wait"),
                "gerekce": GEREKCE.get(i, ""),
            })
    with open(pre + "hata-vakalar.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(vakalar[0]))
        w.writeheader(); w.writerows(vakalar)
    R["n_yanlis"] = len(vakalar)
    R["kategori"] = collections.Counter(v["elle_kategori"] for v in vakalar)
    R["alt"] = collections.Counter(v["elle_alt"] for v in vakalar)
    R["d_bayrak"] = collections.Counter(v["d_bayrak"] for v in vakalar if v["d_bayrak"])
    R["oto"] = collections.Counter(v["oto_etiket"] for v in vakalar)
    R["oto_vs_elle"] = collections.Counter(f'{v["oto_etiket"]}->{v["elle_kategori"]}' for v in vakalar)
    yanlis_problem = sorted({v["id"] for v in vakalar}, key=lambda x: int(x.split("-")[1]))
    R["yanlis_problem"] = yanlis_problem
    R["hep_yanlis"] = [i for i in ids if D[ids.index(i)].sum() == 0]
    # problem düzeyi baskın kategori
    R["problem_kategori"] = {i: sorted({(v["elle_alt"], v["d_bayrak"]) for v in vakalar if v["id"] == i}) for i in yanlis_problem}

    # ---------- 2. kırılımlar ----------
    satirlar = []

    def kirilim(ad, grup_fn, sira=None):
        gruplar = collections.defaultdict(list)
        for k, i in enumerate(ids):
            gruplar[grup_fn(i)].append(k)
        for g in (sira or sorted(gruplar)):
            if g not in gruplar:
                continue
            ks = gruplar[g]
            sub = D[ks]
            acc_s = sub.mean(0)
            sc = [dogru_mu(cogunluk_oyu([P[s][ids[k]]["pred"] for s in range(S)]), val[ids[k]]["gold"]) for k in ks]
            satirlar.append({"kirilim": ad, "grup": g, "n_problem": len(ks),
                             **{f"acc_s{s}": round(float(acc_s[s]), 4) for s in range(S)},
                             "acc_ort": round(float(sub.mean()), 4), "acc_std": round(float(acc_s.std(ddof=1)), 4),
                             "sc3_acc": round(float(np.mean(sc)), 4),
                             "oracle_acc": round(float((sub.sum(1) > 0).mean()), 4),
                             "hep_dogru": int((sub.sum(1) == S).sum()), "hep_yanlis": int((sub.sum(1) == 0).sum()),
                             "yanlis_ornek": int((1 - sub).sum())})

    kirilim("toplam", lambda i: "hepsi")
    kirilim("n_steps_onkayit", lambda i: "1-2" if val[i]["n_steps"] <= 2 else ("3-4" if val[i]["n_steps"] <= 4 else "5+"),
            ["1-2", "3-4", "5+"])
    kirilim("n_steps_manifest", lambda i: "<=2" if val[i]["n_steps"] <= 2 else (">=6" if val[i]["n_steps"] >= 6 else str(val[i]["n_steps"])),
            ["<=2", "3", "4", "5", ">=6"])
    qlen = {i: len(val[i]["question"].split()) for i in ids}
    qq = np.percentile(list(qlen.values()), [25, 50, 75])
    kirilim("soru_uzunlugu_ceyrek", lambda i: f"Q{1 + int(np.searchsorted(qq, qlen[i], side='right'))}", ["Q1", "Q2", "Q3", "Q4"])
    R["soru_uzunlugu_ceyrek_sinir"] = [float(x) for x in qq]
    kirilim("altin_buyukluk", lambda i: ">=1000" if abs(val[i]["gold"]) >= 1000 else ("100-999" if abs(val[i]["gold"]) >= 100 else "<100"),
            ["<100", "100-999", ">=1000"])
    kirilim("sablon_kardesi_test", lambda i: "evet (train-20/1314)" if i in ("train-20", "train-1314") else "hayir")

    # eval_count çeyreği (örnek düzeyi; 900 örnek havuzu)
    ec = np.array([[P[s][i]["eval_count"] for s in range(S)] for i in ids])
    eq = np.percentile(ec.ravel(), [25, 50, 75])
    R["eval_ceyrek_sinir"] = [float(x) for x in eq]
    for qi in range(4):
        lo = -np.inf if qi == 0 else eq[qi - 1]
        hi = np.inf if qi == 3 else eq[qi]
        mask = (ec > lo) & (ec <= hi)
        satirlar.append({"kirilim": "eval_count_ceyrek(ornek)", "grup": f"Q{qi + 1} ({'' if qi == 0 else int(lo)}–{'' if qi == 3 else int(hi)}]",
                         "n_problem": int(mask.sum()), "acc_ort": round(float(D[mask].mean()), 4),
                         "yanlis_ornek": int((1 - D[mask]).sum())})
    # eval_count > p95 ve kırpılma hariç
    trunc = np.array([[P[s][i]["done_reason"] == "length" for s in range(S)] for i in ids])
    m2 = (ec > eq[2]) & ~trunc
    satirlar.append({"kirilim": "eval_count_ceyrek(ornek)", "grup": "Q4 kırpılmayan", "n_problem": int(m2.sum()),
                     "acc_ort": round(float(D[m2].mean()), 4), "yanlis_ornek": int((1 - D[m2]).sum())})
    # seed tutarlılığı
    dag = collections.Counter(int(x) for x in D.sum(1))
    R["seed_dogru_dagilim"] = {k: dag.get(k, 0) for k in range(S + 1)}
    for k in range(S + 1):
        satirlar.append({"kirilim": "seed_dogru_sayisi", "grup": f"{k}/{S}", "n_problem": dag.get(k, 0)})
    # oy marjı (pred değerlerine göre; None ayrı oy sayılmaz)
    marj = {}
    for k, i in enumerate(ids):
        pr = [None if P[s][i]["pred"] is None else round(float(P[s][i]["pred"]), 6) for s in range(S)]
        c = collections.Counter(x for x in pr if x is not None)
        en = max(c.values()) if c else 0
        marj[i] = {3: "3/3", 2: "2/1"}.get(en, "1/1/1" if en == 1 and len(c) == 3 else ("tek-gecerli" if en == 1 else "hicbiri"))
        if en == 1 and len(c) == 2:
            marj[i] = "1/1+None"
        if en == 2 and None in pr:
            marj[i] = "2+None"
    kirilim("oy_marji_proxy(3 seed)", lambda i: marj[i])
    R["oy_marji"] = collections.Counter(marj.values())

    with open(pre + "hata-kirilim.csv", "w", newline="") as f:
        alan = ["kirilim", "grup", "n_problem"] + [f"acc_s{s}" for s in range(S)] + \
               ["acc_ort", "acc_std", "sc3_acc", "oracle_acc", "hep_dogru", "hep_yanlis", "yanlis_ornek"]
        w = csv.DictWriter(f, fieldnames=alan)
        w.writeheader(); w.writerows(satirlar)
    R["kirilim"] = satirlar

    # trend testi (problem düzeyi, n_steps 5+ vs ≤4; ortalama doğruluk Mann–Whitney ve Fisher "en az bir yanlış")
    ns = np.array([val[i]["n_steps"] for i in ids]); herr = (D.sum(1) < S)
    t = [[int((herr & (ns >= 5)).sum()), int((~herr & (ns >= 5)).sum())], [int((herr & (ns < 5)).sum()), int((~herr & (ns < 5)).sum())]]
    R["fisher_5plus_vs_le4_enaz1yanlis"] = {"tablo": t, "p": float(stats.fisher_exact(t)[1])}
    R["spearman_nsteps_probacc"] = [float(x) for x in stats.spearmanr(ns, D.mean(1))]
    ql = np.array([qlen[i] for i in ids])
    R["spearman_qlen_probacc"] = [float(x) for x in stats.spearmanr(ql, D.mean(1))]
    R["spearman_qlen_evalcount"] = [float(x) for x in stats.spearmanr(ql, ec.mean(1))]

    # ---------- 3. overthinking ----------
    kirp = [(i, s) for s in range(S) for i in ids if P[s][i]["done_reason"] == "length"]
    R["n_kirpilma"] = len(kirp)
    R["kirpilma_dogru"] = [(i, s) for i, s in kirp if P[s][i]["dogru"]]
    tek = [ngram_tekrar(P[s][i]["thinking"]) for i, s in kirp]
    R["kirpilma_tekrar8"] = {f"{i}|s{s}": round(ngram_tekrar(P[s][i]["thinking"]), 3) for i, s in kirp}
    # karşılaştırma: kırpılmamış uzun (eval>p95) doğru yanıtlar
    p95 = np.percentile(ec.ravel(), 95)
    uzun_dogru = [(i, s) for s in range(S) for i in ids if P[s][i]["done_reason"] == "stop" and P[s][i]["eval_count"] >= p95 and P[s][i]["dogru"]]
    R["uzun_dogru_tekrar8"] = ozet([ngram_tekrar(P[s][i]["thinking"]) for i, s in uzun_dogru]) if uzun_dogru else None
    R["kirpilma_tekrar8_ozet"] = ozet(tek)
    R["tum_tekrar8_ozet"] = ozet([ngram_tekrar(P[s][i]["thinking"]) for s in range(S) for i in ids])
    R["kirpilma_karakter_per_token"] = {f"{i}|s{s}": round(len(P[s][i]["thinking"]) / P[s][i]["eval_count"], 2) for i, s in kirp}
    R["normal_karakter_per_token"] = round(float(np.median([len(P[s][i]["thinking"]) / max(1, P[s][i]["eval_count"]) for s in range(S) for i in ids if P[s][i]["done_reason"] == "stop"])), 2)
    # kurtarılabilirlik
    kurt = []
    for i, s in kirp:
        if P[s][i]["dogru"]:
            continue
        diger = [P[t][i]["dogru"] for t in range(S) if t != s]
        kurt.append({"id": i, "seed": s, "diger_dogru": sum(diger), "diger_n": len(diger)})
    R["kirpilma_kurtarilabilir"] = {"n_yanlis_kirpilma": len(kurt), "en_az_bir_diger_dogru": sum(k["diger_dogru"] > 0 for k in kurt),
                                    "vakalar": kurt}
    # kırpılan problemlerin SC-3 ile durumu
    kp = sorted({i for i, s in kirp})
    R["kirpilan_problem_sc3"] = {i: bool(dogru_mu(cogunluk_oyu([P[s][i]["pred"] for s in range(S)]), val[i]["gold"])) for i in kp}

    # ---------- 4. SC-3 ----------
    sc = {i: dogru_mu(cogunluk_oyu([P[s][i]["pred"] for s in range(S)]), val[i]["gold"]) for i in ids}
    R["sc3_acc"] = round(float(np.mean(list(sc.values()))), 4)
    R["oracle_acc"] = round(float((D.sum(1) > 0).mean()), 4)
    kurtar, batir = [], []
    for k, i in enumerate(ids):
        ort = D[k].mean()
        if sc[i] and ort < 1:
            kurtar.append((i, int(D[k].sum())))
        if not sc[i] and ort > 0:
            batir.append((i, int(D[k].sum())))
    R["sc3_kurtardi"] = kurtar; R["sc3_batirdi"] = batir
    # SC-3 vs tek-seed eşleştirilmiş: her seed ile McNemar sayıları
    R["sc3_vs_seed"] = []
    for s in range(S):
        b = sum(1 for k, i in enumerate(ids) if sc[i] and not D[k, s]); c = sum(1 for k, i in enumerate(ids) if not sc[i] and D[k, s])
        R["sc3_vs_seed"].append({"seed": s, "sc_dogru_seed_yanlis": b, "sc_yanlis_seed_dogru": c,
                                 "mcnemar_p_exact": float(stats.binomtest(min(b, c), b + c, 0.5).pvalue) if b + c else 1.0})

    # ---------- 6. maliyet ----------
    R["eval_count_tum"] = ozet(ec.ravel())
    R["eval_count_dogru"] = ozet(ec[D == 1]); R["eval_count_yanlis"] = ozet(ec[D == 0])
    yk = np.array([[P[s][i]["done_reason"] == "stop" and not P[s][i]["dogru"] for s in range(S)] for i in ids])
    R["eval_count_yanlis_kirpilmayan"] = ozet(ec[yk])
    R["mw_dogru_vs_yanlis"] = float(stats.mannwhitneyu(ec[D == 1], ec[D == 0]).pvalue)
    R["mw_dogru_vs_yanlis_kirpilmayan"] = float(stats.mannwhitneyu(ec[D == 1], ec[yk]).pvalue)
    sure = np.array([[P[s][i]["sure_sn"] for s in range(S)] for i in ids])
    R["sure_sn"] = ozet(sure.ravel())
    R["duvar_sn"] = [json.load(open(WS / r / "metrics.json"))["duvar_sure_sn"] for r in a.runs]
    R["prompt_eval"] = ozet([P[s][i]["prompt_eval_count"] for s in range(S) for i in ids])
    R["toplam_cikti_token_seed"] = [int(ec[:, s].sum()) for s in range(S)]
    R["kirpilma_token_payi"] = round(float(sum(P[s][i]["eval_count"] for i, s in kirp) / ec.sum()), 4)
    # tutarlılık: kolay (3/3 doğru) problemlerde eval_count seedler arası değişkenlik
    cv = [np.std(ec[k]) / np.mean(ec[k]) for k in range(len(ids)) if D[k].sum() == S]
    R["eval_cv_hep_dogru_medyan"] = round(float(np.median(cv)), 3)

    # ---------- H1b (tüm content'ler) ----------
    h1b = {"n_cozum": 0, "n_ifade": 0, "n_hata_cozum": 0, "hatalar": []}
    for s in range(S):
        for i in ids:
            c = P[s][i]["content"] or ""
            if not c:
                continue
            n, hat = h1b_aritmetik(c)
            h1b["n_cozum"] += 1; h1b["n_ifade"] += n
            if hat:
                h1b["n_hata_cozum"] += 1
                for x in hat:
                    h1b["hatalar"].append({"id": i, "seed": s, "dogru": P[s][i]["dogru"], **x})
    R["h1b"] = h1b

    # ---------- 5. H1 kalibrasyonu (30 örnek, seed sırası 0 content'leri) ----------
    rng = np.random.default_rng(20261012)
    kal_ids = [ids[k] for k in sorted(rng.choice(len(ids), 30, replace=False))]
    R["h1_kalibrasyon_ids"] = kal_ids
    kal_rows = []
    for ver, (sabit, soz, genis) in H1_SURUMLER.items():
        n_isaret = 0
        for i in kal_ids:
            d = h1_dayanaksiz(val[i]["question"], P[0][i]["content"] or "", sabit, soz, genis)
            if d:
                n_isaret += 1
            for x, e in d:
                kal_rows.append({"surum": ver, "kume": "kalibrasyon30", "id": i, "dogru": P[0][i]["dogru"], "islenen": x, "ifade": e})
        R[f"h1_{ver}_isaretli_cozum"] = n_isaret
        # sentetik enjeksiyon duyarlılığı (aynı 30 çözüm; sabit rng)
        rng_e = np.random.default_rng(7)
        yakalandi, denendi = 0, 0
        for i in kal_ids:
            enj = h1_enjeksiyon(val[i]["question"], P[0][i]["content"] or "", rng_e)
            if enj is None:
                continue
            denendi += 1
            d = h1_dayanaksiz(val[i]["question"], enj[0], sabit, soz, genis)
            yakalandi += any(abs(x - enj[1]) < 1e-9 for x, _ in d)
        R[f"h1_{ver}_enjeksiyon"] = [yakalandi, denendi]
        # zenginleştirilmiş küme: durdurulmuş (stop) yanlış yanıtlar + tüm 900
        isaret, r_d, r_y = 0, [], []
        for s in range(S):
            for i in ids:
                p = P[s][i]
                if not p["content"]:
                    continue
                d = h1_dayanaksiz(val[i]["question"], p["content"], sabit, soz, genis)
                (r_d if p["dogru"] else r_y).append(bool(d))
                if not p["dogru"] and p["done_reason"] == "stop" and d:
                    isaret += 1
                if d and ver in ("v1", "v2"):
                    for x, e in d:
                        kal_rows.append({"surum": ver, "kume": "tum900", "id": f"{i}|s{s}", "dogru": p["dogru"], "islenen": x, "ifade": e})
        R[f"h1_{ver}_yanlis_isaretli"] = isaret
        R[f"h1_{ver}_oran_tum"] = {"dogru": [int(sum(r_d)), len(r_d)], "yanlis": [int(sum(r_y)), len(r_y)]}
    with open(pre + "h1-kalibrasyon.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["surum", "kume", "id", "dogru", "islenen", "ifade"])
        w.writeheader(); w.writerows(kal_rows)

    # ---------- 8. ek: ön-uçuş ve aynı seed tekrarı ----------
    ek = {}
    for r in sorted((WS / "runs").glob("*baseline-onucus_s*")):
        pr = {json.loads(l)["id"]: json.loads(l) for l in open(r / "predictions.jsonl")}
        sd = int(r.name.rsplit("_s", 1)[1])
        e = {"acc": round(float(np.mean([p["dogru"] for p in pr.values()])), 4), "n": len(pr)}
        if sd < S and a.runs == VARSAYILAN_RUNS:  # aynı seed numarası tam koşumda var mı (s1,s2)
            ayni = sum(pr[i]["eval_count"] == P[sd][i]["eval_count"] for i in pr)
            ayni_pred = sum((pr[i]["pred"] == P[sd][i]["pred"]) for i in pr)
            e["ayni_seed_tam_kosum_eval_count_esit"] = ayni; e["ayni_seed_pred_esit"] = ayni_pred
        ek[r.name] = e
    R["onucus"] = ek

    def _j(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, collections.Counter):
            return dict(o)
        return str(o)
    json.dump(R, open(pre + "hata-analizi-sayilar.json", "w"), ensure_ascii=False, indent=1, default=_j)
    print(json.dumps({k: R[k] for k in ["seed_acc", "ort_acc", "n_yanlis", "kategori", "alt", "d_bayrak", "oto", "oto_vs_elle",
                                        "seed_dogru_dagilim", "sc3_acc", "oracle_acc", "oy_marji", "n_kirpilma"]},
                     ensure_ascii=False, default=_j))


if __name__ == "__main__":
    main()
