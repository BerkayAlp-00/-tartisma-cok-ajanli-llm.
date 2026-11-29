#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
rakip_kos.py — OTORİTER RAKİP: tek-ajan sıfır-örnekli CoT (Kojima ve ark. 2022 tetikleyicisi + Du ve ark.
\\boxed{} cevap biçimi), aynı taban model (ministral-8b-2512, Mistral La Plateforme API, thinking yok).
Metrik köprüsü + progress yazıcı. Aynı betik ZORUNLU kontrol kolunun (self-consistency havuzu) örneklerini de
üretir: --n-ornek N → problem başına N bağımsız örnek; SC-k çoğunluk oyu (k ≤ N) predictions.jsonl'dan
sonradan hesaplanır (ornek_i ilk k örnek), özet olarak metrics.json'a val_accuracy_sc<k> de yazılır.

Miras: qwen3:8b/Ollama sürümü scripts/_miras/rakip_kos_ollama.py (sha256 bd0dc5b8…). Farklar (K3, 2026-10-20):
  * İstemci Mistral API (llm_istemci.py); Ollama'ya özgü alanlar (vram_orani, ps, ollama_surum, load/eval
    duration, thinking) KIRILMADAN None/0 olarak kalır; None değerler metrics.json'a yazılmaz.
  * --offset eklendi (val300 dilimi: ön-uçuş).
  * Sözleşme alanları: none_orani (cevap çıkarılamayan), kirpildi_orani, ort_cikti_token, toplam_token, model.
  * Test kipinde TÜM doğruluk türevleri (val_accuracy_ornek_ort, sc-k) test_kilitli.json'a gider (miras
    sürümde N>1 test kipinde ornek_ort metrics.json'a sızabiliyordu → düzeltildi); progress.json'a test
    doğruluğu yazılmaz.

Kullanım (kosum.py / kuyruk.py ile; cwd = WS):
  env/.venv/bin/python -I scripts/rakip_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/rakip_kos.py --split val300 --seed 1 --offset 0 --limit 60 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/rakip_kos.py --split val300 --seed 9 --n-ornek 10 --out {RUN_DIR}   # SC havuzu

Argümanlar:
  --split smoke20|val300|test1319   test1319 YALNIZ --test-kilidi-ac VE sonuclar/K5_TEST_KILIDI_ACIK dosyası
                                    varken (K5). Aksi hâlde rc=2 ile REDDEDİLİR.
  --seed S        API random_seed. --n-ornek 1 → seed=S; N>1 → örnek i'nin seed'i = S*1000+i.
  --n-ornek N     problem başına bağımsız örnek (CoT=1; SC havuzu N>1; val_accuracy = N örneğin çoğunluk oyu).
  --offset O      split'in O. probleminden başla (sıra sabit: val300 permütasyon sırası).
  --limit K       offset'ten sonraki ilk K problem.
  --ids a,b       yalnız bu id'ler (TEŞHİS).
  --num-predict   YALNIZ teşhis için geçici üst yazma (metrics'e yazılır); kalıcı değer llm_istemci.NUM_PREDICT.
  --paralel P     eşzamanlı istek (varsayılan llm_istemci.PARALEL); hız sınırı istemcide (RPM_SINIRI).
  --out RUN_DIR   (veya RUN_DIR/metrics.json)

Yazılanlar ({RUN_DIR}):
  metrics.json       düz sözlük (val_accuracy ANA; n, n_hata, none_orani, kirpildi_orani, token/süre, model,
                     cihaz, prompt_sha1, alt_grup) — TEST METRİĞİ ASLA YAZILMAZ.
  predictions.jsonl  problem×örnek başına: id, ornek_i, seed, gold, pred, dogru, cikarma_kurali, content,
                     eval_count, prompt_eval_count, done_reason, n_steps, yanit_id, ...
  progress.json      {"adim","toplam","val_accuracy",...} — kosum.py --kural canlı erken durdurma okur.
  rakip_config.json  istemci sabitleri, prompt kimliği, split sha256, API/model bilgisi.
Çıkış kodu: 0 tamam · 2 test kilidi/argüman · 3 API/model ön kontrolü · 4 kalıcı çağrı hatası (n_hata>0).

SIZINTI: modele giden tek alan `question`; `answer`/`gold` yalnız puanlama sözlüğünde tutulur ve
çalışma anında her prompt'ta '####' ve altın çözüm metni bulunmadığı denetlenir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I modunda betik dizini sys.path'te değil
import llm_istemci as LI  # noqa: E402
from degerlendir import DEGERLENDIRICI_SURUM, cogunluk_oyu, dogru_mu, puanla  # noqa: E402
from promptlar import cot_mesajlari, prompt_kimligi  # noqa: E402

WS = Path(__file__).resolve().parent.parent
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
TEST_SPLITLERI = {"test1319"}
TEST_KILIT_DOSYASI = WS / "sonuclar" / "K5_TEST_KILIDI_ACIK"   # yalnız şef K5'te oluşturur
CIHAZ = f"Mistral API {LI.MODEL}; istemci CPU"


def atomik_yaz(yol: Path, veri):
    tmp = yol.with_suffix(yol.suffix + ".tmp")
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, yol)


