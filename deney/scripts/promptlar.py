#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
promptlar.py — TÜM prompt metinleri tek dosyada (PAYLAŞILAN ALTYAPI). Her şablonun sürümü ve sha1'i
koşum metriklerine yazılır; metin değişirse sha1 değişir → eski koşumlarla karşılaştırma geçersiz.

Saman adam tuzağı (literatur-cipa §8.10): tek-ajan CoT, SC ve debate rolleri AYNI son-cevap biçim
talimatını (BICIM_TALIMATI, Du ve ark. Şekil 15) ve aynı sistem prompt'unu (SISTEM_PROMPT=None) kullanır;
örnekleme/bütçe llm_istemci.py'deki tek kaynaktan gelir. Debate rolleri eklenirken BICIM_TALIMATI
değiştirilmez, yalnız yeni şablon eklenir.

SIZINTI KURALI: şablonlara YALNIZ problemin `question` metni girer. `answer`/`gold` hiçbir şablona
parametre olarak verilmez (cot_mesajlari imzası bunu zorlar; rakip_kos.py ayrıca çalışma anında denetler).

Kullanım:
    from promptlar import cot_mesajlari, prompt_kimligi
    mesajlar = cot_mesajlari(soru)          # [{"role":"user","content":...}]
    prompt_kimligi("cot")                    # {"ad","surum","sha1","sablon"}
