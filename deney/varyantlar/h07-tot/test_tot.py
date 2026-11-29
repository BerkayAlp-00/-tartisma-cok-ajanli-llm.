#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_tot.py — H07 birim testleri (sahte LLM istemcisi; API'ye istek ATMAZ). Kart "Uygulama notu": şablonun pinli README'den
çıkarılan blokla eşitliği; biçim talimatının CoT ile bayt eşitliği; sızıntı (yalnız `question`); seed formülü ve
çakışmazlık; uzman-uyum regex'i; test kilidi. Ek: rakip_kos.py ve mevcut şablonlar değişmedi (CoT regresyonu); uçtan uca
sahte koşum (val ve test kipi; test kipinde doğruluk metrics.json'a girmez).
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/h07-tot/test_tot.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "scripts"))
import promptlar as P  # noqa: E402
import llm_istemci as LI  # noqa: E402
import rakip_kos as R  # noqa: E402
import k5_test_sarmal as SAR  # noqa: E402

_sp = importlib.util.spec_from_file_location("tot_kos", BURASI / "tot_kos.py")
TK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(TK)  # noqa: E702
PY = WS / "env/.venv/bin/python"


def satirlar(split):
    return [json.loads(s) for s in open(TK.SPLITLER[split], encoding="utf-8") if s.strip()]


class SahteIstemci:
    """rakip_kos'un kullandığı LLMIstemci yüzeyi. Yanıt: id'ye göre uzmanlı/uzmansız, doğru/yanlış \\boxed."""
    son = None

    def __init__(self, num_predict=None, paralel=None, ornekleme=None):
        self.ornekleme = dict(LI.ORNEKLEME if ornekleme is None else ornekleme)
        self.kayit, self.say = [], {"n_cagri": 0, "n_basarili": 0, "n_yeniden_deneme": 0, "n_hata": 0, "n_429": 0,
                                    "toplam_girdi_token": 0, "toplam_cikti_token": 0, "n_model_uyumsuz": 0}
        SahteIstemci.son = self

    def on_kontrol(self):
        return {"api": "sahte", "model_digest": LI.MODEL}

    def ps(self):
        return []

    def toplu(self, isler, paralel=None):
        for n, (k, m, sd) in enumerate(isler):
            self.kayit.append((k, m, sd))
            if n % 3 == 0:
                c = "Expert 1: step.\nExpert 2: step.\nExpert 3: I was wrong, I leave.\nFinal: \\boxed{18}"
            elif n % 3 == 1:
                c = "Expert One thinks... then the answer is \\boxed{3}"
            else:
                c = "No experts here. The answer is 7."
            s = LI.CagriSonucu(content=c, prompt_eval_count=100, eval_count=200 + n, done_reason="stop", seed=sd,
                               ekstra={"yanit_model": LI.MODEL, "yanit_id": f"x{n}"}, toplam_baglam=300 + n)
            self.say["n_cagri"] += 1; self.say["n_basarili"] += 1  # noqa: E702
            self.say["toplam_girdi_token"] += 100; self.say["toplam_cikti_token"] += 200 + n  # noqa: E702
            yield k, s

    def sayaclar(self):
        return dict(self.say)

    def kapat(self):
        pass


def _sahte_kos(split, S, rd, ek=(), split_yolu=None, kilit=None):
    eski = (R.LI.LLMIstemci, R.cot_mesajlari, R.prompt_kimligi, dict(R.SPLITLER), R.TEST_KILIT_DOSYASI, dict(TK.SPLITLER))
    R.LI.LLMIstemci = SahteIstemci
    if split_yolu:
        R.SPLITLER[split] = split_yolu; TK.SPLITLER[split] = split_yolu  # noqa: E702
    if kilit:
        R.TEST_KILIT_DOSYASI = kilit
    try:
        return TK.main(["--split", split, "--seed", str(S), *ek, "--out", str(rd)])
    finally:
        R.LI.LLMIstemci, R.cot_mesajlari, R.prompt_kimligi = eski[0], eski[1], eski[2]
        R.SPLITLER.clear(); R.SPLITLER.update(eski[3]); R.TEST_KILIT_DOSYASI = eski[4]  # noqa: E702
        TK.SPLITLER.clear(); TK.SPLITLER.update(eski[5])  # noqa: E702


# ───────────── testler ─────────────
def test_sablon_readmeden_harfiyen():
    k = TK.kaynak_denetle()
    assert k["readme_sha1"] == P.HULBERT_README_SHA1 == hashlib.sha1(TK.README.read_bytes()).hexdigest()
    assert TK.readme_blogu(TK.README.read_text(encoding="utf-8")) == P.HULBERT_TOT
    assert P.HULBERT_TOT.count("\n") == 5 and P.HULBERT_TOT.endswith("The question is...")
    assert "realises they're wrong" in P.HULBERT_TOT and all(ord(ch) < 128 for ch in P.HULBERT_TOT)
    s = P.prompt_kimligi_ek("tot_hulbert")["sablon"]
    assert s == P.HULBERT_TOT + "\n\n{soru}\n\n" + P.BICIM_TALIMATI
    assert P.KOJIMA_TETIK not in s and P.prompt_kimligi_ek("tot_hulbert")["surum"] == "tot-hulbert-c508ff7"
    # bozuk README → RED
    bozuk = TK.README.read_text(encoding="utf-8").replace("they leave.", "they leave!")
    assert TK.readme_blogu(bozuk) != P.HULBERT_TOT


