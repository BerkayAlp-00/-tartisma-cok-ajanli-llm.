#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
metrikler.py — Ön-kayıtlı metrikler (notlar/on-kayit-metrikler.md v1.0 §1–§2, v1.1 §6–§8) için TEK modül.
Sunucuya istek ATMAZ; yalnız kayıt okur. debate_kos.py metrics.json'u bu modülle hesaplar.

İçerik
  (A) H1 v2.1 (DONDURULDU, v1.1 §6) ve H1b (aritmetik). v2 = sonuclar/hata-analizi.md §5 "v2" satırı; kodu
      scripts/hata_analizi.py'den BİREBİR taşındı (aynı sonuç: CoT 900 yanıtında doğru 10/864, yanlış 0/22).
      v2.1 = v2 + (i) sözcükle yazılmış sayının ardından "percent" geliyorsa /100 değeri de dayanak (soruda;
      "twenty-five percent" gibi onlar-birler bileşiği de); (ii) aynı ifade zincirindeki alt çarpımlar
      (bir çarpım zincirinin çarpanlarının ≥2 elemanlı her alt kümesinin çarpımı) zincirin sonraki ifadelerine dayanak.
      Doğrulama raporu: sonuclar/h1-v21-dogrulama.md (`metrikler.py h1-dogrula`). Bundan sonra DEĞİŞMEZ.
  (B) Debate metrikleri (ön-kayıt §2): tur başına doğruluk (hakem/çoğunluk/katı/ajan ort.), C→W ve W→C
      (ajan + karar), oracle farkı, Critic duyarlılık/yanlış alarm/etiketsiz, Judge ezme oranı+isabeti, uyum,
      durdu_tur dağılımı, rol başına length, verilen num_predict dağılımı ve <6000 oranı, "length + boş olmayan
      content" (B3), None oranı, çağrı/problem, token (thinking dahil/hariç-tahmini), temiz-val ve
      bütçe-asimetrisi duyarlılık doğrulukları, kırılımlar (n_steps, tur-0 marjı), H1 v2.1/H1b.
  (C) Kayıt-türevli kartlar: tur_egrisi (K-TUR), uzlasi_kiyasi (K-UZLASI), secici_simulasyon (K-SECICI),
      eslesmis_mcnemar (H01 §3 ilerleme/öldürme ölçütü için yardımcı; karar tahlilcinin).

Tanım notları
  * "aktif" çağrı/tur = tasindi=false (kararlı-uzlaşı durdurmasıyla kopyalanan turlar maliyete ve geçiş
    oranlarına girmez; doğruluk eğrisinde son değerle sayılır — H01 §1, K-TUR).
  * C→W(t→t+1) = P(t+1 yanlış | t doğru), yalnız t+1 aktifken; payda ve pay ayrı yazılır.
  * Critic isabeti BİRİNCİL: tur-1 Critic'in tur-0 çözümleri üzerindeki hükmü; boş content'li çözümler ve
    etiketsiz hükümler ayrı sayılır (H01 uygulama notu).
  * Oracle: en az bir ajanın (Solver ya da Judge) herhangi bir aktif turda doğru cevabı ürettiği problem oranı;
    yalnız-Solver sürümü de yazılır.
  * Uyum (Bertalanič & Fortuna 2026): aktif t≥1'de Solver'ın S^{t-1} modal cevabını (cogunluk_oyu) benimseme
    oranı; "azınlık uyumu" = S^{t-1}'de modalden farklı olan Solver'ların t'de modale geçme oranı.
  * thinking hariç çıktı token'ı Ollama'da ayrı verilmez → eval_count × |content|/(|content|+|thinking|) TAHMİNİ.

CLI:
  python -I scripts/metrikler.py h1-dogrula            # CoT 3 koşum × 300 → v2 vs v2.1 (rapor yazar)
  python -I scripts/metrikler.py kayit RUN_DIR [--R 3] # predictions.jsonl'dan metrikleri yeniden hesapla (yazdırır)
  python -I scripts/metrikler.py kartlar RUN_DIR --out sonuclar   # K-TUR / K-UZLASI / K-SECICI CSV'leri