"""
from __future__ import annotations

import hashlib
import re

SISTEM_PROMPT = None  # hiçbir kolda sistem prompt'u yok (Du ve ark. de kullanmaz)

# Du ve ark. (ICML 2024) Şekil 15 / repo gsm/gen_gsm.py son-cevap biçimi (süslü parantezler .format'tan sonra tekli)
BICIM_TALIMATI = ("Your final answer should be a single numerical number, in the form \\boxed{answer}, "
                  "at the end of your response.")
# Kojima ve ark. (NeurIPS 2022) sıfır-örnekli CoT tetikleyicisi (Tablo 4'te en iyi şablon)
KOJIMA_TETIK = "Let's think step by step."

_SABLONLAR = {
    # Tek-ajan sıfır-örnekli CoT (otoriter rakip). Tek aşamalı: Kojima'nın 2. aşama "Therefore, the answer
    # (arabic numerals) is" çağrısı yerine Du biçim talimatı (sapma: rakip/KURULUM.md "Protokol eşleme").
    "cot": {"surum": "cot-v1", "sablon": "{soru}\n\n" + KOJIMA_TETIK + " " + BICIM_TALIMATI},
}

# ─────────────── H01 debate rolleri (K4b, 2026-10-13; metinler hipotezler/H01.md §2'den HARFİYEN) ───────────────
# EKLEME: yukarıdaki "cot" şablonu ve BICIM_TALIMATI DEĞİŞMEDİ (cot sha1 73476251…6520 assert edilir).
# Yer tutucular kartla aynı: {question} {solution_1} {solution_2} {solution_3} {critic_feedback} {k}.
# Doldurma tek geçişli regex ile yapılır (debate_mesaj): .format KULLANILMAZ (\boxed{answer}), ve bir çözüm
# metninin içinde geçen "{question}" gibi diziler yeniden doldurulmaz.
_COZUM_BLOGU = "Solution 1:\n{solution_1}\n\nSolution 2:\n{solution_2}\n\nSolution 3:\n{solution_3}\n\n"
# (P_ODAK) Critic odak paragrafı — H02 yalnız bu satırı değiştirir (H01 §2 P2 notu)
CRITIC_ODAK_GENEL = "Check each solution carefully for any errors in its reasoning."
_SABLONLAR.update({
    # (P2) Critic: tek çağrı, 3 çözüm; BICIM_TALIMATI YOK (Critic \boxed yazmaz; kullanıcı onayı SIRALAMA §6.2)
    "critic_genel": {"surum": "critic-genel-v1", "sablon": (
        "You are reviewing three independent solutions to the same math word problem.\n\n"
        "Problem:\n{question}\n\n" + _COZUM_BLOGU + CRITIC_ODAK_GENEL + "\n\n"
        "For each solution, briefly explain whether its final answer is correct and, if it is not, point out the "
        "specific mistake. Judge a correct solution as CORRECT; it is perfectly acceptable for all three solutions "
        "to be correct. Do not give a final answer of your own and do not use \\boxed. Use at most three sentences "
        "per solution.\n\n"
        "End your response with exactly these three lines, writing either CORRECT or INCORRECT after each colon:\n"
        "VERDICT 1:\nVERDICT 2:\nVERDICT 3:")},
    # (P3) Solver revizyonu: Du Şekil 15 GSM8K tartışma prompt'u + Critic bloğu + "kendi çözümün" işareti
    "solver_revizyon": {"surum": "solver-revizyon-v1", "sablon": (
        "These are the solutions to the problem from three agents in the previous round. "
        "Solution {k} is your own previous solution.\n\n" + _COZUM_BLOGU +
        "A reviewer checked these solutions and wrote the following feedback:\n{critic_feedback}\n\n"
        "Using the solutions from other agents and the reviewer's feedback as additional information, can you "
        "provide your answer to the math problem? The original math problem is:\n{question}\n\n" + BICIM_TALIMATI)},
    # (P4) Judge: yalnız soru + S^t (Critic'i ve geçmişi görmez)
    "judge": {"surum": "judge-v1", "sablon": (
        "Here is a math word problem:\n{question}\n\nThree agents have proposed the following solutions:\n\n"
        + _COZUM_BLOGU +
        "You are the judge. Examine the solutions and decide the correct final answer to the problem. You may adopt "
        "the answer of any solution, or give a different answer if you conclude that all of them are wrong. "
        + BICIM_TALIMATI)},
})
# ─────────────── H01b (2026-10-13; hipotezler/H01b.md P2' metninden HARFİYEN) ───────────────
# H01'den TEK fark: Critic'in son talimat paragrafı (görünür gerekçe, "Review k:" satırları). Odak satırı
# CRITIC_ODAK_GENEL ortak kalır (H02 yalnız onu değiştirir). v1 şablonu silinmez (H01 dumanı onunla koşuldu).
_SABLONLAR["critic_genel_v2"] = {"surum": "critic-genel-v2", "sablon": (
    "You are reviewing three independent solutions to the same math word problem.\n\n"
    "Problem:\n{question}\n\n" + _COZUM_BLOGU + CRITIC_ODAK_GENEL + "\n\n"
    "Write your review in your visible response, not only in your private reasoning. For each solution, write a "
    "line starting with \"Review 1:\", \"Review 2:\" or \"Review 3:\" followed by one to three sentences that state "
    "whether its final answer is correct and, if it is not, the specific mistake. Judge a correct solution as "
    "CORRECT; it is perfectly acceptable for all three solutions to be correct. Do not give a final answer of your "
    "own and do not use \\boxed.\n\n"
    "End your response with exactly these three lines, writing either CORRECT or INCORRECT after each colon:\n"
    "VERDICT 1:\nVERDICT 2:\nVERDICT 3:")}
# ─────────────── H02 (K4 Tur 2, 2026-10-15; hipotezler/H02.md ⟦P_ODAK⟧ bloğundan HARFİYEN) ───────────────
# Ebeveyn H01b (critic-genel-v2): YALNIZ odak satırı CRITIC_ODAK_GENEL → CRITIC_ODAK_OKUMA. v2'nin görünür
# "Review k:" talimatı KORUNUR. Kart metni v1 tabanlı yazıldı (critic-okuma-v1); H01 koşulmadan H01b ile
# değiştirildiği için uygulanan sürüm v2 tabanlıdır (critic-okuma-v2). Eşleme ve diff:
# notlar/H02-uygulama-notu.md, varyantlar/h02-critic-odak/sablon_dogrula.py. Önceki şablonlar DEĞİŞMEDİ.
CRITIC_ODAK_OKUMA = (
    "Check each solution for errors in how it reads and sets up the problem. Focus on:\n"
    "- whether every quantity is taken from the problem text correctly (numbers, units, and words such as "
    "\"each\", \"per\", \"total\", \"remaining\", \"more than\", \"times as many\");\n"
    "- whether the relationships between the quantities are modeled exactly as the problem states them;\n"
    "- whether the solution answers exactly the question that is asked (the right quantity, in the right unit, "
    "at the right point in time).\n"
    "Arithmetic slips are rare in these solutions; do not re-check calculations line by line unless a number "
    "looks clearly inconsistent.")


def _odak_degistir(sablon: str, yeni_odak: str) -> str:
    """Critic şablonunda P_ODAK satırını (tam olarak bir kez geçmeli) yeni odak bloğuyla değiştirir."""
    assert sablon.count(CRITIC_ODAK_GENEL) == 1, "P_ODAK şablonda tam bir kez geçmeli"
    return sablon.replace(CRITIC_ODAK_GENEL, yeni_odak)


_SABLONLAR["critic_okuma_v2"] = {"surum": "critic-okuma-v2",
                                 "sablon": _odak_degistir(_SABLONLAR["critic_genel_v2"]["sablon"], CRITIC_ODAK_OKUMA)}
DEBATE_ROLLERI = ("critic_genel", "critic_genel_v2", "critic_okuma_v2", "solver_revizyon", "judge")
_YER_TUTUCU = re.compile(r"\{(question|solution_1|solution_2|solution_3|critic_feedback|k)\}")


def debate_mesaj(ad: str, question: str, cozumler: list[str], k: int | None = None,
                 critic_feedback: str | None = None) -> list[dict]:
    """Debate rol mesajları (P2–P4). Parametreler YALNIZ soru metni ve modelin ürettiği (paylaşılabilir) içerik;
    `answer`/`gold` parametresi YOK (sızıntı kuralı). cozumler: 3 metin (Solver 1-2-3 sırası, yer tutucular
    çağıran tarafından uygulanmış)."""
    if ad not in DEBATE_ROLLERI:
        raise KeyError(ad)
    if len(cozumler) != 3:
        raise ValueError("üç çözüm gerekir")
    deger = {"question": question.strip(), "solution_1": cozumler[0], "solution_2": cozumler[1],
             "solution_3": cozumler[2]}
    if ad == "solver_revizyon":
        if k not in (1, 2, 3) or critic_feedback is None:
            raise ValueError("revizyon için k ∈ {1,2,3} ve critic_feedback gerekir")
        deger["k"] = str(k)
        deger["critic_feedback"] = critic_feedback
    sablon = _SABLONLAR[ad]["sablon"]
    return _mesajlar(_YER_TUTUCU.sub(lambda m: deger[m.group(1)], sablon))


def _sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def prompt_kimligi(ad: str) -> dict:
    s = _SABLONLAR[ad]
    return {"ad": ad, "surum": s["surum"], "sha1": _sha1(s["sablon"]), "sablon": s["sablon"],
            "sistem_prompt_sha1": _sha1(SISTEM_PROMPT) if SISTEM_PROMPT else None}


def _mesajlar(kullanici: str) -> list[dict]:
    m = [{"role": "system", "content": SISTEM_PROMPT}] if SISTEM_PROMPT else []
    return m + [{"role": "user", "content": kullanici}]


def cot_mesajlari(soru: str) -> list[dict]:
    """Tek-ajan CoT mesajları. Parametre YALNIZ soru metni (question alanı)."""
    # .format KULLANILMAZ: şablondaki "\boxed{answer}" süslü parantezleri format alanı sanılır
    return _mesajlar(_SABLONLAR["cot"]["sablon"].replace("{soru}", soru.strip(), 1))


def tum_kimlikler() -> dict:
    return {ad: {k: v for k, v in prompt_kimligi(ad).items() if k != "sablon"} for ad in _SABLONLAR}


# ─────────────── ministral-8b kolu H01 (K4b, 2026-10-20; hipotezler/H01.md §1) ───────────────
# YALNIZ EKLEME: yukarıdaki şablonlar (cot-v1 sha1 73476251…6520 dahil) DEĞİŞMEDİ.
# Du ve ark. `construct_message` metni, rakip/llm_multiagent_debate/gsm/gen_gsm.py (pinli commit
# 9846749350eb917ae5bfaaff4c645fc705b8d3af, dosya sha1 c0a8648015f7e1f1fd64e873f5f5d057ba06ce21) satır 6–19'dan
# HARFİYEN. Du'daki "\\boxed{{answer}}" .format sonrası tekli parantezdir → burada "\\boxed{answer}".
# Doldurma birleştirmeyle (Du ile aynı: ajan content'i ve soru ham hâliyle eklenir; .format yok).
DU_GEN_GSM_SHA1 = "c0a8648015f7e1f1fd64e873f5f5d057ba06ce21"
DU_ONEK = "These are the solutions to the problem from other agents: "
DU_AJAN_BLOGU = "\n\n One agent solution: ```{}```"
DU_SONEK = ("\n\n Using the solutions from other agents as additional information, can you provide your answer to "
            "the math problem? \n The original math problem is {}. Your final answer should be a single numerical "
            "number, in the form \\boxed{answer}, at the end of your response.")
_SABLONLAR["du_tartisma"] = {"surum": "du-construct-message-9846749", "sablon": (
    DU_ONEK + DU_AJAN_BLOGU.replace("{}", "{solution_1}") + DU_AJAN_BLOGU.replace("{}", "{solution_2}")
    + DU_SONEK.replace("{}", "{question}", 1))}


def du_tartisma_mesaji(question: str, diger_cevaplar: list[str]) -> dict:
    """Du `construct_message(agents, question, idx)` eşdeğeri: diger_cevaplar = diğer ajanların (artan j sırasıyla)
    önceki tur `content`'leri. Parametre YALNIZ soru metni ve model içeriği (sızıntı kuralı)."""
    if not diger_cevaplar:
        raise ValueError("H01'de diğer ajan sayısı 2; boş liste Du'nun tek-ajan dalıdır (kullanılmaz)")
    s = DU_ONEK
    for c in diger_cevaplar:
        s = s + DU_AJAN_BLOGU.replace("{}", c, 1)
    s = s + DU_SONEK.replace("{}", question, 1)
    return {"role": "user", "content": s}


