#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""degerlendir.py birim testleri. pytest varsa `pytest scripts/test_degerlendir.py`, yoksa
`python -I scripts/test_degerlendir.py` (düz assert; başarısızlıkta rc=1)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from degerlendir import cevap_cikar, cogunluk_oyu, dogru_mu, puanla  # noqa: E402

# (ad, content, beklenen_pred, beklenen_kural)
VAKALAR = [
    ("basit boxed", "So she makes 9*2 = 18 dollars.\n\\boxed{18}", 18.0, "boxed"),
    ("binlik virgül", "Total is \\boxed{1,234,567}.", 1234567.0, "boxed"),
    ("dolar işareti", "The cost is \\boxed{\\$18.00}", 18.0, "boxed"),
    ("çıplak $", "Answer: \\boxed{$1,000}", 1000.0, "boxed"),
    ("negatif", "The change is \\boxed{-10}", -10.0, "boxed"),
    ("unicode eksi", "\\boxed{−3}", -3.0, "boxed"),
    ("ondalık", "\\boxed{2.5}", 2.5, "boxed"),
    ("yüzde", "The percentage is \\boxed{25\\%}", 25.0, "boxed"),
    ("birim kelimesi", "\\boxed{18 \\text{ dollars}}", 18.0, "boxed"),
    ("birden çok boxed → son", "First \\boxed{12}, wait, recheck: \\boxed{14}", 14.0, "boxed"),
    ("kutu içinde işlem", "\\boxed{3 \\times 6 = 18}", 18.0, "boxed_cok_sayi"),
    ("iç içe süslü", "\\boxed{\\frac{3}{4}}", 0.75, "boxed"),
    ("boxed yok, The answer is", "Adding up we get 20 + 18 = 38. The answer is 38.", 38.0, "answer_is"),
    ("answer is + $ + sondaki nokta", "Therefore, the answer is $1,250.", 1250.0, "answer_is"),
    ("son sayı yedeği", "She has 5 apples and buys 7 more, ending with 12", 12.0, "son_sayi"),
    ("boş content", "", None, "bos_content"),
    ("None content", None, None, "bos_content"),
    ("sayısız content", "I cannot determine this.", None, "ayristirilamadi"),
    ("sayısız kutu → yedek", "Let x be it; 4 + 4 = 8 so \\boxed{x}", 8.0, "son_sayi"),
    ("çıkarma işareti negatif değil", "\\boxed{10-3}", 3.0, "boxed_cok_sayi"),
    ("LaTeX binlik {,}", "\\boxed{12{,}000}", 12000.0, "boxed"),
    ("fbox", "\\fbox{42}", 42.0, "boxed"),
]


def test_vakalar():
    hatalar = []
    for ad, content, pred, kural in VAKALAR:
        c = cevap_cikar(content)
        ok_pred = (c.pred is None and pred is None) or (c.pred is not None and pred is not None and abs(c.pred - pred) < 1e-9)
        if not (ok_pred and c.kural == kural):
            hatalar.append(f"{ad}: beklenen ({pred}, {kural}) ≠ bulunan ({c.pred}, {c.kural})")
    assert not hatalar, "\n".join(hatalar)


def test_thinking_kaynak_degil():
    # thinking'de sayı var ama content boş → ayrıştırılamaz ve YANLIŞ (thinking cevap kaynağı değil)
    thinking = "... so the answer must be 18. \\boxed{18}"
    r = puanla("", 18)
    assert r["pred"] is None and r["dogru"] is False and r["cikarma_kurali"] == "bos_content", (r, thinking)


def test_ayristirilamayan_yanlis():
    assert dogru_mu(None, 0) is False          # Du repo'sunun `return 1` hatasının tersi
    assert puanla("no number here", 5)["dogru"] is False


def test_tolerans():
    assert dogru_mu(18.0000001, 18) is True
    assert dogru_mu(18.01, 18) is False
    assert puanla("\\boxed{18.0}", 18)["dogru"] is True


def test_cogunluk():
    assert cogunluk_oyu([18, 20, 18]) == 18
    assert cogunluk_oyu([None, None, 7]) == 7
    assert cogunluk_oyu([None, None]) is None
    assert cogunluk_oyu([5, 6]) == 5           # eşitlikte ilk görülen (Du most_frequent)
    assert cogunluk_oyu([3.0, 3, 4]) == 3


if __name__ == "__main__":
    testler = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    basarisiz = 0
    for t in testler:
        try:
            t()
            print(f"GEÇTİ  {t.__name__}")
        except AssertionError as e:
            basarisiz += 1
            print(f"KALDI  {t.__name__}\n{e}")
    print(f"{len(VAKALAR)} çıkarma vakası + {len(testler) - 1} ek test; başarısız: {basarisiz}")
    sys.exit(1 if basarisiz else 0)
