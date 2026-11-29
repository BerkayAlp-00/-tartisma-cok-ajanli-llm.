#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_ortak.py — Tur 2 ortak çekirdeği + H01 REGRESYON testleri (sahte LLM ve gerçek H01 kayıtları; API'ye istek ATMAZ).
H01 davranışının bit-bit korunduğunun kanıtı:
  (1) promptlar.py yalnız EKLEME: Tur 2 öncesi dosyanın `if __name__` öncesi metni yeni dosyanın ÖNEKİ (sha256) ve
      mevcut 7 şablonun sha1'i değişmedi;
  (2) H01 dosyaları (du_cekirdek.py, varyant_kos.py) H01 koşumlarının kaydettiği sha256 ile aynı; test_du.py 14/14;
  (3) ek = "" iken tur1_kos, H01'in DC.problem_kos(R=1) akışıyla aynı tur-1 kayıtlarını üretir (sahte LLM);
  (4) GERÇEK H01 kayıtlarında (smoke20 + val300 × 3 seed; 2 760 tur-1 çağrısı) Du mesajı ve tam girdi sha1'i
      ortak kurucudan (ek = "") birebir yeniden üretilir.
Kullanım (WS kökünden): env/.venv/bin/python -I varyantlar/tur2-ortak/test_ortak.py   → rc=0 ⇔ hepsi geçti
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import traceback
from pathlib import Path

BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(BURASI))
import tur2_ortak as T  # noqa: E402
import sahte as SH  # noqa: E402

DC, P, WS = T.DC, T.P, T.WS
ESKI_ONEK_UZUNLUK = 11784
ESKI_ONEK_SHA256 = "69f7b80a0d98d79d42cd936bd0324d47b7b0850a29ef52cbbcf8385b494bb3ae"


def test_promptlar_yalniz_ekleme():
    yeni = (WS / "scripts/promptlar.py").read_text(encoding="utf-8")
    assert hashlib.sha256(yeni[:ESKI_ONEK_UZUNLUK].encode("utf-8")).hexdigest() == ESKI_ONEK_SHA256
    assert yeni.endswith('\n\nif __name__ == "__main__":\n    import json\n    for ad in _SABLONLAR:\n'
                         '        k = prompt_kimligi(ad)\n        print(json.dumps({x: k[x] for x in ("ad", "surum", "sha1")}, '
                         'ensure_ascii=False))\n        print(k["sablon"])\n')
    T.sabit_sha1_denetle()
    assert set(T.SABIT_SHA1) | {"inatcilik_du", "critic_blok_du"} == set(P.tum_kimlikler())


def test_h01_dosyalari_degismedi():
    cfg = json.loads((WS / "runs/20261020-173927_h01_s0/debate_config.json").read_text(encoding="utf-8"))
    for p in ("varyantlar/h01-du-debate/du_cekirdek.py", "varyantlar/h01-du-debate/varyant_kos.py",
              "scripts/llm_istemci.py", "scripts/degerlendir.py"):
        assert T.sha256(WS / p) == cfg["betik_sha256"][p], p


def test_h01_test_du_gecer():
    r = subprocess.run([str(WS / "env/.venv/bin/python"), "-I", str(WS / "varyantlar/h01-du-debate/test_du.py")],
                       capture_output=True, text=True, cwd=str(WS))
    assert r.returncode == 0 and "başarısız: 0" in r.stdout, r.stdout[-800:]


