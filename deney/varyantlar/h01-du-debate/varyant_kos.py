#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
varyant_kos.py — H01 (ministral-8b kolu): Du ve ark. çok-ajanlı tartışması; 3 Solver (tur-0 = cot-v1), Du
`construct_message` ile tartışma turları, tam sohbet geçmişi, tur-t çoğunluk oyu. Critic/Judge/durdurma YOK.
Kart: hipotezler/H01.md (bağlayıcı). Ebeveyn: CoT baseline (scripts/rakip_kos.py; DOKUNULMADI).
Aynı istemci (scripts/llm_istemci.py: ministral-8b-2512, T 0.7 / top_p 0.95 / max_tokens 4096, sistem prompt'u yok,
PARALEL 12, süreç içi 170 istek/dk sınırlayıcı), aynı çıkarıcı (scripts/degerlendir.py), aynı şablon dosyası
(scripts/promptlar.py; cot-v1 sha1 73476251…6520 ve Du gen_gsm.py sha1 c0a86480… assert edilir).

Kullanım (kosum.py / kuyruk.py ile; cwd = WS):
  env/.venv/bin/python -I varyantlar/h01-du-debate/varyant_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h01-du-debate/varyant_kos.py --split val300 --seed 0 --offset 0 --limit 40 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h01-du-debate/varyant_kos.py --split val300 --seed 1 --out {RUN_DIR}

Argümanlar:
  --split smoke20|val300|test1319   test1319 YALNIZ --test-kilidi-ac VE sonuclar/K5_TEST_KILIDI_ACIK varken (K5);
                                    aksi hâlde rc=2 ile dosya AÇILMADAN reddedilir.
  --seed S          debate seed'i; çağrı seed'i seed(S,t,j) = 100000 + 1000·S + 100·t + j (H01 §2).
  --R 2             tartışma turu sayısı (varsayılan 2: t = 0,1,2 kaydedilir; ANA KARAR t = 1).
  --offset K --limit N   split sırasında [K, K+N).   --ids a,b   yalnız bu id'ler (teşhis).
  --paralel P       API'ye en çok P eşzamanlı istek (varsayılan llm_istemci.PARALEL = 12).
  --paralel-problem Q   aynı anda işlenen problem sayısı (varsayılan = P). Problem içi turlar sıralı, tur içi 3 ajan paralel.
  --out RUN_DIR (veya RUN_DIR/metrics.json)
Yazılanlar ({RUN_DIR}): predictions.jsonl (problem başına tüm tur/ajan çağrıları), metrics.json (düz; val kipinde
  TEST ANAHTARI YOK; test kipinde doğruluk anahtarları test_ önekli), progress.json (her çağrı sonrası), debate_config.json.
Çıkış: 0 tamam · 2 test kilidi/argüman · 3 API/model ön kontrolü · 4 kalıcı çağrı hatası (n_hata>0) · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from datetime import datetime
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "scripts"))
sys.path.insert(0, str(BURASI))
import llm_istemci as LI  # noqa: E402
from degerlendir import DEGERLENDIRICI_SURUM  # noqa: E402
from promptlar import DU_GEN_GSM_SHA1, prompt_kimligi  # noqa: E402

import du_cekirdek as DC  # noqa: E402

VARYANT = "h01-du-debate"
COT_SHA1 = "73476251ec553eddd1f3168b26e8ae1c9b796520"
GEN_GSM = WS / "rakip/llm_multiagent_debate/gsm/gen_gsm.py"
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
TEST_SPLITLERI = {"test1319"}
TEST_KILIT_DOSYASI = WS / "sonuclar" / "K5_TEST_KILIDI_ACIK"   # yalnız şef K5'te oluşturur
# Ebeveyn (CoT baseline) koşumları — H01 kartı "Ebeveyn varyant": seed S ↔ baseline seed S
COT_RUNS = {0: "runs/20261020-155536_baseline_s0", 1: "runs/20261020-155711_baseline_s1",
            2: "runs/20261020-155855_baseline_s2"}
CIHAZ = f"Mistral API {LI.MODEL}; istemci CPU (GPU yok)"


def atomik_yaz(yol: Path, veri, kilit: threading.Lock | None = None):
    def _y():
        tmp = yol.with_suffix(yol.suffix + f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, yol)
    if kilit:
        with kilit:
            _y()
    else:
        _y()


