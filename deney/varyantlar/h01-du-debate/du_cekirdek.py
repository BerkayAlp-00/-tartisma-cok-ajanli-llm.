#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
du_cekirdek.py — H01 (ministral-8b kolu) akışının SAF mantığı: Du ve ark. çok-ajanlı tartışması, 3 Solver,
tam sohbet geçmişi, tur-t çoğunluk oyu. Critic YOK, Judge YOK, durdurma YOK, thinking YOK. Ağ/IO yok; LLM çağrısı
dışarıdan enjekte edilir (varyant_kos.py gerçek Mistral istemcisini, test_du.py sahte LLM'i verir).

Kart: hipotezler/H01.md §1–§2 (bağlayıcı). Miras: ../11-1-debate-enhanced-…/varyantlar/h01-debate/debate_cekirdek.py
(Critic/Judge/Markov/durdurma/think/num_predict dalları ÇIKARILDI; yalnız seed, çoğunluk, sızıntı, kayıt fikri kaldı).

Akış (H01 §1):
  t = 0 : H_j = [user: cot-v1(soru)]  (j = 0,1,2; birbirini görmez);  S_j^0 ← LLM(H_j);  H_j += [assistant: S_j^0]
  t ≥ 1 : m_j = du_tartisma_mesaji(soru, [S_k^{t-1}.content for k ≠ j, artan k])   (Du construct_message, idx = 2t−1)
          H_j += [user: m_j];  S_j^t ← LLM(H_j);  H_j += [assistant: S_j^t]
  karar_cogunluk^t = cogunluk_oyu(pred(S_0^t), pred(S_1^t), pred(S_2^t))   (None oy değil; eşitlikte ilk görülen = en
          küçük j; 3 None → None → yanlış).  ANA KARAR = karar_cogunluk^1;  t = 2 yalnız kayıt (tur ekseni).
Seed (H01 §2): seed(S, t, j) = 100000 + 1000·S + 100·t + j.
Paylaşılan içerik: diğer ajanın TAM `content`'i, olduğu gibi (boş ya da finish_reason=length olsa da; Du da öyle).
pred: degerlendir.puanla(content) — CoT baseline ile aynı kural (kırpılmış metin dahil, simetrik).
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Callable

WS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WS / "scripts"))
from degerlendir import cogunluk_oyu, dogru_mu, puanla  # noqa: E402
from promptlar import DU_AJAN_BLOGU, DU_ONEK, DU_SONEK, cot_mesajlari, du_tartisma_mesaji  # noqa: E402

CEKIRDEK_SURUM = "h01-du-cekirdek-v1"
SEED_TABANI = 100000
N_AJAN = 3


# ───────────────────────────── küçük saf yardımcılar ─────────────────────────────
def seed_hesapla(S: int, t: int, j: int) -> int:
    """H01 §2. Çakışmazlık sınırları: 0 ≤ S ≤ 899, 0 ≤ t ≤ 9, 0 ≤ j ≤ 9 (on-kayit §6 ile aynı ad alanı, r = 0)."""
    if not (0 <= S <= 899 and 0 <= t <= 9 and 0 <= j <= 9):
        raise ValueError(f"seed ad alanı dışı: S={S} t={t} j={j}")
    return SEED_TABANI + 1000 * S + 100 * t + j


def _r6(p):
    return None if p is None else round(float(p), 6)


def oybirligi(predler: list) -> tuple[bool, float | None]:
    """3 geçerli (None olmayan) pred ve hepsi eşit (1e-6 yuvarlama; cogunluk_oyu ile aynı)."""
    if len(predler) != N_AJAN or any(p is None for p in predler):
        return False, None
    s = {_r6(p) for p in predler}
    return (len(s) == 1), (next(iter(s)) if len(s) == 1 else None)


def bolunme(predler: list) -> str:
    """on-kayit §1: 3/3 · 2/1 · 1/1/1 · None'lu (en az bir None)."""
    if any(p is None for p in predler):
        return "None'lu"
    return {1: "3/3", 2: "2/1", 3: "1/1/1"}[len({_r6(p) for p in predler})]


def mesaj_sha1(mesajlar: list[dict]) -> str:
    return hashlib.sha1("\n".join(f"{m['role']}:{m['content']}" for m in mesajlar).encode("utf-8")).hexdigest()


