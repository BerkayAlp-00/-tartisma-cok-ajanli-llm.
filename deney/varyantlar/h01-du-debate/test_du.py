#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_du.py — H01 (Du tartışması) birim testleri. Sahte LLM; API'ye istek ATMAZ.
Du'nun pinli `construct_message` fonksiyonu rakip/llm_multiagent_debate/gsm/gen_gsm.py'den AST ile çıkarılır
(dosyanın geri kalanı — openai importu, ana döngü — çalıştırılmaz) ve bizim mesajımızla BİREBİR karşılaştırılır.
Kullanım (WS kökünden):  env/.venv/bin/python -I varyantlar/h01-du-debate/test_du.py      → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "scripts"))
sys.path.insert(0, str(BURASI))
import du_cekirdek as DC  # noqa: E402
import promptlar as P  # noqa: E402
from degerlendir import cogunluk_oyu  # noqa: E402

GEN_GSM = WS / "rakip/llm_multiagent_debate/gsm/gen_gsm.py"
SORU = "Tom has 3 apples and buys {question} 4 more. How many apples does he have? (braces {} test)"
ALTIN = "Tom has 3 + 4 = <<3+4=7>>7 apples.\n#### 7"


def du_construct_message():
    """Pinli gen_gsm.py'den yalnız construct_message FunctionDef'ini derleyip döndürür."""
    agac = ast.parse(GEN_GSM.read_text(encoding="utf-8"))
    fn = [n for n in agac.body if isinstance(n, ast.FunctionDef) and n.name == "construct_message"]
    assert len(fn) == 1
    mod = ast.Module(body=fn, type_ignores=[])
    ns: dict = {}
    exec(compile(mod, str(GEN_GSM), "exec"), ns)  # noqa: S102 — yalnız pinli, saf string fonksiyonu
    return ns["construct_message"]


class SahteLLM:
    """Belirlenimci sahte model: cevap = tablo[(t, j)] (seed'den çözülür); içerik süslü parantez, ``` ve '####' içerir.
    Her çağrının girdi mesajlarını kaydeder."""

    def __init__(self, tablo: dict, ozel: dict | None = None):
        self.tablo, self.ozel, self.kayit, self.k = tablo, ozel or {}, [], threading.Lock()

    def __call__(self, mesajlar, seed):
        t, j = (seed % 1000) // 100, seed % 100
        with self.k:
            self.kayit.append((t, j, seed, [dict(m) for m in mesajlar]))
        if (t, j) in self.ozel:
            content, fr = self.ozel[(t, j)]
        else:
            v = self.tablo[(t, j)]
            if v is None:   # rakamsız → degerlendir pred=None (ayristirilamadi); ajan/tura özgü harf imzası
                content = f"#### Agent {'abc'[j]} round {'xyz'[t]}: I cannot decide. Using {{x}} and ```code```."
            else:
                content = (f"#### Agent {j} round {t} (seed {seed}). Using {{x}} and ```code``` here.\n"
                           f"Final: \\boxed{{{v}}}")
            fr = "stop"
        return SimpleNamespace(content=content, prompt_eval_count=10 + len(mesajlar), eval_count=50 + j + 10 * t,
                               done_reason=fr, hata=None, sure_sn=0.01, n_yeniden_deneme=0,
                               ekstra={"yanit_model": "ministral-8b-2512", "yanit_id": f"id{seed}"})


def tablo_yap(t0, t1, t2):
    return {**{(0, j): v for j, v in enumerate(t0)}, **{(1, j): v for j, v in enumerate(t1)},
            **{(2, j): v for j, v in enumerate(t2)}}


def kos(tablo, S=0, R=2, ozel=None, paralel=False):
    llm = SahteLLM(tablo, ozel)
    if paralel:
        ex = ThreadPoolExecutor(4)
        es = lambda th: [f.result() for f in [ex.submit(x) for x in th]]  # noqa: E731
    else:
        es = DC._sirali
    k = DC.problem_kos(SORU, 7, S, R, llm, DC.sizinti_denetleyici(ALTIN), eszamanli=es)
    k["seed_S"] = S
    return k, llm


