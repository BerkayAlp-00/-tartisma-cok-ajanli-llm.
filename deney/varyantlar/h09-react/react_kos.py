#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
react_kos.py — H09 (EK KOL a2): tek ajan, sıfır-örnekli LangChain "zero-shot-react" döngüsü + güvenli hesap makinesi aracı,
en çok 6 iterasyon + 1 "generate" çağrısı. Kart: hipotezler/H09-react.md (bağlayıcı); protokol notlar/on-kayit-ek.md v1.1 §11.

Ebeveynden (CoT, scripts/rakip_kos.py) fark: tek çağrılı Kojima istemi yerine LangChain `ZeroShotAgent` + `AgentExecutor`
döngüsünün portu (yöntem paketi: §1 şablon, §2 Calculator, §3 döngü). Soru metni ve BICIM_TALIMATI (CoT ile bayt eşit), model,
örnekleme, max_tokens, sistem prompt'u (yok), istemci (llm_istemci.py, DEĞİŞTİRİLMEDİ) ve çıkarıcı (degerlendir.cevap_cikar)
CoT ile aynıdır. rakip_kos.py, promptlar.py, llm_istemci.py, degerlendir.py, k5_test_sarmal.py yalnız İMPORT edilir.

Döngü (kart §3; LangChain AgentExecutor portu):
  * iterasyon i = 0..5: mesaj = şablon({input}) + scratchpad; 1 LLM çağrısı (seed 300000 + 1000·S + i).
    Ham çıktı STOP dizilerinin ("\\nObservation:", "\\n\\tObservation:") İLK geçtiği yerde kesilir (API stop'u yok; stop
    taklidi) → log. log, MRKLOutputParser portuyla ayrıştırılır:
      finish → çıktı O, döngü biter (parse_finish) · eylem Calculator → gözlem = hesap_makinesi(girdi) · başka eylem →
      InvalidTool gözlemi · ayrıştırma hatası → LangChain handle_parsing_errors=True gözlemi.
    Ayrıştırma hatası ve geçersiz araç da birer iterasyondur. scratchpad += log + "\\nObservation: " + gözlem + "\\nThought:".
  * 6 iterasyonda AgentFinish yoksa early_stopping_method="generate": scratchpad + GENERATE_EKI ile 1 ek çağrı (seed i=6);
    ayrıştırma AgentFinish verirse generate_finish (o metin), aksi hâlde generate_ham (kesilmiş tam çıktı).
  * Son karar: pred = degerlendir.cevap_cikar(O) (gözlemler O'ya GİRMEZ); kural adı "<çıkış yolu>:<kural>".
  * Kalıcı API hatası (istemci 6 yeniden denemeden sonra) → problem kaydı `hata` ile yazılır, pred None; birleştirmede
    "tamamlanmamış" sayılır ve K5 §6.1 kurtarmasıyla (--ids, aynı seed) yeniden koşulur.
  * Problem kaydı, problemin bütün çağrıları bitince TEK SEFERDE yazılır (on-kayit-ek §11.5).
Problemler paralel (--paralel), problem içi çağrılar sıralı. Hız sınırı istemcide (MISTRAL_RPM).

Kart uygulama notları (sapma değil, beyan): (1) ayrıştırma hatasının scratchpad'e giden `log`'u = kesilmiş ham metin (kart §3
"log = kesilmiş metin"); LangChain send_to_llm=False dalında log'a str(e) koyar (hata öneki + langchain_core sürümüne bağlı
metin) — kart tanımı uygulandı. (2) generate çağrısında ayrıştırıcı istisnası LangChain'de yürütücüyü düşürür; burada
generate_ham sayılır (kart §3 "bulunmazsa kesilmiş tam çıktı"). (3) Final Answer + eylem, Final Answer önce, "\\n\\n" yok →
metin sonuna kadar (kart §3(a) sapması: LangChain'in [:-1] kusuru taşınmaz).

Kullanım (cwd = WS; kuyruk satırları k5_test_sarmal içinden):
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h09-react/react_kos.py --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h09-react/react_kos.py --split val300 --seed 0 --limit 40 --out {RUN_DIR}
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h09-react/react_kos.py --split test1319 --seed 0 --limit 40 \\
      --test-kilidi-ac --out {RUN_DIR}
Çıkış: 0 tamam · 2 kilit/argüman/kaynak/öz-test/seed çakışması · 3 API ön kontrol · 4 kalıcı çağrı hatası · 5 kayıt denetimi.
Test kipinde doğruluk türevleri YALNIZ test_kilitli.json'a; metrics.json/progress.json/stdout doğruluk taşımaz.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
for _p in (str(WS / "scripts"), str(BURASI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import llm_istemci as LI  # noqa: E402
import promptlar as P  # noqa: E402
from degerlendir import DEGERLENDIRICI_SURUM, cevap_cikar, dogru_mu  # noqa: E402
import hesap_makinesi as HM  # noqa: E402
import react_istem as RI  # noqa: E402

KOS_SURUM = "h09-react-kos-v1"
SEED_TABANI = 300000
SPLITLER = {"smoke20": WS / "data/splits/smoke20.jsonl", "val300": WS / "data/splits/val300.jsonl",
            "test1319": WS / "data/splits/test1319.jsonl"}
TEST_SPLITLERI = {"test1319"}
TEST_KILIT_DOSYASI = WS / "sonuclar" / "K5_TEST_KILIDI_ACIK"
KILITLI_BETIKLER = ("scripts/llm_istemci.py", "scripts/promptlar.py", "scripts/degerlendir.py", "scripts/k5_test_sarmal.py")
CIHAZ = f"Mistral API {LI.MODEL}; istemci CPU"
COT_KAYIT = {("smoke20", 0): "runs/20261020-155342_baseline-duman_s0",
             ("val300", 0): "runs/20261020-155536_baseline_s0",
             ("val300", 1): "runs/20261020-155711_baseline_s1",
             ("val300", 2): "runs/20261020-155855_baseline_s2"}
COT_SHA1 = "73476251ec553eddd1f3168b26e8ae1c9b796520"
CIKIS_YOLLARI = ("parse_finish", "generate_finish", "generate_ham", "api_hatasi")


def seed_react(S: int, i: int) -> int:
    if not 0 <= S <= 99:
        raise ValueError(f"S={S} ReAct seed ad alanı dışı (0..99)")
    if not 0 <= i <= RI.MAX_ITERASYON:
        raise ValueError(f"i={i} çağrı sırası 0..{RI.MAX_ITERASYON} dışı")
    return SEED_TABANI + 1000 * S + i


def sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def atomik_yaz(yol: Path, veri, jsonl: bool = False):
    tmp = yol.with_suffix(yol.suffix + ".react.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        if jsonl:
            for r in veri:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        else:
            f.write(json.dumps(veri, ensure_ascii=False, indent=2))
    os.replace(tmp, yol)


# ───────────────────────────── stop taklidi + ayrıştırıcı (MRKLOutputParser portu) ─────────────────────────────
def stop_kes(metin: str | None) -> tuple[str, bool, int]:
    """Ham çıktıyı STOP dizilerinin İLK geçtiği konumda keser (dizi dahil edilmez). Dönüş: (log, kesildi, atılan karakter)."""
    metin = metin or ""
    konumlar = [k for k in (metin.find(s) for s in RI.STOP) if k >= 0]
    if not konumlar:
        return metin, False, 0
    k = min(konumlar)
    return metin[:k], True, len(metin) - k


def ayristir(text: str) -> dict:
    """MRKLOutputParser.parse portu (pinli). Dönüş: {"tur": finish|eylem|hata, ...}. AgentExecutor handle_parsing_errors=True:
    send_to_llm=True dallarında gözlem = e.observation; diğerlerinde "Invalid or incomplete response"."""
    FA = RI.FINAL_ANSWER_ACTION
    includes_answer = FA in text
    m = re.search(RI.EYLEM_REGEX, text, re.DOTALL)
    if m and includes_answer:
        if text.find(FA) < text.find(m.group(0)):
            bas = text.find(FA) + len(FA)
            son = text.find("\n\n", bas)
            cikti = text[bas:son] if son != -1 else text[bas:]      # kart §3(a) sapması: [:-1] kusuru taşınmaz
            return {"tur": "finish", "cikti": cikti.strip(), "alt": "final_eylemden_once"}
        return {"tur": "hata", "gozlem": RI.HATA_GECERSIZ_YANIT, "hata_turu": "final_ve_eylem"}
    if m:
        eylem = m.group(1).strip()
        girdi = m.group(2).strip(" ")
        if girdi.startswith("SELECT ") is False:
            girdi = girdi.strip('"')
        return {"tur": "eylem", "eylem": eylem, "girdi": girdi}
    if includes_answer:
        return {"tur": "finish", "cikti": text.split(FA)[-1].strip(), "alt": "yalniz_final"}
    if not re.search(RI.EKSIK_ACTION_REGEX, text, re.DOTALL):
        return {"tur": "hata", "gozlem": RI.HATA_EKSIK_ACTION, "hata_turu": "eksik_action"}
    if not re.search(RI.EKSIK_INPUT_REGEX, text, re.DOTALL):
        return {"tur": "hata", "gozlem": RI.HATA_EKSIK_INPUT, "hata_turu": "eksik_action_input"}
    return {"tur": "hata", "gozlem": RI.HATA_GECERSIZ_YANIT, "hata_turu": "diger"}


# ───────────────────────────── tek problem: ajan döngüsü ─────────────────────────────
def _cagri_kaydi(i: int, sd: int, s) -> dict:
    ham = s.content or ""
    log, kesildi, atilan = stop_kes(ham) if s.hata is None else ("", False, 0)
    ct = s.eval_count or 0
    return {"i": i, "seed": sd, "ham_content": ham, "log": log, "obs_kesildi": kesildi, "atilan_karakter": atilan,
            "israf_cikti_token_tahmini": round(ct * atilan / len(ham), 1) if ham and atilan else 0.0,
            "finish_reason": s.done_reason, "prompt_tokens": s.prompt_eval_count, "completion_tokens": s.eval_count,
            "hata": s.hata, "sure_sn": s.sure_sn, "n_yeniden_deneme": s.n_yeniden_deneme,
            "yanit_model": (s.ekstra or {}).get("yanit_model"), "yanit_id": (s.ekstra or {}).get("yanit_id"),
            "adim_turu": None, "action": None, "action_input": None, "observation": None, "arac_hata_turu": None,
            "ayristirma_hata_turu": None, "arac_on_islenmis": None, "arac_deger": None}


def problem_coz(soru: str, S: int, llm) -> dict:
    """llm(mesajlar, seed) → CagriSonucu benzeri (content, prompt_eval_count, eval_count, done_reason, hata, sure_sn,
    n_yeniden_deneme, ekstra). Modele giden TEK alan `soru`'dur."""
    adimlar: list[tuple[str, str]] = []
    cagrilar: list[dict] = []
    O, cikis, hata = None, None, None
    for i in range(RI.MAX_ITERASYON):
        sd = seed_react(S, i)
        s = llm(RI.react_mesaji(soru, RI.scratchpad_kur(adimlar)), sd)
        c = _cagri_kaydi(i, sd, s)
        cagrilar.append(c)
        if s.hata is not None:
            c["adim_turu"] = "api_hatasi"
            hata, cikis = s.hata, "api_hatasi"
            break
        a = ayristir(c["log"])
        if a["tur"] == "finish":
            c["adim_turu"] = "finish"
            O, cikis = a["cikti"], "parse_finish"
            break
        if a["tur"] == "eylem":
            c["action"], c["action_input"] = a["eylem"], a["girdi"]
            if a["eylem"] == RI.ARAC_ADI:
                h = HM.hesapla_ayrintili(a["girdi"])
                c.update(adim_turu="arac", observation=h["gozlem"], arac_hata_turu=h["hata_turu"],
                         arac_on_islenmis=h["on_islenmis"], arac_deger=h["deger"])
            else:
                c.update(adim_turu="gecersiz_arac", observation=RI.gecersiz_arac_gozlemi(a["eylem"]))
        else:
            c.update(adim_turu="ayristirma_hatasi", observation=a["gozlem"], ayristirma_hata_turu=a["hata_turu"])
        adimlar.append((c["log"], c["observation"]))
    else:
        sd = seed_react(S, RI.MAX_ITERASYON)
        s = llm(RI.react_mesaji(soru, RI.scratchpad_kur(adimlar) + RI.GENERATE_EKI), sd)
        c = _cagri_kaydi(RI.MAX_ITERASYON, sd, s)
        c["adim_turu"] = "generate"
        cagrilar.append(c)
        if s.hata is not None:
            hata, cikis = s.hata, "api_hatasi"
        else:
            a = ayristir(c["log"])
            if a["tur"] == "finish":
                O, cikis = a["cikti"], "generate_finish"
            else:
                O, cikis = c["log"], "generate_ham"
            c["generate_ayristirma"] = a["tur"]
    arac = [c for c in cagrilar if c["adim_turu"] == "arac"]
    return {"cagrilar": cagrilar, "n_cagri": len(cagrilar), "n_arac": len(arac),
            "n_arac_hata": sum(c["arac_hata_turu"] is not None for c in arac),
            "n_gecerli_gozlem": sum(c["arac_hata_turu"] is None for c in arac),
            "n_ayristirma_hatasi": sum(c["adim_turu"] == "ayristirma_hatasi" for c in cagrilar),
            "n_gecersiz_arac": sum(c["adim_turu"] == "gecersiz_arac" for c in cagrilar),
            "generate_kullanildi": any(c["adim_turu"] == "generate" for c in cagrilar),
            "cikis_yolu": cikis, "final_output": O, "hata": hata}


def kayit_denetle(r: dict, k: dict, S: int) -> list[str]:
    """Kart öldürme kuralları (kayıt düzeyi): seed formülü, çağrı sayısı, tek-değişken bayt, sızıntı, doğru alanı."""
    hata = []
    cg = r["cagrilar"]
    if [c["i"] for c in cg] != list(range(len(cg))) or any(int(c["seed"]) != seed_react(S, c["i"]) for c in cg):
        hata.append("seed formülü / çağrı sırası")
    if not 1 <= len(cg) <= RI.MAX_ITERASYON + 1:
        hata.append(f"çağrı sayısı {len(cg)} ∉ [1, 7]")
    if r["generate_kullanildi"] and (len(cg) != RI.MAX_ITERASYON + 1 or cg[-1]["adim_turu"] != "generate"):
        hata.append("generate yolu çağrı sayısı")
    if r["cikis_yolu"] not in CIKIS_YOLLARI:
        hata.append(f"çıkış yolu {r['cikis_yolu']}")
    cot = P.cot_mesajlari(k["question"])[0]["content"].replace(P.KOJIMA_TETIK + " ", "", 1)
    if RI.react_girdisi(k["question"]) != cot or not cot.endswith("\n\n" + P.BICIM_TALIMATI):
        hata.append("tek-değişken: {input} CoT'un soru+biçim kısmına bayt eşit değil")
    ilk = RI.react_mesaji(k["question"], "")
    metin = "\n".join(x["content"] for x in ilk)
    if len(ilk) != 1 or ilk[0]["role"] != "user" or "####" in metin or (k["answer"].strip() and k["answer"].strip() in metin):
        hata.append("SIZINTI / mesaj biçimi: istemde #### / altın çözüm ya da tek user mesajı değil")
    if dogru_mu(r["pred"], r["gold"]) != bool(r["dogru"]):
        hata.append("dogru alanı yeniden üretilemedi")
    return hata


# ───────────────────────────── yardımcılar ─────────────────────────────
def seed_cakisma_denetle(S_listesi=(0, 1, 2)) -> list[str]:
    """H09 API seed'leri (300000 + 1000·S + i, S ∈ 0..2, i ∈ 0..6) başka bir koşumun seed'iyle çakışıyor mu
    (tüm runs/*/{config,rakip_config,debate_config}.json; rakip n_ornek>1 → seed·1000+i; debate → 100000+1000S+...)."""
    h09 = {seed_react(S, i) for S in S_listesi for i in range(RI.MAX_ITERASYON + 1)}
    out = []
    for d in sorted((WS / "runs").glob("*/")):
        if "h09-react" in d.name:
            continue
        for ad in ("rakip_config.json", "debate_config.json", "config.json"):
            p = d / ad
            if not p.exists():
                continue
            try:
                c = json.loads(p.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                continue
            seedler = set()

            def gez(x, anahtar=""):
                if isinstance(x, dict):
                    for a, b in x.items():
                        gez(b, a)
                elif isinstance(x, list):
                    for b in x:
                        gez(b, anahtar)
                elif "seed" in anahtar.lower() and isinstance(x, (int, str)) and str(x).lstrip("-").isdigit():
                    seedler.add(int(x))
            gez(c)
            if ad == "rakip_config.json":
                a = c.get("arglar") or {}
                n = int(a.get("n_ornek", 1) or 1)
                if n > 1 and a.get("seed") is not None:
                    seedler |= {int(a["seed"]) * 1000 + i for i in range(n)}
            if ad == "debate_config.json":
                Sd = (c.get("arglar") or {}).get("seed")
                if Sd is not None and str(Sd).lstrip("-").isdigit():
                    seedler |= set(range(100000 + 1000 * int(Sd), 100000 + 1000 * int(Sd) + 1000))
            ck = seedler & h09
            if ck:
                out.append(f"{d.name}/{ad}: {sorted(ck)[:5]}")
    return out


def kilit_sha_denetle() -> list[str]:
    """Kilit dosyası varsa paylaşılan betiklerin sha256'ları kilittekiyle aynı olmalı (H09 bunları DEĞİŞTİRMEZ)."""
    if not TEST_KILIT_DOSYASI.exists():
        return []
    k = json.loads(TEST_KILIT_DOSYASI.read_text(encoding="utf-8")).get("sha256") or {}
    return [f"{b}: {sha256(WS / b)[:12]} ≠ kilit {str(k[b])[:12]}" for b in KILITLI_BETIKLER if b in k and sha256(WS / b) != k[b]]


def cot_eslesik(split: str, S: int) -> tuple[str | None, dict]:
    rel = COT_KAYIT.get((split, S))
    if rel is None and split in TEST_SPLITLERI:
        adaylar = sorted((WS / "runs").glob(f"*_cot-test_s{S}_birlesik"))
        rel = str(adaylar[-1].relative_to(WS)) if len(adaylar) == 1 else None
    if rel is None or not (WS / rel / "predictions.jsonl").exists():
        return None, {}
    d = {}
    for s in open(WS / rel / "predictions.jsonl", encoding="utf-8"):
        if s.strip():
            r = json.loads(s)
            d[r["id"]] = r
    return rel, d


def _yuzde(v: list, q: float):
    if not v:
        return None
    v = sorted(v)
    return v[max(0, int(q * len(v) + 0.999999) - 1)]


def adim_kovasi(n: int) -> str:
    return "adim_le2" if n <= 2 else ("adim_ge6" if n >= 6 else f"adim_{n}")


def metrikler(satirlar: list[dict], cot: dict) -> tuple[dict, dict]:
    """(mekanik, dogruluk). Mekanik anahtarların takma adları (toplam_*_orani) k5_test_sarmal MEKANIK_DESEN'ine uyar →
    test kipinde metrics.json'da kalır; doğruluk türevleri test kipinde YALNIZ test_kilitli.json'a."""
    n = len(satirlar)
    cg = [c for r in satirlar for c in r["cagrilar"]]
    nc = len(cg)
    arac = [c for c in cg if c["adim_turu"] == "arac"]
    cpp = [r["n_cagri"] for r in satirlar]
    gir = [sum(c["prompt_tokens"] or 0 for c in r["cagrilar"]) for r in satirlar]
    cik = [sum(c["completion_tokens"] or 0 for c in r["cagrilar"]) for r in satirlar]
    tok = [a + b for a, b in zip(gir, cik)]
    israf = sum(c["israf_cikti_token_tahmini"] for c in cg)
    mek = {"n": n, "n_cikti": n,
           "none_orani": round(sum(r["pred"] is None for r in satirlar) / n, 4), "n_none": sum(r["pred"] is None for r in satirlar),
           "kirpildi_orani": round(sum(c["finish_reason"] == "length" for c in cg) / nc, 4) if nc else 0.0,
           "n_kirpildi": sum(c["finish_reason"] == "length" for c in cg),
           "n_cagri_kayit": nc, "cagri_per_problem": round(nc / n, 3), "medyan_cagri_per_problem": statistics.median(cpp),
           "p90_cagri_per_problem": _yuzde(cpp, 0.90), "p95_cagri_per_problem": _yuzde(cpp, 0.95), "maks_cagri_per_problem": max(cpp),
           "token_per_problem": round(sum(tok) / n, 1), "girdi_token_per_problem": round(sum(gir) / n, 1),
           "cikti_token_per_problem": round(sum(cik) / n, 1), "medyan_token_per_problem": statistics.median(tok),
           "p90_token_per_problem": _yuzde(tok, 0.90), "p95_token_per_problem": _yuzde(tok, 0.95), "maks_token_per_problem": max(tok),
           "medyan_girdi_token_problem": statistics.median(gir), "p90_girdi_token_problem": _yuzde(gir, 0.90),
           "medyan_cikti_token_problem": statistics.median(cik), "p90_cikti_token_problem": _yuzde(cik, 0.90),
           "toplam_israf_cikti_token": round(israf, 1),
           "arac_kullanim_orani": round(sum(r["n_arac"] > 0 for r in satirlar) / n, 4),
           "gecerli_gozlem_problem_orani": round(sum(r["n_gecerli_gozlem"] > 0 for r in satirlar) / n, 4),
           "arac_cagri_per_problem": round(len(arac) / n, 3),
           "arac_hata_orani": round(sum(c["arac_hata_turu"] is not None for c in arac) / len(arac), 4) if arac else 0.0,
           "gecersiz_arac_orani": round(sum(c["adim_turu"] == "gecersiz_arac" for c in cg) / nc, 4) if nc else 0.0,
           "ayristirma_hatasi_orani": round(sum(c["adim_turu"] == "ayristirma_hatasi" for c in cg) / nc, 4) if nc else 0.0,
           "adim_siniri_orani": round(sum(r["generate_kullanildi"] for r in satirlar) / n, 4),
           "finish_yok_orani": round(sum(r["cikis_yolu"] == "generate_ham" for r in satirlar) / n, 4),
           "obs_kesildi_orani": round(sum(c["obs_kesildi"] for c in cg) / nc, 4) if nc else 0.0,
           "boxed_final_orani": round(sum("\\boxed" in (r["final_output"] or "") for r in satirlar) / n, 4),
           "n_hata_problem": sum(r["hata"] is not None for r in satirlar),
           "n_kayit_denetim_hata": sum(len(r["kayit_denetim"]) for r in satirlar),
           "n_model_metninde_dortlu_diyez": sum("####" in (c["log"] or "") for c in cg)}
    for y in CIKIS_YOLLARI:
        mek[f"n_cikis_{y}"] = sum(r["cikis_yolu"] == y for r in satirlar)
    for t in ("sozdizimi", "izin_disi", "sifira_bolme", "sinir", "zaman"):
        mek[f"n_arac_hata_{t}"] = sum(c["arac_hata_turu"] == t for c in arac)
    for t in ("eksik_action", "eksik_action_input", "final_ve_eylem", "diger"):
        mek[f"n_ayristirma_{t}"] = sum(c["ayristirma_hata_turu"] == t for c in cg)
    mek["cagri_dagilimi"] = {str(k): cpp.count(k) for k in sorted(set(cpp))}
    # takma adlar (k5_test_sarmal MEKANIK_DESEN '^toplam_[a-z_]+$'; anlam: kayıttaki tüm çağrılar/problemler üzerinden oran)
    for a in ("arac_kullanim_orani", "arac_hata_orani", "gecersiz_arac_orani", "ayristirma_hatasi_orani", "adim_siniri_orani",
              "finish_yok_orani", "obs_kesildi_orani", "boxed_final_orani", "gecerli_gozlem_problem_orani"):
        mek[f"toplam_{a}"] = mek[a]
    # doğruluk türevleri
    dog = {"accuracy": round(sum(bool(r["dogru"]) for r in satirlar) / n, 4), "n_dogru": sum(bool(r["dogru"]) for r in satirlar)}
    gold_gozlem = [r for r in satirlar if any(c["arac_deger"] is not None and abs(float(c["arac_deger"]) - float(r["gold"])) < 1e-6
                                              for c in r["cagrilar"])]
    dog["gozlem_gold_karar_yanlis_n"] = sum(not r["dogru"] for r in gold_gozlem)
    dog["gozlem_gold_problem_n"] = len(gold_gozlem)
    for ad, alt in (("arac_kullanan", [r for r in satirlar if r["n_gecerli_gozlem"] > 0]),
                    ("gozlemsiz", [r for r in satirlar if r["n_gecerli_gozlem"] == 0]),
                    ("generate_dilimi", [r for r in satirlar if r["generate_kullanildi"]])):
        dog[f"accuracy_{ad}_kesifsel"] = round(sum(bool(r["dogru"]) for r in alt) / len(alt), 4) if alt else None
    es = [r for r in satirlar if r["id"] in cot]
    if es:
        dog["cot_eslesik_accuracy"] = round(sum(bool(cot[r["id"]]["dogru"]) for r in es) / len(es), 4)
        dog["delta_vs_cot_eslesik"] = round(sum(bool(r["dogru"]) for r in es) / len(es) - dog["cot_eslesik_accuracy"], 4)
        dog["mcnemar_b_wc_vs_cot"] = sum((not cot[r["id"]]["dogru"]) and bool(r["dogru"]) for r in es)
        dog["mcnemar_c_cw_vs_cot"] = sum(bool(cot[r["id"]]["dogru"]) and not r["dogru"] for r in es)
    kova: dict = {}
    for r in satirlar:
        kova.setdefault(adim_kovasi(r.get("n_steps") or 0), []).append(bool(r["dogru"]))
    dog["alt_grup"] = {k: round(sum(v) / len(v), 4) for k, v in sorted(kova.items())}
    return mek, dog


# ───────────────────────────── ana akış ─────────────────────────────
def main(argv=None, istemci=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=sorted(SPLITLER))
    ap.add_argument("--seed", type=int, required=True, help="S (0..2); API seed'i 300000 + 1000·S + i")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--ids", default=None)
    ap.add_argument("--paralel", type=int, default=LI.PARALEL, help="eşzamanlı PROBLEM sayısı (problem içi çağrılar sıralı)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-kilidi-ac", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    rd = Path(a.out)
    rd = rd.parent if rd.suffix == ".json" else rd
    rd.mkdir(parents=True, exist_ok=True)
    test_mi = a.split in TEST_SPLITLERI
    if test_mi and not (a.test_kilidi_ac and TEST_KILIT_DOSYASI.exists()):
        print(f"[react] RED: '{a.split}' KİLİTLİ. Gerekli: --test-kilidi-ac VE {TEST_KILIT_DOSYASI}", file=sys.stderr)
        return 2
    if a.offset < 0:
        print("[react] --offset ≥ 0 olmalı", file=sys.stderr)
        return 2
    # ── koşum öncesi denetimler (kart öldürme kuralları: şablon bayt, hesap makinesi öz-testi, seed, kilitli betikler) ──
    try:
        sd0 = seed_react(a.seed, 0)
        kim = RI.react_kimligi()
    except ValueError as e:
        print(f"[react] RED: {e}", file=sys.stderr)
        return 2
    red = RI.kaynak_listesi_dogrula() + [f"hesap makinesi öz-testi: {x}" for x in HM.oz_test()]
    if P.prompt_kimligi("cot")["sha1"] != COT_SHA1:
        red.append("cot-v1 şablonu değişmiş")
    red += [f"seed çakışması: {x}" for x in seed_cakisma_denetle()]
    red += [f"kilitli betik değişmiş: {x}" for x in kilit_sha_denetle()]
    if red:
        print("[react] RED (koşum başlamaz): " + " | ".join(red), file=sys.stderr)
        atomik_yaz(rd / "on_kontrol_hata.json", {"hata": red, "zaman": datetime.now().isoformat()})
        return 2
    # ── veri: modele giden TEK alan question; gold/answer yalnız puanlama/denetim ──
    yol = SPLITLER[a.split]
    kayitlar = [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]
    if a.ids:
        by = {k["id"]: k for k in kayitlar}
        kayitlar = [by[i.strip()] for i in a.ids.split(",") if i.strip() in by]
    kayitlar = kayitlar[a.offset:]
    if a.limit:
        kayitlar = kayitlar[:a.limit]
    if not kayitlar:
        print("[react] seçilen problem yok", file=sys.stderr)
        return 2
    for k in kayitlar:
        ilk = "\n".join(x["content"] for x in RI.react_mesaji(k["question"], ""))
        if "####" in ilk or k["answer"].strip() in ilk:
            print(f"[react] RED: SIZINTI {k['id']} istemde altın cevap", file=sys.stderr)
            return 2
    # ── istemci + ön kontrol ──
    try:
        ist = istemci if istemci is not None else LI.LLMIstemci(num_predict=LI.NUM_PREDICT, paralel=a.paralel)
        sunucu = ist.on_kontrol()
    except LI.OnKontrolHatasi as e:
        print(f"[react] ÖN KONTROL BAŞARISIZ: {e}", file=sys.stderr)
        atomik_yaz(rd / "on_kontrol_hata.json", {"hata": str(e), "zaman": datetime.now().isoformat()})
        return 3
    cot_rel, cot = cot_eslesik(a.split, a.seed)
    cfg = {"betik": "varyantlar/h09-react/react_kos.py", "betik_sha256": sha256(Path(__file__).resolve()), "kos_surum": KOS_SURUM,
           "arglar": vars(a), "split_dosyasi": str(yol.relative_to(WS)), "split_sha256": sha256(yol), "n_problem": len(kayitlar),
           "ilk_id": kayitlar[0]["id"], "son_id": kayitlar[-1]["id"],
           "istemci": {**LI.istemci_yapilandirmasi(num_predict=LI.NUM_PREDICT), "ornekleme": dict(ist.ornekleme)},
           "prompt": {x: v for x, v in kim.items() if x != "kaynak"}, "kaynak": kim["kaynak"],
           "degerlendirici": DEGERLENDIRICI_SURUM, "sunucu": sunucu, "cihaz": CIHAZ, "kart": "hipotezler/H09-react.md",
           "seed_S": a.seed, "api_seed_ilk": sd0,
           "seed_kurali": "seed_react(S, i) = 300000 + 1000·S + i; i = problem içi çağrı sırası 0..6 (6 = generate)",
           "max_iterasyon": RI.MAX_ITERASYON, "early_stopping_method": "generate", "stop_taklidi": RI.STOP,
           "hesap_makinesi": {"surum": HM.HESAP_SURUM, "sha256": sha256(BURASI / "hesap_makinesi.py"),
                              "girdi_maks": HM.GIRDI_MAKS, "us_maks": HM.US_MAKS, "taban_maks": HM.TABAN_MAKS,
                              "ara_maks": HM.ARA_MAKS, "zaman_siniri_sn": HM.ZAMAN_SINIRI_SN},
           "betik_sha256_ek": {b: sha256(BURASI / b) for b in ("react_istem.py", "hesap_makinesi.py")},
           "paylasilan_sha256": {b: sha256(WS / b) for b in KILITLI_BETIKLER},
           "cot_sablon_sha1": P.prompt_kimligi("cot")["sha1"], "cot_eslesik_run": cot_rel,
           "degisen_tek_sey": "CoT tek çağrı (Kojima) → LangChain zero-shot-react döngüsü + Calculator (≤6 iterasyon + generate)",
           "baslangic": datetime.now().isoformat()}
    atomik_yaz(rd / "react_config.json", cfg)
    print(f"[react] {KOS_SURUM} split={a.split} S={a.seed} n={len(kayitlar)} şablon={kim['sha1'][:12]} "
          f"paralel={a.paralel} rpm={LI.RPM_SINIRI}", flush=True)
    # ── koşum ──
    toplam = len(kayitlar)
    atomik_yaz(rd / "progress.json", {"adim": 0, "toplam": toplam, "tamamlanan": 0})
    sira = {k["id"]: j for j, k in enumerate(kayitlar)}
    satirlar = []
    say = {"none": 0, "kirp": 0, "hata": 0, "cagri": 0, "arac": 0, "arac_hata": 0, "ayr": 0, "gen": 0, "dogru": 0}

    def isle(k):
        t1 = time.time()
        r = problem_coz(k["question"], a.seed, lambda m, s: ist.sohbet(m, s))
        return k, r, round(time.time() - t1, 2)
    kismi = rd / "predictions.partial.jsonl"
    with open(kismi, "w", encoding="utf-8") as fp, ThreadPoolExecutor(max_workers=max(1, a.paralel)) as ex:
        for f in as_completed([ex.submit(isle, k) for k in kayitlar]):
            k, r, sure = f.result()
            c = cevap_cikar(r["final_output"]) if r["hata"] is None else None
            pred = c.pred if c else None
            sat = {"id": k["id"], "gold": k["gold"], "n_steps": k.get("n_steps"), "split": a.split, "seed_S": a.seed,
                   **r, "pred": pred, "dogru": dogru_mu(pred, k["gold"]),
                   "cikarma_kurali": f"{r['cikis_yolu']}:{c.kural if c else 'cagri_hatasi'}", "ham": c.ham if c else None,
                   "cot_eslesik_dogru": (bool(cot[k["id"]]["dogru"]) if k["id"] in cot else None),
                   "prompt_sha1": sha1(json.dumps(RI.react_mesaji(k["question"], ""), ensure_ascii=False, sort_keys=True)),
                   "prompt_tokens": sum(x["prompt_tokens"] or 0 for x in r["cagrilar"]),
                   "completion_tokens": sum(x["completion_tokens"] or 0 for x in r["cagrilar"]),
                   "kirpildi": any(x["finish_reason"] == "length" for x in r["cagrilar"]), "sure_sn": sure}
            sat["kayit_denetim"] = kayit_denetle(sat, k, a.seed)
            satirlar.append(sat)
            fp.write(json.dumps(sat, ensure_ascii=False) + "\n"); fp.flush()  # noqa: E702
            say["none"] += int(pred is None); say["kirp"] += sum(x["finish_reason"] == "length" for x in r["cagrilar"])  # noqa: E702
            say["hata"] += sum(x["hata"] is not None for x in r["cagrilar"]); say["cagri"] += r["n_cagri"]  # noqa: E702
            say["arac"] += r["n_arac"]; say["arac_hata"] += r["n_arac_hata"]; say["ayr"] += r["n_ayristirma_hatasi"]  # noqa: E702
            say["gen"] += int(r["generate_kullanildi"]); say["dogru"] += int(sat["dogru"])  # noqa: E702
            j = len(satirlar)
            pr = {"adim": j, "toplam": toplam, "tamamlanan": j, "none": say["none"], "kirpildi": say["kirp"],
                  "n_hata": say["hata"], "n_cagri": say["cagri"], "cagri_per_problem": round(say["cagri"] / j, 3),
                  "arac_hata_orani": round(say["arac_hata"] / say["arac"], 4) if say["arac"] else 0.0,
                  "ayristirma_hatasi_orani": round(say["ayr"] / say["cagri"], 4) if say["cagri"] else 0.0,
                  "adim_siniri": say["gen"], "gecen_sn": round(time.time() - t0, 1)}
            if not test_mi:
                pr["val_accuracy"] = round(say["dogru"] / j, 4)
            atomik_yaz(rd / "progress.json", pr)
            if j % 25 == 0 or j == toplam:
                print(f"[react] {j}/{toplam} " + ("" if test_mi else f"acc={say['dogru'] / j:.3f} ")
                      + f"çağrı/problem={say['cagri'] / j:.2f} araç_hata={pr['arac_hata_orani']} ayr_hata={pr['ayristirma_hatasi_orani']} "
                      f"adım_sınırı={say['gen']} none={say['none']} kırpıldı={say['kirp']} hata={say['hata']} {time.time() - t0:.0f}s", flush=True)
    satirlar.sort(key=lambda r: sira[r["id"]])
    atomik_yaz(rd / "predictions.jsonl", satirlar, jsonl=True)
    kismi.unlink(missing_ok=True)
    duvar = round(time.time() - t0, 1)
    sy = ist.sayaclar()
    ist.kapat()
    # ── metrikler ──
    mek, dog = metrikler(satirlar, cot)
    m = {"split": a.split, "seed": a.seed, "offset": a.offset, **mek,
         "n_cagri": sy["n_cagri"], "n_yeniden_deneme": sy["n_yeniden_deneme"], "n_429": sy.get("n_429", 0),
         "n_hata": sy["n_hata"], "n_model_uyumsuz": sy.get("n_model_uyumsuz", 0),
         "toplam_girdi_token": sy["toplam_girdi_token"], "toplam_cikti_token": sy["toplam_cikti_token"],
         "toplam_token": sy["toplam_girdi_token"] + sy["toplam_cikti_token"],
         "egitim_sure_sn": duvar, "duvar_sure_sn": duvar, "cagri_per_dk": round(sy["n_cagri"] / duvar * 60, 1) if duvar else None,
         "model": LI.MODEL, "model_digest": sunucu.get("model_digest"), "temperature": ist.ornekleme.get("temperature"),
         "top_p": ist.ornekleme.get("top_p"), "num_predict": LI.NUM_PREDICT, "paralel": a.paralel, "rpm_siniri": LI.RPM_SINIRI,
         "prompt_sha1": kim["sha1"], "prompt_surum": kim["surum"], "prompt_sha1_arac_girdi_tanimi": kim["kaynak"]["arac_girdi_tanimi_sha1"],
         **{"prompt_sha1_kaynak_" + re.sub(r"[^a-z0-9_]", "_", x[:-3]): v["sha1"] for x, v in kim["kaynak"]["dosyalar"].items()},
         "degerlendirici": DEGERLENDIRICI_SURUM, "cihaz": CIHAZ, "param_sayisi": 8.0e9,
         "param_sayisi_kaynak": "nominal 8B (Mistral /v1/models parameter_size)", "cot_eslesik_run": Path(cot_rel).name if cot_rel else None}
    if test_mi:
        kp = rd / "test_kilitli.json"
        kl = json.loads(kp.read_text(encoding="utf-8")) if kp.exists() else {}
        kl.update({f"test_{x}": v for x, v in dog.items() if x not in ("n_dogru", "alt_grup")})
        kl.update({"n": mek["n"], "n_dogru": dog["n_dogru"], "split": a.split, "alt_grup": dog["alt_grup"]})
        atomik_yaz(kp, kl)
    else:
        m = {"val_accuracy": dog["accuracy"], **m, "n_dogru": dog["n_dogru"], "alt_grup": dog["alt_grup"]}
        for x, v in dog.items():
            if x in ("accuracy", "n_dogru", "alt_grup"):
                continue
            m[x if x.startswith("mcnemar") or x.endswith("_n") else f"val_{x}"] = v
    m = {x: v for x, v in m.items() if v is not None}
    assert not any(x.startswith("test_") for x in m), "metrics.json'a test_ anahtarı yazılamaz"
    if test_mi:
        assert not any(x.startswith("val_") or "acc" in x or "dogru" in x for x in m), "test kipinde metrics.json doğruluk taşıyamaz"
    atomik_yaz(rd / "metrics.json", m)
    print(f"[react] BİTTİ {a.split} S={a.seed} n={mek['n']} " + ("(test doğruluğu kilitli dosyada) " if test_mi else
                                                               f"acc={dog['accuracy']:.4f} ")
          + f"çağrı/problem={mek['cagri_per_problem']} token/problem={mek['token_per_problem']} araç_hata={mek['arac_hata_orani']} "
          f"ayr_hata={mek['ayristirma_hatasi_orani']} adım_sınırı={mek['adim_siniri_orani']} finish_yok={mek['finish_yok_orani']} "
          f"none={mek['none_orani']} kırpıldı={mek['kirpildi_orani']} hata={sy['n_hata']} kayıt_denetim={mek['n_kayit_denetim_hata']} "
          f"duvar={duvar}s", flush=True)
    if sy["n_hata"]:
        return 4
    return 5 if mek["n_kayit_denetim_hata"] else 0


if __name__ == "__main__":
    sys.exit(main())
