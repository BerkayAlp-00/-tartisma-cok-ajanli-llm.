#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
tur2_ortak.py — Tur 2 kartlarının (H04, H05, H06) ORTAK çekirdeği. H01 çekirdeğini (varyantlar/h01-du-debate/
du_cekirdek.py) IMPORT EDER, DEĞİŞTİRMEZ. Üç kart da H01 kaydını (predictions.jsonl) yalnız okur.

Sağladıkları:
  * H01 kayıt haritası (split, S) → run dizini; kayıt yükleme ve tutarlılık denetimi (rc=0, seed, split, id kapsaması).
  * seed_rol(S, t, r, j) = 100000 + 1000S + 100t + 10r + j   (on-kayit-metrikler §6; r: Solver 0, Critic 1, Judge 2).
  * tur1_kos: tur-0 H01 kaydından AYNEN (deepcopy) + tur-1 Du mesajına isteğe bağlı EK blok (j başına). ek = "" iken
    akış H01'in tur-1 akışıyla birebir aynıdır (test_ortak.py: sahte LLM ile DC.problem_kos(R=1) ve gerçek H01
    kayıtlarında prompt_sha1 eşitliği).
  * kos_ana: H01 varyant_kos.py'nin koşucu iskeleti (test kilidi, ön kontrol, paralellik, progress.json,
    predictions.jsonl, metrics.json, debate_config.json, kayıt denetimi, çıkış kodları) — karta özgü kısım `Kart`
    nesnesinin kancalarıyla verilir.
Çıkış kodları (H01 ile aynı): 0 tamam · 2 test kilidi/argüman/ebeveyn kaydı · 3 API ön kontrolü · 4 kalıcı çağrı
hatası (n_hata>0) · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys
import threading
import time
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from datetime import datetime
from pathlib import Path
from typing import Callable

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
H01_DIZIN = WS / "varyantlar" / "h01-du-debate"
for _p in (WS / "scripts", H01_DIZIN):          # SONA eklenir: varyant dizinlerindeki aynı adlı modülleri gölgelemez
    if str(_p) not in sys.path:
        sys.path.append(str(_p))
import du_cekirdek as DC  # noqa: E402
import promptlar as P  # noqa: E402
from degerlendir import DEGERLENDIRICI_SURUM, TOLERANS  # noqa: E402

ORTAK_SURUM = "tur2-ortak-v1"
N_AJAN = DC.N_AJAN
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
TEST_SPLITLERI = {"test1319"}
TEST_KILIT_DOSYASI = WS / "sonuclar" / "K5_TEST_KILIDI_ACIK"
# H01 kayıtları (ebeveyn; kart "Ebeveyn varyant"): smoke20 = kuyruk tur1 aşama-1 dumanı; val300 = tam koşumlar.
# val300[0:40] ön-uçuşu da val300 tam kaydının ilk 40 problemini kullanır (kart: tur-0/Solver'lar "H01 kaydından").
H01_KAYIT = {("smoke20", 0): "runs/20261020-173615_h01-duman_s0",
             ("val300", 0): "runs/20261020-173927_h01_s0",
             ("val300", 1): "runs/20261020-175504_h01_s1",
             ("val300", 2): "runs/20261020-181112_h01_s2"}
# Şablon sha1'leri (Tur 2 öncesi; DEĞİŞMEZ — her koşumda assert)
SABIT_SHA1 = {"cot": "73476251ec553eddd1f3168b26e8ae1c9b796520",
              "du_tartisma": "7966fb3d722e0f04bf42346b4234ad9c896bf7c2",
              "judge": "3a975126705911f8082d3383e8ef1c0c0f14e01c",
              "critic_okuma_v2": "96cf60c1d641a35759e4a7b1a4e378ee9ecd1546",
              "critic_genel": "642168c4fc36f0ce60535f264b69fdb4abc0d94a",
              "critic_genel_v2": "179a3ea79485142ebfcf58a4579045a57892e218",
              "solver_revizyon": "ab6a05bdb3e5f35efa5a5de78b2a7bc4b2c50315"}