# ───────────────────────────── testler ─────────────────────────────
def test_gen_gsm_pin():
    assert hashlib.sha1(GEN_GSM.read_bytes()).hexdigest() == P.DU_GEN_GSM_SHA1


def test_cot_sha1_degismedi():
    assert P.prompt_kimligi("cot")["sha1"] == "73476251ec553eddd1f3168b26e8ae1c9b796520"


def test_du_mesaji_harfiyen():
    cm = du_construct_message()
    zor = ["plain", "", "with {braces} and {} and {0}", "```fence``` and \\boxed{12}", "#### 5\n\nlong\n" * 50,
           "{question} placeholder-like", "unicode − ünlü ş"]
    for a_ in zor:
        for b_ in zor:
            ajanlar = [[{"role": "user", "content": "q"}, {"role": "assistant", "content": a_}],
                       [{"role": "user", "content": "q"}, {"role": "assistant", "content": b_}]]
            for soru in (SORU, "Plain question?", "Q with {} {x}"):
                du = cm(ajanlar, soru, 1)
                biz = P.du_tartisma_mesaji(soru, [a_, b_])
                assert du == biz, (a_, b_, soru)
    # idx=3 (tur-2) seçimi: Du agent[3] = tur-1 asistan mesajı
    ajanlar = [[{"role": "user", "content": "q"}, {"role": "assistant", "content": "r0a"},
                {"role": "user", "content": "m"}, {"role": "assistant", "content": "r1a"}],
               [{"role": "user", "content": "q"}, {"role": "assistant", "content": "r0b"},
                {"role": "user", "content": "m"}, {"role": "assistant", "content": "r1b"}]]
    assert cm(ajanlar, SORU, 3) == P.du_tartisma_mesaji(SORU, ["r1a", "r1b"])


def test_du_metni_beklenen_parcalar():
    m = P.du_tartisma_mesaji("Q?", ["A", "B"])["content"]
    assert m.startswith("These are the solutions to the problem from other agents: \n\n One agent solution: ```A```")
    assert "\n\n One agent solution: ```B```\n\n Using the solutions from other agents as additional information" in m
    assert m.endswith("The original math problem is Q?. Your final answer should be a single numerical number, "
                      "in the form \\boxed{answer}, at the end of your response.")
    assert "{{" not in m and "\\boxed{answer}" in m


def test_akis_du_dongusuyle_ozdes():
    """Bizim tam akışımız, Du'nun gen_gsm.py ana döngüsünün (ilk prompt = cot-v1, aynı sahte LLM) ürettiği ajan
    bağlamlarıyla birebir aynı mesaj dizilerini üretmeli (rounds = R+1)."""
    cm = du_construct_message()
    tablo = tablo_yap([7, 8, None], [7, 7, 8], [7, 7, 7])
    k, llm = kos(tablo, S=1, R=2)
    # Du ana döngüsünün simülasyonu (gen_gsm.py satır 44–62; openai yerine sahte LLM)
    du_llm = SahteLLM(tablo)
    ctx = [list(P.cot_mesajlari(SORU)) for _ in range(3)]
    for rnd in range(3):
        for i, c in enumerate(ctx):
            if rnd != 0:
                diger = ctx[:i] + ctx[i + 1:]
                c.append(cm(diger, SORU, 2 * rnd - 1))
            s = du_llm([dict(x) for x in c], DC.seed_hesapla(1, rnd, i))
            c.append({"role": "assistant", "content": s.content})
    biz = {(t, j): m for t, j, _, m in llm.kayit}
    du = {(t, j): m for t, j, _, m in du_llm.kayit}
    assert biz.keys() == du.keys() and all(biz[x] == du[x] for x in biz)