"""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import itertools
import json
import math
import operator
import re
import statistics as st
import sys
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS / "scripts"))
from degerlendir import cogunluk_oyu, dogru_mu  # noqa: E402

METRIKLER_SURUM = "metrikler-v1.1 (H1-v2.1 donmuş; +critic_gerekceli_oran)"
BUTCE_ESIGI = 6000
TAM_BUTCE = 7680
# K3.5'te debate koşulmadan önce sabitlenen 12 belirsizlik problemi (H01 "Temiz-val duyarlılığı")
TEMIZ_HARIC = ("train-487", "train-5520", "train-5599",                                  # d-güçlü
               "train-118", "train-4834", "train-5515", "train-5776", "train-6286",       # d-zayıf
               "train-1700", "train-1755", "train-2025", "train-6314")                    # d_bayrak
COT_RUNS = ("runs/20261012-151527_baseline_s0", "runs/20261012-164638_baseline_s1",
            "runs/20261012-175856_baseline_s2")

# =============================================================================================
# (A) H1 / H1b — v2 kodu scripts/hata_analizi.py'den birebir; v2.1 eklemeleri işaretli
# =============================================================================================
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


_CARPIM_SOZ = {"of", "times", "by", "per", "x", "each", "every"}


def latex_normalize(t: str) -> str:
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    t = t.replace("\u2009", "").replace("\u00a0", " ")
    for _ in range(3):
        t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", t)
    t = re.sub(r"\\(?:text|mathrm|textbf|mathbf|operatorname)\w*\s*\{([^{}]*)\}",
               lambda m: f" {m.group(1)} " if (m.group(1).strip().lower() in _CARPIM_SOZ
                                               or not re.search(r"[A-Za-z]", m.group(1))) else " ETIKET ", t)
    t = re.sub(r"\\(?:times|cdot|ast)", "*", t)
    t = re.sub(r"\\(?:boxed|fbox)", " ", t)
    t = t.replace("\\div", "/").replace("\\left", "").replace("\\right", "")
    t = t.replace("\\$", " ").replace("$", " ").replace("**", " ").replace("\\,", "").replace("{,}", ",")
    t = re.sub(r"(\d+(?:\.\d+)?)\s*\\?%", r"(\1/100)", t)
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    t = re.sub(r"(?<=\d)\s+[xX]\s+(?=[\d(])", " * ", t)
    t = re.sub(r"(?<=\d)\s*\(", " * (", t)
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


def _sag_ifade(p: str) -> str:
    e = _IFADE_BAS.match(p).group(0).rstrip()
    sonra = p[len(e):]
    if e.strip() and sonra[:1].isalpha():
        return ""
    if e.strip() and e.strip()[-1] in "+-*/" and sonra.lstrip()[:1].isalpha():
        return ""
    return _temizle(e)


def _sol_ifade(p: str, satir_basi: bool) -> str:
    e = _IFADE_KUYRUK.search(p).group(0)
    once = p[:len(p) - len(e)].rstrip()
    son_tok = re.split(r"\s+", once)[-1] if once else ""
    if once and (once[-1].isdigit() or once[-1] in "_)]" or re.fullmatch(r"[A-Za-z]", son_tok)
                 or re.search(r"[A-Za-z]_\w*$", son_tok) or son_tok.lower() in _CARPIM_SOZ):
        return ""
    if once and once[-1].isalpha() and e.strip()[:1] in "+-*/":
        return ""
    e = e.strip()
    if not once and satir_basi and e.startswith("-"):
        e = e[1:].strip()
    e = e.lstrip("+*/").strip()
    if e.startswith("-") and once:
        return ""
    return _temizle(e)


def denklem_zincirleri(metin: str):
    out = []
    for satir in latex_normalize(metin).split("\n"):
        if "=" not in satir:
            continue
        parca = re.split(r"(?<![<>!=])=(?!=)", satir)
        ciftler = []
        for k in range(len(parca) - 1):
            ciftler.append((_sol_ifade(parca[k], k == 0), _sag_ifade(parca[k + 1])))
        out.append(ciftler)
    return out


def h1b_aritmetik(metin: str):
    """Ön-kayıtlı H1b: bitişik iki ifadeden en az biri işlem içeriyorsa değerleri karşılaştırılır.
    Tolerans 1e-6·max(1,|gerçek|); yüzde birimi gösterimi ve ondalık yuvarlama ayrı işaretlenir."""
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
            if yuzde and (abs(iddia * 100 - gercek) <= 1e-6 * max(1.0, abs(gercek))
                          or abs(iddia - gercek * 100) <= 1e-6 * max(1.0, abs(iddia))):
                continue
            if abs(iddia - gercek) > 1e-6 * max(1.0, abs(gercek)):
                hane = len(sag.split(".")[1]) if re.fullmatch(r"-?\d+\.\d+", sag) else 0
                yuvarlama = abs(round(gercek, hane) - iddia) < 1e-9 if hane else False
                hatalar.append({"sol": sol, "sag": sag, "gercek": gercek, "iddia": iddia, "yuvarlama": yuvarlama})
    return n_ifade, hatalar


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
SABIT_V0 = {0, 1, 2, 10, 100, 12, 7, 24, 60, 52, 365}
SABIT_V1_EK = {1000, 16, 30, 5280, 3600, 0.5, 4, 3}
SIRA_SOZ = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7,
            "eighth": 8, "ninth": 9, "tenth": 10}
_ONLAR = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_BIRLER = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}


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


def sozcuk_yuzdeleri(metin: str) -> set:
    """v2.1 (i): sözcükle yazılmış sayı + 'percent' → değer/100 ('five percent' → 0.05;
    'twenty-five percent' / 'twenty five percent' → 0.25)."""
    out = set()
    low = metin.lower()
    for m in re.finditer(r"\bper\s*cent\b|\bpercent\b", low):
        onceki = re.findall(r"[a-z]+", low[max(0, m.start() - 40):m.start()])
        if not onceki:
            continue
        w = onceki[-1]
        if len(onceki) >= 2 and onceki[-2] in _ONLAR and w in _BIRLER:
            out.add((_ONLAR[onceki[-2]] + _BIRLER[w]) / 100)
        elif w in SOZCUK_SAYI:
            out.add(float(SOZCUK_SAYI[w]) / 100)
    return out


def _icinde(v, kume):
    return any(abs(v - k) <= 1e-6 * max(1.0, abs(k)) for k in kume)


def _carpim_zincirleri(node, out):
    """v2.1 (ii) yardımcı: AST'deki her maksimal çarpım zincirinin çarpan değerleri."""
    def duzle(n):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
            return duzle(n.left) + duzle(n.right)
        return [n]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        carpanlar = []
        for c in duzle(node):
            try:
                carpanlar.append(_deg(c, []))
            except (ValueError, ZeroDivisionError, OverflowError):
                carpanlar = None
                break
            _carpim_zincirleri(c, out)
        if carpanlar and len(carpanlar) >= 2:
            out.append(carpanlar)
        return
    for c in ast.iter_child_nodes(node):
        _carpim_zincirleri(c, out)


def alt_carpimlar(e: str) -> set:
    """v2.1 (ii): ifadedeki her çarpım zincirinin ≥2 elemanlı her alt kümesinin çarpımı (en çok 8 çarpan)."""
    try:
        agac = ast.parse(e.strip(), mode="eval").body
    except SyntaxError:
        return set()
    zincirler: list = []
    _carpim_zincirleri(agac, zincirler)
    out = set()
    for z in zincirler:
        if len(z) > 8:
            continue
        for r in range(2, len(z) + 1):
            for alt in itertools.combinations(z, r):
                try:
                    out.add(math.prod(alt))
                except OverflowError:
                    pass
    return out