# ─────────────── ministral-8b kolu Tur 2 (K4b, 2026-10-20; hipotezler/H06.md §1 ve H04.md §1) ───────────────
# YALNIZ EKLEME: yukarıdaki şablonlar ve fonksiyonlar DEĞİŞMEDİ (cot, du_tartisma, judge, critic_okuma_v2 sha1'leri
# varyantlar/tur2-ortak/test_ortak.py'de assert edilir). Metinler kartlardan HARFİYEN; kartta "\n\n" yazımı Python
# kaçışıdır (DU_AJAN_BLOGU ile aynı biçim: iki satır sonu + bir boşluk).
# Konum (iki kartta da): son ajan bloğundan hemen sonra, DU_SONEK'ten hemen önce. Ek blok çıkarılınca mesaj
# du_tartisma_mesaji(...) ile BAYT EŞİT olur (tek-değişken kanıtı; du_tartisma_mesaji_ekli bunu yapısal olarak sağlar).
INATCILIK_DU = ("\n\n Before you answer, re-read the original problem and check your own previous solution against it. "
                "The other agents' solutions may contain mistakes. Change your previous answer only if you can point to "
                "a specific error in your own reasoning; do not change it merely because the other agents reached a "
                "different answer or because they agree with each other. If you find no such error, keep your previous "
                "answer.")