def test_mevcut_sablonlar_ve_rakip_kos_degismedi():
    sabit = {"cot": "73476251ec553eddd1f3168b26e8ae1c9b796520", "du_tartisma": "7966fb3d722e0f04bf42346b4234ad9c896bf7c2",
             "judge": "3a975126705911f8082d3383e8ef1c0c0f14e01c", "critic_okuma_v2": "96cf60c1d641a35759e4a7b1a4e378ee9ecd1546"}
    for ad, h in sabit.items():
        assert P.prompt_kimligi(ad)["sha1"] == h, ad
    assert "tot_hulbert" not in P.tum_kimlikler()                     # _SABLONLAR anahtar kümesi değişmedi
    for run in ("runs/20261020-155536_baseline_s0", "runs/20261021-034140_cot-test_s0_birlesik"):
        p = WS / run / ("rakip_config.json" if (WS / run / "rakip_config.json").exists() else "kaynak_config.json")
        cfg = json.loads(p.read_text(encoding="utf-8"))
        assert cfg["betik_sha256"] == hashlib.sha256((WS / "scripts/rakip_kos.py").read_bytes()).hexdigest(), run
    # modül import edilince rakip_kos'un ad bağları DEĞİŞMEZ (yalnız TK.main içinde, geçici)
    assert R.cot_mesajlari is P.cot_mesajlari and R.prompt_kimligi is P.prompt_kimligi


def test_bicim_talimati_cot_ile_bayt_esit_ve_tek_degisken():
    zor = ["Q {} {x} {soru} \\boxed{1}?", "  boşluklu soru  \n", "unicode − ş ğ", "#### olmayan"]
    for soru in [r["question"] for sp in ("smoke20", "val300") for r in satirlar(sp)] + zor:
        assert TK.tek_degisken_esit(soru), soru[:60]
        t = P.tot_mesajlari(soru)[0]["content"]
        c = P.cot_mesajlari(soru)[0]["content"]
        assert t.endswith("\n\n" + P.BICIM_TALIMATI) and c.endswith(" " + P.BICIM_TALIMATI)
        assert t.split("\n\n", 1)[0] == P.HULBERT_TOT.split("\n\n")[0]
    assert len(P.tot_mesajlari("x")) == 1 and P.SISTEM_PROMPT is None


def test_sizinti_yalniz_question():
    assert list(inspect.signature(P.tot_mesajlari).parameters) == ["soru"]
    for r in satirlar("val300"):
        m = "\n".join(x["content"] for x in P.tot_mesajlari(r["question"]))
        assert "####" not in m and r["answer"].strip() not in m