def sizinti_denetleyici(altin_cozum: str) -> Callable[[list[dict], list[str]], None]:
    """Çalışma anı sızıntı assert'i (rakip_kos.py kuralının debate hâli). Şablon + soru iskeletinde '####' YOK; tam
    mesaj dizisinde altın çözüm metni YOK. Model içerikleri ('####' markdown başlığı olabilir) iskeletten çıkarılır."""
    altin = (altin_cozum or "").strip()

    def denetle(mesajlar: list[dict], model_parcalari: list[str]) -> None:
        metin = "\n".join(m["content"] for m in mesajlar)
        iskelet = metin
        for p in sorted((x for x in model_parcalari if x), key=len, reverse=True):
            iskelet = iskelet.replace(p, "")
        assert "####" not in iskelet, "SIZINTI: prompt iskeletinde '####'"
        assert not altin or altin not in metin, "SIZINTI: prompt'ta altın çözüm metni"
    return denetle


def _sirali(thunks):
    return [f() for f in thunks]


# ───────────────────────────── çağrı kaydı ─────────────────────────────
def _ajan_kaydi(j: int, t: int, seed: int, mesajlar: list[dict], s, gold, du_mesaji: str | None) -> dict:
    """s: llm_istemci.CagriSonucu (ya da aynı alanlara sahip sahte nesne)."""
    content = s.content or ""
    if s.hata:
        pz = {"pred": None, "dogru": False, "cikarma_kurali": "cagri_hatasi", "ham": None}
    else:
        pz = puanla(content, gold)
    ek = getattr(s, "ekstra", None) or {}
    return {
        "j": j, "t": t, "seed": seed, "content": content,
        "pred": pz["pred"], "dogru": bool(pz["dogru"]), "cikarma_kurali": pz["cikarma_kurali"], "ham": pz["ham"],
        "prompt_tokens": s.prompt_eval_count, "completion_tokens": s.eval_count, "finish_reason": s.done_reason,
        "kirpildi": s.done_reason == "length",
        "mesaj_sayisi": len(mesajlar), "prompt_sha1": mesaj_sha1(mesajlar),
        "du_mesaji": du_mesaji,                       # t ≥ 1: bu turda geçmişe eklenen Du mesajı (denetim için)
        "sure_sn": getattr(s, "sure_sn", None), "n_yeniden_deneme": getattr(s, "n_yeniden_deneme", 0),
        "hata": s.hata, "yanit_model": ek.get("yanit_model"), "yanit_id": ek.get("yanit_id"),
        "content_karakter": len(content),
    }


def _tur_kaydi(t: int, ajanlar: list[dict], gold) -> dict:
    predler = [a["pred"] for a in ajanlar]
    kc = cogunluk_oyu(predler)
    ob, ob_cevap = oybirligi(predler)
    return {"t": t, "ajanlar": ajanlar, "predler": predler, "karar_cogunluk": kc,
            "dogru_karar": dogru_mu(kc, gold), "oybirligi": ob, "oybirligi_cevap": ob_cevap,
            "bolunme": bolunme(predler)}


# ───────────────────────────── problem akışı ─────────────────────────────
def problem_kos(soru: str, gold, S: int, R: int, cagir: Callable, sizinti: Callable,
                eszamanli: Callable = _sirali) -> dict:
    """Bir problemin tam H01 akışı. cagir(mesajlar, seed) → CagriSonucu. gold yalnız puanlamada kullanılır; hiçbir
    prompt fonksiyonuna verilmez. Dönüş: {"turlar": [...], "karar_cogunluk_t{t}", "dogru_t{t}", ...}."""
    if not (1 <= R <= 3):
        raise ValueError("R ∈ {1,2,3}")
    gecmis: list[list[dict]] = [list(cot_mesajlari(soru)) for _ in range(N_AJAN)]
    turlar: list[dict] = []

    def tek(j: int, t: int, du_mesaji: str | None, model_parcalari: list[str]) -> dict:
        mesajlar = [dict(m) for m in gecmis[j]]          # bu çağrının girdisi (anlık kopya)
        sizinti(mesajlar, model_parcalari)
        sd = seed_hesapla(S, t, j)
        s = cagir(mesajlar, sd)
        return _ajan_kaydi(j, t, sd, mesajlar, s, gold, du_mesaji)

    for t in range(0, R + 1):
        du_mesajlari: list[str | None] = [None] * N_AJAN
        parcalar: list[list[str]] = [[] for _ in range(N_AJAN)]
        if t >= 1:
            onceki = turlar[t - 1]["ajanlar"]
            for j in range(N_AJAN):
                digerleri = [onceki[k]["content"] for k in range(N_AJAN) if k != j]     # kendi cevabı HARİÇ, artan k
                m = du_tartisma_mesaji(soru, digerleri)
                gecmis[j].append(m)
                du_mesajlari[j] = m["content"]
                parcalar[j] = [a["content"] for tur in turlar for a in tur["ajanlar"]]  # geçmişteki TÜM model içeriği
        ajanlar = eszamanli([(lambda j=j: tek(j, t, du_mesajlari[j], parcalar[j])) for j in range(N_AJAN)])
        for j, a in enumerate(ajanlar):
            gecmis[j].append({"role": "assistant", "content": a["content"]})
        turlar.append(_tur_kaydi(t, ajanlar, gold))

    out = {"turlar": turlar}
    for t, tur in enumerate(turlar):
        out[f"karar_cogunluk_t{t}"] = tur["karar_cogunluk"]
        out[f"dogru_t{t}"] = tur["dogru_karar"]
    out["karar"] = turlar[1]["karar_cogunluk"]                 # ANA KARAR (Du rounds=2 → t=1)
    out["dogru"] = turlar[1]["dogru_karar"]
    return out


