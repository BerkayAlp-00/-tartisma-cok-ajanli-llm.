#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
react_istem.py — H09 ReAct istemi (kart hipotezler/H09-react.md §1; bağlayıcı) + pinli kaynak denetimi.

Parçalar LangChain `langchain==0.3.27` (commit bdf1cd383ce36dc18381a3bf3fb0a579337a32b5) ve langchain-community
(commit dbbeccb50013354a74af43d8cb9eeb30eb0fb4f1) dosyalarının yerel kopyalarından (kaynak/) HARFİYEN alınır. Aşağıdaki
sabitler kartın metnidir; `kaynak_denetle()` aynı parçaları kaynak dosyalardan `ast` ile (dosya ÇALIŞTIRILMADAN) çıkarıp
assert eder. Uyuşmazlık → koşum başlamaz (react_kos rc=2). Bağlayıcı olan kaynaktır.

SABLON = PREFIX + "\\n\\n" + "Calculator: " + ARAC_ACIKLAMA + "\\n\\n" + FORMAT_INSTRUCTIONS(tool_names=Calculator) + "\\n\\n" + SUFFIX
{input} = soru.strip() + "\\n\\n" + BICIM_TALIMATI (promptlar.py'den; CoT ile bayt eşit). Doldurma tek geçişte, `.format` YOK:
şablon {input} ve {agent_scratchpad} yer tutucularında bölünür ve parçalar birleştirilir (model metnindeki süslü parantezler
ve sorudaki olası yer tutucu dizgeleri yeniden doldurulmaz). Her çağrı TEK `user` mesajı (promptlar._mesajlar; sistem yok).
"""
from __future__ import annotations

import ast
import hashlib
import json
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
WS = BURASI.parents[1]
if str(WS / "scripts") not in sys.path:
    sys.path.insert(0, str(WS / "scripts"))
import promptlar as P  # noqa: E402

REACT_SURUM = "react-lc-0.3.27-bdf1cd3"
LC_COMMIT = "bdf1cd383ce36dc18381a3bf3fb0a579337a32b5"
LCC_COMMIT = "dbbeccb50013354a74af43d8cb9eeb30eb0fb4f1"
KAYNAK = BURASI / "kaynak"
KAYNAK_DOSYALARI = {   # yerel ad → (depo, commit, depo içi yol)
    "lc_mrkl_prompt.py": ("langchain-ai/langchain", LC_COMMIT, "libs/langchain/langchain/agents/mrkl/prompt.py"),
    "lc_mrkl_base.py": ("langchain-ai/langchain", LC_COMMIT, "libs/langchain/langchain/agents/mrkl/base.py"),
    "lc_mrkl_output_parser.py": ("langchain-ai/langchain", LC_COMMIT, "libs/langchain/langchain/agents/mrkl/output_parser.py"),
    "lc_agent.py": ("langchain-ai/langchain", LC_COMMIT, "libs/langchain/langchain/agents/agent.py"),
    "lc_tools.py": ("langchain-ai/langchain", LC_COMMIT, "libs/langchain/langchain/agents/tools.py"),
    "lcc_load_tools.py": ("langchain-ai/langchain-community", LCC_COMMIT,
                          "libs/community/langchain_community/agent_toolkits/load_tools.py"),
}

# ── kartın metni (§1) ──
LC_PREFIX = "Answer the following questions as best you can. You have access to the following tools:"
LC_FORMAT_INSTRUCTIONS = """Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question"""
LC_SUFFIX = """Begin!

Question: {input}
Thought:{agent_scratchpad}"""
ARAC_ADI = "Calculator"
ARAC_ACIKLAMA_LC = "Useful for when you need to answer questions about math."
ARAC_GIRDI_TANIMI = ("The input must be a single arithmetic expression that uses only numbers, parentheses and the operators "
                     "+, -, *, / and **, for example (12 + 3) * 4 / 5.")
ARAC_ACIKLAMA = ARAC_ACIKLAMA_LC + " " + ARAC_GIRDI_TANIMI
REACT_SABLON = (LC_PREFIX + "\n\n" + ARAC_ADI + ": " + ARAC_ACIKLAMA + "\n\n"
                + LC_FORMAT_INSTRUCTIONS.replace("{tool_names}", ARAC_ADI) + "\n\n" + LC_SUFFIX)
# ── döngü sabitleri (§3; kaynaktan assert) ──
OBSERVATION_PREFIX = "Observation: "
LLM_PREFIX = "Thought:"
STOP = ["\n" + OBSERVATION_PREFIX.rstrip(), "\n\t" + OBSERVATION_PREFIX.rstrip()]
FINAL_ANSWER_ACTION = "Final Answer:"
EYLEM_REGEX = r"Action\s*\d*\s*:[\s]*(.*?)[\s]*Action\s*\d*\s*Input\s*\d*\s*:[\s]*(.*)"
EKSIK_ACTION_REGEX = r"Action\s*\d*\s*:[\s]*(.*?)"
EKSIK_INPUT_REGEX = r"[\s]*Action\s*\d*\s*Input\s*\d*\s*:[\s]*(.*)"
HATA_EKSIK_ACTION = "Invalid Format: Missing 'Action:' after 'Thought:"
HATA_EKSIK_INPUT = "Invalid Format: Missing 'Action Input:' after 'Action:'"
HATA_GECERSIZ_YANIT = "Invalid or incomplete response"
GENERATE_EKI = "\n\nI now need to return a final answer based on the previous steps:"
MAX_ITERASYON = 6


def gecersiz_arac_gozlemi(eylem: str) -> str:
    """tools.InvalidTool._run: f"{requested_tool_name} is not a valid tool, " f"try one of [{available_tool_names_str}]." """
    return f"{eylem} is not a valid tool, try one of [{ARAC_ADI}]."


def sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def _sha1_dosya(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


# ───────────────────────────── istem ─────────────────────────────
_I, _S = "{input}", "{agent_scratchpad}"
assert REACT_SABLON.count(_I) == 1 and REACT_SABLON.count(_S) == 1 and REACT_SABLON.endswith(_S)
_ON, _ORTA = REACT_SABLON.split(_I)[0], REACT_SABLON.split(_I)[1][:-len(_S)]


def react_girdisi(soru: str) -> str:
    return soru.strip() + "\n\n" + P.BICIM_TALIMATI


def react_metni(soru: str, scratchpad: str) -> str:
    """Doldurulmuş şablon (tek geçiş): ön + {input} + orta + scratchpad."""
    return _ON + react_girdisi(soru) + _ORTA + scratchpad


def react_mesaji(soru: str, scratchpad: str) -> list[dict]:
    return P._mesajlar(react_metni(soru, scratchpad))


def scratchpad_kur(adimlar: list[tuple[str, str]]) -> str:
    """Agent._construct_scratchpad: log + "\\n" + observation_prefix + gözlem + "\\n" + llm_prefix."""
    return "".join(f"{log}\n{OBSERVATION_PREFIX}{obs}\n{LLM_PREFIX}" for log, obs in adimlar)


# ───────────────────────────── pinli kaynak denetimi ─────────────────────────────
def _agac(ad: str) -> ast.Module:
    return ast.parse((KAYNAK / ad).read_text(encoding="utf-8"))   # yalnız ayrıştırma; kaynak ÇALIŞTIRILMAZ


def _modul_sabiti(agac: ast.Module, ad: str):
    for d in agac.body:
        if isinstance(d, ast.Assign) and any(isinstance(t, ast.Name) and t.id == ad for t in d.targets):
            return ast.literal_eval(d.value)
    raise ValueError(f"kaynakta {ad} yok")


def _fonksiyon(agac: ast.AST, ad: str, sinif: str | None = None):
    """sinif verilirse YALNIZ o sınıfın (doğrudan) metodu; aynı adlı başka sınıf metotları karışmaz."""
    if sinif is not None:
        for c in ast.walk(agac):
            if isinstance(c, ast.ClassDef) and c.name == sinif:
                for d in c.body:
                    if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef)) and d.name == ad:
                        return d
        raise ValueError(f"kaynakta {sinif}.{ad}() yok")
    for d in ast.walk(agac):
        if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef)) and d.name == ad:
            return d
    raise ValueError(f"kaynakta {ad}() yok")


def _donus_sabiti(agac: ast.AST, fonk: str, sinif: str | None = None) -> str:
    for d in ast.walk(_fonksiyon(agac, fonk, sinif)):
        if isinstance(d, ast.Return) and isinstance(d.value, ast.Constant):
            return d.value.value
    raise ValueError(f"{fonk}() sabit döndürmüyor")


def _sabitler(agac: ast.AST) -> set:
    return {d.value for d in ast.walk(agac) if isinstance(d, ast.Constant) and isinstance(d.value, str)}


def kaynak_denetle() -> dict:
    """Kaynak dosyalardan çıkarılan parçalar kartın sabitleriyle HARFİYEN aynı olmalı. Dönüş: kaynak kimliği."""
    hatalar = []

    def es(ad, kaynak, kart):
        if kaynak != kart:
            hatalar.append(f"{ad}: kaynak {kaynak!r} ≠ kart {kart!r}")
    pr = _agac("lc_mrkl_prompt.py")
    es("PREFIX", _modul_sabiti(pr, "PREFIX"), LC_PREFIX)
    es("FORMAT_INSTRUCTIONS", _modul_sabiti(pr, "FORMAT_INSTRUCTIONS"), LC_FORMAT_INSTRUCTIONS)
    es("SUFFIX", _modul_sabiti(pr, "SUFFIX"), LC_SUFFIX)
    es("FORMAT_INSTRUCTIONS.format(tool_names)", _modul_sabiti(pr, "FORMAT_INSTRUCTIONS").format(tool_names=ARAC_ADI),
       LC_FORMAT_INSTRUCTIONS.replace("{tool_names}", ARAC_ADI))
    base_txt = (KAYNAK / "lc_mrkl_base.py").read_text(encoding="utf-8")
    base = ast.parse(base_txt)
    es("observation_prefix", _donus_sabiti(base, "observation_prefix", "ZeroShotAgent"), OBSERVATION_PREFIX)
    es("llm_prefix", _donus_sabiti(base, "llm_prefix", "ZeroShotAgent"), LLM_PREFIX)
    if 'template = f"{prefix}\\n\\n{tool_strings}\\n\\n{format_instructions}\\n\\n{suffix}"' not in base_txt:
        hatalar.append("create_prompt birleştirmesi kaynakta bulunamadı")
    if 'tool_names = ", ".join([tool.name for tool in tools])' not in base_txt:
        hatalar.append("tool_names birleştirmesi kaynakta bulunamadı")
    op = _agac("lc_mrkl_output_parser.py")
    es("FINAL_ANSWER_ACTION", _modul_sabiti(op, "FINAL_ANSWER_ACTION"), FINAL_ANSWER_ACTION)
    es("MISSING_ACTION_AFTER_THOUGHT", _modul_sabiti(op, "MISSING_ACTION_AFTER_THOUGHT_ERROR_MESSAGE"), HATA_EKSIK_ACTION)
    es("MISSING_ACTION_INPUT_AFTER_ACTION", _modul_sabiti(op, "MISSING_ACTION_INPUT_AFTER_ACTION_ERROR_MESSAGE"), HATA_EKSIK_INPUT)
    parse_sab = _sabitler(_fonksiyon(op, "parse", "MRKLOutputParser"))
    for ad, rx in (("eylem regex", EYLEM_REGEX), ("eksik Action regex", EKSIK_ACTION_REGEX),
                   ("eksik Action Input regex", EKSIK_INPUT_REGEX)):
        if rx not in parse_sab:
            hatalar.append(f"{ad} parse() içinde yok: {rx!r}")
    ag_txt = (KAYNAK / "lc_agent.py").read_text(encoding="utf-8")
    ag = ast.parse(ag_txt)
    stop_kaynak = ['f"\\n{self.observation_prefix.rstrip()}"', 'f"\\n\\t{self.observation_prefix.rstrip()}"']
    if not all(s in ast.get_source_segment(ag_txt, _fonksiyon(ag, "_stop", "Agent")) for s in stop_kaynak):
        hatalar.append("Agent._stop dizileri kaynakta beklenen biçimde değil")
    es("stop (hesaplanan)", [f"\n{_donus_sabiti(base, 'observation_prefix', 'ZeroShotAgent').rstrip()}",
                             f"\n\t{_donus_sabiti(base, 'observation_prefix', 'ZeroShotAgent').rstrip()}"], STOP)
    if GENERATE_EKI not in _sabitler(_fonksiyon(ag, "return_stopped_response", "Agent")):
        hatalar.append("generate eki return_stopped_response içinde yok")
    if HATA_GECERSIZ_YANIT not in _sabitler(_fonksiyon(ag, "_iter_next_step", "AgentExecutor")):
        hatalar.append("'Invalid or incomplete response' _iter_next_step içinde yok")
    if ('thoughts += f"\\n{self.observation_prefix}{observation}\\n{self.llm_prefix}"'
            not in ast.get_source_segment(ag_txt, _fonksiyon(ag, "_construct_scratchpad", "Agent"))):
        hatalar.append("_construct_scratchpad biçimi kaynakta bulunamadı")
    tl_txt = (KAYNAK / "lc_tools.py").read_text(encoding="utf-8")
    if not ('f"{requested_tool_name} is not a valid tool, "' in tl_txt and 'f"try one of [{available_tool_names_str}]."' in tl_txt):
        hatalar.append("InvalidTool iletisi kaynakta bulunamadı")
    lt = _agac("lcc_load_tools.py")
    arac = None
    for d in ast.walk(_fonksiyon(lt, "_get_llm_math")):
        if isinstance(d, ast.Call) and getattr(d.func, "id", None) == "Tool":
            kw = {k.arg: ast.literal_eval(k.value) for k in d.keywords if k.arg in ("name", "description")}
            arac = (kw.get("name"), kw.get("description"))
    es("llm-math aracı (ad, açıklama)", arac, (ARAC_ADI, ARAC_ACIKLAMA_LC))
    if hatalar:
        raise ValueError("KAYNAK DENETİMİ BAŞARISIZ: " + " | ".join(hatalar))
    return {"surum": REACT_SURUM, "langchain_commit": LC_COMMIT, "langchain_community_commit": LCC_COMMIT,
            "dosyalar": {ad: {"depo": d, "commit": c, "yol": y, "sha1": _sha1_dosya(KAYNAK / ad)}
                         for ad, (d, c, y) in KAYNAK_DOSYALARI.items()},
            "sablon_sha1": sha1(REACT_SABLON), "arac_girdi_tanimi_sha1": sha1(ARAC_GIRDI_TANIMI),
            "bicim_talimati_sha1": sha1(P.BICIM_TALIMATI)}


def react_kimligi() -> dict:
    k = kaynak_denetle()
    return {"ad": "react_lc_zero_shot", "surum": REACT_SURUM, "sha1": k["sablon_sha1"], "sablon": REACT_SABLON,
            "sistem_prompt_sha1": sha1(P.SISTEM_PROMPT) if P.SISTEM_PROMPT else None, "kaynak": k}


def kaynak_listesi_dogrula() -> list[str]:
    """kaynak/SHA1SUMS ile yerel kopyalar aynı mı (indirme sonrası değişmedi mi)."""
    p = KAYNAK / "SHA1SUMS"
    if not p.exists():
        return ["kaynak/SHA1SUMS yok"]
    bek = dict(reversed(s.split(None, 1)) for s in p.read_text(encoding="utf-8").splitlines() if s.strip())
    bek = {k.strip(): v for k, v in bek.items()}
    return [f"{ad}: sha1 {_sha1_dosya(KAYNAK / ad)} ≠ {bek.get(ad)}" for ad in KAYNAK_DOSYALARI
            if bek.get(ad) != _sha1_dosya(KAYNAK / ad)]


if __name__ == "__main__":
    print(json.dumps({k: v for k, v in react_kimligi().items() if k != "sablon"}, ensure_ascii=False, indent=1))
    print(REACT_SABLON)