def h1_dayanaksiz(soru: str, metin: str, sabit: set, sozluk=True, genis=False, v21=False, baglam: str | None = None):
    """Ön-kayıt §6.2 H1: işlenen dayanaklı ⇔ soru sayısı ∪ önceki hesap sonucu ∪ sabit.
    genis (v2): + soru oran/yüzde tümleyenleri, sıra sözcükleri, ÖNCEKİ satırlarda düzyazıyla geçmiş sayılar.
    v21: + (i) sözcük sayı + percent → /100; (ii) aynı ifade zincirindeki alt çarpımlar.
    baglam (debate uygulaması): prompt'ta GÖRÜLEN önceki çözüm/geri bildirim metni; içindeki sayılar
    "önceki hesap sonucu" sayılır (revizyon/Judge çağrıları; CoT ve tur-0'da None)."""
    q = soru_sayilari(soru, sozluk)
    if v21:
        q |= sozcuk_yuzdeleri(soru)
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
    if baglam:
        for m in re.finditer(r"\d+(?:\.\d+)?", latex_normalize(baglam)):
            v = float(m.group(0)); hesaplanan |= {v, v / 100}
    dayanaksiz = []
    for satir in metin.split("\n"):
        for ciftler in denklem_zincirleri(satir):
            zincir_alt: set = set()
            for e in [x for c in ciftler for x in c]:
                d = ifade_degerlendir(e)
                if d is None:
                    continue
                v, lit, alt = d
                if re.search(r"\d\s*[+\-*/]", e):
                    for x in lit:
                        if not (_icinde(x, q) or _icinde(x, hesaplanan) or _icinde(x, sabit)
                                or (v21 and _icinde(x, zincir_alt))):
                            dayanaksiz.append((x, e))
                hesaplanan |= set(alt) | {v} | set(lit)
                if v21:
                    zincir_alt |= alt_carpimlar(e)
        if genis:
            for m in re.finditer(r"\d+(?:\.\d+)?", latex_normalize(satir)):
                hesaplanan.add(float(m.group(0)))
    return dayanaksiz


H1_SURUMLER = {"v2": dict(sabit=SABIT_V0 | SABIT_V1_EK, sozluk=True, genis=True, v21=False),
               "v2.1": dict(sabit=SABIT_V0 | SABIT_V1_EK, sozluk=True, genis=True, v21=True)}
H1_DONMUS = "v2.1"


def h1(soru: str, metin: str, surum: str = H1_DONMUS, baglam: str | None = None):
    return h1_dayanaksiz(soru, metin, baglam=baglam, **H1_SURUMLER[surum])


# =============================================================================================
# (B) Debate metrikleri
# =============================================================================================
def _r6(p):
    return None if p is None else round(float(p), 6)


def _oran(pay, payda):
    return round(pay / payda, 4) if payda else None


def _ort(x):
    x = list(x)
    return round(st.mean(x), 4) if x else None


def _paylasilan(c):
    return c["content"] if c.get("paylasilan_ozel") is None else c["paylasilan_ozel"]


def _solverlar(tur):
    return sorted((c for c in tur["cagrilar"] if c["rol"].startswith("solver")), key=lambda c: c["j"])


def _rol(tur, rol):
    x = [c for c in tur["cagrilar"] if c["rol"] == rol]
    return x[0] if x else None


REVIEW_RE = re.compile(r"^\s*\**\s*Review\s*([123])\s*\**\s*:", re.IGNORECASE | re.MULTILINE)


def critic_review_sayisi(c) -> int:
    """Critic çağrısının paylaşılan (think silinmiş) metninde farklı indeksli 'Review k:' satırı sayısı.
    Kayıtta n_review varsa o kullanılır (debate_cekirdek.review_sayisi ile aynı regex)."""
    if c.get("n_review") is not None:
        return c["n_review"]
    metin = c["content"] if c.get("paylasilan_ozel") is None else c["paylasilan_ozel"]
    return len({x.group(1) for x in REVIEW_RE.finditer(metin or "")})


def rol_grubu(c) -> str:
    if c["rol"].startswith("solver"):
        return "solver_t0" if c["kaynak_t"] == 0 else "solver_rev"
    return c["rol"]


def aktif_cagrilar(k):
    for tur in k["turlar"]:
        if not tur["tasindi"]:
            yield from tur["cagrilar"]


def _yuzdelik(x, q):
    x = sorted(x)
    if not x:
        return None
    i = min(len(x) - 1, max(0, int(math.ceil(q * len(x))) - 1))
    return x[i]


def _cikti_thinking_haric(c):
    ev = c.get("eval_count") or 0
    a, b = c.get("content_karakter", len(c.get("content") or "")), c.get("thinking_karakter", len(c.get("thinking") or ""))
    return ev * a / (a + b) if (a + b) else ev