CRITIC_BLOK_DU = ("\n\n A reviewer checked all three solutions from the previous round, including your own. In the review, "
                  "Solution {k} is your own previous solution, and the two solutions shown above are Solution {a} and "
                  "Solution {b}, in that order. Numbers that the reviewer introduced and that do not appear in the problem "
                  "or in any of the three solutions have been replaced by [N]. The review: ```{critic_feedback}```")
_SABLONLAR["inatcilik_du"] = {"surum": "inatcilik-du-v1", "sablon": (
    DU_ONEK + DU_AJAN_BLOGU.replace("{}", "{solution_1}") + DU_AJAN_BLOGU.replace("{}", "{solution_2}")
    + INATCILIK_DU + DU_SONEK.replace("{}", "{question}", 1))}
_SABLONLAR["critic_blok_du"] = {"surum": "critic-blok-du-v1", "sablon": CRITIC_BLOK_DU}
_CRITIC_BLOK_YT = re.compile(r"\{(k|a|b|critic_feedback)\}")


def du_tartisma_mesaji_ekli(question: str, diger_cevaplar: list[str], ek: str) -> dict:
    """Du mesajı + `ek` bloğu (son ajan bloğundan sonra, DU_SONEK'ten önce). ek = "" → du_tartisma_mesaji ile birebir."""
    taban = du_tartisma_mesaji(question, diger_cevaplar)["content"]
    sonek = DU_SONEK.replace("{}", question, 1)
    assert taban.endswith(sonek)
    return {"role": "user", "content": taban[:len(taban) - len(sonek)] + ek + sonek}


def inatcilik_du_mesaji(question: str, diger_cevaplar: list[str]) -> dict:
    """H06: Du mesajı + INATCILIK_DU paragrafı."""
    return du_tartisma_mesaji_ekli(question, diger_cevaplar, INATCILIK_DU)


