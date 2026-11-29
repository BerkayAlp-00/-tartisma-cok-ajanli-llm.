#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
degerlendir.py — GSM8K cevap çıkarma ve doğruluk (PAYLAŞILAN ALTYAPI; tüm kollar aynı çıkarıcıyı kullanır).

Kurallar (literatur-cipa.md §7; ön-kayıtlı, sürüm DEGERLENDIRICI_SURUM):
  1. Kaynak YALNIZ modelin `content` alanıdır; `thinking` izi ASLA cevap kaynağı değildir.
  2. Sıra: (a) `content`'teki SON \\boxed{...} (iç içe süslü parantez dengeli okunur)
           (b) yoksa / ayrıştırılamazsa: SON "the answer is" (ve "final answer is", "answer:") sonrası ilk sayı
           (c) yoksa: `content`'teki SON sayı
  3. Normalizasyon: LaTeX ($, \\$, \\text{}, \\,, {,}), binlik virgül (1,234,567), %, birim kelimeleri,
     sondaki nokta; Unicode eksi (−) → '-'; \\frac{a}{b} → a/b. Kutu içinde birden çok sayı varsa SONUNCUSU
     alınır ve kural adına "_cok_sayi" eklenir (ör. "\\boxed{3 \\times 6 = 18}").
  4. Doğru ⇔ |pred − gold| < 1e-6. Ayrıştırılamayan (pred=None) = YANLIŞ ve ayrıca sayılır
     (Du ve ark. repo'sundaki `if pred_answer is None: return 1` hatasının TERSİ).

API:
    cevap_cikar(content) -> Cikarim(pred: float|None, kural: str, ham: str|None)
    dogru_mu(pred, gold) -> bool
    puanla(content, gold) -> dict(pred, dogru, cikarma_kurali, ham)
    cogunluk_oyu(predler) -> float|None   # SC/debate için: None'lar hariç; eşitlikte ilk görülen kazanır (Du `most_frequent`)
Kural adları: boxed · boxed_cok_sayi · answer_is · son_sayi · bos_content · ayristirilamadi
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

DEGERLENDIRICI_SURUM = "degerlendir-v1"
TOLERANS = 1e-6

_SAYI = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?")
_BINLIK = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")
_ANSWER_IS = re.compile(r"(?:final\s+answer|the\s+answer|answer)\s*(?:is|:|=)\s*:?", re.IGNORECASE)


@dataclass
class Cikarim:
    pred: float | None
    kural: str
    ham: str | None = None


def _boxed_icerikleri(metin: str) -> list[str]:
    """Tüm \\boxed{...} / \\fbox{...} içeriklerini sırayla, dengeli süslü parantezle döndürür."""
    out = []
    for m in re.finditer(r"\\(?:boxed|fbox)\s*\{", metin):
        i, derinlik, bas = m.end(), 1, m.end()
        while i < len(metin) and derinlik:
            if metin[i] == "{":
                derinlik += 1
            elif metin[i] == "}":
                derinlik -= 1
            i += 1
        if derinlik == 0:
            out.append(metin[bas:i - 1])
    return out


def _normalize(s: str) -> str:
    s = s.replace("−", "-").replace("–", "-").replace("\u2009", "").replace("\u00a0", " ")
    s = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\text\w*\s*\{([^{}]*)\}", r" \1 ", s)       # \text{dollars} → dollars
    s = re.sub(r"\\mathrm\s*\{([^{}]*)\}", r" \1 ", s)
    s = s.replace("{,}", ",").replace("\\,", "").replace("\\!", "").replace("\\ ", " ")
    s = s.replace("\\$", " ").replace("$", " ").replace("\\%", " ").replace("%", " ")
    s = s.replace("\\left", "").replace("\\right", "")
    s = _BINLIK.sub("", s)                                     # 1,234,567 → 1234567
    s = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", s)             # 1 234 567 (ince boşluk) → 1234567
    s = re.sub(r"\((-?\d+(?:\.\d+)?)\)/\((-?\d+(?:\.\d+)?)\)", r"\1/\2", s)
    return s


def _sayiya(tok: str) -> float | None:
    try:
        if "/" in tok:
            a, b = tok.split("/", 1)
            return float(a) / float(b) if float(b) != 0 else None
        return float(tok)
    except ValueError:
        return None


def _sayilar(s: str) -> list[float]:
    out = []
    nm = _normalize(s)
    for m in _SAYI.finditer(nm):
        tok = m.group(0)
        # "5-3" gibi ifadelerde eksi işlem işaretidir; önünde rakam/harf/')' varsa eksiyi at
        bas = m.start()
        if tok.startswith("-") and bas > 0 and (nm[bas - 1].isalnum() or nm[bas - 1] in ")"):
            tok = tok[1:]
        v = _sayiya(tok)
        if v is not None:
            out.append(v)
    return out


def cevap_cikar(content: str | None) -> Cikarim:
    if content is None or not content.strip():
        return Cikarim(None, "bos_content", None)
    kutular = _boxed_icerikleri(content)
    if kutular:
        son = kutular[-1]
        say = _sayilar(son)
        if len(say) == 1:
            return Cikarim(say[0], "boxed", son)
        if len(say) > 1:
            return Cikarim(say[-1], "boxed_cok_sayi", son)
        # son kutu sayısız (ör. \boxed{x}) → sonraki kurallara düş
    eslesmeler = list(_ANSWER_IS.finditer(content))
    if eslesmeler:
        kuyruk = content[eslesmeler[-1].end():]
        # yalnız ilk satır/cümle içinde ilk sayı (Kojima "answer cleansing": tetikleyiciden sonra ilk sayı)
        parca = re.split(r"\n\s*\n", kuyruk, maxsplit=1)[0][:200]
        say = _sayilar(parca)
        if say:
            return Cikarim(say[0], "answer_is", parca.strip()[:80])
    say = _sayilar(content)
    if say:
        return Cikarim(say[-1], "son_sayi", None)
    return Cikarim(None, "ayristirilamadi", None)


def dogru_mu(pred: float | None, gold: float) -> bool:
    return pred is not None and abs(float(pred) - float(gold)) < TOLERANS


def puanla(content: str | None, gold: float) -> dict:
    c = cevap_cikar(content)
    return {"pred": c.pred, "dogru": dogru_mu(c.pred, gold), "cikarma_kurali": c.kural, "ham": c.ham}


def cogunluk_oyu(predler: list) -> float | None:
    """Ayrıştırılamayanlar (None) oy değildir. Eşitlikte İLK görülen kazanır (Du `most_frequent` ile aynı).
    Sayılar 1e-6 toleransla aynı kabul edilir (round 6)."""
    gecerli = [round(float(p), 6) for p in predler if p is not None]
    if not gecerli:
        return None
    say = Counter(gecerli)
    enc = max(say.values())
    for p in gecerli:
        if say[p] == enc:
            return p
    return None