def debate_metrikleri(kayitlar: list[dict], R: int, sorular: dict | None = None) -> dict:
    """sorular: id → question (H1 için; yoksa kayıttaki `_soru`)."""
    n = len(kayitlar)
    m: dict = {"n": n}
    son = [k["turlar"][R] for k in kayitlar]
    m["val_accuracy"] = _ort(int(t["karar_hakem_dogru"]) for t in son)          # ANA: son tur karar_hakem (yedekli)
    m["n_dogru"] = sum(int(t["karar_hakem_dogru"]) for t in son)
    m["val_accuracy_kati"] = _ort(int(t["karar_hakem_kati_dogru"]) for t in son)
    m["val_accuracy_cogunluk_son"] = _ort(int(t["karar_cogunluk_dogru"]) for t in son)
    m["val_accuracy_cogunluk"] = m["val_accuracy_cogunluk_son"]
    for t in range(R + 1):
        tt = [k["turlar"][t] for k in kayitlar]
        m[f"val_accuracy_tur{t}_hakem"] = _ort(int(x["karar_hakem_dogru"]) for x in tt)
        m[f"val_accuracy_tur{t}_hakem_kati"] = _ort(int(x["karar_hakem_kati_dogru"]) for x in tt)
        m[f"val_accuracy_tur{t}_cogunluk"] = _ort(int(x["karar_cogunluk_dogru"]) for x in tt)
        m[f"val_accuracy_tur{t}_ajan_ort"] = _ort(int(bool(c["dogru"])) for x in tt for c in _solverlar(x))
        m[f"n_aktif_tur{t}"] = sum(not x["tasindi"] for x in tt)
    # None (son karar) ve yedek
    m["none_orani_son_karar"] = _oran(sum(t["karar_hakem"] is None for t in son), n)
    m["none_orani_son_karar_kati"] = _oran(sum(t["karar_hakem_kati"] is None for t in son), n)
    m["hakem_yedek_orani_son"] = _oran(sum(bool(t["hakem_yedek"]) for t in son), n)
    m["hakem_atlandi_orani_son"] = _oran(sum(bool(t["hakem_atlandi"]) for t in son), n)
    hd = [t for k in kayitlar for t in k["turlar"] if not t["tasindi"] and not t["hakem_atlandi"]]
    m["hakem_yedek_orani_tum_judge"] = _oran(sum(bool(t["hakem_yedek"]) for t in hd), len(hd))
    hdisi = [(k, t) for k in kayitlar for t in k["turlar"] if not t["tasindi"] and t["hakem_havuz_disi"]]
    m["n_hakem_havuz_disi"] = len(hdisi)
    m["n_hakem_havuz_disi_dogru"] = sum(dogru_mu(t["judge_pred"], k["gold"]) for k, t in hdisi)
    m["n_hakem_havuz_disi_son"] = sum(bool(t["hakem_havuz_disi"]) for t in son)
    # durdu_tur
    dd = collections.Counter(k["durdu_tur"] for k in kayitlar)
    for t in range(1, R + 1):
        m[f"durdu_tur_{t}"] = dd.get(t, 0)
    m["durmadi"] = dd.get(None, 0)
    # C→W / W→C — ajan (aktif t+1) ve karar (aktif t+1)
    for ad in ("ajan", "hakem", "cogunluk"):
        tcw = tcp = twc = twp = 0
        for t in range(R):
            cw = cp = wc = wp = 0
            for k in kayitlar:
                a, b = k["turlar"][t], k["turlar"][t + 1]
                if b["tasindi"]:
                    continue
                if ad == "ajan":
                    ciftler = [(bool(x["dogru"]), bool(y["dogru"])) for x, y in zip(_solverlar(a), _solverlar(b))]
                else:
                    ciftler = [(a[f"karar_{ad}_dogru"], b[f"karar_{ad}_dogru"])]
                for once, sonra in ciftler:
                    if once:
                        cp += 1; cw += int(not sonra)
                    else:
                        wp += 1; wc += int(sonra)
            m[f"cw_{ad}_tur{t + 1}_n"], m[f"cw_{ad}_tur{t + 1}_payda"] = cw, cp
            m[f"wc_{ad}_tur{t + 1}_n"], m[f"wc_{ad}_tur{t + 1}_payda"] = wc, wp
            tcw += cw; tcp += cp; twc += wc; twp += wp
        m[f"cw_{ad}_n"], m[f"cw_{ad}_payda"], m[f"cw_{ad}_orani"] = tcw, tcp, _oran(tcw, tcp)
        m[f"wc_{ad}_n"], m[f"wc_{ad}_payda"], m[f"wc_{ad}_orani"] = twc, twp, _oran(twc, twp)
    # net (tur-0 → son) karar düzeyi
    for ad in ("hakem", "cogunluk"):
        m[f"cw_{ad}_0_son_n"] = sum(k["turlar"][0][f"karar_{ad}_dogru"] and not k["turlar"][R][f"karar_{ad}_dogru"]
                                    for k in kayitlar)
        m[f"wc_{ad}_0_son_n"] = sum((not k["turlar"][0][f"karar_{ad}_dogru"]) and k["turlar"][R][f"karar_{ad}_dogru"]
                                    for k in kayitlar)
    # Oracle
    or_tum = [any(c["dogru"] for c in aktif_cagrilar(k) if c["rol"] != "critic") for k in kayitlar]
    or_sol = [any(c["dogru"] for c in aktif_cagrilar(k) if c["rol"].startswith("solver")) for k in kayitlar]
    m["oracle_tum"], m["oracle_solver"] = _ort(map(int, or_tum)), _ort(map(int, or_sol))
    m["oracle_farki"] = round(m["oracle_tum"] - m["val_accuracy"], 4) if n else None
    m["oracle_farki_solver"] = round(m["oracle_solver"] - m["val_accuracy"], 4) if n else None
    # Critic isabeti — birincil: tur-1 Critic, tur-0 çözümleri
    cs = {"tp": 0, "fn": 0, "fa": 0, "tn": 0, "etiketsiz_yanlis": 0, "etiketsiz_dogru": 0,
          "bos_incorrect": 0, "bos_correct": 0, "bos_etiketsiz": 0}
    for k in kayitlar:
        t1 = k["turlar"][1]
        if t1["tasindi"]:
            continue
        cr = _rol(t1, "critic")
        for c, v in zip(_solverlar(k["turlar"][0]), cr["verdict"] or [None] * 3):
            if not (c["content"] or "").strip():
                cs["bos_" + ("etiketsiz" if v is None else v.lower())] += 1
            elif v is None:
                cs["etiketsiz_dogru" if c["dogru"] else "etiketsiz_yanlis"] += 1
            elif c["dogru"]:
                cs["fa" if v == "INCORRECT" else "tn"] += 1
            else:
                cs["tp" if v == "INCORRECT" else "fn"] += 1
    for kk, vv in cs.items():
        m[f"critic_t1_{kk}"] = vv
    m["critic_duyarlilik"] = _oran(cs["tp"], cs["tp"] + cs["fn"])
    m["critic_yanlis_alarm"] = _oran(cs["fa"], cs["fa"] + cs["tn"])
    crt = [c for k in kayitlar for c in aktif_cagrilar(k) if c["rol"] == "critic"]
    slotlar = [v for c in crt for v in (c["verdict"] or [None] * 3)]
    m["n_critic_cagri"] = len(crt)
    m["critic_etiketsiz_orani"] = _oran(sum(v is None for v in slotlar), len(slotlar))       # öldürme kuralı (slot)
    m["critic_etiketsiz_cagri_orani"] = _oran(sum(any(v is None for v in (c["verdict"] or [None])) for c in crt), len(crt))
    m["critic_incorrect_orani"] = _oran(sum(v == "INCORRECT" for v in slotlar), len(slotlar))
    # H01b: görünür gerekçe (≥1 "Review k:" satırı) ve Critic content karakter dağılımı
    nrev = [critic_review_sayisi(c) for c in crt]
    m["critic_gerekceli_oran"] = _oran(sum(x >= 1 for x in nrev), len(nrev))
    m["critic_tam_gerekceli_oran"] = _oran(sum(x == 3 for x in nrev), len(nrev))
    ck = [len(c["content"] or "") for c in crt]
    if ck:
        m["critic_content_kr_ort"], m["critic_content_kr_medyan"] = _ort(ck), st.median(ck)
        m["critic_content_kr_min"], m["critic_content_kr_p95"], m["critic_content_kr_maks"] = min(ck), _yuzdelik(ck, 0.95), max(ck)
    # Judge ezme (yedek ve atlama hariç)
    for t in list(range(R + 1)) + ["son"]:
        tt = son if t == "son" else [k["turlar"][t] for k in kayitlar if not k["turlar"][t]["tasindi"]]
        ez = [x for x in tt if not x["hakem_yedek"] and not x["hakem_atlandi"] and x["karar_hakem"] != x["karar_cogunluk"]]
        m[f"judge_ezme_{'son' if t == 'son' else f'tur{t}'}_n"] = len(ez)
        m[f"judge_ezme_{'son' if t == 'son' else f'tur{t}'}_orani"] = _oran(len(ez), len(tt))
        m[f"judge_ezme_{'son' if t == 'son' else f'tur{t}'}_isabet"] = _oran(sum(x["karar_hakem_dogru"] for x in ez), len(ez))
    # Uyum
    uy = uy_n = az = az_n = 0
    for k in kayitlar:
        for t in range(1, R + 1):
            b = k["turlar"][t]
            if b["tasindi"]:
                continue
            onc = _solverlar(k["turlar"][t - 1])
            modal = cogunluk_oyu([c["pred"] for c in onc])
            if modal is None:
                continue
            for x, y in zip(onc, _solverlar(b)):
                benim = _r6(y["pred"]) == modal
                uy += int(benim); uy_n += 1
                if _r6(x["pred"]) != modal:
                    az += int(benim); az_n += 1
    m["uyum_orani"], m["uyum_payda"] = _oran(uy, uy_n), uy_n
    m["uyum_azinlik_orani"], m["uyum_azinlik_payda"] = _oran(az, az_n), az_n
    # Çağrı düzeyi mekanik/maliyet
    tum = [c for k in kayitlar for c in aktif_cagrilar(k)]
    m["n_cagri"] = len(tum)
    m["cagri_per_problem"] = round(len(tum) / n, 3) if n else None
    for g in ("solver_t0", "solver_rev", "critic", "judge"):
        gc = [c for c in tum if rol_grubu(c) == g]
        m[f"n_cagri_{g}"] = len(gc)
        m[f"length_orani_{g}"] = _oran(sum(c["done_reason"] == "length" for c in gc), len(gc))
        m[f"np6000_alti_orani_{g}"] = _oran(sum(bool(c["butce_6000_alti"]) for c in gc), len(gc))
        m[f"ort_eval_count_{g}"] = _ort(c["eval_count"] or 0 for c in gc)
        m[f"ort_prompt_eval_count_{g}"] = _ort(c["prompt_eval_count"] or 0 for c in gc)
        m[f"parse_fail_orani_{g}"] = (_oran(sum(c["pred"] is None for c in gc), len(gc)) if g != "critic" else None)
    rjc = [c for c in tum if rol_grubu(c) in ("solver_rev", "critic", "judge")]
    m["length_orani_rev_judge_critic"] = _oran(sum(c["done_reason"] == "length" for c in rjc), len(rjc))
    m["length_orani_tum"] = _oran(sum(c["done_reason"] == "length" for c in tum), len(tum))
    m["n_length_bos_olmayan_content"] = sum(c["done_reason"] == "length" and bool((c["content"] or "").strip()) for c in tum)
    npv = [c["verilen_num_predict"] for c in tum]
    m["np6000_alti_orani"] = _oran(sum(x < BUTCE_ESIGI for x in npv), len(npv))
    m["np_kisildi_orani"] = _oran(sum(x < TAM_BUTCE for x in npv), len(npv))
    m["np_verilen_min"], m["np_verilen_p05"] = (min(npv) if npv else None), _yuzdelik(npv, 0.05)
    m["np_verilen_medyan"] = st.median(npv) if npv else None
    m["baglam_riski_orani"] = _oran(sum(bool(c["baglam_riski"]) for c in tum), len(tum))
    m["maks_toplam_baglam"] = max(((c["prompt_eval_count"] or 0) + (c["eval_count"] or 0)) for c in tum) if tum else None
    m["maks_tahmini_prompt_token"] = max(c["tahmini_prompt_token"] for c in tum) if tum else None
    m["n_think_silindi"] = sum(bool(c["think_silindi"]) for c in tum)
    m["n_cagri_hata"] = sum(c["hata"] is not None for c in tum)
    # Token (problem başına; thinking dahil çıktı = eval_count)
    gir = [sum(c["prompt_eval_count"] or 0 for c in aktif_cagrilar(k)) for k in kayitlar]
    cik = [sum(c["eval_count"] or 0 for c in aktif_cagrilar(k)) for k in kayitlar]
    cikh = [sum(_cikti_thinking_haric(c) for c in aktif_cagrilar(k)) for k in kayitlar]
    m["ort_girdi_token_problem"], m["ort_cikti_token_problem"] = _ort(gir), _ort(cik)
    m["ort_cikti_token_thinking_haric_tahmini_problem"] = _ort(cikh)
    m["ort_toplam_token_problem"] = _ort(a + b for a, b in zip(gir, cik))
    m["ort_tahmini_girdi_token_problem_kr3"] = _ort(sum(c["tahmini_prompt_token"] for c in aktif_cagrilar(k)) for k in kayitlar)
    m["toplam_girdi_token"], m["toplam_cikti_token"] = sum(gir), sum(cik)
    m["k_yildiz_tahmini"] = round(m["ort_toplam_token_problem"] / 1486) if n else None   # SIRALAMA §4: T_cot=1486
    # Duyarlılık doğrulukları
    tz = [k for k in kayitlar if k["id"] not in TEMIZ_HARIC]
    m["n_temiz"], m["val_accuracy_temiz"] = len(tz), _ort(int(k["dogru"]) for k in tz)
    bu = [k for k in kayitlar if not any(c["butce_6000_alti"] for c in aktif_cagrilar(k))]
    m["n_np6000_ustu"], m["val_accuracy_np6000_ustu"] = len(bu), _ort(int(k["dogru"]) for k in bu)
    # Kırılımlar
    ag = collections.defaultdict(list)
    for k in kayitlar:
        ns = k.get("n_steps") or 0
        ag["n_steps_" + ("1-2" if ns <= 2 else ("3-4" if ns <= 4 else "5+"))].append(int(k["dogru"]))
        ag["tur0_marj_" + k["tur0_marj"]].append(int(k["dogru"]))
    m["alt_grup"] = {g: round(st.mean(v), 4) for g, v in sorted(ag.items())}
    for g, v in sorted(ag.items()):
        if g.startswith("tur0_marj_"):
            m["n_" + g.replace("'", "").replace("/", "_")] = len(v)
    # H1 v2.1 / H1b (zemin; Solver content'leri)
    h1s = {"t0": [0, 0], "rev": [0, 0]}
    h1b = {"t0": [0, 0], "rev": [0, 0]}
    for k in kayitlar:
        soru = (sorular or {}).get(k["id"], k.get("_soru"))
        for tur in k["turlar"]:
            if tur["tasindi"]:
                continue
            onceki = None
            if tur["t"] > 0:
                onc = _solverlar(k["turlar"][tur["t"] - 1])
                cr = _rol(tur, "critic")
                onceki = "\n".join([_paylasilan(c) for c in onc] + ([_paylasilan(cr)] if cr else []))
            for c in _solverlar(tur):
                if not (c["content"] or "").strip():
                    continue
                g = "t0" if tur["t"] == 0 else "rev"
                if soru is not None:
                    h1s[g][0] += int(bool(h1(soru, c["content"], baglam=onceki))); h1s[g][1] += 1
                _, hat = h1b_aritmetik(c["content"])
                h1b[g][0] += int(any(not x["yuvarlama"] for x in hat)); h1b[g][1] += 1
    for g in ("t0", "rev"):
        if h1s[g][1]:
            m[f"h1_v21_isaret_orani_solver_{g}"] = _oran(*h1s[g])
        m[f"h1b_hata_orani_solver_{g}"] = _oran(*h1b[g])
    return m