def critic_blok_du(k: int, a: int, b: int, critic_feedback: str) -> str:
    """H04 CRITIC_BLOK (k = alıcı ajanın 1-tabanlı indeksi; a < b diğer ikisi). Tek geçişli doldurma: Critic metnindeki
    süslü parantezler/yer tutucu benzeri diziler yeniden doldurulmaz. critic_feedback = MASKELİ Critic metni."""
    if sorted({k, a, b}) != [1, 2, 3] or not a < b:
        raise ValueError("k, a, b = {1,2,3} permütasyonu ve a < b olmalı")
    deger = {"k": str(k), "a": str(a), "b": str(b), "critic_feedback": critic_feedback}
    return _CRITIC_BLOK_YT.sub(lambda m: deger[m.group(1)], CRITIC_BLOK_DU)


# ─────────────── EK KOL H07 (2026-10-21; hipotezler/H07-tot.md §1) ───────────────
# YALNIZ EKLEME: yukarıdaki şablonlar, fonksiyonlar ve _SABLONLAR sözlüğü DEĞİŞMEDİ (tur2-ortak/test_ortak.py
# `test_promptlar_yalniz_ekleme` _SABLONLAR anahtar kümesini sabitler → ToT şablonu ayrı sözlükte, _SABLONLAR_EK).
# Hulbert (2023) bloğu, github.com/dave1010/tree-of-thought-prompting pinli commit c508ff76b4732e69edfb5c13a784f7add5ed51ca
# README.md "## Tree-of-Thought Prompting" bölümünden HARFİYEN (6 satır, "\n" ile birleşik; düz ASCII kesme işareti; üç ASCII
# nokta). Kaynak dosyanın yerel kopyası varyantlar/h07-tot/kaynak/hulbert_README_c508ff76.md (sha1 aşağıda); tot_kos.py her
# koşumda bloğu bu dosyadan programatik olarak çıkarır ve HULBERT_TOT ile karşılaştırır (assert).
HULBERT_COMMIT = "c508ff76b4732e69edfb5c13a784f7add5ed51ca"
HULBERT_README_SHA1 = "8782cd476f6a375cc30c55c0d99a10189b93ef5d"
HULBERT_TOT = ("Imagine three different experts are answering this question.\n"
               "All experts will write down 1 step of their thinking,\n"
               "then share it with the group.\n"
               "Then all experts will go on to the next step, etc.\n"
               "If any expert realises they're wrong at any point then they leave.\n"
               "The question is...")
# Şablon: HULBERT_TOT + "\n\n" + {soru} + "\n\n" + BICIM_TALIMATI (Kojima tetikleyicisi YOK; biçim talimatı CoT ile bayt eşit)
_SABLONLAR_EK = {"tot_hulbert": {"surum": "tot-hulbert-c508ff7", "sablon": HULBERT_TOT + "\n\n{soru}\n\n" + BICIM_TALIMATI}}


def prompt_kimligi_ek(ad: str) -> dict:
    """EK kol şablon kimliği (prompt_kimligi ile aynı biçim + kaynak README sha1/commit)."""
    s = _SABLONLAR_EK[ad]
    return {"ad": ad, "surum": s["surum"], "sha1": _sha1(s["sablon"]), "sablon": s["sablon"],
            "sistem_prompt_sha1": _sha1(SISTEM_PROMPT) if SISTEM_PROMPT else None,
            "kaynak_commit": HULBERT_COMMIT, "kaynak_readme_sha1": HULBERT_README_SHA1}


def tot_mesajlari(soru: str) -> list[dict]:
    """H07 tek-ajan sıfır-örnekli ToT (Hulbert) mesajları. Parametre YALNIZ soru metni (question alanı). Doldurma
    cot_mesajlari ile aynı: .replace("{soru}", soru.strip(), 1); .format yok; sistem prompt'u yok."""
    return _mesajlar(_SABLONLAR_EK["tot_hulbert"]["sablon"].replace("{soru}", soru.strip(), 1))


if __name__ == "__main__":
    import json
    for ad in _SABLONLAR:
        k = prompt_kimligi(ad)
        print(json.dumps({x: k[x] for x in ("ad", "surum", "sha1")}, ensure_ascii=False))
        print(k["sablon"])
