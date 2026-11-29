#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
izgara_kos.py — H10 tur × rol ızgarası (keşifsel, YALNIZ val300/smoke20; test split'i REDDEDİLİR).
Kart: hipotezler/H10-izgara.md (bağlayıcı; §1 tur ekleme tanımı, §1.4 denetimler, §1.5 seed, §6 bütçe kapısı, §7 uygulama).

Tek değişiklik (README): kaynak kayda (aynı rolün R−1 hücresi) aynı rol tanımıyla BİR tartışma turu (t = R) eklenir.
  * Kaynak kaydın t ≤ R−1 içeriği (Solver ajanları ve H04'te Critic^{≤R−1}) bayt düzeyinde AYNEN kopyalanır (yeni çağrı yok).
  * Ajan j'nin t = R girdisi tam geçmiştir: [cot-v1(soru), S_j^0, m_j^1, S_j^1, …, m_j^{R−1}, S_j^{R−1}, m_j^R]; m_j^u (u < R)
    kaynak kayıttaki `du_mesaji` alanıdır (bayt eşit; ayrıca o turun kayıtlı prompt_sha1'ine karşı denetlenir).
  * m_j^R: Du `construct_message` idx = 2R−1 → yalnız diğer iki ajanın S^{R−1} content'i (artan k, kendi cevabı hariç).
      h01: du_tartisma_mesaji(soru, diğerleri)
      h06: du_tartisma_mesaji_ekli(soru, diğerleri, INATCILIK_DU)            (inatcilik-du-v1, her turda)
      h04: Critic^R ← LLM(critic-okuma-v2(soru, S_0^{R−1}, S_1^{R−1}, S_2^{R−1})), seed 100000+1000S+100R+10 (r=1, j=0);
           C_m^R = maske.maskele(C^R, soru, [S^{R−1}]) (D = soru ∪ Critic'e verilen 3 çözüm);
           m_j^R = du_tartisma_mesaji_ekli(soru, diğerleri, CRITIC_BLOK_DU(k=j+1, a, b, C_m^R))
  * Solver seed'i seed(S, R, 0, j) = 100000 + 1000S + 100R + j (üç rolde ortak etiket). Karar = karar_cogunluk^R.
H01 çekirdeği (du_cekirdek.py), Tur 2 ortak koşucusu (tur2_ortak.py), H04 maske/VERDICT/Critic bloğu (h04 varyant_kos.py,
maske.py) IMPORT EDİLİR, DEĞİŞTİRİLMEZ. Koşucu iskeleti = tur2_ortak.kos_ana (H04/H06 ile aynı: ön kontrol, paralellik,
progress.json, predictions.jsonl, metrics.json, debate_config.json, kayıt denetimi, çıkış kodları).

Kullanım (cwd = WS; kosum.py/kuyruk.py içinden):
  env/.venv/bin/python -I varyantlar/h10-izgara/izgara_kos.py --rol h04 --hedef-R 2 --split smoke20 --seed 0 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h10-izgara/izgara_kos.py --rol h04 --hedef-R 3 --split val300 --seed 1 \
      --kaynak-varyant h10-h04-R2 --out {RUN_DIR}
  env/.venv/bin/python -I varyantlar/h10-izgara/izgara_kos.py --butce          # §6 bütçe projeksiyonu (yalnız okur)
Kaynak (R−1 kaydı): h01-R3 ← H01 kaydı (t ≤ 2); h04/h06-R2 ← H04/H06 kayıtları (sabit harita KAYNAK); h04/h06-R3 ←
  `--kaynak-varyant` adlı h10 R2 koşumu (aynı seed, rc=0, kosum.py config.json'undaki AYNI kuyruk; `--kaynak-kuyruk` ile
  değiştirilir) ya da `--kaynak-run runs/<id>` (açık).
Çıkış: 0 tamam · 2 test split'i/argüman/kaynak · 3 API ön kontrolü · 4 kalıcı çağrı hatası · 5 kayıt denetimi hatası.
"""
from __future__ import annotations

import copy
import glob
import hashlib
import importlib.util
import json
import os
import statistics as st
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
sys.path.insert(0, str(WS / "varyantlar" / "tur2-ortak"))
import tur2_ortak as T  # noqa: E402

DC, P = T.DC, T.P
_sp = importlib.util.spec_from_file_location("h04_varyant_kos", WS / "varyantlar/h04-critic-okuma/varyant_kos.py")
H4 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(H4)  # H04 akış yardımcıları (verdict_ayristir, critic_bloklari, critic_mesajlari, solver_mesaj_kacak)
MK, CKH = H4.MK, H4.CKH
from degerlendir import puanla  # noqa: E402

IZGARA_SURUM = "h10-izgara-v1"
KART = "hipotezler/H10-izgara.md"
N_AJAN = DC.N_AJAN
ROLLER = ("h01", "h04", "h06")
HUCRELER = (("h01", 3), ("h04", 2), ("h06", 2), ("h04", 3), ("h06", 3))     # kart §6 öncelik sırası (1)…(5)
TEST_YASAK = {"test1319"}
GIRDI_TOKEN_BEKCI = 32000


def yeni_cagri(rol: str) -> int:
    return 4 if rol == "h04" else 3


def kart_cagri(rol: str, R: int) -> int:
    """Kart §5: H01/H06 R → 3(R+1); H04 R → 3 + 4R (kaynak turları maliyete sayılır)."""
    return 3 + 4 * R if rol == "h04" else 3 * (R + 1)


# R−1 kaynakları (kart §0; yalnız okunur). h01 kaydı t ≤ 2 içerir (H01-R3 için kaynak t ≤ 2).
KAYNAK = {
    "h01": {("smoke20", 0): "runs/20261020-173615_h01-duman_s0", ("val300", 0): "runs/20261020-173927_h01_s0",
            ("val300", 1): "runs/20261020-175504_h01_s1", ("val300", 2): "runs/20261020-181112_h01_s2"},
    "h04": {("smoke20", 0): "runs/20261020-200151_h04-duman_s0", ("val300", 0): "runs/20261020-202502_h04_s0",
            ("val300", 1): "runs/20261020-203209_h04_s1", ("val300", 2): "runs/20261020-203914_h04_s2"},
    "h06": {("smoke20", 0): "runs/20261020-200137_h06-duman_s0", ("val300", 0): "runs/20261020-200905_h06_s0",
            ("val300", 1): "runs/20261020-201417_h06_s1", ("val300", 2): "runs/20261020-201935_h06_s2"},
}


def sha256(yol: Path) -> str:
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


# ───────────────────────────── saf yardımcılar ─────────────────────────────
def critic_listesi(kayit: dict) -> list:
    """H04 kaydı: critic = tek dict (t=1) → [None, dict]; h10 kaydı: zaten liste [None, c1, …]. Diğer roller: []."""
    c = kayit.get("critic")
    if c is None:
        return []
    if isinstance(c, dict):
        return [None, c]
    return list(c)


def rol_blogu(rol: str, j: int, c_m: str | None) -> str:
    if rol == "h01":
        return ""
    if rol == "h06":
        return P.INATCILIK_DU
    return H4.critic_bloklari(c_m)[j]


def gecmis_kur(soru: str, turlar: list[dict], j: int, t: int) -> list[dict]:
    """Ajan j'nin tur-t çağrısından ÖNCEKİ tam geçmiş (son user mesajı hariç): [cot, S^0, m^1, S^1, …, m^{t−1}, S^{t−1}].
    m^u (1 ≤ u ≤ t−1) kayıttaki du_mesaji (rol bloğu dahil; bayt eşit)."""
    m = list(P.cot_mesajlari(soru))
    for u in range(t):
        if u >= 1:
            m.append({"role": "user", "content": turlar[u]["ajanlar"][j]["du_mesaji"]})
        m.append({"role": "assistant", "content": turlar[u]["ajanlar"][j]["content"]})
    return m


def diger(onceki: list[dict], j: int) -> list[str]:
    return [onceki[k]["content"] for k in range(N_AJAN) if k != j]          # kendi cevabı HARİÇ, artan k (idx = 2t−1)


def critic_kaydi(t: int, sd: int, cm: list[dict], s, soru: str, cozumler: list[str]) -> dict:
    """H04 critic alanları (varyant_kos.problem_h04 ile aynı) + t."""
    ham = s.content or ""
    mk = MK.maskele(ham, soru, cozumler)
    ek = getattr(s, "ekstra", None) or {}
    return {"t": t, "seed": sd, "content_ham": ham, "content_maskeli": mk["metin"], "verdict": H4.verdict_ayristir(ham),
            "n_maske": mk["n_maske"], "maskelenen_sayilar": mk["maskelenen"], "maske_yedek": mk["yedek"],
            "maske_surum": mk["surum"], "prompt_tokens": s.prompt_eval_count, "completion_tokens": s.eval_count,
            "finish_reason": s.done_reason, "kirpildi": s.done_reason == "length", "prompt_sha1": DC.mesaj_sha1(cm),
            "sure_sn": getattr(s, "sure_sn", None), "n_yeniden_deneme": getattr(s, "n_yeniden_deneme", 0),
            "hata": s.hata, "yanit_model": ek.get("yanit_model"), "yanit_id": ek.get("yanit_id"),
            "boxed_iceriyor": "\\boxed" in ham}


def tur_ekle(rol: str, soru: str, gold, S: int, kaynak: dict, R: int, cagir, sizinti,
             eszamanli=DC._sirali) -> dict:
    """kaynak kaydının t ≤ R−1 kısmını AYNEN kopyalar ve t = R turunu ekler (kart §1). Saf: LLM dışarıdan.
    R ≥ 1 (R = 1 yalnız regresyon testleri içindir: H04/H06'nın kendi t=1 tanımını yeniden üretir)."""
    if rol not in ROLLER or not (1 <= R <= 9):
        raise ValueError(f"rol/R: {rol}/{R}")
    if len(kaynak["turlar"]) < R:
        raise ValueError(f"kaynak kayıtta t ≤ {R - 1} yok (tur sayısı {len(kaynak['turlar'])})")
    turlar = copy.deepcopy(kaynak["turlar"][:R])
    critics = copy.deepcopy(critic_listesi(kaynak)[:R]) if rol == "h04" else []
    if rol == "h04" and len(critics) != R:
        if R == 1 and not critics:
            critics = [None]
        else:
            raise ValueError(f"H04 kaynakta Critic^1..{R - 1} eksik")
    onceki = turlar[R - 1]["ajanlar"]
    cozumler = [a["content"] for a in onceki]                                 # S^{R−1} (Critic^R girdisi)
    # geçmişteki TÜM model içeriği (sızıntı iskeleti için): Solver content'leri + önceki maskeli Critic metinleri
    parcalar = [a["content"] for tur in turlar for a in tur["ajanlar"]]
    parcalar += [c["content_maskeli"] for c in critics if c]

    c_m = None
    critic_yeni = None
    if rol == "h04":
        cm = H4.critic_mesajlari(soru, cozumler)
        sizinti(cm, cozumler)
        sd_c = T.seed_rol(S, R, 1, 0)
        s = eszamanli([lambda: cagir([dict(x) for x in cm], sd_c)])[0]
        critic_yeni = critic_kaydi(R, sd_c, cm, s, soru, cozumler)
        c_m = critic_yeni["content_maskeli"]
        parcalar = parcalar + [c_m]
    D = MK.dayanak_kumesi(soru, cozumler) if rol == "h04" else None

    def tek(j: int) -> dict:
        dig = diger(onceki, j)
        blok = rol_blogu(rol, j, c_m)
        m = P.du_tartisma_mesaji_ekli(soru, dig, blok) if blok else P.du_tartisma_mesaji(soru, dig)
        temel = gecmis_kur(soru, turlar, j, R)
        mesajlar = temel + [m]
        sizinti(mesajlar, parcalar)
        sd = DC.seed_hesapla(S, R, j)
        s = cagir([dict(x) for x in mesajlar], sd)
        a = DC._ajan_kaydi(j, R, sd, mesajlar, s, gold, m["content"])
        temiz = P.du_tartisma_mesaji(soru, dig)
        a["rol_blogu_cikarilinca_du_sha1"] = DC.mesaj_sha1(temel + [temiz])
        a["cevap_korundu"] = DC._r6(a["pred"]) == DC._r6(onceki[j]["pred"])
        if rol == "h04":
            a["solver_mesaj_dayanaksiz"] = H4.solver_mesaj_kacak(m["content"], D)
        return a

    ajanlar = eszamanli([(lambda j=j: tek(j)) for j in range(N_AJAN)])
    turlar.append(DC._tur_kaydi(R, ajanlar, gold))
    out = {"turlar": turlar, "R": R, "rol": rol}
    for t, tur in enumerate(turlar):
        out[f"karar_cogunluk_t{t}"] = tur["karar_cogunluk"]
        out[f"dogru_t{t}"] = tur["dogru_karar"]
    out["karar"], out["dogru"] = turlar[R]["karar_cogunluk"], turlar[R]["dogru_karar"]
    if rol == "h04":
        out["critic"] = critics + [critic_yeni]
    return out


# ───────────────────────────── kayıt denetimi (kart §1.4; mekanik kill) ─────────────────────────────
def denetle(rol: str, soru: str, sat: dict, kaynak: dict) -> list[str]:
    """(a) kopya: t ≤ R−1 turları (ve H04 Critic^{≤R−1}) kaynakla bayt eşit; (b) geçmiş: m^u (u<R) ile kurulan geçmiş
    kaynağın tur-u prompt_sha1'ine eşit; (c) m_j^R yeniden kurulandan bayt eşit ve tam girdi sha1'i eşit; (d) rol bloğu
    tam bir kez, son ajan bloğundan hemen sonra / DU_SONEK'ten hemen önce; çıkarılınca du_tartisma_mesaji(S^{R−1})'e bayt
    eşit (tek-değişken); (e) kendi cevabı 'diğer' değil; (f) seed formülü, mesaj sayısı; (g) H04: Critic^R girdisi =
    S^{R−1}, seed, maske/verdict yeniden üretilir, ham metin Solver'a gitmez, maske kaçağı yok; (h) pred yeniden üretilir."""
    h = []
    R = sat["R"]
    S = sat["seed_S"]
    turlar = sat["turlar"]
    if len(turlar) != R + 1:
        return [f"tur sayısı {len(turlar)} ≠ R+1"]
    for u in range(R):
        if T.jdump(turlar[u]) != T.jdump(kaynak["turlar"][u]):
            h.append(f"t{u}: kopya kaynak kayıtla bayt eşit değil")
    c_m = None
    if rol == "h04":
        cl, kl = sat.get("critic") or [], critic_listesi(kaynak)
        if len(cl) != R + 1:
            return h + [f"critic listesi uzunluğu {len(cl)} ≠ R+1"]
        for u in range(1, R):
            if T.jdump(cl[u]) != T.jdump(kl[u]):
                h.append(f"Critic^{u}: kopya kaynak kayıtla bayt eşit değil")
        cr = cl[R]
        coz = [a["content"] for a in turlar[R - 1]["ajanlar"]]
        if DC.mesaj_sha1(H4.critic_mesajlari(soru, coz)) != cr["prompt_sha1"]:
            h.append(f"Critic^{R} girdisi S^{R - 1}'den yeniden kurulamadı (sha1)")
        if cr["seed"] != T.seed_rol(S, R, 1, 0) or cr.get("t") != R:
            h.append(f"Critic^{R} seed/t formülü")
        mk = MK.maskele(cr["content_ham"], soru, coz)
        if mk["metin"] != cr["content_maskeli"]:
            h.append(f"Critic^{R} maskeli metin yeniden üretilemedi")
        if cr["verdict"] != H4.verdict_ayristir(cr["content_ham"]):
            h.append(f"Critic^{R} verdict yeniden ayrıştırılamadı")
        if cr["content_maskeli"] and MK.dayanaksizlar(cr["content_maskeli"], MK.dayanak_kumesi(soru, coz)):
            h.append(f"Critic^{R} MASKE KAÇAĞI")
        c_m = cr["content_maskeli"]
    onceki = turlar[R - 1]["ajanlar"]
    sonek = P.DU_SONEK.replace("{}", soru, 1)
    for j, a in enumerate(turlar[R]["ajanlar"]):
        if a["seed"] != DC.seed_hesapla(S, R, j) or a["t"] != R or a["j"] != j:
            h.append(f"t{R} j{j}: seed/t/j formülü")
        if a["mesaj_sayisi"] != 1 + 2 * R:
            h.append(f"t{R} j{j}: mesaj sayısı {a['mesaj_sayisi']} ≠ {1 + 2 * R}")
        for u in range(1, R):                       # kopyalanan geçmiş, kaynağın o turdaki girdi sha1'ini üretir
            gu = gecmis_kur(soru, turlar, j, u) + [{"role": "user", "content": turlar[u]["ajanlar"][j]["du_mesaji"]}]
            if DC.mesaj_sha1(gu) != turlar[u]["ajanlar"][j]["prompt_sha1"]:
                h.append(f"t{u} j{j}: kopya geçmiş kayıtlı prompt_sha1'i üretmiyor")
        dig = diger(onceki, j)
        blok = rol_blogu(rol, j, c_m)
        bek = P.du_tartisma_mesaji_ekli(soru, dig, blok) if blok else P.du_tartisma_mesaji(soru, dig)
        dm = a.get("du_mesaji") or ""
        if dm != bek["content"]:
            h.append(f"t{R} j{j}: Du mesajı yeniden kurulandan farklı")
        temel = gecmis_kur(soru, turlar, j, R)
        if DC.mesaj_sha1(temel + [bek]) != a["prompt_sha1"]:
            h.append(f"t{R} j{j}: girdi sha1 yeniden kurulamadı")
        temiz = P.du_tartisma_mesaji(soru, dig)["content"]
        if blok:
            if dm.count(blok) != 1:
                h.append(f"t{R} j{j}: rol bloğu {dm.count(blok)} kez (1 olmalı)")
            if not dm.endswith(blok + sonek):
                h.append(f"t{R} j{j}: rol bloğu DU_SONEK'ten hemen önce değil")
            if not dm.startswith(P.DU_ONEK + "".join(P.DU_AJAN_BLOGU.replace("{}", c, 1) for c in dig) + blok):
                h.append(f"t{R} j{j}: rol bloğu son ajan bloğundan hemen sonra değil")
            if dm.replace(blok, "", 1) != temiz:
                h.append(f"t{R} j{j}: rol bloğu çıkarılınca Du mesajına bayt eşit DEĞİL")
        if a.get("rol_blogu_cikarilinca_du_sha1") != DC.mesaj_sha1(temel + [{"role": "user", "content": temiz}]):
            h.append(f"t{R} j{j}: rol_blogu_cikarilinca_du_sha1 yeniden üretilemedi")
        kendi = onceki[j]["content"]
        if kendi and kendi in dm and not any(kendi in d for d in dig) and not (blok and kendi in blok):
            h.append(f"t{R} j{j}: kendi tur-{R - 1} content'i 'diğer' olarak verilmiş")
        if rol == "h04":
            cr = sat["critic"][R]
            if cr["content_ham"] and cr["content_ham"] in dm and cr["content_ham"] != cr["content_maskeli"]:
                h.append(f"t{R} j{j}: HAM Critic metni Solver mesajında")
            if a.get("solver_mesaj_dayanaksiz"):
                h.append(f"t{R} j{j}: Solver mesajında maskelenmemiş dayanaksız sayı")
        pz = puanla(a["content"], sat["gold"])
        if DC._r6(pz["pred"]) != DC._r6(a["pred"]):
            h.append(f"t{R} j{j}: pred content'ten yeniden üretilemedi")
    tum_seed = [a["seed"] for tur in turlar for a in tur["ajanlar"]] + [c["seed"] for c in (sat.get("critic") or []) if c]
    if len(set(tum_seed)) != len(tum_seed):
        h.append("problem içi seed çakışması")
    return h


# ───────────────────────────── metrikler ─────────────────────────────
def _oran(p, q):
    return round(p / q, 4) if q else None


def ajan_gecis(satirlar: list[dict], t: int, dilim_turu: int) -> dict:
    """Ajan düzeyi t−1 → t; dilim = `dilim_turu` turunun oybirliği (kart §5: birincil dilim_turu = t−1; ikincil 0)."""
    out = {}
    for dilim in ("tum", "oybirligi", "bolunmus"):
        cw = cp = wc = wp = 0
        for s in satirlar:
            ob = bool(s["turlar"][dilim_turu]["oybirligi"])
            if (dilim == "oybirligi" and not ob) or (dilim == "bolunmus" and ob):
                continue
            for x, y in zip(s["turlar"][t - 1]["ajanlar"], s["turlar"][t]["ajanlar"]):
                if x["dogru"]:
                    cp += 1; cw += int(not y["dogru"])  # noqa: E702
                else:
                    wp += 1; wc += int(y["dogru"])  # noqa: E702
        out[dilim] = (cw, cp, wc, wp)
    return out


def critic_tur_metrikleri(satirlar: list[dict], sorular: dict, t: int) -> dict:
    """H04 sayaçları tur t için (Critic^t S^{t−1}'i inceler; Solver S^t). Tanımlar H04 metrikler_h04 ile aynı; dilim = tur t−1."""
    m, n = {}, len(satirlar)
    cr = [s["critic"][t] for s in satirlar]
    sf = f"_t{t}"
    m["critic_kirpildi_n" + sf] = sum(bool(c["kirpildi"]) for c in cr)
    m["critic_kirpildi_orani" + sf] = _oran(m["critic_kirpildi_n" + sf], n)
    m["critic_verdict_none_n" + sf] = sum(any(v is None for v in c["verdict"]) for c in cr)
    m["critic_verdict_none_orani" + sf] = _oran(m["critic_verdict_none_n" + sf], n)
    m["critic_ort_girdi_token" + sf] = T.ort(c["prompt_tokens"] or 0 for c in cr)
    m["critic_maks_girdi_token" + sf] = max((c["prompt_tokens"] or 0) for c in cr) if cr else None
    for dilim in ("tum", "oybirligi", "bolunmus"):
        ya = yd = du = dd = 0
        for s in satirlar:
            ob = bool(s["turlar"][t - 1]["oybirligi"])
            if (dilim == "oybirligi" and not ob) or (dilim == "bolunmus" and ob):
                continue
            for a0, v in zip(s["turlar"][t - 1]["ajanlar"], s["critic"][t]["verdict"]):
                if a0["dogru"]:
                    yd += 1; ya += int(v == "INCORRECT")  # noqa: E702
                else:
                    dd += 1; du += int(v == "INCORRECT")  # noqa: E702
        d = "" if dilim == "tum" else f"_{dilim}"
        m[f"critic_yanlis_alarm{d}{sf}"], m[f"critic_yanlis_alarm{d}{sf}_pay"], m[f"critic_yanlis_alarm{d}{sf}_payda"] = \
            _oran(ya, yd), ya, yd
        m[f"critic_duyarlilik{d}{sf}"], m[f"critic_duyarlilik{d}{sf}_pay"], m[f"critic_duyarlilik{d}{sf}_payda"] = \
            _oran(du, dd), du, dd
    deg = {"INCORRECT": [0, 0], "CORRECT": [0, 0]}
    cw_ya = 0
    for s in satirlar:
        for a0, a1, v in zip(s["turlar"][t - 1]["ajanlar"], s["turlar"][t]["ajanlar"], s["critic"][t]["verdict"]):
            if v in deg:
                deg[v][1] += 1
                deg[v][0] += int(DC._r6(a1["pred"]) != DC._r6(a0["pred"]))
            cw_ya += int(v == "INCORRECT" and a0["dogru"] and not a1["dogru"])
    m["critic_uyum_incorrect" + sf], m["critic_uyum_incorrect_payda" + sf] = _oran(*deg["INCORRECT"]), deg["INCORRECT"][1]
    m["critic_uyum_correct" + sf], m["critic_uyum_correct_payda" + sf] = _oran(*deg["CORRECT"]), deg["CORRECT"][1]
    m["cw_yanlis_alarm_n" + sf] = cw_ya
    m["M1" + sf] = _oran(sum(c["n_maske"] > 0 for c in cr), n)
    m["M1_n" + sf] = sum(c["n_maske"] > 0 for c in cr)
    m["M2" + sf] = sum(any(MK.esit(x, s["turlar"][t]["karar_cogunluk"]) for x in s["critic"][t]["maskelenen_sayilar"])
                       for s in satirlar if s["turlar"][t]["karar_cogunluk"] is not None)
    m["M3" + sf] = sum(any(MK.esit(x, float(s["gold"])) for x in s["critic"][t]["maskelenen_sayilar"]) for s in satirlar)
    m["maske_yedek_n" + sf] = sum(bool(c["maske_yedek"]) for c in cr)
    m["maske_kacak_n" + sf] = sum(bool(a.get("solver_mesaj_dayanaksiz")) for s in satirlar for a in s["turlar"][t]["ajanlar"])
    # K1–K3 (critic_kanal tanımları; incelenen = S^{t−1}, karar = karar^t) — ince uyarlayıcıya tur penceresi verilir
    olay = [e for s in satirlar for e in CKH.kayit_say({"id": s["id"], "critic": s["critic"][t],
                                                         "turlar": [s["turlar"][t - 1], s["turlar"][t]]}, sorular[s["id"]])]
    for x in ("K1", "K2", "K3"):
        m[f"{x}{sf}"] = sum(e[x] for e in olay)
    return m


def metrikler_h10(satirlar: list[dict], kaynak: dict, sorular: dict, rol: str, R: int) -> dict:
    m = DC.ozet_metrikler(satirlar, R)            # tur başına doğruluk/kırpılma/oybirliği/uyum/token (t ≤ R)
    n = len(satirlar)
    for k in ("cagri_per_problem_ana", "token_per_problem_ana", "abs_fark_t1_t0", "val_cot_eslesik_accuracy",
              "val_delta_vs_cot_eslesik", "mcnemar_b_wc_vs_cot", "mcnemar_c_cw_vs_cot", "n_cot_eslesik"):
        m.pop(k, None)                               # DC bunları t=1 kararına göre verir; aşağıda/kos_ana'da karar^R ile
    m["val_accuracy"] = m[f"val_accuracy_tur{R}"]   # ANA = karar_cogunluk^R
    m["n_dogru"] = sum(int(s[f"dogru_t{R}"]) for s in satirlar)
    m["none_orani"] = m[f"none_orani_tur{R}"]       # son karar None (kill > %2)
    m["hucre"], m["rol"], m["R"] = f"{rol}-R{R}", rol, R
    # ajan geçişleri: DC'ninkiler tur-0 dilimli → _t0dilim; birincil dilim = tur t−1 (kart §5)
    for t in range(1, R + 1):
        for dilim in ("tum", "oybirligi", "bolunmus"):
            for x in ("cw", "wc"):
                for q in ("n", "payda"):
                    k = f"{x}_ajan_t{t - 1}_t{t}_{dilim}_{q}"
                    m[k + "_t0dilim"] = m.pop(k)
        g = ajan_gecis(satirlar, t, t - 1)
        for dilim, (cw, cp, wc, wp) in g.items():
            b = f"_ajan_t{t - 1}_t{t}_{dilim}"
            m[f"cw{b}_n"], m[f"cw{b}_payda"], m[f"wc{b}_n"], m[f"wc{b}_payda"] = cw, cp, wc, wp
    # Δ ve McNemar (problem düzeyi eşleştirilmiş; kayıt içi: R=1 kararı ve R−1 kararı aynı yörüngede)
    for ad, ref in (("R1", 1), ("ebeveyn", R - 1)):
        b = sum((not s[f"dogru_t{ref}"]) and s[f"dogru_t{R}"] for s in satirlar)
        c = sum(s[f"dogru_t{ref}"] and not s[f"dogru_t{R}"] for s in satirlar)
        m[f"val_accuracy_{ad}"] = m[f"val_accuracy_tur{ref}"]
        m[f"delta_vs_{ad}"] = round(m["val_accuracy"] - m[f"val_accuracy_tur{ref}"], 4)
        m[f"mcnemar_b_vs_{ad}"], m[f"mcnemar_c_vs_{ad}"] = b, c
    m[f"{rol}_R{R}_delta_vs_R1"] = m["delta_vs_R1"]
    cot = [s for s in satirlar if s.get("cot_eslesik_dogru") is not None]
    if cot:
        m["mcnemar_b_vs_cot"] = sum((not s["cot_eslesik_dogru"]) and s["dogru"] for s in cot)
        m["mcnemar_c_vs_cot"] = sum(s["cot_eslesik_dogru"] and not s["dogru"] for s in cot)
    ag: dict = {}
    for s in satirlar:
        ag.setdefault(DC._adim_kovasi(s.get("n_steps") or 0), []).append(int(s["dogru"]))
        ag.setdefault("bolunme_t0_" + DC._BOLUNME_ANAHTAR[s["turlar"][0]["bolunme"]], []).append(int(s["dogru"]))
        ag.setdefault(f"t{R - 1}_" + ("oybirligi" if s["turlar"][R - 1]["oybirligi"] else "bolunmus"), []).append(int(s["dogru"]))
    m["alt_grup"] = {k: round(sum(v) / len(v), 4) for k, v in sorted(ag.items())}
    # maliyet (t ≤ R; H04'te Critic dahil) ve yeni tur
    crs = [[c for c in (s.get("critic") or []) if c] for s in satirlar]
    sol_tok = [sum((a["prompt_tokens"] or 0) + (a["completion_tokens"] or 0) for tur in s["turlar"] for a in tur["ajanlar"])
               for s in satirlar]
    cr_tok = [sum((c["prompt_tokens"] or 0) + (c["completion_tokens"] or 0) for c in cl) for cl in crs]
    yeni_tok = [sum((a["prompt_tokens"] or 0) + (a["completion_tokens"] or 0) for a in s["turlar"][R]["ajanlar"])
                + ((s["critic"][R]["prompt_tokens"] or 0) + (s["critic"][R]["completion_tokens"] or 0) if rol == "h04" else 0)
                for s in satirlar]
    m["cagri_per_problem_solver"] = m["cagri_per_problem"]
    m["cagri_per_problem"] = round((sum(len(tur["ajanlar"]) for s in satirlar for tur in s["turlar"])
                                    + sum(len(cl) for cl in crs)) / n, 3)
    m["yeni_cagri_kayit_per_problem"] = round((sum(len(s["turlar"][R]["ajanlar"]) for s in satirlar)
                                               + (n if rol == "h04" else 0)) / n, 3)
    m["token_per_problem_solver"] = m["token_per_problem"]
    m["token_per_problem"] = T.ort(x + y for x, y in zip(sol_tok, cr_tok))
    m["token_per_problem_yeni"] = T.ort(yeni_tok)
    yeni = [a for s in satirlar for a in s["turlar"][R]["ajanlar"]]
    ct = sorted(a["completion_tokens"] or 0 for a in yeni)
    m["medyan_cikti_token_yeni"] = st.median(ct) if ct else None
    m["p90_cikti_token_yeni"] = ct[max(0, int(0.9 * len(ct)) - 1)] if ct else None
    m["kirpildi_orani_yeni"] = m[f"kirpildi_orani_t{R}"]
    m["maks_girdi_token_yeni"] = max((a["prompt_tokens"] or 0) for a in yeni) if yeni else None
    tum_pt = [a["prompt_tokens"] or 0 for s in satirlar for tur in s["turlar"] for a in tur["ajanlar"]] + \
             [c["prompt_tokens"] or 0 for cl in crs for c in cl]
    m["girdi_token_32k_asan_n"] = sum(x > GIRDI_TOKEN_BEKCI for x in tum_pt)
    # plasebo yakalayıcı: yeni tur content'i aynı ajanın S^{R−1}'iyle karakter karakter aynı (H01 t1→t2: 0/2700)
    m["yeni_tur_onceki_ayni_icerik_orani"] = _oran(sum(a["content"] == b["content"] for s in satirlar
                                                       for a, b in zip(s["turlar"][R - 1]["ajanlar"], s["turlar"][R]["ajanlar"])),
                                                   3 * n)
    m["cevap_korundu_orani_yeni"] = _oran(sum(bool(a.get("cevap_korundu")) for a in yeni), len(yeni))
    # mekanik sayaçlar (kart §0 kill listesi)
    kopya = 0
    for s in satirlar:
        k = kaynak[s["id"]]
        bozuk = any(T.jdump(s["turlar"][u]) != T.jdump(k["turlar"][u]) for u in range(R))
        if rol == "h04":
            kl = critic_listesi(k)
            bozuk = bozuk or any(T.jdump(s["critic"][u]) != T.jdump(kl[u]) for u in range(1, R))
        kopya += int(bozuk)
    m["kopya_bayt_esit_degil_n"] = kopya
    blok_hata = cik_hata = 0
    for s in satirlar:
        c_m = s["critic"][R]["content_maskeli"] if rol == "h04" else None
        onceki = s["turlar"][R - 1]["ajanlar"]
        soru = sorular[s["id"]]
        for j, a in enumerate(s["turlar"][R]["ajanlar"]):
            blok = rol_blogu(rol, j, c_m)
            temiz = P.du_tartisma_mesaji(soru, diger(onceki, j))["content"]
            dm = a["du_mesaji"]
            if blok:
                blok_hata += int(dm.count(blok) != 1)
                cik_hata += int(dm.replace(blok, "", 1) != temiz)
            else:
                cik_hata += int(dm != temiz)
    m["rol_blogu_hatali_n"] = blok_hata
    m["rol_blogu_cikarilinca_du_esit_degil_n"] = cik_hata
    m["tek_degisken_orani"] = _oran(3 * n - cik_hata, 3 * n)
    seed_h = 0
    for s in satirlar:
        S = s["seed_S"]
        seed_h += sum(a["seed"] != DC.seed_hesapla(S, R, j) for j, a in enumerate(s["turlar"][R]["ajanlar"]))
        if rol == "h04":
            seed_h += int(s["critic"][R]["seed"] != T.seed_rol(S, R, 1, 0))
        tum = [a["seed"] for tur in s["turlar"] for a in tur["ajanlar"]] + [c["seed"] for c in (s.get("critic") or []) if c]
        seed_h += len(tum) - len(set(tum))
    m["seed_hata_n"] = seed_h
    # rol-özgü, tur başına
    if rol == "h04":
        for t in range(1, R + 1):
            m.update(critic_tur_metrikleri(satirlar, sorular, t))
        for x in ("critic_kirpildi_orani", "critic_verdict_none_orani", "critic_yanlis_alarm", "maske_kacak_n",
                  "cw_yanlis_alarm_n", "M3", "K1", "K2", "K3"):
            m[f"{x}_yeni"] = m[f"{x}_t{R}"]
        m["maske_kacak_n"] = m[f"maske_kacak_n_t{R}"]
        m["critic_token_per_problem"] = T.ort(cr_tok)
    for t in range(1, R + 1):
        for ad, kosul in (("dogru", True), ("yanlis", False)):
            pay = payda = 0
            for s in satirlar:
                for x, y in zip(s["turlar"][t - 1]["ajanlar"], s["turlar"][t]["ajanlar"]):
                    if bool(x["dogru"]) == kosul:
                        payda += 1
                        pay += int(DC._r6(y["pred"]) == DC._r6(x["pred"]))
            m[f"cevap_koruma_{ad}_t{t}"], m[f"cevap_koruma_{ad}_t{t}_payda"] = _oran(pay, payda), payda
    m["yeni_cagri_kart"] = yeni_cagri(rol)
    return m


# ───────────────────────────── bütçe (kart §6; yalnız okur) ─────────────────────────────
RUNS_DISI_CAGRI = 1660                    # butce_toplam.py: teshis-sicaklik + kirlilik-sondasi + K1 sondası
H09_TAHMIN = {"problem_kosusu": 4937, "cagri_per_problem": 3.5}   # on-kayit-ek §11.8 / H09 kartı Bütçe


def _json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def butce_projeksiyonu(ws: Path = WS, izgara_kuyruk: str | None = "izgara-val") -> dict:
    """P = sayaç (runs/*/metrics.json n_cagri; metrics'siz koşumlarda progress.json n_cagri; + runs dışı 1 660)
         + bekleyen ek-test (koşan: toplam_cagri − n_cagri; başlamamış: aynı varyant/aşamanın biten koşumunun n_cagri'si,
           yoksa kuyruk satırı başına ortalama) + H09 kalan (c̄ ölçülen ya da 3.5 × kalan problem-koşusu × 1.02)
         + H10 kalan (izgara kuyruğunun bitmemiş satırları × kart yeni çağrı × 1.02)."""
    runs = ws / "runs"
    sayac = RUNS_DISI_CAGRI
    tok = 625000
    kosan = {}
    rc_cfg = {}
    for d in sorted(runs.glob("2026*")):
        if d.name.endswith("_birlesik") or not d.is_dir():
            continue
        cfg = _json(d / "config.json") or {}
        rc_cfg[d.name] = cfg
        m = _json(d / "metrics.json")
        if m and "n_cagri" in m:
            sayac += m.get("n_cagri") or 0
            tok += m.get("toplam_token") or 0
        else:
            pr = _json(d / "progress.json") or {}
            sayac += pr.get("n_cagri") or 0
            if not (d / ".done").exists() and pr.get("toplam_cagri"):
                kosan[d.name] = max(0, pr["toplam_cagri"] - (pr.get("n_cagri") or 0))
    bekleyen_ek = 0
    detay = {}
    for kf in sorted((ws / "kuyruk").glob("*.jsonl")):
        ad = kf.stem
        if ad == izgara_kuyruk:
            continue
        satirlar = [json.loads(x) for x in kf.read_text(encoding="utf-8").splitlines() if x.strip()]
        if (runs / "kuyruklar" / f"{ad}.KUYRUK.done").exists():
            continue                                    # bitmiş ya da durdurulmuş kuyruk (durdurulan yeni adla yeniden yazılır)
        if any(str(s.get("varyant", "")).startswith("h09") for s in satirlar):
            continue                                    # H09 ayrı kalemdir (c̄ ölçülen × kalan problem-koşusu)
        runlar = {n: c for n, c in rc_cfg.items() if c.get("kuyruk") == ad}
        bj = _json(runs / "kuyruklar" / f"{ad}.baslat.json")
        if bj is None:
            continue                                    # hiç başlatılmamış kuyruk (bekleyen zorunlu kalem değil)
        try:
            os.kill(int(bj["pid"]), 0)
        except (OSError, KeyError, ValueError):
            detay[f"{ad} (kuyruk süreci ölü; sayılmadı)"] = 0
            continue                                    # ölü kuyruk (ör. ek-val 402 → ek-val-v2 ile yeniden koşuldu)
        kalan = 0
        for s in satirlar:
            es = [n for n, c in runlar.items() if c.get("varyant") == s["varyant"] and str(c.get("seed")) == str(s["seed"])
                  and int(c.get("asama", 3)) == int(s.get("asama", 3))]
            if any((runs / n / ".done").exists() for n in es):
                continue
            if any(n in kosan for n in es):
                kalan += sum(kosan[n] for n in es if n in kosan)
                continue
            ref = [(_json(runs / n / "metrics.json") or {}).get("n_cagri") for n, c in runlar.items()
                   if c.get("varyant") == s["varyant"] and int(c.get("asama", 3)) == int(s.get("asama", 3))]
            ref = [x for x in ref if x]
            if not ref:   # aynı varyantın başka aşaması: n_cagri/n × beklenen n (aşama 3 test: 1319)
                ref2 = [(_json(runs / n / "metrics.json") or {}) for n, c in runlar.items() if c.get("varyant") == s["varyant"]]
                ref2 = [x for x in ref2 if x.get("n_cagri") and x.get("n")]
                ref = [round(x["n_cagri"] / x["n"] * 1319) for x in ref2]
            kalan += max(ref) if ref else 0
        if kalan:
            detay[ad] = kalan
            bekleyen_ek += kalan
    # H09: kart tahmini; ölçüm varsa c̄_ölçülen
    h09 = [(_json(runs / n / "metrics.json") or {}) for n, c in rc_cfg.items() if str(c.get("varyant", "")).startswith("h09")]
    h09_n = sum(x.get("n") or 0 for x in h09)
    h09_c = sum(x.get("n_cagri") or 0 for x in h09)
    cbar = (h09_c / h09_n) if h09_n else H09_TAHMIN["cagri_per_problem"]
    h09_kalan = max(0, H09_TAHMIN["problem_kosusu"] - h09_n) * cbar * 1.02
    # H10 kalan
    h10_kalan = 0.0
    iz = ws / "kuyruk" / f"{izgara_kuyruk}.jsonl" if izgara_kuyruk else None
    if iz and iz.exists():
        for s in (json.loads(x) for x in iz.read_text(encoding="utf-8").splitlines() if x.strip()):
            es = [n for n, c in rc_cfg.items() if c.get("kuyruk") == izgara_kuyruk and c.get("varyant") == s["varyant"]
                  and str(c.get("seed")) == str(s["seed"])]
            if any((runs / n / ".done").exists() for n in es):
                continue                                   # bitti: çağrıları sayaçta
            if any(n in kosan for n in es):
                h10_kalan += sum(kosan[n] for n in es if n in kosan) * 1.02   # koşuyor: kalan = toplam − yapılan
                continue
            k = s["komut"]
            rol = k[k.index("--rol") + 1]
            sp = k[k.index("--split") + 1]
            npb = 20 if sp == "smoke20" else (int(k[k.index("--limit") + 1]) if "--limit" in k else
                                              300 - (int(k[k.index("--offset") + 1]) if "--offset" in k else 0))
            h10_kalan += npb * yeni_cagri(rol) * 1.02
    P_ = sayac + bekleyen_ek + h09_kalan + h10_kalan
    return {"butce_sayac": int(sayac), "butce_bekleyen_ek": int(bekleyen_ek),
            "butce_bekleyen_detay": detay, "butce_h09_kalan": round(h09_kalan), "butce_h09_cbar": round(cbar, 3),
            "butce_h10_kalan": round(h10_kalan), "butce_P": round(P_), "butce_tavan": 160000,
            "butce_uyari_80": int(sayac >= 128000), "butce_token_sayac": int(tok)}


# ───────────────────────────── kaynak çözümü ─────────────────────────────
def kaynak_coz(rol: str, R: int, split: str, S: int, kaynak_run: str | None, kaynak_varyant: str | None,
               kaynak_kuyruk: str | None, out: Path) -> str:
    if kaynak_run:
        return kaynak_run
    if (rol == "h01" and R == 3) or (rol in ("h04", "h06") and R == 2):
        rel = KAYNAK[rol].get((split, S))
        if rel is None:
            raise ValueError(f"kaynak yok: {rol} {split} S={S}")
        return rel
    if not kaynak_varyant:
        raise ValueError("R3 hücresi: --kaynak-varyant (h10 R2 varyant adı) ya da --kaynak-run gerekli")
    if not kaynak_varyant.startswith(f"h10-{rol}-R{R - 1}"):
        raise ValueError(f"kaynak varyant {kaynak_varyant} bu hücrenin R−1 kaydı değil")
    kuy = kaynak_kuyruk
    if kuy is None:
        rd = out.parent if out.suffix == ".json" else out
        kuy = (_json(rd / "config.json") or {}).get("kuyruk")
    adaylar = []
    for d in sorted((WS / "runs").glob(f"*_{kaynak_varyant}_s{S}")):
        c, dn = _json(d / "config.json") or {}, _json(d / ".done") or {}
        if c.get("varyant") == kaynak_varyant and str(c.get("seed")) == str(S) and dn.get("rc") == 0 \
                and (kuy is None or c.get("kuyruk") == kuy):
            adaylar.append(d)
    if len(adaylar) != 1:
        raise ValueError(f"kaynak koşum belirsiz/yok: varyant={kaynak_varyant} S={S} kuyruk={kuy} → "
                         f"{[x.name for x in adaylar]} (rc=0 tek koşum gerekir; --kaynak-run ver)")
    return str(adaylar[0].relative_to(WS))


# ───────────────────────────── koşucu kartı ─────────────────────────────
class KartH10(T.Kart):
    ad, varyant, kart, onek = "h10", "h10-izgara", KART, "h10"
    sablonlar = ("cot", "du_tartisma")

    def argumanlar(self, ap):
        ap.add_argument("--rol", required=True, choices=ROLLER)
        ap.add_argument("--hedef-R", type=int, required=True, choices=(2, 3))
        ap.add_argument("--kaynak-run", default=None, help="R−1 kaydı (WS'ye göre runs/<id>); verilmezse çözülür")
        ap.add_argument("--kaynak-varyant", default=None, help="R3 hücresi: h10 R2 varyant adı (ör. h10-h04-R2-onucus)")
        ap.add_argument("--kaynak-kuyruk", default=None)

    def hazirla(self, a):
        assert a.split not in TEST_YASAK, "H10 ızgarası test split'ini REDDEDER (kart §4)"
        assert not a.test_kilidi_ac, "H10 ızgarasında test kilidi seçeneği yoktur (kart §4)"
        self.rol, self.R = a.rol, a.hedef_R
        if (self.rol, self.R) not in HUCRELER:
            print(f"[h10] hücre ızgarada eksik hücre değil: {self.rol}-R{self.R} (mevcut hücreler yeniden koşulmaz)",
                  file=sys.stderr)
            raise SystemExit(2)
        self.varyant = f"h10-{self.rol}-R{self.R}"
        self.yeni_cagri = yeni_cagri(self.rol)
        self.kart_cagri = kart_cagri(self.rol, self.R)
        self.betikler = ("varyantlar/h10-izgara/izgara_kos.py", "varyantlar/h04-critic-okuma/varyant_kos.py",
                         "varyantlar/h04-critic-okuma/maske.py", "varyantlar/h04-critic-okuma/critic_kanal_h04.py")
        self.sablonlar = {"h01": ("cot", "du_tartisma"), "h06": ("cot", "du_tartisma", "inatcilik_du"),
                          "h04": ("cot", "du_tartisma", "critic_okuma_v2", "critic_blok_du")}[self.rol]
        try:
            a.h01_run = kaynak_coz(self.rol, self.R, a.split, a.seed, a.kaynak_run, a.kaynak_varyant, a.kaynak_kuyruk,
                                   Path(a.out))
        except ValueError as e:
            print(f"[h10] KAYNAK: {e}", file=sys.stderr)
            raise SystemExit(2)
        self.kaynak_rel = a.h01_run
        self.kaynak_sha = sha256(WS / a.h01_run / "predictions.jsonl")

    def problem(self, k, h01s, a, cagir, eszamanli, sizinti):
        out = tur_ekle(self.rol, k["question"], k["gold"], a.seed, h01s, self.R, cagir, sizinti, eszamanli=eszamanli)
        out["kaynak_sha256"] = self.kaynak_sha
        out["kaynak_tur0_kaynak_run"] = h01s.get("tur0_kaynak_run")
        return out

    def denetle(self, soru, sat, h01s):
        return denetle(self.rol, soru, sat, h01s)

    def metrikler(self, satirlar, h01, sorular):
        m = metrikler_h10(satirlar, h01, sorular, self.rol, self.R)
        m["kaynak_run"] = Path(self.kaynak_rel).name
        m["kaynak_sha256"] = self.kaynak_sha
        try:
            m.update({k: v for k, v in butce_projeksiyonu().items() if not isinstance(v, dict)})
        except Exception as e:  # noqa: BLE001
            m["butce_hata"] = str(e)[:200]
        return m

    def ekstra_cfg(self, a):
        return {"betik": "varyantlar/h10-izgara/izgara_kos.py", "varyant": self.varyant, "izgara": IZGARA_SURUM,
                "rol": self.rol, "hedef_R": self.R, "kaynak_run": self.kaynak_rel, "kaynak_sha256": self.kaynak_sha,
                "degisen_tek_sey": "kaynak kayda (aynı rol R−1) aynı rol tanımıyla bir tartışma turu (t = R) eklenir",
                "ana_karar": f"karar_cogunluk^{self.R}", "kart_cagri_per_problem": self.kart_cagri,
                "seed_kurali_yeni_tur": f"Solver 100000+1000S+{100 * self.R}+j"
                                       + (f"; Critic 100000+1000S+{100 * self.R}+10" if self.rol == "h04" else ""),
                "notlar": "metrics.json'daki tur2_ortak kökenli delta_vs_h01 / val_accuracy_h01_eslesik / mcnemar_*_vs_h01 "
                          "anahtarları KAYNAK kaydın t=1 kararına (= aynı rol R=1) karşıdır; birincil anahtar delta_vs_R1."}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--butce" in argv:
        print(json.dumps(butce_projeksiyonu(), ensure_ascii=False, indent=1))
        return 0
    # test split'i ve kilit seçeneği dosya açılmadan ve dizin kurulmadan reddedilir (kart §4)
    if "--test-kilidi-ac" in argv or any(x in TEST_YASAK for x in argv) or any(x.startswith("--split=test") for x in argv):
        print("[h10] RED: H10 ızgarası yalnız validation (val300/smoke20) koşar; test split'i ve --test-kilidi-ac "
              "kabul edilmez (kart §4).", file=sys.stderr)
        return 2
    return T.kos_ana(KartH10(), argv)


if __name__ == "__main__":
    sys.exit(main())