# =============================================================================================
# (C) Kayıt-türevli kartlar ve eşleştirilmiş test
# =============================================================================================
def tur_egrisi(kayitlar: list[dict], R: int = 3) -> list[dict]:
    """K-TUR: R=0..3 için acc_hakem, acc_cogunluk, acc_ajan_ort, C→W/W→C (karar-hakem, t-1→t), n_aktif,
    kümülatif ort. token; taşımasız alt küme (tur-1'de durmamış problemler) ayrıca."""
    rows = []
    for alt_kume in ("tum", "tasimasiz"):
        ks = kayitlar if alt_kume == "tum" else [k for k in kayitlar if k["durdu_tur"] != 1]
        kum = [0] * len(ks)
        for r in range(R + 1):
            tt = [k["turlar"][r] for k in ks]
            for i, x in enumerate(tt):
                if not x["tasindi"]:
                    kum[i] += sum((c["prompt_eval_count"] or 0) + (c["eval_count"] or 0) for c in x["cagrilar"])
            cw = wc = 0
            if r > 0:
                for k in ks:
                    a, b = k["turlar"][r - 1]["karar_hakem_dogru"], k["turlar"][r]["karar_hakem_dogru"]
                    cw += int(a and not b); wc += int((not a) and b)
            rows.append({"alt_kume": alt_kume, "R": r, "n": len(ks),
                         "acc_hakem": _ort(int(x["karar_hakem_dogru"]) for x in tt),
                         "acc_cogunluk": _ort(int(x["karar_cogunluk_dogru"]) for x in tt),
                         "acc_ajan_ort": _ort(int(bool(c["dogru"])) for x in tt for c in _solverlar(x)),
                         "cw_hakem": cw, "wc_hakem": wc, "n_aktif": sum(not x["tasindi"] for x in tt),
                         "token_kumulatif_ort": _ort(kum)})
    return rows