# ───────────────────────────── kayıt denetimi (yeniden kurma) ─────────────────────────────
def gecmisi_yeniden_kur(soru: str, kayit: dict, j: int, t: int) -> list[dict]:
    """Kayıttan ajan j'nin tur-t çağrısının girdi mesaj dizisini yeniden üretir (tam geçmiş)."""
    m = list(cot_mesajlari(soru))
    for u in range(t):
        m.append({"role": "assistant", "content": kayit["turlar"][u]["ajanlar"][j]["content"]})
        onceki = kayit["turlar"][u]["ajanlar"]
        m.append(du_tartisma_mesaji(soru, [onceki[k]["content"] for k in range(N_AJAN) if k != j]))
    return m


def kayit_denetle(soru: str, kayit: dict) -> list[str]:
    """H01 mekanik öldürme kuralı denetimi (kayıt): her t ≥ 1 çağrısında (a) girdi = tam geçmiş (sha1 eşleşmesi),
    (b) Du mesajı diğer iki ajanın tur-(t−1) content'ini artan sırayla TAM içeriyor, (c) kendi tur-(t−1) content'i
    "diğer" olarak verilmemiş (kendi content'i bir diğerininkiyle birebir aynıysa (c) sınanamaz, atlanır),
    (d) seed formülü. Dönüş: hata listesi (boş = temiz)."""
    hatalar = []
    S = kayit.get("seed_S")
    for t, tur in enumerate(kayit["turlar"]):
        for j, a in enumerate(tur["ajanlar"]):
            if S is not None and a["seed"] != seed_hesapla(S, t, j):
                hatalar.append(f"t{t} j{j}: seed {a['seed']} ≠ formül")
            beklenen = gecmisi_yeniden_kur(soru, kayit, j, t)
            if mesaj_sha1(beklenen) != a["prompt_sha1"]:
                hatalar.append(f"t{t} j{j}: girdi geçmişi kayıttan yeniden kurulamadı (sha1 farklı)")
            if t == 0:
                if a.get("du_mesaji") is not None or a["mesaj_sayisi"] != 1:
                    hatalar.append(f"t0 j{j}: tur-0 girdisi tek cot-v1 mesajı değil")
                continue
            onceki = kayit["turlar"][t - 1]["ajanlar"]
            dm = a.get("du_mesaji") or ""
            if dm != beklenen[-1]["content"]:
                hatalar.append(f"t{t} j{j}: kayıtlı Du mesajı yeniden kurulandan farklı")
            digerleri = [onceki[k]["content"] for k in range(N_AJAN) if k != j]
            # bağımsız (şablon sabitlerinden) beklenen metin: önek + diğerlerinin blokları (artan k) + sonek
            bagimsiz = (DU_ONEK + "".join(DU_AJAN_BLOGU.replace("{}", c, 1) for c in digerleri)
                        + DU_SONEK.replace("{}", soru, 1))
            if dm != bagimsiz:
                hatalar.append(f"t{t} j{j}: Du mesajı (önek + diğer iki blok + sonek) biçimine uymuyor")
            for k, c in zip([k for k in range(N_AJAN) if k != j], digerleri):
                if ("One agent solution: ```" + c + "```") not in dm:
                    hatalar.append(f"t{t} j{j}: ajan {k}'nın tur-{t - 1} content'i mesajda eksik")
            if dm.count("\n\n One agent solution: ```") < N_AJAN - 1:
                hatalar.append(f"t{t} j{j}: Du mesajında ajan bloğu < {N_AJAN - 1}")
            kendi = onceki[j]["content"]
            if kendi and kendi in dm and not any(kendi in d for d in digerleri):
                hatalar.append(f"t{t} j{j}: kendi tur-{t - 1} content'i 'diğer' olarak verilmiş")
            if a["mesaj_sayisi"] != 1 + 2 * t:
                hatalar.append(f"t{t} j{j}: mesaj sayısı {a['mesaj_sayisi']} ≠ {1 + 2 * t} (tam geçmiş değil)")
    return hatalar


