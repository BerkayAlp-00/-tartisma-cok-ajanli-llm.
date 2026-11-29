#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_react.py — H09 birim testleri (SAHTE LLM; API çağrısı YOK; test kümesinin sorularına/sonuçlarına bakılmaz).
Kart hipotezler/H09-react.md "Uygulama notu" listesi: pinli kaynaktan şablon eşitliği; BICIM_TALIMATI'nın CoT ile bayt eşitliği;
stop taklidi; ayrıştırıcının dört dalı ve hata iletileri; generate yolu; iterasyon sayımı; sızıntı (yalnız question); seed formülü;
hesap makinesi güvenliği (1000 rastgele ifade + kaçış denemeleri + ön işleme); test kilidi; kilitli betiklerin sha256'sı.
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h09-react/test_react.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import ast
import hashlib
import io
import json
import operator
import random
import sys
import tempfile
import traceback
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
for _p in (str(WS / "scripts"), str(BURASI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import hesap_makinesi as HM  # noqa: E402
import llm_istemci as LI  # noqa: E402
import promptlar as P  # noqa: E402
import react_istem as RI  # noqa: E402
import react_kos as RK  # noqa: E402

TESTLER = []


def test(f):
    TESTLER.append(f)
    return f


def soru_listesi(split):
    return [json.loads(s) for s in open(WS / f"data/splits/{split}.jsonl", encoding="utf-8") if s.strip()]


class Sahte:
    """Sahte LLM: yanitlar = çağrı sırasına göre metin listesi (ya da fonksiyon(mesajlar, seed) → metin)."""

    def __init__(self, yanitlar, hata_i=None, finish="stop"):
        self.yanitlar, self.hata_i, self.finish = yanitlar, hata_i, finish
        self.cagrilar = []

    def __call__(self, mesajlar, seed):
        i = len(self.cagrilar)
        self.cagrilar.append((mesajlar, seed))
        if self.hata_i is not None and i == self.hata_i:
            return LI.CagriSonucu(hata="HTTP 500: sahte", seed=seed)
        y = self.yanitlar(mesajlar, seed) if callable(self.yanitlar) else self.yanitlar[min(i, len(self.yanitlar) - 1)]
        return LI.CagriSonucu(content=y, prompt_eval_count=500 + 50 * i, eval_count=40, done_reason=self.finish, seed=seed,
                              ekstra={"yanit_model": LI.MODEL, "yanit_id": f"s{i}"})


class SahteIstemci:
    def __init__(self, yanit_fn):
        self.f, self.n, self.ornekleme = yanit_fn, 0, dict(LI.ORNEKLEME)

    def on_kontrol(self):
        return {"model_digest": LI.MODEL, "api": "sahte"}

    def sohbet(self, m, seed, num_predict=None):
        self.n += 1
        return LI.CagriSonucu(content=self.f(m, seed), prompt_eval_count=600, eval_count=60, done_reason="stop", seed=seed,
                              ekstra={"yanit_model": LI.MODEL, "yanit_id": "x"})

    def sayaclar(self):
        return {"n_cagri": self.n, "n_yeniden_deneme": 0, "n_429": 0, "n_hata": 0, "n_model_uyumsuz": 0,
                "toplam_girdi_token": 600 * self.n, "toplam_cikti_token": 60 * self.n}

    def kapat(self):
        pass


# ───────────────────────────── şablon / kaynak ─────────────────────────────
@test
def sablon_pinli_kaynaktan():
    k = RI.kaynak_denetle()
    assert RI.kaynak_listesi_dogrula() == [], RI.kaynak_listesi_dogrula()
    agac = ast.parse((RI.KAYNAK / "lc_mrkl_prompt.py").read_text(encoding="utf-8"))
    sab = {t.id: ast.literal_eval(d.value) for d in agac.body if isinstance(d, ast.Assign) for t in d.targets}
    beklenen = (f"{sab['PREFIX']}\n\n" + "Calculator: " + RI.ARAC_ACIKLAMA_LC + " " + RI.ARAC_GIRDI_TANIMI + "\n\n"
                + sab["FORMAT_INSTRUCTIONS"].format(tool_names="Calculator") + "\n\n" + sab["SUFFIX"])
    assert beklenen == RI.REACT_SABLON
    assert k["sablon_sha1"] == hashlib.sha1(beklenen.encode()).hexdigest()
    assert RI.REACT_SURUM == "react-lc-0.3.27-bdf1cd3" and RI.STOP == ["\nObservation:", "\n\tObservation:"]
    m = RI.react_mesaji("  Q?  ", "")
    assert len(m) == 1 and m[0]["role"] == "user" and P.SISTEM_PROMPT is None
    assert m[0]["content"].endswith("Question: Q?\n\n" + P.BICIM_TALIMATI + "\nThought:")
    # tek geçiş: sorudaki yer tutucu dizgeleri yeniden doldurulmaz; .format kullanılmaz (\boxed{answer})
    m2 = RI.react_metni("x {agent_scratchpad} {input} {answer}", "SP")
    assert "x {agent_scratchpad} {input} {answer}" in m2 and m2.endswith("\nThought:SP") and "\\boxed{answer}" in m2


@test
def bicim_talimati_cot_bayt_esit():
    for k in soru_listesi("smoke20") + soru_listesi("val300"):
        cot = P.cot_mesajlari(k["question"])[0]["content"].replace(P.KOJIMA_TETIK + " ", "", 1)
        assert RI.react_girdisi(k["question"]) == cot and cot.endswith("\n\n" + P.BICIM_TALIMATI), k["id"]
    assert P.prompt_kimligi("cot")["sha1"] == RK.COT_SHA1


@test
def kilitli_betikler_degismedi():
    kl = json.loads((WS / "sonuclar/K5_TEST_KILIDI_ACIK").read_text(encoding="utf-8"))["sha256"]
    for b in ("scripts/promptlar.py", "scripts/llm_istemci.py", "scripts/degerlendir.py", "scripts/k5_test_sarmal.py",
              "scripts/ek_birlestir.py", "scripts/ek_analiz.py", "scripts/kurgusal_hata.py"):
        assert hashlib.sha256((WS / b).read_bytes()).hexdigest() == kl[b], b
    assert RK.kilit_sha_denetle() == []


# ───────────────────────────── stop taklidi + ayrıştırıcı ─────────────────────────────
@test
def stop_taklidi():
    assert RK.stop_kes("A\nAction: Calculator\nAction Input: 2+3\nObservation: 5\nThought: x") == \
        ("A\nAction: Calculator\nAction Input: 2+3", True, len("\nObservation: 5\nThought: x"))
    assert RK.stop_kes("a\n\tObservation: 1\nObservation: 2")[0] == "a"            # ilk geçen dizi
    assert RK.stop_kes("a\nObservation: 1\n\tObservation: 2")[0] == "a"
    assert RK.stop_kes("Observation: başta yeni satırsız") == ("Observation: başta yeni satırsız", False, 0)
    assert RK.stop_kes(None) == ("", False, 0)


@test
def ayristirici_dort_dal():
    A = RK.ayristir
    # (a) eylem + Final Answer: Final önce → "\n\n"'e kadar; "\n\n" yoksa sona kadar ([:-1] kusuru taşınmaz)
    assert A("Final Answer: 42\n\nAction: Calculator\nAction Input: 1") == {"tur": "finish", "cikti": "42", "alt": "final_eylemden_once"}
    assert A("Final Answer: 42 Action: Calculator Action Input: 1")["cikti"] == "42 Action: Calculator Action Input: 1"
    r = A("Action: Calculator\nAction Input: 1+1\nFinal Answer: 2")
    assert r == {"tur": "hata", "gozlem": "Invalid or incomplete response", "hata_turu": "final_ve_eylem"}
    # (b) yalnız eylem
    assert A(" I should add.\nAction: Calculator\nAction Input: \"2 + 3\"  ") == {"tur": "eylem", "eylem": "Calculator", "girdi": "2 + 3"}
    assert A("Action 1: calculator\nAction 1 Input: 3*3") == {"tur": "eylem", "eylem": "calculator", "girdi": "3*3"}
    # (c) yalnız Final Answer
    assert A(" I now know the final answer\nFinal Answer: The answer is \\boxed{18}.") == \
        {"tur": "finish", "cikti": "The answer is \\boxed{18}.", "alt": "yalniz_final"}
    assert A("Final Answer: 1\nFinal Answer: 2")["cikti"] == "2"
    # (d) hiçbiri — hata iletileri pinli koddan harfiyen
    assert A("I think the answer is 5.") == {"tur": "hata", "gozlem": "Invalid Format: Missing 'Action:' after 'Thought:",
                                            "hata_turu": "eksik_action"}
    assert A("Action: Calculator") == {"tur": "hata", "gozlem": "Invalid Format: Missing 'Action Input:' after 'Action:'",
                                      "hata_turu": "eksik_action_input"}
    assert A("Action Input: 5\nAction: Calculator")["hata_turu"] == "diger"
    assert RI.gecersiz_arac_gozlemi("Search") == "Search is not a valid tool, try one of [Calculator]."


# ───────────────────────────── döngü ─────────────────────────────
@test
def dongu_arac_sonra_final():
    L = Sahte([" I need 2+3.\nAction: Calculator\nAction Input: 2+3\nObservation: 6\nThought: sanrı",
               " I now know the final answer\nFinal Answer: \\boxed{5}"])
    r = RK.problem_coz("Soru?", 1, L)
    assert r["cikis_yolu"] == "parse_finish" and r["final_output"] == "\\boxed{5}" and r["n_cagri"] == 2
    c0, c1 = r["cagrilar"]
    assert c0["obs_kesildi"] and c0["observation"] == "5" and c0["adim_turu"] == "arac" and c0["arac_hata_turu"] is None
    assert [s for _, s in L.cagrilar] == [301000, 301001]
    m1 = L.cagrilar[1][0][0]["content"]
    assert m1.endswith("Thought: I need 2+3.\nAction: Calculator\nAction Input: 2+3\nObservation: 5\nThought:")
    assert "sanrı" not in m1 and "Observation: 6" not in m1         # stop taklidi: sanrı gözlem scratchpad'e girmez
    assert m1.startswith(L.cagrilar[0][0][0]["content"])               # şablon + scratchpad (aynı tek user mesajı)


@test
def dongu_arac_hatalari_ve_gecersiz_arac_ve_ayristirma():
    L = Sahte(["Action: Calculator\nAction Input: x + 1", "Action: Calculator\nAction Input: 5/0",
               "Action: Search\nAction Input: q", "no format", "Final Answer: 7"])
    r = RK.problem_coz("S", 0, L)
    t = [c["adim_turu"] for c in r["cagrilar"]]
    assert t == ["arac", "arac", "gecersiz_arac", "ayristirma_hatasi", "finish"], t
    assert [c["observation"] for c in r["cagrilar"][:4]] == [HM.HATA_GECERSIZ, HM.HATA_SIFIR,
                                                             "Search is not a valid tool, try one of [Calculator].",
                                                             RI.HATA_EKSIK_ACTION]
    assert r["n_arac"] == 2 and r["n_arac_hata"] == 2 and r["n_gecersiz_arac"] == 1 and r["n_ayristirma_hatasi"] == 1
    assert [c["arac_hata_turu"] for c in r["cagrilar"][:2]] == ["izin_disi", "sifira_bolme"]


@test
def adim_siniri_generate_finish_ve_ham():
    L = Sahte(["Action: Calculator\nAction Input: 1+1"] * 6 + [" Final Answer: \\boxed{2}"])
    r = RK.problem_coz("S", 2, L)
    assert r["n_cagri"] == 7 and r["generate_kullanildi"] and r["cikis_yolu"] == "generate_finish" and r["final_output"] == "\\boxed{2}"
    assert [s for _, s in L.cagrilar] == [302000 + i for i in range(7)]
    son = L.cagrilar[-1][0][0]["content"]
    assert son.endswith("Observation: 2\nThought:" + RI.GENERATE_EKI) and son.count("Observation: 2\nThought:") == 6
    L2 = Sahte(["Action: Calculator\nAction Input: 1+1"] * 6 + [" So it is 2.\nObservation: x"])
    r2 = RK.problem_coz("S", 0, L2)
    assert r2["cikis_yolu"] == "generate_ham" and r2["final_output"] == " So it is 2." and r2["n_cagri"] == 7
    L3 = Sahte(["bozuk"] * 6 + ["Action: Calculator\nAction Input: 3"])      # generate'te eylem → ham
    r3 = RK.problem_coz("S", 0, L3)
    assert r3["cikis_yolu"] == "generate_ham" and r3["n_ayristirma_hatasi"] == 6
    L4 = Sahte(["Action: Calculator\nAction Input: 1"] * 5 + ["Final Answer: 9"])  # 6. iterasyonda finish → generate YOK
    r4 = RK.problem_coz("S", 0, L4)
    assert r4["n_cagri"] == 6 and not r4["generate_kullanildi"] and r4["cikis_yolu"] == "parse_finish"


@test
def api_hatasi():
    r = RK.problem_coz("S", 0, Sahte(["Action: Calculator\nAction Input: 1"], hata_i=1))
    assert r["cikis_yolu"] == "api_hatasi" and r["final_output"] is None and r["hata"] and r["n_cagri"] == 2
    r = RK.problem_coz("S", 0, Sahte(["Action: Calculator\nAction Input: 1"], hata_i=6))
    assert r["cikis_yolu"] == "api_hatasi" and r["generate_kullanildi"] and r["n_cagri"] == 7


@test
def sizinti_yalniz_question():
    k = soru_listesi("smoke20")[0]
    L = Sahte(["Action: Calculator\nAction Input: 1+1", "Final Answer: 1"])
    RK.problem_coz(k["question"], 0, L)
    for mesajlar, _ in L.cagrilar:
        metin = "\n".join(x["content"] for x in mesajlar)
        assert "####" not in metin and k["answer"].strip() not in metin and k["question"].strip() in metin
    import inspect
    assert list(inspect.signature(RK.problem_coz).parameters) == ["soru", "S", "llm"]


@test
def seed_formulu_ve_cakisma():
    assert RK.seed_react(0, 0) == 300000 and RK.seed_react(2, 6) == 302006
    for S, i in ((-1, 0), (100, 0), (0, 7), (0, -1)):
        try:
            RK.seed_react(S, i)
            raise AssertionError(f"{S},{i} kabul edildi")
        except ValueError:
            pass
    assert RK.seed_cakisma_denetle() == [], RK.seed_cakisma_denetle()


# ───────────────────────────── hesap makinesi ─────────────────────────────
_IZIN = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
         ast.Pow, ast.UAdd, ast.USub)


def basvuru(ifade: str):
    """BAĞIMSIZ başvuru değerlendiricisi: CPython ast + aynı izin listesi + derlenmiş ağacın boş ortamda eval'i (yalnız testte)."""
    agac = ast.parse(ifade, mode="eval")
    for d in ast.walk(agac):
        if not isinstance(d, _IZIN) or (isinstance(d, ast.Constant) and (isinstance(d.value, bool) or not isinstance(d.value, (int, float)))):
            return "GECERSIZ"
    try:
        x = eval(compile(agac, "<ref>", "eval"), {"__builtins__": {}}, {})  # noqa: S307
        ara = [eval(compile(ast.Expression(d), "<ref>", "eval"), {"__builtins__": {}}, {})  # noqa: S307
               for d in ast.walk(agac.body) if isinstance(d, (ast.BinOp, ast.UnaryOp))]
    except ZeroDivisionError:
        return "SIFIR"
    if any(abs(v) > HM.ARA_MAKS for v in ara):
        return "SINIR"
    return x


def rastgele_ifade(rng, d=0):
    if d >= 3 or rng.random() < 0.3:
        x = rng.choice([rng.randint(0, 999), round(rng.uniform(0, 100), rng.randint(1, 3))])
        return str(x)
    op = rng.choice(["+", "-", "*", "/", "//", "%", "**", "u-", "()"])
    if op == "**":
        return f"({rng.randint(0, 12)} ** {rng.randint(0, 3)})"
    if op == "u-":
        return f"-{rastgele_ifade(rng, d + 1)}"
    if op == "()":
        return f"({rastgele_ifade(rng, d + 1)})"
    return f"{rastgele_ifade(rng, d + 1)} {op} {rastgele_ifade(rng, d + 1)}"


@test
def hesap_1000_rastgele_basvuru_ile_esit():
    rng = random.Random(20261024)
    n_sifir = n = 0
    while n < 1000:
        e = rastgele_ifade(rng)
        if len(e) > HM.GIRDI_MAKS:
            continue
        ref = basvuru(e)
        n += 1
        if ref == "SIFIR":
            n_sifir += 1
            assert HM.hesapla(e) == HM.HATA_SIFIR, e
        elif ref == "SINIR" or abs(ref) > HM.ARA_MAKS:
            assert HM.hesapla(e) == HM.HATA_GECERSIZ, e
        else:
            assert HM.hesapla(e) == HM.bicimle(ref), (e, HM.hesapla(e), ref)
    assert n == 1000 and n_sifir > 0


@test
def hesap_kacis_ve_sinirlar():
    for k in HM.KACIS + ("__import__('os').system('ls')", "(1).__class__", "a.b", "f(1)", "1<2", "lambda: 1", "[x for x in ()]",
                         "True + 1", "{1: 2}", "1; 2", "import os", "1j", "x[0]", "...", "(-8) ** 0.5"):
        assert HM.hesapla(k) == HM.HATA_GECERSIZ, k
    assert HM.hesapla("1" + "+1" * 150) == HM.HATA_GECERSIZ                      # > 200 karakter
    assert HM.hesapla("2 ** 64") == HM.HATA_GECERSIZ                              # üs sınırda, sonuç > 1e15
    assert HM.hesapla("2 ** 49") == str(2 ** 49) and HM.hesapla("2 ** 65") == HM.HATA_GECERSIZ
    assert HM.hesapla("1000001 ** 2") == HM.HATA_GECERSIZ and HM.hesapla("1000000 ** 2") == "1000000000000"
    assert HM.hesapla("0 ** -1") == HM.HATA_SIFIR and HM.hesapla("5 % 0") == HM.HATA_SIFIR and HM.hesapla("5 // 0") == HM.HATA_SIFIR
    assert HM.hesapla("1e15 * 10") == HM.HATA_GECERSIZ and HM.hesapla("-0.0") == "0"
    eski = HM.ZAMAN_SINIRI_SN
    try:
        HM.ZAMAN_SINIRI_SN = -1.0
        r = HM.hesapla_ayrintili("1+1")
        assert r["gozlem"] == HM.HATA_GECERSIZ and r["hata_turu"] == "zaman"
    finally:
        HM.ZAMAN_SINIRI_SN = eski


@test
def hesap_on_isleme():
    assert HM.oz_test() == []
    for g, o in (("  `12 × 3`  ", "12 * 3"), ("12 × 3 =", "12 * 3 "), ("`4+4` =", "4+4` "), ("$1,250.50 + $3", "1250.50 + 3"), ("2^10", "2**10"), ("8 − 3 – 1", "8 - 3 - 1"),
                 ("10 ÷ 4\nmore", "10 / 4"), ("'5'", "5"), ("1,23", "1,23"), ("12,345,678", "12345678"), ("3 ==", "3 =")):
        assert HM.on_isle(g) == o, (g, HM.on_isle(g), o)
    assert HM.hesapla("1,23") == HM.HATA_GECERSIZ        # tuple → izin dışı
    assert HM.hesapla("`4+4` =") == HM.HATA_GECERSIZ      # kart §2 sırası harfiyen: önce kırpma, SONRA sondaki '=' (ters tırnak kalır)
    assert HM.hesapla("12,345,678 / 2") == "6172839" and HM.hesapla("50 % 3") == "2"
    # araç yalnız ifadeyi görür: modül veri/dosya/ağ adı içermez
    kaynak = (BURASI / "hesap_makinesi.py").read_text(encoding="utf-8")
    for yasak in ("open(", "import os", "import sys", "httpx", "jsonl", "subprocess", "socket", "pathlib"):
        assert yasak not in kaynak, yasak
    cagri = {d.func.id for d in ast.walk(ast.parse(kaynak)) if isinstance(d, ast.Call) and isinstance(d.func, ast.Name)}
    assert not cagri & {"eval", "exec", "compile", "open", "__import__", "getattr"}, cagri


# ───────────────────────────── uçtan uca (sahte istemci) ─────────────────────────────
def _sahte_yanit(m, seed):
    i = seed % 1000
    if i == 0:
        return " I should compute.\nAction: Calculator\nAction Input: 6 * 7\nObservation: 42\nThought: I now know"
    return " I now know the final answer\nFinal Answer: The answer is \\boxed{42}."


def _main(argv, ist):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = RK.main(argv, istemci=ist)
    return rc, out.getvalue(), err.getvalue()


@test
def test_kilidi():
    with tempfile.TemporaryDirectory() as td:
        rc, _, err = _main(["--split", "test1319", "--seed", "0", "--out", td], SahteIstemci(_sahte_yanit))
        assert rc == 2 and "KİLİTLİ" in err and not (Path(td) / "metrics.json").exists()


@test
def uctan_uca_val_kipi():
    with tempfile.TemporaryDirectory() as td:
        ist = SahteIstemci(_sahte_yanit)
        rc, out, err = _main(["--split", "smoke20", "--seed", "0", "--paralel", "4", "--out", td], ist)
        assert rc == 0, (rc, err[-500:])
        m = json.loads((Path(td) / "metrics.json").read_text(encoding="utf-8"))
        for k in ("val_accuracy", "n", "n_hata", "none_orani", "kirpildi_orani", "cagri_per_problem", "token_per_problem",
                  "arac_hata_orani", "adim_siniri_orani", "finish_yok_orani", "n_model_uyumsuz", "egitim_sure_sn", "param_sayisi",
                  "cihaz", "alt_grup", "prompt_sha1", "n_kayit_denetim_hata", "toplam_arac_hata_orani", "boxed_final_orani"):
            assert k in m, k
        assert not any(k.startswith("test_") for k in m)
        assert m["n"] == 20 and m["cagri_per_problem"] == 2.0 and m["arac_hata_orani"] == 0.0 and m["n_kayit_denetim_hata"] == 0
        assert m["obs_kesildi_orani"] == 0.5 and m["n_cikis_parse_finish"] == 20 and m["prompt_sha1"] == RI.react_kimligi()["sha1"]
        R = [json.loads(s) for s in open(Path(td) / "predictions.jsonl", encoding="utf-8")]
        alanlar = ("id", "gold", "n_steps", "split", "seed_S", "cagrilar", "n_cagri", "n_arac", "n_arac_hata", "n_ayristirma_hatasi",
                   "generate_kullanildi", "cikis_yolu", "final_output", "pred", "dogru", "cikarma_kurali", "cot_eslesik_dogru", "prompt_sha1")
        assert all(a in R[0] for a in alanlar)
        for a in ("i", "seed", "ham_content", "log", "obs_kesildi", "finish_reason", "prompt_tokens", "completion_tokens", "adim_turu",
                  "action", "action_input", "observation", "arac_hata_turu"):
            assert a in R[0]["cagrilar"][0], a
        assert [r["id"] for r in R] == [k["id"] for k in soru_listesi("smoke20")]
        assert all(r["pred"] == 42.0 and r["cikarma_kurali"] == "parse_finish:boxed" for r in R)
        pr = json.loads((Path(td) / "progress.json").read_text(encoding="utf-8"))
        assert pr["adim"] == 20 and "val_accuracy" in pr
        cfg = json.loads((Path(td) / "react_config.json").read_text(encoding="utf-8"))
        assert cfg["kaynak"]["langchain_commit"] == RI.LC_COMMIT and cfg["seed_S"] == 0


@test
def uctan_uca_test_kipi_sarmal():
    import k5_test_sarmal as KS
    eski = (RK.TEST_SPLITLERI, RK.TEST_KILIT_DOSYASI)
    with tempfile.TemporaryDirectory() as td:
        kilit = Path(td) / "kilit"
        kilit.write_text("{}", encoding="utf-8")
        RK.TEST_SPLITLERI, RK.TEST_KILIT_DOSYASI = {"smoke20"}, kilit      # test kipi yolu smoke20 üzerinde (test verisi açılmaz)
        try:
            rd = Path(td) / "run"
            rc, out, _ = _main(["--split", "smoke20", "--seed", "1", "--limit", "5", "--test-kilidi-ac", "--out", str(rd)],
                               SahteIstemci(_sahte_yanit))
            assert rc == 0 and "acc=" not in out
            pr = json.loads((rd / "progress.json").read_text(encoding="utf-8"))
            assert not any("acc" in k or "dogru" in k for k in pr)
            KS.son_isle(rd, True)
            m = json.loads((rd / "metrics.json").read_text(encoding="utf-8"))
            assert all(KS.mekanik_mi(k) for k in m) and m["k5_metrics_test_anahtar"] == 0 and m["k5_metrics_val_anahtar"] == 0
            for k in ("n", "n_hata", "n_model_uyumsuz", "none_orani", "kirpildi_orani", "cagri_per_problem", "token_per_problem",
                      "toplam_arac_hata_orani", "toplam_adim_siniri_orani", "toplam_ayristirma_hatasi_orani", "toplam_finish_yok_orani",
                      "toplam_gecersiz_arac_orani", "n_kayit_denetim_hata", "maks_cagri_per_problem", "prompt_sha1", "egitim_sure_sn"):
                assert k in m, k
            kl = json.loads((rd / "test_kilitli.json").read_text(encoding="utf-8"))
            assert "test_accuracy" in kl and "n_dogru" in kl
        finally:
            RK.TEST_SPLITLERI, RK.TEST_KILIT_DOSYASI = eski


def main() -> int:
    hata = 0
    for f in TESTLER:
        try:
            f()
            print(f"  ✓ {f.__name__}")
        except Exception:  # noqa: BLE001
            hata += 1
            print(f"  ✗ {f.__name__}\n{traceback.format_exc()}")
    print(f"[test_react] {len(TESTLER) - hata}/{len(TESTLER)} geçti")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