def uzlasi_kiyasi(kayitlar: list[dict], R: int = 3) -> list[dict]:
    """K-UZLASI: t=0..R için acc_hakem, acc_cogunluk, n_ezme, ezme_isabet, n_havuz_disi, n_yedek (+ tur-0 marjına göre)."""
    rows = []
    marjlar = ["tum"] + sorted({k["tur0_marj"] for k in kayitlar})
    for mj in marjlar:
        ks = kayitlar if mj == "tum" else [k for k in kayitlar if k["tur0_marj"] == mj]
        for t in range(R + 1):
            tt = [k["turlar"][t] for k in ks]
            ez = [x for x in tt if not x["hakem_yedek"] and not x["hakem_atlandi"] and x["karar_hakem"] != x["karar_cogunluk"]]
            rows.append({"marj": mj, "t": t, "n": len(ks), "acc_hakem": _ort(int(x["karar_hakem_dogru"]) for x in tt),
                         "acc_hakem_kati": _ort(int(x["karar_hakem_kati_dogru"]) for x in tt),
                         "acc_cogunluk": _ort(int(x["karar_cogunluk_dogru"]) for x in tt),
                         "n_ezme": len(ez), "ezme_isabet": _oran(sum(x["karar_hakem_dogru"] for x in ez), len(ez)),
                         "n_havuz_disi": sum(bool(x["hakem_havuz_disi"]) for x in tt),
                         "n_yedek": sum(bool(x["hakem_yedek"]) for x in tt),
                         "n_atlandi": sum(bool(x["hakem_atlandi"]) for x in tt)})
    return rows