def test_kendi_cevabi_haric_ve_sira():
    tablo = tablo_yap([1, 2, 3], [4, 5, 6], [7, 8, 9])
    k, llm = kos(tablo, R=2, paralel=True)
    c = {(t, j): m for t, j, _, m in llm.kayit}
    for t in (1, 2):
        for j in range(3):
            son = c[(t, j)][-1]["content"]
            kendi = k["turlar"][t - 1]["ajanlar"][j]["content"]
            dig = [k["turlar"][t - 1]["ajanlar"][x]["content"] for x in range(3) if x != j]
            assert kendi not in son, (t, j)
            assert all(("```" + d + "```") in son for d in dig)
            assert son.index(dig[0]) < son.index(dig[1])          # artan j sırası
            # tur-(t−2) içerikleri bu turun Du mesajında yok (idx = 2t−1: yalnız bir önceki tur)
            if t == 2:
                assert all(k["turlar"][0]["ajanlar"][x]["content"] not in son for x in range(3))


def test_tam_gecmis():
    tablo = tablo_yap([1, 2, 3], [4, 5, 6], [7, 8, 9])
    k, llm = kos(tablo, R=2)
    c = {(t, j): m for t, j, _, m in llm.kayit}
    for j in range(3):
        assert c[(0, j)] == P.cot_mesajlari(SORU)
        assert [m["role"] for m in c[(1, j)]] == ["user", "assistant", "user"]
        assert [m["role"] for m in c[(2, j)]] == ["user", "assistant", "user", "assistant", "user"]
        assert c[(2, j)][:3] == c[(1, j)]
        assert c[(2, j)][1]["content"] == k["turlar"][0]["ajanlar"][j]["content"]
        assert c[(2, j)][3]["content"] == k["turlar"][1]["ajanlar"][j]["content"]
        assert c[(1, j)][0]["content"] == c[(0, j)][0]["content"]   # tur-0 = cot-v1 birebir


def test_seed_formulu_ve_cakismazlik():
    assert DC.seed_hesapla(0, 0, 0) == 100000 and DC.seed_hesapla(2, 1, 2) == 102102 and DC.seed_hesapla(1, 2, 0) == 101200
    tum = {DC.seed_hesapla(S, t, j) for S in range(3) for t in range(3) for j in range(3)}
    assert len(tum) == 27
    diger = {0, 1, 2} | {b + i for b in (9000, 10000, 11000, 7000, 8000) for i in range(10)}
    assert not tum & diger
    tablo = tablo_yap([1, 2, 3], [4, 5, 6], [7, 8, 9])
    k, llm = kos(tablo, S=2, R=2)
    for t, j, sd, _ in llm.kayit:
        assert sd == 100000 + 2000 + 100 * t + j
    for t in range(3):
        assert [a["seed"] for a in k["turlar"][t]["ajanlar"]] == [102000 + 100 * t + j for j in range(3)]
    for bad in ((900, 0, 0), (0, 10, 0), (0, 0, 10), (-1, 0, 0)):
        try:
            DC.seed_hesapla(*bad)
            raise AssertionError(bad)
        except ValueError:
            pass