def test_seed_rol():
    assert T.seed_rol(0, 1, 2, 0) == 100120 and T.seed_rol(2, 1, 2, 0) == 102120        # H05 Judge (t1)
    assert T.seed_rol(1, 0, 2, 0) == 101020                                               # H05-t0 Judge
    assert T.seed_rol(0, 1, 1, 0) == 100110 and T.seed_rol(1, 1, 1, 0) == 101110          # H04 Critic
    for S in range(3):
        for t in range(3):
            for j in range(3):
                assert T.seed_rol(S, t, 0, j) == DC.seed_hesapla(S, t, j)
    solver = {DC.seed_hesapla(S, t, j) for S in range(3) for t in range(3) for j in range(3)}
    rol = {T.seed_rol(S, t, r, 0) for S in range(3) for t in (0, 1) for r in (1, 2)}
    diger = {0, 1, 2} | {b + i for b in (9000, 10000, 11000) for i in range(10)}
    assert not (solver & rol) and not (rol & diger)
    for bad in ((900, 0, 0, 0), (0, 0, 10, 0), (0, 10, 0, 0)):
        try:
            T.seed_rol(*bad)
            raise AssertionError(bad)
        except ValueError:
            pass


def test_ekli_mesaj_cikarilinca_du_ile_ayni():
    zor = ["plain", "", "with {braces} and {} and {0}", "```fence``` \\boxed{12}", "#### 5\n\nlong\n" * 20,
           "{question} placeholder", "unicode − ş"]
    for a in zor:
        for b in zor:
            for soru in (SH.SORU, "Q {} {x}?"):
                taban = P.du_tartisma_mesaji(soru, [a, b])
                assert P.du_tartisma_mesaji_ekli(soru, [a, b], "") == taban
                for ek in (P.INATCILIK_DU, P.critic_blok_du(1, 2, 3, "rev {k} [N] ```x```")):
                    m = P.du_tartisma_mesaji_ekli(soru, [a, b], ek)["content"]
                    assert m.replace(ek, "", 1) == taban["content"]
                    assert m.endswith(ek + P.DU_SONEK.replace("{}", soru, 1))
                    assert m.startswith(P.DU_ONEK + P.DU_AJAN_BLOGU.replace("{}", a, 1) + P.DU_AJAN_BLOGU.replace("{}", b, 1) + ek)


def test_ek_bos_iken_h01_tur1_akisiyla_ozdes():
    """Sahte LLM: H01'in kendi akışı (DC.problem_kos, R=1) ile tur1_kos(ek="") aynı tur-1 kayıtlarını üretmeli."""
    for t0, t1 in (([7, 8, None], [7, 7, 8]), ([1, 2, 3], [4, 5, 6]), ([7, 7, 7], [7, 7, 7])):
        tablo = {**{(0, j): v for j, v in enumerate(t0)}, **{(1, j): v for j, v in enumerate(t1)}}
        for S in (0, 2):
            llm_h = SH.SahteLLM(SH.tablo_yanit(tablo))
            h = DC.problem_kos(SH.SORU, 7, S, 1, llm_h, DC.sizinti_denetleyici(SH.ALTIN))
            llm_v = SH.SahteLLM(SH.tablo_yanit(tablo))
            v = T.tur1_kos(SH.SORU, 7, S, h["turlar"][0], llm_v, DC.sizinti_denetleyici(SH.ALTIN))
            assert all(x[0] == 1 for x in llm_v.kayit) and len(llm_v.kayit) == 3      # yalnız tur-1 çağrısı
            hk = {(x[0], x[2]): x[4] for x in llm_h.kayit if x[0] == 1}
            vk = {(x[0], x[2]): x[4] for x in llm_v.kayit}
            assert hk == vk                                                               # girdi mesajları birebir
            sil = lambda a: {k: x for k, x in a.items() if k not in ("sure_sn", "cevap_korundu")}  # noqa: E731
            assert [sil(a) for a in h["turlar"][1]["ajanlar"]] == [sil(a) for a in v["turlar"][1]["ajanlar"]]
            assert {k: x for k, x in h["turlar"][1].items() if k != "ajanlar"} == \
                   {k: x for k, x in v["turlar"][1].items() if k != "ajanlar"}
            assert T.jdump(v["turlar"][0]) == T.jdump(h["turlar"][0])
            assert v["karar"] == h["karar"] and v["dogru"] == h["dogru"]