def sha256(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def adim_kovasi(n: int) -> str:
    return "adim_le2" if n <= 2 else ("adim_ge6" if n >= 6 else f"adim_{n}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=sorted(SPLITLER))
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n-ornek", type=int, default=1)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--ids", default=None)
    ap.add_argument("--num-predict", type=int, default=None, help="YALNIZ teşhis")
    ap.add_argument("--paralel", type=int, default=LI.PARALEL)
    ap.add_argument("--sicaklik", type=float, default=None,
                    help="örnekleme sıcaklığı (notlar/sicaklik-karari.md); None → llm_istemci.ORNEKLEME")
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-kilidi-ac", action="store_true")
    a = ap.parse_args()

    t0 = time.time()
    rd = Path(a.out)
    if rd.suffix == ".json":
        rd = rd.parent
    rd.mkdir(parents=True, exist_ok=True)

    # ── test kilidi (K5'e kadar test'e dokunulmaz) ──
    test_mi = a.split in TEST_SPLITLERI
    if test_mi and not (a.test_kilidi_ac and TEST_KILIT_DOSYASI.exists()):
        print(f"[rakip] RED: '{a.split}' KİLİTLİ (K5'e kadar). Gerekli: --test-kilidi-ac VE {TEST_KILIT_DOSYASI} "
              f"(yalnız şef K5'te oluşturur).", file=sys.stderr)
        return 2
    if a.n_ornek < 1 or a.offset < 0:
        print("[rakip] --n-ornek ≥ 1 ve --offset ≥ 0 olmalı", file=sys.stderr)
        return 2

    # ── veri: modele gidecek alan (question) ile puanlama alanları (gold) AYRI tutulur ──
    yol = SPLITLER[a.split]
    kayitlar = [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]
    if a.ids:
        istenen = [x.strip() for x in a.ids.split(",") if x.strip()]
        by = {k["id"]: k for k in kayitlar}
        kayitlar = [by[i] for i in istenen if i in by]
    kayitlar = kayitlar[a.offset:]
    if a.limit:
        kayitlar = kayitlar[:a.limit]
    if not kayitlar:
        print("[rakip] seçilen problem yok", file=sys.stderr)
        return 2
    model_girdisi = [(k["id"], k["question"]) for k in kayitlar]               # ← modele giden TEK alan
    puanlama = {k["id"]: {"gold": k["gold"], "n_steps": k.get("n_steps"), "answer": k["answer"]} for k in kayitlar}

    npred = a.num_predict or LI.NUM_PREDICT
    pk = prompt_kimligi("cot")
    isler, sira = [], {}
    n_butce_kisilir = 0
    for idx, (pid, soru) in enumerate(model_girdisi):
        mesajlar = cot_mesajlari(soru)
        n_butce_kisilir += int(LI.guvenli_num_predict(mesajlar, num_predict=npred) < npred)
        metin = "\n".join(m["content"] for m in mesajlar)
        cevap = puanlama[pid]["answer"]
        assert "####" not in metin and cevap.strip() not in metin, f"SIZINTI: {pid} prompt'unda altın cevap var"
        for i in range(a.n_ornek):
            s = a.seed if a.n_ornek == 1 else a.seed * 1000 + i
            isler.append(((pid, i), mesajlar, s))
            sira[(pid, i)] = idx * a.n_ornek + i

    # ── ön kontrol: API, pinli model ──
    try:
        orn = None if a.sicaklik is None else {"temperature": a.sicaklik, "top_p": 0.95 if a.sicaklik > 0 else 1.0}
        ist = LI.LLMIstemci(num_predict=npred, paralel=a.paralel, ornekleme=orn)
        sunucu = ist.on_kontrol()
    except LI.OnKontrolHatasi as e:
        print(f"[rakip] ÖN KONTROL BAŞARISIZ: {e}", file=sys.stderr)
        atomik_yaz(rd / "on_kontrol_hata.json", {"hata": str(e), "zaman": datetime.now().isoformat()})
        return 3
    print(f"[rakip] ön kontrol tamam: {json.dumps(sunucu, ensure_ascii=False)}", flush=True)

    cfg = {"betik": "rakip_kos.py", "betik_sha256": sha256(Path(__file__).resolve()), "arglar": vars(a),
           "split_dosyasi": str(yol.relative_to(WS)), "split_sha256": sha256(yol), "n_problem": len(kayitlar),
           "ilk_id": kayitlar[0]["id"], "son_id": kayitlar[-1]["id"], "n_cagri_plan": len(isler),
           "istemci": {**LI.istemci_yapilandirmasi(num_predict=npred), "ornekleme": dict(ist.ornekleme)}, "prompt": pk,
           "degerlendirici": DEGERLENDIRICI_SURUM, "sunucu": sunucu, "cihaz": CIHAZ,
           "ollama_ozgu_alanlar": {"vram_orani": None, "ps": ist.ps(), "thinking": "yok (model akıl yürütme modeli değil)"},
           "seed_kurali": "n_ornek=1 → seed; N>1 → seed*1000+i", "baslangic": datetime.now().isoformat()}
    atomik_yaz(rd / "rakip_config.json", cfg)

    # ── koşum ──
    toplam = len(isler)
    atomik_yaz(rd / "progress.json", {"adim": 0, "toplam": toplam, "tamamlanan": 0})
    satirlar = []
    n_dogru = n_none = n_len = n_hata = 0
    kismi = rd / "predictions.partial.jsonl"
    with open(kismi, "w", encoding="utf-8") as fp:
        for (pid, i), s in ist.toplu(isler, paralel=a.paralel):
            g = puanlama[pid]
            p = puanla(s.content, g["gold"]) if s.hata is None else {"pred": None, "dogru": False,
                                                                     "cikarma_kurali": "cagri_hatasi", "ham": None}
            sat = {"id": pid, "ornek_i": i, "seed": s.seed, "gold": g["gold"], "pred": p["pred"],
                   "dogru": p["dogru"], "cikarma_kurali": p["cikarma_kurali"], "ham": p["ham"],
                   "n_steps": g["n_steps"], "done_reason": s.done_reason, "kirpildi": s.kirpildi,
                   "baglam_riski": s.baglam_riski, "eval_count": s.eval_count,
                   "prompt_eval_count": s.prompt_eval_count, "toplam_baglam": s.toplam_baglam,
                   "sure_sn": s.sure_sn, "n_yeniden_deneme": s.n_yeniden_deneme, "hata": s.hata,
                   "yanit_model": s.ekstra.get("yanit_model"), "yanit_id": s.ekstra.get("yanit_id"),
                   "thinking_karakter": len(s.thinking or ""), "content_karakter": len(s.content or ""),
                   "content": s.content, "thinking": s.thinking}
            satirlar.append(sat)
            fp.write(json.dumps(sat, ensure_ascii=False) + "\n"); fp.flush()
            n_dogru += int(p["dogru"]); n_none += int(p["pred"] is None); n_len += int(s.kirpildi)
            n_hata += int(s.hata is not None)
            k = len(satirlar)
            pr = {"adim": k, "toplam": toplam, "tamamlanan": k, "none": n_none, "kirpildi": n_len,
                  "n_hata": n_hata, "gecen_sn": round(time.time() - t0, 1)}
            if not test_mi:   # test kipinde ilerlemeye doğruluk yazılmaz (K5 kilidi)
                pr["val_accuracy"] = round(n_dogru / k, 4)
            atomik_yaz(rd / "progress.json", pr)
            if k % 25 == 0 or k == toplam:
                print(f"[rakip] {k}/{toplam} " + ("" if test_mi else f"acc={n_dogru / k:.3f} ")
                      + f"none={n_none} kirpildi={n_len} hata={n_hata} {time.time() - t0:.0f}s", flush=True)
    satirlar.sort(key=lambda r: sira[(r["id"], r["ornek_i"])])
    with open(rd / "predictions.jsonl", "w", encoding="utf-8") as fp:
        for r in satirlar:
            fp.write(json.dumps(r, ensure_ascii=False) + "\n")
    kismi.unlink(missing_ok=True)
    duvar = round(time.time() - t0, 1)
    ist.kapat()

    # ── metrikler ──
    say = ist.sayaclar()
    ok = [r for r in satirlar if r["hata"] is None]
    ev = [r["eval_count"] for r in ok if r["eval_count"] is not None]
    pe = [r["prompt_eval_count"] for r in ok if r["prompt_eval_count"] is not None]
    tb = [r["toplam_baglam"] for r in ok if r["toplam_baglam"] is not None]
    ornekler_by = {}
    for r in satirlar:
        ornekler_by.setdefault(r["id"], []).append(r)          # sıralı: ornek_i artan
    # problem düzeyi karar: N=1 → tek örnek; N>1 → çoğunluk oyu (None oy değil; eşitlikte ilk görülen)
    problem_dogru, problem_none, kova = {}, {}, {}
    sc_k = {k: 0 for k in range(1, a.n_ornek + 1)} if a.n_ornek > 1 else {}
    for pid, _ in model_girdisi:
        orn = ornekler_by[pid]
        if a.n_ornek == 1:
            problem_dogru[pid] = bool(orn[0]["dogru"]); problem_none[pid] = orn[0]["pred"] is None
        else:
            oy = cogunluk_oyu([r["pred"] for r in orn])
            problem_dogru[pid] = dogru_mu(oy, puanlama[pid]["gold"]); problem_none[pid] = oy is None
            for k in sc_k:
                sc_k[k] += int(dogru_mu(cogunluk_oyu([r["pred"] for r in orn[:k]]), puanlama[pid]["gold"]))
        kova.setdefault(adim_kovasi(puanlama[pid]["n_steps"] or 0), []).append(problem_dogru[pid])
    n = len(model_girdisi)
    acc = sum(problem_dogru.values()) / n
    kurallar = {}
    for r in satirlar:
        kurallar[r["cikarma_kurali"]] = kurallar.get(r["cikarma_kurali"], 0) + 1
    nc = len(satirlar)
    n_none_c = sum(r["pred"] is None for r in satirlar)
    n_kirp = sum(bool(r["kirpildi"]) for r in satirlar)
    m = {
        "split": a.split, "seed": a.seed, "n_ornek": a.n_ornek, "offset": a.offset,
        "n": n, "n_dogru": int(sum(problem_dogru.values())), "n_cikti": nc,
        # sözleşme alanları (K3 2026-10-20)
        "none_orani": round(n_none_c / nc, 4), "n_none": n_none_c,
        "kirpildi_orani": round(n_kirp / nc, 4), "n_kirpildi": n_kirp,
        "none_orani_problem": round(sum(problem_none.values()) / n, 4),
        "ort_cikti_token": round(statistics.mean(ev), 1) if ev else None,
        "medyan_cikti_token": statistics.median(ev) if ev else None,
        "p95_cikti_token": sorted(ev)[max(0, int(0.95 * len(ev)) - 1)] if ev else None,
        "maks_cikti_token": max(ev) if ev else None,
        "ort_girdi_token": round(statistics.mean(pe), 1) if pe else None,
        "maks_girdi_token": max(pe) if pe else None,
        "toplam_cikti_token": say["toplam_cikti_token"], "toplam_girdi_token": say["toplam_girdi_token"],
        "toplam_token": say["toplam_cikti_token"] + say["toplam_girdi_token"],
        "n_cagri": say["n_cagri"], "n_yeniden_deneme": say["n_yeniden_deneme"], "n_429": say.get("n_429", 0),
        "n_hata": say["n_hata"], "n_model_uyumsuz": say.get("n_model_uyumsuz", 0),
        "egitim_sure_sn": duvar, "duvar_sure_sn": duvar,
        "cagri_per_dk": round(say["n_cagri"] / duvar * 60, 1) if duvar else None,
        "ort_cagri_sure_sn": round(statistics.mean(r["sure_sn"] for r in satirlar), 2),
        "maks_cagri_sure_sn": round(max(r["sure_sn"] for r in satirlar), 2),
        # miras adları (metrikler.py / hata_analizi.py uyumu)
        "parse_fail_rate": round(n_none_c / nc, 4), "n_parse_fail": n_none_c,
        "length_trunc_rate": round(n_kirp / nc, 4), "n_length_trunc": n_kirp,
        "format_disi_rate": round(sum(r["cikarma_kurali"] != "boxed" for r in satirlar) / nc, 4),
        "n_butce_kisilir_tahmini": n_butce_kisilir,
        "maks_toplam_baglam": max(tb) if tb else None,
        "maks_baglam_orani": round(max(tb) / LI.NUM_CTX, 5) if tb else None,
        "ort_content_karakter": round(statistics.mean(r["content_karakter"] for r in ok), 1) if ok else None,
        # Ollama'ya özgü (API'de karşılığı yok) → None, metrics.json'a yazılmaz; rakip_config.json'da kayıtlı
        "vram_orani": None, "ollama_surum": sunucu.get("ollama_surum"), "maks_load_duration_sn": 0,
        "model": LI.MODEL, "model_digest": sunucu.get("model_digest"),
        "temperature": ist.ornekleme.get("temperature"), "top_p": ist.ornekleme.get("top_p"),
        "num_ctx": LI.NUM_CTX, "num_predict": npred, "num_predict_teshis_ustyazma": bool(a.num_predict),
        "paralel": a.paralel, "rpm_siniri": LI.RPM_SINIRI,
        "prompt_sha1": pk["sha1"], "prompt_surum": pk["surum"], "degerlendirici": DEGERLENDIRICI_SURUM,
        "cihaz": CIHAZ,
        **{f"n_kural_{k}": v for k, v in sorted(kurallar.items())},
        "alt_grup": {k: round(sum(v) / len(v), 4) for k, v in sorted(kova.items())},
    }
    dogruluk = {"accuracy": round(acc, 4)}
    if a.n_ornek > 1:
        dogruluk["accuracy_ornek_ort"] = round(sum(r["dogru"] for r in satirlar) / nc, 4)
        for k, v in sc_k.items():
            dogruluk[f"accuracy_sc{k}"] = round(v / n, 4)
    if test_mi:
        # TEST METRİĞİ metrics.json'a ASLA girmez (K5 kilidi): tüm doğruluk türevleri ayrı dosyaya
        atomik_yaz(rd / "test_kilitli.json", {**{f"test_{k}": v for k, v in dogruluk.items()}, "n": n,
                                              "n_dogru": m.pop("n_dogru"), "split": a.split,
                                              "alt_grup": m.pop("alt_grup")})
    else:
        m = {**{f"val_{k}": v for k, v in dogruluk.items()}, **m}
    m = {k: v for k, v in m.items() if v is not None}   # None metrik sayılmaz; beklenti_kontrol float() çökmesin
    atomik_yaz(rd / "metrics.json", m)
    print(f"[rakip] BİTTİ {a.split} seed={a.seed} n={n} N={a.n_ornek} "
          + (f"acc={acc:.4f} " if not test_mi else "(test metriği kilitli dosyada) ")
          + f"none={n_none_c} kirpildi={n_kirp} hata={say['n_hata']} ort_cikti={m.get('ort_cikti_token')} "
          f"maks_cikti={m.get('maks_cikti_token')} cagri={say['n_cagri']} duvar={duvar}s", flush=True)
    return 4 if say["n_hata"] else 0


if __name__ == "__main__":
    sys.exit(main())