def sha256(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def cot_eslesik(seed: int) -> tuple[dict, str | None]:
    """Baseline seed S'nin problem düzeyi doğruluğu (id → bool). Yoksa boş."""
    rel = COT_RUNS.get(seed)
    if rel is None or not (WS / rel / "predictions.jsonl").exists():
        return {}, None
    d = {}
    for s in open(WS / rel / "predictions.jsonl", encoding="utf-8"):
        if s.strip():
            r = json.loads(s)
            d[r["id"]] = bool(r["dogru"])
    return d, Path(rel).name


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=sorted(SPLITLER))
    ap.add_argument("--seed", type=int, required=True, help="debate seed'i S")
    ap.add_argument("--R", type=int, default=2)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--ids", default=None)
    ap.add_argument("--paralel", type=int, default=LI.PARALEL)
    ap.add_argument("--paralel-problem", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-kilidi-ac", action="store_true")
    a = ap.parse_args()

    t0 = time.time()
    # ── test kilidi (K5'e kadar test'e dokunulmaz; dosya AÇILMADAN ve çıktı dizini kurulmadan red) ──
    test_mi = a.split in TEST_SPLITLERI
    if test_mi and not (a.test_kilidi_ac and TEST_KILIT_DOSYASI.exists()):
        print(f"[h01] RED: '{a.split}' KİLİTLİ (K5'e kadar). Gerekli: --test-kilidi-ac VE {TEST_KILIT_DOSYASI} "
              f"(yalnız şef K5'te oluşturur).", file=sys.stderr)
        return 2
    rd = Path(a.out)
    if rd.suffix == ".json":
        rd = rd.parent
    rd.mkdir(parents=True, exist_ok=True)
    pp = a.paralel_problem or a.paralel
    if not (1 <= a.R <= 3) or a.paralel < 1 or pp < 1 or not (0 <= a.seed <= 899) or a.offset < 0:
        print("[h01] argüman hatası: R ∈ 1..3, paralel ≥ 1, 0 ≤ seed ≤ 899, offset ≥ 0", file=sys.stderr)
        return 2
    # ── şablon değişmezliği ve Du dosyası pini ──
    assert prompt_kimligi("cot")["sha1"] == COT_SHA1, "cot-v1 şablonu DEĞİŞMİŞ — CoT baseline ile kıyas geçersiz"
    gen_sha1 = hashlib.sha1(GEN_GSM.read_bytes()).hexdigest() if GEN_GSM.exists() else None
    assert gen_sha1 in (None, DU_GEN_GSM_SHA1), f"pinli gen_gsm.py değişmiş: {gen_sha1}"

    # ── veri: modele giden TEK alan question; gold/answer yalnız puanlama ve sızıntı denetiminde ──
    yol = SPLITLER[a.split]
    kayitlar = [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]
    if a.ids:
        by = {k["id"]: k for k in kayitlar}
        kayitlar = [by[i.strip()] for i in a.ids.split(",") if i.strip() in by]
    kayitlar = kayitlar[a.offset:]
    if a.limit:
        kayitlar = kayitlar[:a.limit]
    if not kayitlar:
        print("[h01] seçilen problem yok", file=sys.stderr)
        return 2
    sira = {k["id"]: n for n, k in enumerate(kayitlar)}
    cot_d, cot_run = ({}, None) if test_mi else cot_eslesik(a.seed)

    # ── ön kontrol: API, pinli model ──
    try:
        ist = LI.LLMIstemci(paralel=a.paralel)
        sunucu = ist.on_kontrol()
    except LI.OnKontrolHatasi as e:
        print(f"[h01] ÖN KONTROL BAŞARISIZ: {e}", file=sys.stderr)
        atomik_yaz(rd / "on_kontrol_hata.json", {"hata": str(e), "zaman": datetime.now().isoformat()})
        return 3
    print(f"[h01] ön kontrol tamam: {json.dumps(sunucu, ensure_ascii=False)}", flush=True)

    betikler = {p: sha256(WS / p) for p in ("scripts/llm_istemci.py", "scripts/degerlendir.py", "scripts/promptlar.py",
                                           "varyantlar/h01-du-debate/du_cekirdek.py",
                                           "varyantlar/h01-du-debate/varyant_kos.py")}
    pk_cot, pk_du = prompt_kimligi("cot"), prompt_kimligi("du_tartisma")
    cfg = {"betik": "varyantlar/h01-du-debate/varyant_kos.py", "kart": "hipotezler/H01.md", "varyant": VARYANT,
           "arglar": vars(a), "paralel_problem": pp,
           "split_dosyasi": str(yol.relative_to(WS)), "split_sha256": sha256(yol), "n_problem": len(kayitlar),
           "ilk_id": kayitlar[0]["id"], "son_id": kayitlar[-1]["id"], "n_cagri_plan": len(kayitlar) * 3 * (a.R + 1),
           "istemci": {**LI.istemci_yapilandirmasi(), "ornekleme": dict(ist.ornekleme)},
           "promptlar": {"cot": {k: v for k, v in pk_cot.items() if k != "sablon"},
                         "du_tartisma": {k: v for k, v in pk_du.items() if k != "sablon"}},
           "du_gen_gsm": {"yol": str(GEN_GSM.relative_to(WS)), "sha1": gen_sha1, "commit": "9846749350eb917ae5bfaaff4c645fc705b8d3af"},
           "degerlendirici": DEGERLENDIRICI_SURUM, "cekirdek": DC.CEKIRDEK_SURUM, "sunucu": sunucu,
           "betik_sha256": betikler, "cot_eslesik_run": cot_run,
           "seed_kurali": "seed(S,t,j) = 100000 + 1000S + 100t + j", "ana_karar": "karar_cogunluk^1",
           "ollama_ozgu_alanlar": {"vram_orani": None, "ps": ist.ps(), "thinking": "yok"},
           "baslangic": datetime.now().isoformat()}
    atomik_yaz(rd / "debate_config.json", cfg)

    # ── eşzamanlılık: Q problem aynı anda; API'ye en çok P eşzamanlı istek (çağrı havuzu); hız sınırı istemcide ──
    kilit, pkilit = threading.Lock(), threading.Lock()
    durum = {"n_cagri": 0, "tamam": 0, "dogru": 0, "n_hata": 0, "none": 0, "kirpildi": 0}
    toplam = len(kayitlar)
    toplam_cagri = toplam * 3 * (a.R + 1)
    pj = rd / "progress.json"

    def ilerleme_yaz():
        with kilit:
            k = durum["tamam"]
            v = {"adim": k, "toplam": toplam, "tamamlanan": k, "n_cagri": durum["n_cagri"],
                 "toplam_cagri": toplam_cagri, "n_hata": durum["n_hata"], "none": durum["none"],
                 "kirpildi": durum["kirpildi"], "gecen_sn": round(time.time() - t0, 1)}
            if k and not test_mi:   # test kipinde ilerlemeye doğruluk yazılmaz (K5 kilidi)
                v["val_accuracy"] = round(durum["dogru"] / k, 4)
        atomik_yaz(pj, v, pkilit)

    def cagir(mesajlar, seed):
        s = ist.sohbet(mesajlar, seed=seed)
        with kilit:
            durum["n_cagri"] += 1
            durum["n_hata"] += int(s.hata is not None)
            durum["kirpildi"] += int(s.done_reason == "length")
        ilerleme_yaz()
        return s

    cagri_havuzu = ThreadPoolExecutor(max_workers=a.paralel, thread_name_prefix="cagri")

    def eszamanli(thunks):
        fs = [cagri_havuzu.submit(f) for f in thunks]
        return [f.result() for f in fs]

    kismi = rd / "predictions.partial.jsonl"
    fp = open(kismi, "w", encoding="utf-8")
    satirlar = []

    def problem_isi(k: dict) -> dict:
        tp = time.time()
        sonuc = DC.problem_kos(k["question"], k["gold"], a.seed, a.R, cagir, DC.sizinti_denetleyici(k["answer"]),
                               eszamanli=eszamanli)
        sat = {"id": k["id"], "gold": k["gold"], "n_steps": k.get("n_steps"), "split": a.split, "seed_S": a.seed,
               "R": a.R, **sonuc, "cot_eslesik_dogru": cot_d.get(k["id"]), "sure_sn": round(time.time() - tp, 2)}
        with kilit:
            satirlar.append(sat)
            fp.write(json.dumps(sat, ensure_ascii=False) + "\n"); fp.flush()
            durum["tamam"] += 1
            durum["dogru"] += int(sat["dogru"])
            durum["none"] += int(sat["karar"] is None)
            n_t, n_d = durum["tamam"], durum["dogru"]
        ilerleme_yaz()
        if n_t % 10 == 0 or n_t == toplam:
            print(f"[h01] {n_t}/{toplam} " + ("" if test_mi else f"acc_t1={n_d / n_t:.3f} ")
                  + f"cagri={durum['n_cagri']} hata={durum['n_hata']} kirpildi={durum['kirpildi']} "
                  f"duvar={time.time() - t0:.0f}s", flush=True)
        return sat

    ilerleme_yaz()
    havuz = ThreadPoolExecutor(max_workers=pp, thread_name_prefix="problem")
    futs = [havuz.submit(problem_isi, k) for k in kayitlar]
    wait(futs, return_when=FIRST_EXCEPTION)
    hatali = [f for f in futs if f.done() and f.exception() is not None]
    if hatali:
        havuz.shutdown(wait=False, cancel_futures=True)
        cagri_havuzu.shutdown(wait=False, cancel_futures=True)
        fp.close()
        raise hatali[0].exception()
    havuz.shutdown(wait=True)
    cagri_havuzu.shutdown(wait=True)
    fp.close()

    satirlar.sort(key=lambda r: sira[r["id"]])
    with open(rd / "predictions.jsonl", "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    kismi.unlink(missing_ok=True)
    duvar = round(time.time() - t0, 1)
    ist.kapat()
    say = ist.sayaclar()

    # ── kayıt denetimi (H01 mekanik öldürme kuralı: diğerlerinin content'i tam, kendi cevabı yok, tam geçmiş) ──
    sorular = {k["id"]: k["question"] for k in kayitlar}
    denetim = {r["id"]: DC.kayit_denetle(sorular[r["id"]], r) for r in satirlar}
    denetim_hata = {i: h for i, h in denetim.items() if h}
    if denetim_hata:
        atomik_yaz(rd / "kayit_denetimi_hata.json", denetim_hata)

    # ── metrikler ──
    m = DC.ozet_metrikler(satirlar, a.R)
    m.update({
        "split": a.split, "seed": a.seed, "offset": a.offset,
        "n_kayit_denetim_hata": sum(len(h) for h in denetim_hata.values()),
        "n_hata": say["n_hata"], "n_model_uyumsuz": say.get("n_model_uyumsuz", 0), "n_429": say.get("n_429", 0),
        "n_yeniden_deneme": say["n_yeniden_deneme"], "n_cagri": say["n_cagri"],
        "toplam_girdi_token": say["toplam_girdi_token"], "toplam_cikti_token": say["toplam_cikti_token"],
        "toplam_token": say["toplam_girdi_token"] + say["toplam_cikti_token"],
        "egitim_sure_sn": duvar, "duvar_sure_sn": duvar, "sure_sn": duvar,
        "s_per_problem": round(duvar / len(satirlar), 2),
        "cagri_per_dk": round(say["n_cagri"] / duvar * 60, 1) if duvar else None,
        "model": LI.MODEL, "model_digest": sunucu.get("model_digest"),
        "temperature": ist.ornekleme.get("temperature"), "top_p": ist.ornekleme.get("top_p"),
        "num_predict": LI.NUM_PREDICT, "paralel": a.paralel, "paralel_problem": pp, "rpm_siniri": LI.RPM_SINIRI,
        "prompt_sha1": pk_cot["sha1"], "prompt_surum": pk_cot["surum"],
        "prompt_sha1_du_tartisma": pk_du["sha1"], "prompt_surum_du_tartisma": pk_du["surum"],
        "du_gen_gsm_sha1": gen_sha1, "degerlendirici": DEGERLENDIRICI_SURUM, "cekirdek": DC.CEKIRDEK_SURUM,
        "cot_eslesik_run": cot_run,
        "param_sayisi": 8.0e9, "param_sayisi_kaynak": "nominal 8B (Mistral /v1/models parameter_size; tam sayı yayımlanmadı)",
        "cihaz": CIHAZ,
    })
    if test_mi:
        # K5: doğruluk türevleri test_ önekli (deney-sozlesmesi "Standart koşum sözleşmesi"); val_ anahtarı YOK
        m = {("test_" + k[4:] if k.startswith("val_") else k): v for k, v in m.items()}
    else:
        assert not any(k.startswith("test_") for k in m), "val kipinde metrics.json'a test_ anahtarı yazılamaz"
    m = {k: v for k, v in m.items() if v is not None}   # None metrik sayılmaz
    ana = "test_accuracy" if test_mi else "val_accuracy"
    m = {ana: m.pop(ana), **m}
    atomik_yaz(rd / "metrics.json", m)
    print(f"[h01] BİTTİ {a.split} S={a.seed} R={a.R} n={len(satirlar)} "
          + ("" if test_mi else f"acc t0/t1/t2={m.get('val_acc_t0')}/{m.get('val_acc_t1')}/{m.get('val_acc_t2')} ")
          + f"none={m.get('none_orani')} kirpildi_t1={m.get('kirpildi_orani_t1')} cagri/problem={m.get('cagri_per_problem')} "
          f"token/problem={m.get('token_per_problem')} (ana {m.get('token_per_problem_ana')}) hata={say['n_hata']} "
          f"denetim_hata={m['n_kayit_denetim_hata']} duvar={duvar}s", flush=True)
    if say["n_hata"]:
        return 4
    return 5 if denetim_hata else 0


if __name__ == "__main__":
    sys.exit(main())