def test_gercek_h01_kayitlari_yeniden_kurulur():
    """GERÇEK H01 kayıtları: ortak kurucu (ek = "") H01 tur-1 Du mesajını ve girdi sha1'ini bit-bit yeniden üretir."""
    sorular = {}
    for sp in ("smoke20", "val300"):
        for s in T.SPLITLER[sp].read_text(encoding="utf-8").splitlines():
            if s.strip():
                k = json.loads(s)
                sorular[k["id"]] = k["question"]
    n = 0
    for (sp, S), rel in T.H01_KAYIT.items():
        h01 = T.h01_kaydi(rel, sp, S)
        for pid, r in h01.items():
            soru = sorular[pid]
            ajan0 = r["turlar"][0]["ajanlar"]
            for j, a in enumerate(r["turlar"][1]["ajanlar"]):
                dig = [ajan0[k]["content"] for k in range(3) if k != j]
                m = P.du_tartisma_mesaji_ekli(soru, dig, "")
                assert m["content"] == a["du_mesaji"], (rel, pid, j)
                assert DC.mesaj_sha1(T.tur1_gecmis(soru, ajan0, j, m)) == a["prompt_sha1"], (rel, pid, j)
                assert a["seed"] == DC.seed_hesapla(S, 1, j)
                n += 1
            # H01'in kendi denetimi de temiz (ebeveyn kaydı sağlam)
            assert DC.kayit_denetle(soru, r) == [], (rel, pid)
    assert n == 3 * (20 + 3 * 300), n


def test_tur1_denetle_temiz_ve_bozuk():
    h01, _ = SH.h01_kaydi_yap([7, 8, 8], [7, 7, 8])
    llm = SH.SahteLLM(SH.tablo_yanit({(1, j): v for j, v in enumerate([7, 7, 7])}))
    v = T.tur1_kos(SH.SORU, 7, 0, h01["turlar"][0], llm, DC.sizinti_denetleyici(SH.ALTIN), ekler=["\n\n EK."] * 3)
    v = json.loads(json.dumps({**v, "seed_S": 0}))
    assert T.tur1_denetle(SH.SORU, v, h01, ["\n\n EK."] * 3) == []
    b = json.loads(json.dumps(v)); b["turlar"][0]["ajanlar"][1]["content"] += " "
    assert any("tur-0" in x for x in T.tur1_denetle(SH.SORU, b, h01, ["\n\n EK."] * 3))
    b = json.loads(json.dumps(v)); b["turlar"][1]["ajanlar"][2]["du_mesaji"] = "\n\n EK." + b["turlar"][1]["ajanlar"][2]["du_mesaji"].replace("\n\n EK.", "")
    assert any("DU_SONEK" in x or "farklı" in x for x in T.tur1_denetle(SH.SORU, b, h01, ["\n\n EK."] * 3))
    b = json.loads(json.dumps(v)); b["turlar"][1]["ajanlar"][0]["seed"] = 5
    assert any("seed" in x for x in T.tur1_denetle(SH.SORU, b, h01, ["\n\n EK."] * 3))


def test_kiyas_metrikleri():
    h01 = {"a": {"dogru_t1": True, "karar_cogunluk_t1": 7.0}, "b": {"dogru_t1": False, "karar_cogunluk_t1": 3.0},
           "c": {"dogru_t1": True, "karar_cogunluk_t1": 7.0}}
    sat = [{"id": "a", "dogru": True, "karar": 7.0, "cot_eslesik_dogru": True},
           {"id": "b", "dogru": True, "karar": 7.0, "cot_eslesik_dogru": False},
           {"id": "c", "dogru": False, "karar": None, "cot_eslesik_dogru": None}]
    m = T.kiyas_metrikleri(sat, h01, "hx")
    assert m["delta_vs_h01"] == 0.0 and m["hx_delta_vs_h01"] == 0.0
    assert m["mcnemar_b_wc_vs_h01"] == 1 and m["mcnemar_c_cw_vs_h01"] == 1 and m["n_fark_karar_vs_h01"] == 2
    assert m["n_cot_eslesik"] == 2 and m["mcnemar_b_wc_vs_cot"] == 1 and m["mcnemar_c_cw_vs_cot"] == 0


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