def secici_simulasyon(kayitlar: list[dict], R: int = 3) -> list[dict]:
    """K-SECICI: tur-0'da 3/3 geçerli ve eşit → karar = ortak cevap, token = yalnız tur-0'ın 3 Solver çağrısı;
    aksi hâlde tam H01 kararı ve token'ı."""
    rows = []
    for k in kayitlar:
        t0 = k["turlar"][0]
        sol0 = _solverlar(t0)
        tetik = not t0["oybirligi"]
        tok_tam = sum((c["prompt_eval_count"] or 0) + (c["eval_count"] or 0) for c in aktif_cagrilar(k))
        tok_t0 = sum((c["prompt_eval_count"] or 0) + (c["eval_count"] or 0) for c in sol0)
        karar_s = k["karar_son_hakem"] if tetik else t0["oybirligi_cevap"]
        rows.append({"id": k["id"], "marj": k["tur0_marj"], "tetik": int(tetik),
                     "karar_tam": k["karar_son_hakem"], "dogru_tam": int(k["dogru"]),
                     "karar_secici": karar_s, "dogru_secici": int(dogru_mu(karar_s, k["gold"])),
                     "token_tam": tok_tam, "token_secici": tok_tam if tetik else tok_t0})
    return rows


def eslesmis_mcnemar(a: dict, b: dict) -> dict:
    """a, b: id → doğru (bool). Ortak id'lerde b10 = a doğru b yanlış, b01 = tersi; süreklilik düzeltmeli χ² p."""
    ort = sorted(set(a) & set(b))
    b10 = sum(bool(a[i]) and not b[i] for i in ort)
    b01 = sum((not a[i]) and bool(b[i]) for i in ort)
    if b10 + b01 == 0:
        p = 1.0
    else:
        chi = (abs(b10 - b01) - 1) ** 2 / (b10 + b01)
        p = math.erfc(math.sqrt(chi / 2))          # χ²(1) üst kuyruk
    return {"n": len(ort), "a_dogru_b_yanlis": b10, "a_yanlis_b_dogru": b01, "p_cc": round(p, 6)}


def cot_zorluk_orani(ids: list[str]) -> float | None:
    """Süre tahmini düzeltmesi için: CoT baseline'ın (3 koşum) bu id'lerdeki ort. eval_count'u / val300 ortalaması.
    <1 → dilim CoT için ortalamadan kolay (ör. val300[20:60]: 1066/1383). Baseline kayıtları yoksa None."""
    try:
        P = [[json.loads(s) for s in open(WS / r / "predictions.jsonl", encoding="utf-8")] for r in COT_RUNS]
    except OSError:
        return None
    tum = [x["eval_count"] or 0 for p in P for x in p]
    secili = set(ids)
    dil = [x["eval_count"] or 0 for p in P for x in p if x["id"] in secili]
    if not dil or not tum:
        return None
    return round(st.mean(dil) / st.mean(tum), 4)


def kayit_oku(run_dir: Path, soru_ekle: bool = True) -> list[dict]:
    ks = [json.loads(s) for s in open(Path(run_dir) / "predictions.jsonl", encoding="utf-8") if s.strip()]
    if soru_ekle:
        val = {}
        for f in ("val300.jsonl",):
            for s in open(WS / "data/splits" / f, encoding="utf-8"):
                r = json.loads(s); val[r["id"]] = r["question"]
        for k in ks:
            k["_soru"] = val.get(k["id"])
    return ks


# =============================================================================================
# H1 v2.1 doğrulaması (CoT 900 yanıt)
# =============================================================================================
def h1_dogrula(cikti: Path) -> dict:
    val = {json.loads(l)["id"]: json.loads(l) for l in open(WS / "data/splits/val300.jsonl", encoding="utf-8")}
    P = [{json.loads(l)["id"]: json.loads(l) for l in open(WS / r / "predictions.jsonl", encoding="utf-8")} for r in COT_RUNS]
    R: dict = {}
    isaretler: dict = {}
    for ver in ("v2", "v2.1"):
        r_d, r_y, sat = [], [], []
        for s, Ps in enumerate(P):
            for i in val:
                p = Ps[i]
                if not p["content"]:
                    continue
                d = h1(val[i]["question"], p["content"], surum=ver)
                (r_d if p["dogru"] else r_y).append(bool(d))
                for x, e in d:
                    sat.append((f"{i}|s{s}", bool(p["dogru"]), x, e))
        R[ver] = {"dogru": [int(sum(r_d)), len(r_d)], "yanlis": [int(sum(r_y)), len(r_y)], "islenenler": sat}
        isaretler[ver] = {x[0] for x in sat}
    h1b_say = {"n_cozum": 0, "n_ifade": 0, "n_hata_cozum": 0}
    for Ps in P:
        for i in val:
            c = Ps[i]["content"] or ""
            if not c:
                continue
            n_if, hat = h1b_aritmetik(c)
            h1b_say["n_cozum"] += 1; h1b_say["n_ifade"] += n_if; h1b_say["n_hata_cozum"] += int(bool(hat))
    R["h1b"] = h1b_say
    ref = json.load(open(WS / "sonuclar/hata-analizi-sayilar.json", encoding="utf-8"))
    R["ref_v2"] = ref["h1_v2_oran_tum"]
    R["ref_h1b"] = {k: ref["h1b"][k] for k in ("n_cozum", "n_ifade", "n_hata_cozum")}
    R["v2_tutarli"] = (R["v2"]["dogru"] == R["ref_v2"]["dogru"] and R["v2"]["yanlis"] == R["ref_v2"]["yanlis"])
    R["h1b_tutarli"] = (h1b_say == R["ref_h1b"])
    R["v21_dusen"] = sorted(isaretler["v2"] - isaretler["v2.1"])
    R["v21_yeni"] = sorted(isaretler["v2.1"] - isaretler["v2"])
    # sentetik enjeksiyon duyarlılığı (hata_analizi.h1_enjeksiyon ile aynı kalibrasyon kümesi ve rng)
    sys.path.insert(0, str(WS / "scripts"))
    import numpy as np
    import hata_analizi as HA
    ids = list(val)
    rng = np.random.default_rng(20261012)
    kal_ids = [ids[k] for k in sorted(rng.choice(len(ids), 30, replace=False))]
    for ver in ("v2", "v2.1"):
        rng_e = np.random.default_rng(7)
        yak = den = 0
        for i in kal_ids:
            enj = HA.h1_enjeksiyon(val[i]["question"], P[0][i]["content"] or "", rng_e)
            if enj is None:
                continue
            den += 1
            yak += any(abs(x - enj[1]) < 1e-9 for x, _ in h1(val[i]["question"], enj[0], surum=ver))
        R[f"enjeksiyon_{ver}"] = [yak, den]
        R[f"kalibrasyon30_isaretli_{ver}"] = sum(bool(h1(val[i]["question"], P[0][i]["content"] or "", surum=ver))
                                                for i in kal_ids)
    _h1_rapor_yaz(R, cikti)
    return R