# ───────────────────────────── özet metrikler (saf; kayıttan) ─────────────────────────────
def _oran(pay, payda):
    return round(pay / payda, 4) if payda else None


def _ort(x):
    x = list(x)
    return round(sum(x) / len(x), 4) if x else None


def _adim_kovasi(n: int) -> str:
    return "adim_le2" if n <= 2 else ("adim_ge6" if n >= 6 else f"adim_{n}")


_BOLUNME_ANAHTAR = {"3/3": "3_3", "2/1": "2_1", "1/1/1": "1_1_1", "None'lu": "none_lu"}


def ozet_metrikler(satirlar: list[dict], R: int) -> dict:
    """predictions.jsonl satırlarından (problem başına) metrikler. Doğruluk anahtarları 'val_' önekli döner;
    test kipinde çağıran 'test_' önekine çevirir. ANA: val_accuracy = karar_cogunluk^1 doğruluğu."""
    n = len(satirlar)
    m: dict = {"n": n, "R": R}
    m["val_accuracy"] = _ort(int(s["dogru_t1"]) for s in satirlar)
    m["n_dogru"] = sum(int(s["dogru_t1"]) for s in satirlar)
    tum = [a for s in satirlar for tur in s["turlar"] for a in tur["ajanlar"]]
    for t in range(R + 1):
        tt = [s["turlar"][t] for s in satirlar]
        acc = _ort(int(x["dogru_karar"]) for x in tt)
        m[f"val_accuracy_tur{t}"] = acc
        m[f"val_acc_t{t}"] = acc
        m[f"val_accuracy_ajan_ort_tur{t}"] = _ort(int(a["dogru"]) for x in tt for a in x["ajanlar"])
        m[f"none_orani_tur{t}"] = _oran(sum(x["karar_cogunluk"] is None for x in tt), n)
        at = [a for x in tt for a in x["ajanlar"]]
        m[f"n_kirpildi_t{t}"] = sum(bool(a["kirpildi"]) for a in at)
        m[f"kirpildi_orani_t{t}"] = _oran(m[f"n_kirpildi_t{t}"], len(at))
        m[f"none_orani_ajan_t{t}"] = _oran(sum(a["pred"] is None for a in at), len(at))
        m[f"oybirligi_orani_t{t}"] = _oran(sum(bool(x["oybirligi"]) for x in tt), n)
        m[f"token_per_problem_t{t}"] = _ort(sum((a["prompt_tokens"] or 0) + (a["completion_tokens"] or 0)
                                                for a in x["ajanlar"]) for x in tt)
        m[f"ort_girdi_token_t{t}"] = _ort(a["prompt_tokens"] or 0 for a in at)
        m[f"ort_cikti_token_t{t}"] = _ort(a["completion_tokens"] or 0 for a in at)
    m["none_orani"] = m["none_orani_tur1"]                       # son (ana) karar None oranı — öldürme kuralı
    m["none_orani_ajan"] = _oran(sum(a["pred"] is None for a in tum), len(tum))
    m["kirpildi_orani"] = _oran(sum(bool(a["kirpildi"]) for a in tum), len(tum))
    m["abs_fark_t1_t0"] = round(abs(m["val_accuracy_tur1"] - m["val_accuracy_tur0"]), 4) if n else None
    m["val_oracle"] = _ort(int(any(a["dogru"] for a in (x for tur in s["turlar"] for x in tur["ajanlar"])))
                           for s in satirlar)
    # bölünme (tur-0) dağılımı
    for ad, k in _BOLUNME_ANAHTAR.items():
        m[f"n_bolunme_t0_{k}"] = sum(s["turlar"][0]["bolunme"] == ad for s in satirlar)
    # C→W / W→C: karar düzeyi (t → t+1) ve ajan düzeyi (oybirliği / bölünmüş dilim ayrı)
    for t in range(R):
        a_, b_ = f"t{t}", f"t{t + 1}"
        m[f"cw_karar_{a_}_{b_}"] = sum(s[f"dogru_t{t}"] and not s[f"dogru_t{t + 1}"] for s in satirlar)
        m[f"wc_karar_{a_}_{b_}"] = sum((not s[f"dogru_t{t}"]) and s[f"dogru_t{t + 1}"] for s in satirlar)
        for dilim in ("tum", "oybirligi", "bolunmus"):
            cw = cp = wc = wp = 0
            for s in satirlar:
                ob0 = bool(s["turlar"][0]["oybirligi"])
                if (dilim == "oybirligi" and not ob0) or (dilim == "bolunmus" and ob0):
                    continue
                for x, y in zip(s["turlar"][t]["ajanlar"], s["turlar"][t + 1]["ajanlar"]):
                    if x["dogru"]:
                        cp += 1; cw += int(not y["dogru"])
                    else:
                        wp += 1; wc += int(y["dogru"])
            m[f"cw_ajan_{a_}_{b_}_{dilim}_n"], m[f"cw_ajan_{a_}_{b_}_{dilim}_payda"] = cw, cp
            m[f"wc_ajan_{a_}_{b_}_{dilim}_n"], m[f"wc_ajan_{a_}_{b_}_{dilim}_payda"] = wc, wp
    # uyum (t=1): modal benimseme ve azınlık uyumu (Bertalanič & Fortuna 2026 tanımı)
    for t in range(1, R + 1):
        uy = uy_n = az = az_n = 0
        for s in satirlar:
            onc = s["turlar"][t - 1]["ajanlar"]
            modal = cogunluk_oyu([a["pred"] for a in onc])
            if modal is None:
                continue
            for x, y in zip(onc, s["turlar"][t]["ajanlar"]):
                benim = _r6(y["pred"]) == modal
                uy += int(benim); uy_n += 1
                if _r6(x["pred"]) != modal:
                    az += int(benim); az_n += 1
        m[f"uyum_orani_t{t}"], m[f"uyum_payda_t{t}"] = _oran(uy, uy_n), uy_n
        m[f"azinlik_uyum_orani_t{t}"], m[f"azinlik_uyum_payda_t{t}"] = _oran(az, az_n), az_n
    # maliyet
    m["n_cagri_kayit"] = len(tum)
    m["cagri_per_problem"] = round(len(tum) / n, 3) if n else None
    m["cagri_per_problem_ana"] = round(sum(len(s["turlar"][t]["ajanlar"]) for s in satirlar for t in (0, 1)) / n, 3) if n else None
    gir = [sum(a["prompt_tokens"] or 0 for tur in s["turlar"] for a in tur["ajanlar"]) for s in satirlar]
    cik = [sum(a["completion_tokens"] or 0 for tur in s["turlar"] for a in tur["ajanlar"]) for s in satirlar]
    ana = [sum((a["prompt_tokens"] or 0) + (a["completion_tokens"] or 0) for tur in s["turlar"][:2] for a in tur["ajanlar"])
           for s in satirlar]
    m["girdi_token_per_problem"], m["cikti_token_per_problem"] = _ort(gir), _ort(cik)
    m["token_per_problem"] = _ort(x + y for x, y in zip(gir, cik))
    m["token_per_problem_ana"] = _ort(ana)
    m["toplam_girdi_token_kayit"], m["toplam_cikti_token_kayit"] = sum(gir), sum(cik)
    ct = [a["completion_tokens"] or 0 for a in tum]
    pt = [a["prompt_tokens"] or 0 for a in tum]
    m["maks_cikti_token"] = max(ct) if ct else None
    m["maks_girdi_token"] = max(pt) if pt else None
    m["cikti_tok_gt1000_orani"] = _oran(sum(x > 1000 for x in ct), len(ct))
    # CoT (baseline seed S) ile eşleştirilmiş (yalnız eşleşen id'ler)
    es = [s for s in satirlar if s.get("cot_eslesik_dogru") is not None]
    m["n_cot_eslesik"] = len(es)
    if es:
        m["val_cot_eslesik_accuracy"] = _ort(int(s["cot_eslesik_dogru"]) for s in es)
        m["val_delta_vs_cot_eslesik"] = round(_ort(int(s["dogru_t1"]) for s in es) - m["val_cot_eslesik_accuracy"], 4)
        m["mcnemar_b_wc_vs_cot"] = sum((not s["cot_eslesik_dogru"]) and s["dogru_t1"] for s in es)
        m["mcnemar_c_cw_vs_cot"] = sum(s["cot_eslesik_dogru"] and not s["dogru_t1"] for s in es)
    # alt gruplar (ana karar doğruluğu)
    ag: dict = {}
    for s in satirlar:
        ag.setdefault(_adim_kovasi(s.get("n_steps") or 0), []).append(int(s["dogru_t1"]))
        ag.setdefault("bolunme_t0_" + _BOLUNME_ANAHTAR[s["turlar"][0]["bolunme"]], []).append(int(s["dogru_t1"]))
    m["alt_grup"] = {k: round(sum(v) / len(v), 4) for k, v in sorted(ag.items())}
    return m