def test_cogunluk_esitlik_ve_none():
    assert cogunluk_oyu([3.0, 4.0, 5.0]) == 3.0                    # 1/1/1 → ilk görülen (j=0)
    assert cogunluk_oyu([None, 4.0, 5.0]) == 4.0                   # None oy değil; eşitlikte ilk görülen
    assert cogunluk_oyu([None, None, 7.0]) == 7.0
    assert cogunluk_oyu([None, None, None]) is None
    assert cogunluk_oyu([5.0, 6.0, 6.0]) == 6.0
    assert cogunluk_oyu([7.0000001, 7.0, 8.0]) == 7.0              # 1e-6 yuvarlama
    # akışta: tur-1 1/1/1 → j=0'ın cevabı; 3 None → karar None → yanlış
    k, _ = kos(tablo_yap([7, 7, 7], [9, 7, 8], [None, None, None]), R=2)
    assert k["karar_cogunluk_t1"] == 9.0 and k["dogru_t1"] is False and k["karar"] == 9.0 and k["dogru"] is False
    assert k["karar_cogunluk_t2"] is None and k["dogru_t2"] is False and k["turlar"][2]["bolunme"] == "None'lu"
    assert k["turlar"][0]["oybirligi"] and k["turlar"][0]["bolunme"] == "3/3" and k["dogru_t0"] is True
    k, _ = kos(tablo_yap([None, 7, 8], [None, 7, 8], [8, 7, 7]), R=2)
    assert k["karar_cogunluk_t1"] == 7.0 and k["dogru_t1"] is True    # None atlanır, 7 ilk görülen
    assert k["karar_cogunluk_t2"] == 7.0 and k["turlar"][2]["bolunme"] == "2/1"


def test_kirpilmis_ve_bos_icerik_oldugu_gibi_paylasilir():
    ozel = {(0, 1): ("Let's compute 3 + 4 = 7 and then 12", "length"), (0, 2): ("", "stop")}
    k, llm = kos(tablo_yap([7, None, None], [7, 7, 7], [7, 7, 7]), R=1, ozel=ozel)
    c = {(t, j): m for t, j, _, m in llm.kayit}
    m0 = c[(1, 0)][-1]["content"]
    assert "One agent solution: ```Let's compute 3 + 4 = 7 and then 12```" in m0
    assert "One agent solution: ``````" in m0                         # boş içerik olduğu gibi
    a1 = k["turlar"][0]["ajanlar"][1]
    assert a1["kirpildi"] and a1["finish_reason"] == "length" and a1["pred"] == 12.0   # degerlendir kuralı (son sayı)
    assert k["turlar"][0]["ajanlar"][2]["pred"] is None and k["turlar"][0]["ajanlar"][2]["cikarma_kurali"] == "bos_content"
    assert c[(1, 2)][1] == {"role": "assistant", "content": ""}


def test_kayit_denetimi_temiz_ve_bozuk():
    k, _ = kos(tablo_yap([1, 2, 3], [4, 5, 6], [7, 8, 9]), S=0, R=2)
    k = json.loads(json.dumps(k))
    assert DC.kayit_denetle(SORU, k) == []
    # (a) kendi cevabı "diğer" olarak verilmiş
    b = json.loads(json.dumps(k))
    a = b["turlar"][1]["ajanlar"][0]
    kendi = b["turlar"][0]["ajanlar"][0]["content"]
    a["du_mesaji"] = P.du_tartisma_mesaji(SORU, [kendi, b["turlar"][0]["ajanlar"][2]["content"]])["content"]
    h = DC.kayit_denetle(SORU, b)
    assert any("kendi" in x for x in h) and any("eksik" in x for x in h)
    # (b) bir diğerinin içeriği eksik
    b = json.loads(json.dumps(k))
    b["turlar"][2]["ajanlar"][1]["du_mesaji"] = P.du_tartisma_mesaji(SORU, [b["turlar"][1]["ajanlar"][0]["content"]])["content"]
    assert any("eksik" in x or "blo" in x for x in DC.kayit_denetle(SORU, b))
    # (c) Markov geçmiş (tam değil) → sha1 / mesaj sayısı hatası
    b = json.loads(json.dumps(k))
    b["turlar"][2]["ajanlar"][2]["mesaj_sayisi"] = 3
    assert any("tam geçmiş" in x for x in DC.kayit_denetle(SORU, b))
    # (d) seed bozuk
    b = json.loads(json.dumps(k))
    b["turlar"][1]["ajanlar"][1]["seed"] = 5
    assert any("seed" in x for x in DC.kayit_denetle(SORU, b))