def _h1_rapor_yaz(R: dict, cikti: Path):
    L = ["# H1 v2.1 doğrulaması — CoT baseline 900 yanıt (K4b, 2026-10-13)", "",
         "*deney-yurutucu. Sunucuya istek atılmadı. Komut: `env/.venv/bin/python -I scripts/metrikler.py h1-dogrula`. "
         "Uygulama: `scripts/metrikler.py` (`h1`, `h1_dayanaksiz`, `h1b_aritmetik`). Bağlayıcı: ön-kayıt v1.1 §6.*", "",
         "| Ölçüm | hata-analizi (K3.5) | metrikler.py v2 | metrikler.py **v2.1** |", "|---|---|---|---|",
         f"| İşaretli doğru yanıt | {R['ref_v2']['dogru'][0]}/{R['ref_v2']['dogru'][1]} | {R['v2']['dogru'][0]}/{R['v2']['dogru'][1]} | **{R['v2.1']['dogru'][0]}/{R['v2.1']['dogru'][1]}** |",
         f"| İşaretli yanlış yanıt (boş olmayan content) | {R['ref_v2']['yanlis'][0]}/{R['ref_v2']['yanlis'][1]} | {R['v2']['yanlis'][0]}/{R['v2']['yanlis'][1]} | **{R['v2.1']['yanlis'][0]}/{R['v2.1']['yanlis'][1]}** |",
         f"| Kalibrasyon-30'da işaretli | 0 | {R['kalibrasyon30_isaretli_v2']} | {R['kalibrasyon30_isaretli_v2.1']} |",
         f"| Sentetik enjeksiyon duyarlılığı | 24/27 | {R['enjeksiyon_v2'][0]}/{R['enjeksiyon_v2'][1]} | {R['enjeksiyon_v2.1'][0]}/{R['enjeksiyon_v2.1'][1]} |",
         f"| H1b (çözüm / ifade / hatalı çözüm) | {R['ref_h1b']['n_cozum']} / {R['ref_h1b']['n_ifade']} / {R['ref_h1b']['n_hata_cozum']} | "
         f"{R['h1b']['n_cozum']} / {R['h1b']['n_ifade']} / {R['h1b']['n_hata_cozum']} | (H1b sürümden bağımsız) |", "",
         f"**Tutarlılık:** v2 = K3.5 → **{'EVET' if R['v2_tutarli'] else 'HAYIR'}**; H1b = K3.5 → **{'EVET' if R['h1b_tutarli'] else 'HAYIR'}**.", "",
         "## v2.1 farkı (işaretli yanıt kümesi)",
         f"- v2'de işaretli olup v2.1'de düşenler ({len(R['v21_dusen'])}): {', '.join(x.replace('|', ' ') for x in R['v21_dusen']) or '—'} "
         "(K3.5 sınıfları: (i) 'Five percent' → 0.05; (iii) `2000×0.08×2.5 = 2000×0.2` alt çarpımı)",
         f"- v2.1'de yeni işaretlenenler ({len(R['v21_yeni'])}): {', '.join(R['v21_yeni']) or '—'}", "",
         "## v2.1'de kalan işlenenler (hepsi elle bakılacak; K3.5'te v2'nin 13 işleneninin tamamı yanlış pozitifti)",
         "| yanıt | doğru mu | işlenen | ifade |", "|---|---|---|---|"]
    for y, d, x, e in R["v2.1"]["islenenler"]:
        L.append(f"| {y.replace('|', ' ')} | {d} | {x:g} | `{e}` |")
    L += ["", "## Dondurma",
          "- v2.1 = v2 + (i) sözcük sayı (tek sözcük ya da onlar-birler bileşiği) + \"percent\" → /100 dayanak (soru metninde); "
          "(ii) aynı ifade zincirinde, önceki ifadelerdeki çarpım zincirlerinin ≥2 elemanlı alt kümelerinin çarpımları dayanak.",
          "- Bu rapordan sonra `scripts/metrikler.py` H1 tanımı **DONMUŞTUR** (`H1_DONMUS = \"v2.1\"`); değişiklik = yeni sürüm + keşifsel etiketi.",
          "- Debate uygulaması: revizyon çağrılarında prompt'ta görülen önceki çözümler + Critic metnindeki sayılar \"önceki hesap sonucu\" sayılır "
          "(`baglam`); tur-0 Solver'lar CoT ile aynı koşulda (baglam yok). Statü: zemin metriği (v1.1 §6)."]
    cikti.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    alt.add_parser("h1-dogrula")
    k = alt.add_parser("kayit"); k.add_argument("run_dir"); k.add_argument("--R", type=int, default=3)
    kk = alt.add_parser("kartlar"); kk.add_argument("run_dir"); kk.add_argument("--R", type=int, default=3)
    kk.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.komut == "h1-dogrula":
        R = h1_dogrula(WS / "sonuclar/h1-v21-dogrulama.md")
        print(json.dumps({x: R[x] for x in ("ref_v2", "v2_tutarli", "h1b_tutarli", "v21_dusen", "v21_yeni",
                                            "enjeksiyon_v2", "enjeksiyon_v2.1")}, ensure_ascii=False))
        print("v2:", R["v2"]["dogru"], R["v2"]["yanlis"], " v2.1:", R["v2.1"]["dogru"], R["v2.1"]["yanlis"])
        return 0
    ks = kayit_oku(Path(a.run_dir))
    if a.komut == "kayit":
        print(json.dumps(debate_metrikleri(ks, a.R), ensure_ascii=False, indent=1))
        return 0
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    ad = Path(a.run_dir).name
    for isim, fn in (("K-TUR", tur_egrisi), ("K-UZLASI", uzlasi_kiyasi), ("K-SECICI", secici_simulasyon)):
        rows = fn(ks, a.R)
        with open(out / f"{isim}-{ad}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        print(f"yazıldı: {out / f'{isim}-{ad}.csv'} ({len(rows)} satır)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