def test_seed_formulu_ve_cakismazlik():
    assert [TK.seed_tot(S) for S in (0, 1, 2)] == [200000, 201000, 202000]
    for bad in (-1, 800):
        try:
            TK.seed_tot(bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    tot = {TK.seed_tot(S) for S in range(3)}
    kullanilan = set()
    for d in (WS / "runs").iterdir():
        for ad in ("rakip_config.json", "debate_config.json"):
            p = d / ad
            if p.exists():
                c = json.loads(p.read_text(encoding="utf-8"))
                if "tot" in c:
                    assert int(c["arglar"]["seed"]) == TK.seed_tot(int(c["tot"]["seed_S"]))   # ToT koşumunun kendisi
                    continue
                S = int(c["arglar"]["seed"])
                if ad == "rakip_config.json":
                    N = int(c["arglar"].get("n_ornek", 1))
                    kullanilan |= {S} if N == 1 else {S * 1000 + i for i in range(N)}
                else:
                    kullanilan |= {100000 + 1000 * S + 100 * t + 10 * r + j for t in range(3) for r in range(3) for j in range(3)}
    assert kullanilan and not (tot & kullanilan), sorted(tot & kullanilan)


def test_uzman_uyum_regex():
    assert TK.uzman_etiketleri("Expert 1: a\nExpert 2: b") == {"1", "2"}
    assert len(TK.uzman_etiketleri("**Expert A**: x. expert b: y")) == 2
    assert len(TK.uzman_etiketleri("Expert One ... Expert Two")) == 2
    assert len(TK.uzman_etiketleri("Expert 1 says, then Expert 1 again")) == 1
    assert TK.uzman_etiketleri("Let's think step by step.") == set()
    assert TK.AYRILMA_RE.search("Expert 3 leaves the group") and not TK.AYRILMA_RE.search("cleaved")


def test_test_kilidi_reddeder():
    td = Path(tempfile.mkdtemp(prefix="_test_tmp_", dir=BURASI))
    try:
        for ek in ([], ["--test-kilidi-ac"]):
            if ek and R.TEST_KILIT_DOSYASI.exists():
                continue                    # kilit gerçekten açıksa (şef açtıysa) yalnız bayraksız red sınanır
            r = subprocess.run([str(PY), "-I", str(BURASI / "tot_kos.py"), "--split", "test1319", "--seed", "0", *ek,
                                "--out", str(td / "x")], capture_output=True, text=True, cwd=str(WS))
            assert r.returncode == 2 and "KİLİTLİ" in r.stderr, r.stderr[-400:]
            assert not (td / "x" / "rakip_config.json").exists() and not (td / "x" / "predictions.jsonl").exists()
        r = subprocess.run([str(PY), "-I", str(BURASI / "tot_kos.py"), "--split", "val300", "--seed", "0", "--n-ornek", "5",
                            "--out", str(td / "y")], capture_output=True, text=True, cwd=str(WS))
        assert r.returncode == 2
    finally:
        shutil.rmtree(td, ignore_errors=True)


def test_uctan_uca_sahte_val():
    td = Path(tempfile.mkdtemp(prefix="_test_tmp_", dir=BURASI))
    try:
        rc = _sahte_kos("smoke20", 0, td / "r", ek=["--limit", "6"])
        assert rc == 0, rc
        ist = SahteIstemci.son
        assert len(ist.kayit) == 6 and all(sd == 200000 for _, _, sd in ist.kayit)
        assert all(m == P.tot_mesajlari(k["question"]) for (k, (_, m, _)) in zip(satirlar("smoke20"), ist.kayit))
        pr = [json.loads(s) for s in open(td / "r/predictions.jsonl", encoding="utf-8")]
        for x in ("id", "gold", "n_steps", "split", "seed_S", "seed", "content", "pred", "dogru", "cikarma_kurali",
                  "prompt_tokens", "completion_tokens", "finish_reason", "kirpildi", "uzman_uyum", "ayrilma_ifadesi",
                  "cot_eslesik_dogru", "prompt_sha1"):
            assert all(x in r for r in pr), x
        assert [r["uzman_uyum"] for r in pr] == [True, False, False] * 2
        assert all(r["kayit_denetim"] == [] for r in pr) and all(r["cot_eslesik_dogru"] is not None for r in pr)
        m = json.loads((td / "r/metrics.json").read_text(encoding="utf-8"))
        for x in ("val_accuracy", "none_orani", "kirpildi_orani", "boxed_orani", "uzman_uyum_orani", "cagri_per_problem",
                  "token_per_problem", "val_delta_vs_cot_eslesik", "mcnemar_b_wc_vs_cot", "mcnemar_c_cw_vs_cot",
                  "prompt_sha1", "hulbert_readme_sha1", "n_kayit_denetim_hata", "egitim_sure_sn", "param_sayisi", "cihaz"):
            assert x in m, x
        assert m["prompt_sha1"] == P.prompt_kimligi_ek("tot_hulbert")["sha1"] != P.prompt_kimligi("cot")["sha1"]
        assert m["cagri_per_problem"] == 1.0 and m["seed_S"] == 0 and m["uzman_uyum_orani"] == round(2 / 6, 4)
        assert not any(k.startswith("test_") for k in m)
        cfg = json.loads((td / "r/rakip_config.json").read_text(encoding="utf-8"))
        assert cfg["betik"] == "rakip_kos.py" and cfg["tot"]["api_seed"] == 200000 and cfg["prompt"]["surum"] == "tot-hulbert-c508ff7"
        assert R.cot_mesajlari is P.cot_mesajlari                       # geri alındı
    finally:
        shutil.rmtree(td, ignore_errors=True)


def test_uctan_uca_sahte_test_kipi_dogruluk_kilitli():
    """Test kipi (sahte split = smoke20 kopyası, sahte kilit): metrics.json + sarmal → doğruluk alanı YOK."""
    td = Path(tempfile.mkdtemp(prefix="_test_tmp_", dir=BURASI))
    try:
        sp = td / "sahte_test.jsonl"
        shutil.copy(TK.SPLITLER["smoke20"], sp)
        kilit = td / "KILIT"; kilit.write_text("x")  # noqa: E702
        rc = _sahte_kos("test1319", 2, td / "r", ek=["--limit", "4", "--test-kilidi-ac"], split_yolu=sp, kilit=kilit)
        assert rc == 0, rc
        assert all(sd == 202000 for _, _, sd in SahteIstemci.son.kayit)
        m = SAR.son_isle(td / "r", True)
        assert m["k5_metrics_test_anahtar"] == 0 and m["k5_metrics_val_anahtar"] == 0 and m["k5_test_kilitli_var"] == 1
        assert not any(("acc" in k) or ("dogru" in k) or ("delta" in k) or ("mcnemar" in k) for k in m)
        assert m["cagri_per_problem"] == 1.0 and m["n_kayit_denetim_hata"] == 0
        k = json.loads((td / "r/test_kilitli.json").read_text(encoding="utf-8"))
        assert "test_accuracy" in k and "test_accuracy_uzman_uyumlu_kesifsel" in k
        pr = json.loads((td / "r/progress.json").read_text(encoding="utf-8"))
        assert not any(("acc" in x) or ("dogru" in x) for x in pr)
    finally:
        shutil.rmtree(td, ignore_errors=True)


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