def test_sizinti_assert():
    den = DC.sizinti_denetleyici(ALTIN)
    den(P.cot_mesajlari(SORU), [])
    den([{"role": "user", "content": "x #### y"}], ["x #### y"])     # model içeriğindeki '####' sorun değil
    for bozuk in ([{"role": "user", "content": SORU + " ####"}], [{"role": "user", "content": SORU + ALTIN}]):
        try:
            den(bozuk, [])
            raise AssertionError("sızıntı yakalanmadı")
        except AssertionError as e:
            assert "SIZINTI" in str(e)


def test_ozet_metrikler():
    satirlar = []
    for i, (t0, t1, t2) in enumerate([([7, 7, 7], [7, 7, 7], [7, 7, 7]),
                                      ([7, 8, 8], [7, 7, 8], [7, 7, 7]),
                                      ([8, 8, 8], [8, 8, 8], [8, 8, 8]),
                                      ([None, None, None], [None, 8, None], [7, None, None])]):
        k, _ = kos(tablo_yap(t0, t1, t2), R=2)
        satirlar.append({"id": f"p{i}", "gold": 7, "n_steps": 3, "seed_S": 0, "R": 2, **k,
                         "cot_eslesik_dogru": [True, False, False, True][i]})
    satirlar = json.loads(json.dumps(satirlar))
    m = DC.ozet_metrikler(satirlar, 2)
    assert m["val_accuracy"] == 0.5 and m["val_acc_t1"] == 0.5 and m["val_accuracy_tur1"] == 0.5
    assert m["val_acc_t0"] == 0.25 and m["val_acc_t2"] == 0.75
    assert m["cagri_per_problem"] == 9.0 and m["cagri_per_problem_ana"] == 6.0
    assert m["none_orani"] == 0.0 and m["none_orani_tur0"] == 0.25
    assert m["cw_karar_t0_t1"] == 0 and m["wc_karar_t0_t1"] == 1
    assert m["n_bolunme_t0_3_3"] == 2 and m["n_bolunme_t0_2_1"] == 1 and m["n_bolunme_t0_none_lu"] == 1
    assert m["val_cot_eslesik_accuracy"] == 0.5 and m["mcnemar_b_wc_vs_cot"] == 1 and m["mcnemar_c_cw_vs_cot"] == 1
    assert m["abs_fark_t1_t0"] == 0.25
    assert not any(x.startswith("test_") for x in m)


def test_test_kilidi_reddeder():
    py = WS / "env/.venv/bin/python"
    r = subprocess.run([str(py), "-I", str(BURASI / "varyant_kos.py"), "--split", "test1319", "--seed", "0",
                        "--out", "/nonexistent-dir-h01/x"], capture_output=True, text=True)
    assert r.returncode == 2 and "KİLİTLİ" in r.stderr, r.stderr
    r = subprocess.run([str(py), "-I", str(BURASI / "varyant_kos.py"), "--split", "test1319", "--seed", "0",
                        "--test-kilidi-ac", "--out", "/nonexistent-dir-h01/x"], capture_output=True, text=True)
    assert r.returncode == 2 and "KİLİTLİ" in r.stderr, r.stderr   # bayrak var ama kilit dosyası yok


# mkdir /nonexistent-dir-h01 başarısız olurdu → test kipinde red, mkdir'den ÖNCE olmalı. Koşucu rd.mkdir'i kilit
# denetiminden önce yapıyorsa bu test PermissionError/rc=1 verir; bu yüzden kilit sırası da sınanmış olur.

def main() -> int:
    testler = [(n, f) for n, f in globals().items() if n.startswith("test_") and callable(f)]
    hata = 0
    for n, f in testler:
        try:
            f()
            print(f"  OK   {n}")
        except Exception:  # noqa: BLE001
            hata += 1
            print(f"  FAIL {n}\n{traceback.format_exc()}")
    print(f"{len(testler)} test, başarısız: {hata}")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
