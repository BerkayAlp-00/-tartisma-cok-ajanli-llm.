#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
maske.py — H04 §2 sayı maskeleme (bağlayıcı tanım; deterministik, LLM'siz, saf fonksiyon).

  * Sayı belirteci: degerlendir._sayilar (critic_kanal.py ile aynı tokenizer).
  * Dayanak kümesi D = _sayilar(soru) ∪ _sayilar(c_0) ∪ _sayilar(c_1) ∪ _sayilar(c_2)  (üç tur-0 content'i).
  * Eşitlik |x − y| ≤ 1e-6·max(1, |x|, |y|).
  * Critic content'inde D'de olmayan her sayı belirteci "[N]" ile değiştirilir.
  * Muaf: etiket konumundaki indeksler — "Review k:", "VERDICT k:", "Solution k" (k ∈ {1,2,3}).
    H1 v2.1 sabit listesi (60, 100, 12 …) MUAF DEĞİLDİR.
Uygulama: _sayilar normalize edilmiş metin üzerinde çalıştığı için konum bilgisi vermez. Bu yüzden ham metinde aday
belirteç aralıkları (LaTeX \\frac{a}{b}, binlik ayraçlı sayılar, a/b kesirleri, işaret kuralı _sayilar ile aynı) bulunur,
her aralığın değerleri _sayilar(aralık) ile hesaplanır ve en az biri D dışındaysa aralığın tamamı maskelenir.
DOĞRULAMA (her çağrıda): maskeli metinde etiket indeksleri çıkarılınca _sayilar'ın bulduğu her değer D'de olmalı. Değilse
(normalizasyonun aralık sınırını aştığı nadir durum) YEDEK geçiş: etiket dışı her rakam dizisi maskelenir (daha katı;
`yedek=True` kaydedilir). Doğrulama ikinci geçişten sonra da tutmazsa AssertionError (Solver'a dayanaksız sayı gidemez).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[2]
if str(WS / "scripts") not in sys.path:
    sys.path.insert(0, str(WS / "scripts"))
from degerlendir import _sayilar  # noqa: E402

MASKE = "[N]"
MASKE_SURUM = "h04-maske-v1"
# Etiket: "Review k:", "VERDICT k:" (k ile ':' arasında markdown yıldızı olabilir) ve "Solution k". Grup 1 = indeks.
_ETIKET = re.compile(r"(?i)\b(?:review|verdict)\s*([123])(?=\s*\**\s*:)|\bsolution\s*([123])(?!\d)")
# Aday sayı aralığı (ham metin): LaTeX kesir | rakam [binlik grupları] [ondalık] [/rakam[ondalık]]
_ARALIK = re.compile(r"\\[dt]?frac\s*\{[^{}]*\}\s*\{[^{}]*\}"
                     r"|\d+(?:[,\u2009\u00a0 ]\d{3}(?!\d))*(?:\.\d+)?(?:/\d+(?:\.\d+)?)?")
_EKSI = "-−–"
_RAKAM = re.compile(r"\d+")


def esit(x: float, y: float) -> bool:
    return abs(x - y) <= 1e-6 * max(1.0, abs(x), abs(y))


def icinde(x: float, kume) -> bool:
    return any(esit(x, y) for y in kume)


def dayanak_kumesi(soru: str, cozumler: list[str]) -> list[float]:
    D: list[float] = []
    for metin in [soru] + list(cozumler):
        for x in _sayilar(metin or ""):
            if not icinde(x, D):
                D.append(x)
    return D


def _etiket_konumlari(metin: str) -> set[int]:
    """Etiket indeksi rakamlarının karakter konumları."""
    out = set()
    for m in _ETIKET.finditer(metin):
        g = 1 if m.group(1) is not None else 2
        out.add(m.start(g))
    return out


def _etiketsiz(metin: str) -> str:
    """Doğrulama için: etiket indeks rakamlarını harfle değiştirir (konum korunur)."""
    k = _etiket_konumlari(metin)
    return "".join("k" if i in k else ch for i, ch in enumerate(metin))


def dayanaksizlar(metin: str, D) -> list[float]:
    """Etiket indeksleri dışında, _sayilar'ın bulduğu ve D'de olmayan değerler."""
    return [x for x in _sayilar(_etiketsiz(metin)) if not icinde(x, D)]


def maskele(critic: str, soru: str, cozumler: list[str]) -> dict:
    """Dönüş: {"metin": C_m, "n_maske": int, "maskelenen": [değerler], "yedek": bool, "surum"}."""
    critic = critic or ""
    D = dayanak_kumesi(soru, cozumler)
    etiket = _etiket_konumlari(critic)
    parcalar, maskelenen, n, son = [], [], 0, 0
    for m in _ARALIK.finditer(critic):
        bas, bit = m.start(), m.end()
        if bas in etiket and bit - bas == 1:
            continue                                              # etiket indeksi (muaf)
        # işaret kuralı (_sayilar ile aynı): önünde eksi var ve eksiden önce harf/rakam/')' yoksa işaret sayıya aittir
        if bas > 0 and critic[bas - 1] in _EKSI and not (bas > 1 and (critic[bas - 2].isalnum() or critic[bas - 2] == ")")):
            bas -= 1
        degerler = _sayilar(critic[bas:bit])
        disarida = [x for x in degerler if not icinde(x, D)]
        if disarida:
            parcalar.append(critic[son:bas]); parcalar.append(MASKE)
            maskelenen.extend(disarida); n += 1; son = bit
    parcalar.append(critic[son:])
    metin = "".join(parcalar)
    yedek = False
    if dayanaksizlar(metin, D):
        # YEDEK: etiket dışı tüm rakam dizileri maskelenir (daha katı); ham metinden yeniden
        yedek = True
        parcalar, maskelenen, n, son = [], [], 0, 0
        for m in _RAKAM.finditer(critic):
            if m.start() in etiket and m.end() - m.start() == 1:
                continue
            parcalar.append(critic[son:m.start()]); parcalar.append(MASKE)
            maskelenen.extend(_sayilar(m.group(0))); n += 1; son = m.end()
        parcalar.append(critic[son:])
        metin = "".join(parcalar)
    kalan = dayanaksizlar(metin, D)
    assert not kalan, f"MASKE KAÇAĞI: dayanaksız sayı Solver'a gidecekti: {kalan[:5]}"
    return {"metin": metin, "n_maske": n, "maskelenen": maskelenen, "yedek": yedek, "surum": MASKE_SURUM}