CIHAZ = "Mistral API ministral-8b-2512; istemci CPU (GPU yok)"


def sabit_sha1_denetle():
    for ad, h in SABIT_SHA1.items():
        assert P.prompt_kimligi(ad)["sha1"] == h, f"şablon '{ad}' DEĞİŞMİŞ (sha1) — H01/CoT kıyası geçersiz"


def seed_rol(S: int, t: int, r: int, j: int) -> int:
    """on-kayit-metrikler §6. r = 0 iken DC.seed_hesapla ile aynı."""
    if not (0 <= S <= 899 and 0 <= t <= 9 and 0 <= r <= 9 and 0 <= j <= 9):
        raise ValueError(f"seed ad alanı dışı: S={S} t={t} r={r} j={j}")
    return 100000 + 1000 * S + 100 * t + 10 * r + j


def esit(a, b) -> bool:
    """degerlendir toleransı (|a − b| < 1e-6); None yalnız None'a eşit DEĞİL (None hiçbir şeye eşit sayılmaz)."""
    return a is not None and b is not None and abs(float(a) - float(b)) < TOLERANS


def jdump(x) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True)


def sha256(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


# ───────────────────────────── H01 kaydı ─────────────────────────────
def h01_kaydi(rel: str, split: str, S: int) -> dict:
    """H01 predictions.jsonl → {id: satır}. Damga rc=0, config seed/split tutarlılığı zorunlu."""
    rd = WS / rel
    done = json.loads((rd / ".done").read_text(encoding="utf-8"))
    if done.get("rc") != 0:
        raise ValueError(f"H01 kaydı damgası rc={done.get('rc')} ≠ 0: {rel}")
    cfg = json.loads((rd / "debate_config.json").read_text(encoding="utf-8"))
    if cfg["arglar"]["split"] != split or int(cfg["arglar"]["seed"]) != S:
        raise ValueError(f"H01 kaydı split/seed uyuşmuyor: {rel} ({cfg['arglar']['split']}, S={cfg['arglar']['seed']})")
    d = {}
    for s in (rd / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if s.strip():
            r = json.loads(s)
            assert r["seed_S"] == S and r["split"] == split
            d[r["id"]] = r
    return d


# ───────────────────────────── tur-1 akışı (tur-0 kayıttan) ─────────────────────────────
def tur1_gecmis(soru: str, tur0_ajanlar: list[dict], j: int, du_mesaji: dict) -> list[dict]:
    """H01 tur-1 girdisi: [user: cot-v1(soru), assistant: S_j^0, user: m_j] (DC.gecmisi_yeniden_kur(t=1) ile aynı)."""
    return list(P.cot_mesajlari(soru)) + [{"role": "assistant", "content": tur0_ajanlar[j]["content"]}, du_mesaji]


def tur1_kos(soru: str, gold, S: int, tur0: dict, cagir: Callable, sizinti: Callable,
             ekler: list[str] | None = None, ek_model_parcalari: list[str] | None = None,
             eszamanli: Callable = DC._sirali) -> dict:
    """tur0 = H01 kaydının turlar[0]'ı (kopyası alınır, değiştirilmez). ekler[j] = ajan j'nin Du mesajına eklenecek
    blok ("" = H01). Dönüş: H01 problem_kos biçimi, R = 1 (turlar = [tur0 kopyası, tur1])."""
    tur0 = copy.deepcopy(tur0)
    ajan0 = tur0["ajanlar"]
    ekler = ekler if ekler is not None else [""] * N_AJAN
    parcalar = [a["content"] for a in ajan0] + list(ek_model_parcalari or [])

    def tek(j: int) -> dict:
        digerleri = [ajan0[k]["content"] for k in range(N_AJAN) if k != j]       # kendi cevabı HARİÇ, artan k
        m = P.du_tartisma_mesaji_ekli(soru, digerleri, ekler[j])
        mesajlar = tur1_gecmis(soru, ajan0, j, m)
        sizinti(mesajlar, parcalar)
        sd = DC.seed_hesapla(S, 1, j)
        s = cagir([dict(x) for x in mesajlar], sd)
        a = DC._ajan_kaydi(j, 1, sd, mesajlar, s, gold, m["content"])
        if ekler[j]:
            temiz = P.du_tartisma_mesaji(soru, digerleri)
            a["du_mesaji_ek_cikarilmis_sha1"] = DC.mesaj_sha1(tur1_gecmis(soru, ajan0, j, temiz))
        a["cevap_korundu"] = DC._r6(a["pred"]) == DC._r6(ajan0[j]["pred"])   # H06 kartı: P(pred(S_j^1) = pred(S_j^0))
        return a

    ajanlar = eszamanli([(lambda j=j: tek(j)) for j in range(N_AJAN)])
    tur1 = DC._tur_kaydi(1, ajanlar, gold)
    out = {"turlar": [tur0, tur1]}
    for t, tur in enumerate(out["turlar"]):
        out[f"karar_cogunluk_t{t}"] = tur["karar_cogunluk"]
        out[f"dogru_t{t}"] = tur["dogru_karar"]
    out["karar"], out["dogru"] = tur1["karar_cogunluk"], tur1["dogru_karar"]
    return out


def tur1_denetle(soru: str, kayit: dict, h01: dict, ek_beklenen: list[str]) -> list[str]:
    """Kart mekanik kuralları (H04/H06): (a) tur-0 H01 kaydıyla bayt eşit; (b) tur-1 Du mesajı = Du(diğer iki ajan,
    artan) + ek + sonek, yeniden kurulandan bayt eşit; (c) EK ÇIKARILINCA H01'in AYNI problem/seed/j için kaydettiği
    Du mesajına bayt eşit ve tam girdi sha1'i H01 tur-1 prompt_sha1'ine eşit (tek-değişken kanıtı); (d) ek tam bir
    kez ve DU_SONEK'ten hemen önce; (e) kendi cevabı 'diğer' olarak verilmemiş; (f) seed ve mesaj sayısı."""
    hatalar = []
    if jdump(kayit["turlar"][0]) != jdump(h01["turlar"][0]):
        hatalar.append("t0: tur-0 kopyası H01 kaydıyla bayt eşit değil")
    S = kayit["seed_S"]
    ajan0 = kayit["turlar"][0]["ajanlar"]
    for j, a in enumerate(kayit["turlar"][1]["ajanlar"]):
        dig = [ajan0[k]["content"] for k in range(N_AJAN) if k != j]
        if a["seed"] != DC.seed_hesapla(S, 1, j):
            hatalar.append(f"t1 j{j}: seed formülü")
        if a["mesaj_sayisi"] != 3:
            hatalar.append(f"t1 j{j}: mesaj sayısı {a['mesaj_sayisi']} ≠ 3")
        beklenen = P.du_tartisma_mesaji_ekli(soru, dig, ek_beklenen[j])
        dm = a.get("du_mesaji") or ""
        if dm != beklenen["content"]:
            hatalar.append(f"t1 j{j}: Du mesajı yeniden kurulandan farklı")
        if DC.mesaj_sha1(tur1_gecmis(soru, ajan0, j, beklenen)) != a["prompt_sha1"]:
            hatalar.append(f"t1 j{j}: girdi sha1 yeniden kurulamadı")
        ek = ek_beklenen[j]
        if ek:
            if dm.count(ek) != 1:
                hatalar.append(f"t1 j{j}: ek blok {dm.count(ek)} kez (1 olmalı)")
            sonek = P.DU_SONEK.replace("{}", soru, 1)
            if not dm.endswith(ek + sonek):
                hatalar.append(f"t1 j{j}: ek blok DU_SONEK'ten hemen önce değil")
            cikarilmis = dm.replace(ek, "", 1)
            h01a = h01["turlar"][1]["ajanlar"][j]
            if cikarilmis != h01a.get("du_mesaji"):
                hatalar.append(f"t1 j{j}: ek çıkarılınca H01 Du mesajına bayt eşit DEĞİL")
            if a.get("du_mesaji_ek_cikarilmis_sha1") != h01a["prompt_sha1"]:
                hatalar.append(f"t1 j{j}: ek çıkarılmış girdi sha1 ≠ H01 tur-1 prompt_sha1")
            if not dm.startswith(P.DU_ONEK + "".join(P.DU_AJAN_BLOGU.replace("{}", c, 1) for c in dig) + ek):
                hatalar.append(f"t1 j{j}: ek son ajan bloğundan hemen sonra değil")
        kendi = ajan0[j]["content"]
        if kendi and kendi in dm and not any(kendi in d for d in dig) and not (ek and kendi in ek):
            hatalar.append(f"t1 j{j}: kendi tur-0 content'i 'diğer' olarak verilmiş")
    return hatalar


# ───────────────────────────── ortak metrik yardımcıları ─────────────────────────────
def oran(pay, payda):
    return round(pay / payda, 4) if payda else None


def ort(x):
    x = list(x)
    return round(sum(x) / len(x), 4) if x else None


def kiyas_metrikleri(satirlar: list[dict], h01: dict, onek: str) -> dict:
    """Ana karar (s['dogru']) ile H01 ana kararı (h01 dogru_t1) eşleştirilmiş: Δ, McNemar b (W→C) / c (C→W)."""
    m = {}
    es = [(int(s["dogru"]), int(h01[s["id"]]["dogru_t1"])) for s in satirlar]
    if es:
        m["val_accuracy_h01_eslesik"] = ort(y for _, y in es)
        d = round(ort(x for x, _ in es) - m["val_accuracy_h01_eslesik"], 4)
        m["delta_vs_h01"] = d
        m[f"{onek}_delta_vs_h01"] = d
        m["mcnemar_b_wc_vs_h01"] = sum(1 for x, y in es if x and not y)
        m["mcnemar_c_cw_vs_h01"] = sum(1 for x, y in es if y and not x)
        m["n_fark_karar_vs_h01"] = sum(not esit_veya_none(s["karar"], h01[s["id"]]["karar_cogunluk_t1"]) for s in satirlar)
    cot = [s for s in satirlar if s.get("cot_eslesik_dogru") is not None]
    m["n_cot_eslesik"] = len(cot)
    if cot:
        m["val_cot_eslesik_accuracy"] = ort(int(s["cot_eslesik_dogru"]) for s in cot)
        m["val_delta_vs_cot_eslesik"] = round(ort(int(s["dogru"]) for s in cot) - m["val_cot_eslesik_accuracy"], 4)
        m["mcnemar_b_wc_vs_cot"] = sum((not s["cot_eslesik_dogru"]) and s["dogru"] for s in cot)
        m["mcnemar_c_cw_vs_cot"] = sum(s["cot_eslesik_dogru"] and not s["dogru"] for s in cot)
    return m


def esit_veya_none(a, b) -> bool:
    return (a is None and b is None) or esit(a, b)


# ───────────────────────────── ortak koşucu ─────────────────────────────
class Kart:
    """Karta özgü kancalar. Alt sınıf doldurur."""
    ad = "?"            # log öneki
    varyant = "?"
    kart = "?"
    onek = "?"          # metrik öneki (h04/h05/h06)
    yeni_cagri = 0      # problem başına yeni API çağrısı
    kart_cagri = 0      # kart bütçesi: problem başına toplam çağrı (maliyete sayılan, tur-0 kaydı dahil)
    betikler: tuple = ()
    sablonlar: tuple = ()   # config/metrics'e sha1'i yazılacak şablon adları

    def argumanlar(self, ap: argparse.ArgumentParser):
        pass

    def hazirla(self, a):
        pass

    def problem(self, k: dict, h01s: dict, a, cagir, eszamanli, sizinti) -> dict:
        raise NotImplementedError

    def denetle(self, soru: str, sat: dict, h01s: dict) -> list[str]:
        return []

    def metrikler(self, satirlar: list[dict], h01: dict, sorular: dict) -> dict:
        raise NotImplementedError

    def ekstra_cfg(self, a) -> dict:
        return {}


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


def kos_ana(kart: Kart, argv=None) -> int:
    import llm_istemci as LI  # API istemcisi yalnız gerçek koşumda (testler sahte LLM ile çekirdeği çağırır)
    ap = argparse.ArgumentParser(description=getattr(sys.modules.get(type(kart).__module__), "__doc__", None),
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=sorted(SPLITLER))
    ap.add_argument("--seed", type=int, required=True, help="debate seed'i S (H01 seed S kaydı okunur)")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--ids", default=None)
    ap.add_argument("--h01-run", default=None, help="H01 ebeveyn kaydı (WS'ye göre); varsayılan H01_KAYIT haritası")
    ap.add_argument("--paralel", type=int, default=LI.PARALEL)
    ap.add_argument("--paralel-problem", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-kilidi-ac", action="store_true")
    kart.argumanlar(ap)
    a = ap.parse_args(argv)
    t0 = time.time()
    test_mi = a.split in TEST_SPLITLERI
    if test_mi and not (a.test_kilidi_ac and TEST_KILIT_DOSYASI.exists()):
        print(f"[{kart.ad}] RED: '{a.split}' KİLİTLİ (K5'e kadar). Gerekli: --test-kilidi-ac VE {TEST_KILIT_DOSYASI} "
              f"(yalnız şef K5'te oluşturur).", file=sys.stderr)
        return 2
    rd = Path(a.out)
    if rd.suffix == ".json":
        rd = rd.parent
    pp = a.paralel_problem or a.paralel
    if a.paralel < 1 or pp < 1 or not (0 <= a.seed <= 899) or a.offset < 0:
        print(f"[{kart.ad}] argüman hatası: paralel ≥ 1, 0 ≤ seed ≤ 899, offset ≥ 0", file=sys.stderr)
        return 2
    sabit_sha1_denetle()
    kart.hazirla(a)

    yol = SPLITLER[a.split]
    kayitlar = [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]
    if a.ids:
        by = {k["id"]: k for k in kayitlar}
        kayitlar = [by[i.strip()] for i in a.ids.split(",") if i.strip() in by]
    kayitlar = kayitlar[a.offset:]
    if a.limit:
        kayitlar = kayitlar[:a.limit]
    if not kayitlar:
        print(f"[{kart.ad}] seçilen problem yok", file=sys.stderr)
        return 2
    h01_rel = a.h01_run or H01_KAYIT.get((a.split, a.seed))
    if h01_rel is None:
        print(f"[{kart.ad}] H01 ebeveyn kaydı yok: split={a.split} S={a.seed} (--h01-run ver)", file=sys.stderr)
        return 2
    try:
        h01 = h01_kaydi(h01_rel, a.split, a.seed)
    except (ValueError, FileNotFoundError, AssertionError) as e:
        print(f"[{kart.ad}] H01 kaydı geçersiz: {e}", file=sys.stderr)
        return 2
    eksik = [k["id"] for k in kayitlar if k["id"] not in h01]
    if eksik:
        print(f"[{kart.ad}] H01 kaydında olmayan problemler: {eksik[:5]} …", file=sys.stderr)
        return 2
    a.h01_rel = h01_rel
    rd.mkdir(parents=True, exist_ok=True)
    sira = {k["id"]: n for n, k in enumerate(kayitlar)}

    try:
        ist = LI.LLMIstemci(paralel=a.paralel)
        sunucu = ist.on_kontrol()
    except LI.OnKontrolHatasi as e:
        print(f"[{kart.ad}] ÖN KONTROL BAŞARISIZ: {e}", file=sys.stderr)
        atomik_yaz(rd / "on_kontrol_hata.json", {"hata": str(e), "zaman": datetime.now().isoformat()})
        return 3
    print(f"[{kart.ad}] ön kontrol tamam: {json.dumps(sunucu, ensure_ascii=False)}", flush=True)

    betik_listesi = ("scripts/llm_istemci.py", "scripts/degerlendir.py", "scripts/promptlar.py",
                     "varyantlar/h01-du-debate/du_cekirdek.py", "varyantlar/tur2-ortak/tur2_ortak.py") + kart.betikler
    sablon = {ad: {k: v for k, v in P.prompt_kimligi(ad).items() if k != "sablon"} for ad in kart.sablonlar}
    cfg = {"betik": f"varyantlar/{kart.varyant}/varyant_kos.py", "kart": kart.kart, "varyant": kart.varyant,
           "arglar": vars(a), "paralel_problem": pp, "split_dosyasi": str(yol.relative_to(WS)),
           "split_sha256": sha256(yol), "n_problem": len(kayitlar), "ilk_id": kayitlar[0]["id"],
           "son_id": kayitlar[-1]["id"], "n_cagri_plan": len(kayitlar) * kart.yeni_cagri,
           "ebeveyn_h01_run": h01_rel, "ebeveyn_h01_predictions_sha256": sha256(WS / h01_rel / "predictions.jsonl"),
           "istemci": {**LI.istemci_yapilandirmasi(), "ornekleme": dict(ist.ornekleme)}, "promptlar": sablon,
           "degerlendirici": DEGERLENDIRICI_SURUM, "cekirdek": DC.CEKIRDEK_SURUM, "ortak": ORTAK_SURUM,
           "sunucu": sunucu, "betik_sha256": {p: sha256(WS / p) for p in betik_listesi},
           "seed_kurali": "seed(S,t,r,j) = 100000 + 1000S + 100t + 10r + j (on-kayit §6)",
           "baslangic": datetime.now().isoformat(), **kart.ekstra_cfg(a)}
    atomik_yaz(rd / "debate_config.json", cfg)

    kilit, pkilit = threading.Lock(), threading.Lock()
    durum = {"n_cagri": 0, "tamam": 0, "dogru": 0, "n_hata": 0, "none": 0, "kirpildi": 0}
    toplam = len(kayitlar)
    toplam_cagri = toplam * kart.yeni_cagri
    pj = rd / "progress.json"

    def ilerleme_yaz():
        with kilit:
            k = durum["tamam"]
            v = {"adim": k, "toplam": toplam, "tamamlanan": k, "n_cagri": durum["n_cagri"],
                 "toplam_cagri": toplam_cagri, "n_hata": durum["n_hata"], "none": durum["none"],
                 "kirpildi": durum["kirpildi"], "gecen_sn": round(time.time() - t0, 1)}
            if k and not test_mi:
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
        h01s = h01[k["id"]]
        sonuc = kart.problem(k, h01s, a, cagir, eszamanli, DC.sizinti_denetleyici(k["answer"]))
        sat = {"id": k["id"], "gold": k["gold"], "n_steps": k.get("n_steps"), "split": a.split, "seed_S": a.seed,
               **sonuc, "cot_eslesik_dogru": h01s.get("cot_eslesik_dogru"), "kaynak_run": Path(h01_rel).name,
               "sure_sn": round(time.time() - tp, 2)}
        with kilit:
            satirlar.append(sat)
            fp.write(json.dumps(sat, ensure_ascii=False) + "\n"); fp.flush()
            durum["tamam"] += 1
            durum["dogru"] += int(sat["dogru"])
            durum["none"] += int(sat["karar"] is None)
            n_t, n_d = durum["tamam"], durum["dogru"]
        ilerleme_yaz()
        if n_t % 10 == 0 or n_t == toplam:
            print(f"[{kart.ad}] {n_t}/{toplam} " + ("" if test_mi else f"acc={n_d / n_t:.3f} ")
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

    sorular = {k["id"]: k["question"] for k in kayitlar}
    denetim = {r["id"]: kart.denetle(sorular[r["id"]], r, h01[r["id"]]) for r in satirlar}
    denetim_hata = {i: h for i, h in denetim.items() if h}
    if denetim_hata:
        atomik_yaz(rd / "kayit_denetimi_hata.json", denetim_hata)

    m = kart.metrikler(satirlar, h01, sorular)
    m.update(kiyas_metrikleri(satirlar, h01, kart.onek))
    m["kart_cagri_sapma"] = round(m["cagri_per_problem"] - kart.kart_cagri, 3)
    m.update({
        "split": a.split, "seed": a.seed, "offset": a.offset, "ebeveyn_h01_run": Path(h01_rel).name,
        "n_kayit_denetim_hata": sum(len(h) for h in denetim_hata.values()),
        "n_hata": say["n_hata"], "n_model_uyumsuz": say.get("n_model_uyumsuz", 0), "n_429": say.get("n_429", 0),
        "n_yeniden_deneme": say["n_yeniden_deneme"], "n_cagri": say["n_cagri"],
        "yeni_cagri_per_problem": round(say["n_cagri"] / len(satirlar), 3),
        "toplam_girdi_token": say["toplam_girdi_token"], "toplam_cikti_token": say["toplam_cikti_token"],
        "toplam_token": say["toplam_girdi_token"] + say["toplam_cikti_token"],
        "egitim_sure_sn": duvar, "duvar_sure_sn": duvar, "sure_sn": duvar,
        "s_per_problem": round(duvar / len(satirlar), 2),
        "cagri_per_dk": round(say["n_cagri"] / duvar * 60, 1) if duvar else None,
        "model": LI.MODEL, "model_digest": sunucu.get("model_digest"),
        "temperature": ist.ornekleme.get("temperature"), "top_p": ist.ornekleme.get("top_p"),
        "num_predict": LI.NUM_PREDICT, "paralel": a.paralel, "paralel_problem": pp, "rpm_siniri": LI.RPM_SINIRI,
        "degerlendirici": DEGERLENDIRICI_SURUM, "cekirdek": DC.CEKIRDEK_SURUM, "ortak": ORTAK_SURUM,
        "param_sayisi": 8.0e9, "param_sayisi_kaynak": "nominal 8B (Mistral /v1/models parameter_size)",
        "cihaz": CIHAZ,
        **{f"prompt_sha1_{ad}": v["sha1"] for ad, v in sablon.items()},
        **{f"prompt_surum_{ad}": v["surum"] for ad, v in sablon.items()},
    })
    if test_mi:
        m = {("test_" + k[4:] if k.startswith("val_") else k): v for k, v in m.items()}
    else:
        assert not any(k.startswith("test_") for k in m), "val kipinde metrics.json'a test_ anahtarı yazılamaz"
    m = {k: v for k, v in m.items() if v is not None}
    ana = "test_accuracy" if test_mi else "val_accuracy"
    m = {ana: m.pop(ana), **m}
    atomik_yaz(rd / "metrics.json", m)
    print(f"[{kart.ad}] BİTTİ {a.split} S={a.seed} n={len(satirlar)} "
          + ("" if test_mi else f"acc={m.get('val_accuracy')} (H01 eşlesik {m.get('val_accuracy_h01_eslesik')}, "
             f"Δ={m.get('delta_vs_h01')}) ")
          + f"cagri/problem={m.get('cagri_per_problem')} token/problem={m.get('token_per_problem')} "
            f"hata={say['n_hata']} denetim_hata={m['n_kayit_denetim_hata']} duvar={duvar}s", flush=True)
    if say["n_hata"]:
        return 4
    return 5 if denetim_hata else 0
