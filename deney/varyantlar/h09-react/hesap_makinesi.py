#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hesap_makinesi.py — H09 ReAct kolunun TEK aracı: güvenli aritmetik hesap makinesi (kart hipotezler/H09-react.md §2; bağlayıcı).

Ön işleme (sabit, sırayla): (1) Action Input'un ilk satırı; (2) baştaki/sondaki boşluk, ters tırnak ve tırnak atılır,
sondaki TEK '=' atılır; (3) '×'→'*', '÷'→'/', '−'/'–'→'-', '^'→'**'; (4) '$' silinir, binlik virgül
(?<=\\d),(?=\\d{3}(?!\\d)) silinir (degerlendir._BINLIK ile aynı desen). Başka yeniden yazım YOK; '%' Python mod işlecidir.
Değerlendirme: ast.parse(mode="eval"); izinli düğümler YALNIZ Expression, BinOp(Add, Sub, Mult, Div, FloorDiv, Mod, Pow),
UnaryOp(UAdd, USub), Constant(int/float; bool HARİÇ). İsim, çağrı, öznitelik, indeks, karşılaştırma, lambda, comprehension,
dizge REDDEDİLİR. eval/exec/compile YOK: ağaç elle yürütülür. Veriye, dosyaya, ağa erişim YOK (yalnız `girdi` dizgesi).
Sınırlar: girdi ≤ 200 karakter; '**' için |üs| ≤ 64 ve |taban| ≤ 1e6; her ara sonuç (sabitler dahil) |x| ≤ 1e15 ve sonlu;
zaman sınırı (şef talimatı, 2026-10-24): ağaç yürütmesi ZAMAN_SINIRI_SN'yi aşarsa geçersiz sayılır (yukarıdaki sınırlarla
pratikte asla tetiklenmez; savunma amaçlı). Gözlem: tamsayı (ya da float.is_integer()) → str(int(x)); değilse format(x, ".10g").
Hata gözlemleri iki SABİT metin: HATA_GECERSIZ, HATA_SIFIR (dumandan önce sabit; sonra değişmez).
"""
from __future__ import annotations

import ast
import math
import operator
import re
import time

HESAP_SURUM = "h09-hesap-v1"
GIRDI_MAKS = 200
US_MAKS = 64
TABAN_MAKS = 1e6
ARA_MAKS = 1e15
ZAMAN_SINIRI_SN = 1.0
HATA_GECERSIZ = "Error: the input is not a valid arithmetic expression."
HATA_SIFIR = "Error: division by zero."
_BINLIK = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")
_ESLE = (("×", "*"), ("÷", "/"), ("−", "-"), ("–", "-"), ("^", "**"))
_IKILI = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
          ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow}
_TEKLI = {ast.UAdd: operator.pos, ast.USub: operator.neg}


class _Gecersiz(Exception):
    """sözdizimi / izin dışı düğüm / sınır / zaman → HATA_GECERSIZ"""

    def __init__(self, tur: str):
        super().__init__(tur)
        self.tur = tur


class _Sifir(Exception):
    pass


def on_isle(girdi: str) -> str:
    s = (girdi or "").split("\n", 1)[0]
    s = s.strip(" \t\r\f\v`'\"")
    if s.endswith("="):
        s = s[:-1]
    for a, b in _ESLE:
        s = s.replace(a, b)
    s = s.replace("$", "")
    return _BINLIK.sub("", s)


def _sinir(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise _Gecersiz("sinir")                  # complex vb. (ör. negatif tabanın kesirli kuvveti)
    if isinstance(x, float) and not math.isfinite(x):
        raise _Gecersiz("sinir")
    if abs(x) > ARA_MAKS:
        raise _Gecersiz("sinir")
    return x


def _yurut(d, bitis: float):
    if time.monotonic() > bitis:
        raise _Gecersiz("zaman")
    if isinstance(d, ast.Expression):
        return _yurut(d.body, bitis)
    if isinstance(d, ast.Constant):
        if isinstance(d.value, bool) or not isinstance(d.value, (int, float)):
            raise _Gecersiz("izin_disi")
        return _sinir(d.value)
    if isinstance(d, ast.UnaryOp):
        f = _TEKLI.get(type(d.op))
        if f is None:
            raise _Gecersiz("izin_disi")
        return _sinir(f(_yurut(d.operand, bitis)))
    if isinstance(d, ast.BinOp):
        f = _IKILI.get(type(d.op))
        if f is None:
            raise _Gecersiz("izin_disi")
        a = _yurut(d.left, bitis)
        b = _yurut(d.right, bitis)
        if isinstance(d.op, ast.Pow) and (abs(b) > US_MAKS or abs(a) > TABAN_MAKS):
            raise _Gecersiz("sinir")
        if isinstance(d.op, (ast.Div, ast.FloorDiv, ast.Mod)) and b == 0:
            raise _Sifir()
        try:
            return _sinir(f(a, b))
        except ZeroDivisionError:                   # 0 ** negatif
            raise _Sifir() from None
        except (OverflowError, ValueError, TypeError):
            raise _Gecersiz("sinir") from None
    raise _Gecersiz("izin_disi")


def bicimle(x) -> str:
    if isinstance(x, int) or float(x).is_integer():
        return str(int(x))
    return format(x, ".10g")


def hesapla_ayrintili(girdi: str) -> dict:
    """Dönüş: {gozlem, hata_turu (None | sozdizimi | izin_disi | sifira_bolme | sinir | zaman), on_islenmis, deger}."""
    s = on_isle(girdi)
    out = {"on_islenmis": s, "deger": None, "hata_turu": None, "gozlem": None}
    if not s or len(s) > GIRDI_MAKS:
        out.update(hata_turu="sinir" if s else "sozdizimi", gozlem=HATA_GECERSIZ)
        return out
    try:
        agac = ast.parse(s, mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        out.update(hata_turu="sozdizimi", gozlem=HATA_GECERSIZ)
        return out
    try:
        x = _yurut(agac, time.monotonic() + ZAMAN_SINIRI_SN)
    except _Sifir:
        out.update(hata_turu="sifira_bolme", gozlem=HATA_SIFIR)
        return out
    except _Gecersiz as e:
        out.update(hata_turu=e.tur, gozlem=HATA_GECERSIZ)
        return out
    except RecursionError:
        out.update(hata_turu="sinir", gozlem=HATA_GECERSIZ)
        return out
    out.update(deger=x, gozlem=bicimle(x))
    return out


def hesapla(girdi: str) -> str:
    return hesapla_ayrintili(girdi)["gozlem"]


# Koşum başında çağrılan öz-test (kart öldürme kuralı "hesap makinesi birim testi başarısız"); tam test test_react.py'de.
KACIS = ("__import__('os')", "().__class__", "open", "x", "1 if 1 else 2", "[1]", "'a'*3", "9**9**9", "10**100")
ORNEKLER = (("(12 + 3) * 4 / 5", "12"), ("1,234 + 1", "1235"), ("$5 × 3 =", "15"), ("2^3", "8"), ("10 ÷ 4", "2.5"),
            ("`7 − 2`", "5"), ('"3*3"', "9"), ("1/3", "0.3333333333"), ("7 % 3", "1"), ("5/0", HATA_SIFIR),
            ("2 ** -1", "0.5"), ("3*4\nObservation: 12", "12"), ("1e16", HATA_GECERSIZ), ("", HATA_GECERSIZ))


def oz_test() -> list[str]:
    hatalar = [f"kaçış kabul edildi: {k!r}" for k in KACIS if hesapla(k) != HATA_GECERSIZ]
    hatalar += [f"{g!r} → {hesapla(g)!r} ≠ {b!r}" for g, b in ORNEKLER if hesapla(g) != b]
    return hatalar
