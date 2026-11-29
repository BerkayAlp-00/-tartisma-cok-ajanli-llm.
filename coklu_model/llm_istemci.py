#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
llm_istemci.py — Mistral La Plateforme /v1/chat/completions istemcisi (PAYLAŞILAN ALTYAPI: rakip_kos.py,
SC kontrolü, debate varyantları hepsi BUNU kullanır → tüm kollar aynı model/örnekleme/bütçe).

Miras: qwen3:8b/Ollama workspace'inin istemcisiyle (scripts/_miras/llm_istemci_ollama.py) AYNI API yüzeyi
(LLMIstemci, CagriSonucu, on_kontrol, sohbet, toplu, sayaclar, ps, kapat, guvenli_num_predict). Farklar:
  * Arka uç: HTTPS API, anahtar ~/.config/mistral/api_key (veya MISTRAL_API_KEY); anahtar HİÇBİR çıktıya yazılmaz.
  * Model PİNLİ sürüm: ministral-8b-2512 (ağırlıkları açık; "-latest" takma adı YASAK). Ollama digest'i yerine
    on_kontrol /v1/models'ta modelin varlığını ve sürüm kimliğini doğrular; yanıttaki `model` alanı her çağrıda
    kaydedilir ve beklenen kimlikten farklıysa sayılır (n_model_uyumsuz).
  * Thinking yok (ministral-8b akıl yürütme modeli değil) → `thinking` alanı hep "".
  * Bağlam 256k → NUM_CTX bilgi amaçlı; kırpılma yalnız max_tokens (NUM_PREDICT) sınırından (finish_reason=length).
  * Hız sınırı: hesap 188 istek/dk, 625k token/dk (K1 sondası, 2026-10-20). İstemci içi kayan pencere sınırlayıcı
    RPM_SINIRI (varsayılan 170) — TÜM iş parçacıkları paylaşır; 429'da Retry-After/üstel bekleme ile yeniden dener.
    Aynı anda TEK koşum süreci (kuyruk paralel=1) varsayılır.
  * Seed: API `random_seed` alanı. API tarafında bit-bit determinizm garanti DEĞİL (makalede beyan).
"""
from __future__ import annotations

import collections
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Iterator

import httpx

# ───────────── TEK DOĞRULUK KAYNAĞI (K1 protokol sabitleri) ─────────────
HOST = "https://api.mistral.ai"
MODEL = os.environ.get("DEBATE_MODEL", "ministral-8b-2512")            # pinli sürüm (K1 kararı); takma ad kullanılmaz
MODEL_DIGEST = MODEL                   # API'de digest yok → pinli sürüm kimliği bu rolü üstlenir
THINK = False
ORNEKLEME = {"temperature": 0.7, "top_p": 0.95}   # K1: tüm kollarda aynı; çeşitlilik (SC/debate) için açgözlü YASAK
NUM_CTX = 262144                       # model bağlamı (/v1/models max_context_length); bilgi amaçlı
NUM_PREDICT = int(os.environ.get("DEBATE_NUM_PREDICT", 4096))   # max_tokens; CoT ort. ~250 tok (K1 sondası)
PROMPT_PAYI = 0
PARALEL = int(os.environ.get("DEBATE_PARALEL", 12))
RPM_SINIRI = int(os.environ.get("MISTRAL_RPM", 170))             # hesap sınırı 188/dk; %10 pay
KEEP_ALIVE = None
YENIDEN_DENEME = 6
BEKLEME_TABANI_SN = 2.0
ZAMAN_ASIMI_SN = 300.0


def _anahtar() -> str:
    k = os.environ.get("MISTRAL_API_KEY")
    if not k:
        p = Path.home() / ".config/mistral/api_key"
        k = p.read_text().strip() if p.exists() else ""
    return k


class OnKontrolHatasi(RuntimeError):
    """API/model ön kontrolü başarısız (koşum başlamamalı, rc≠0)."""


@dataclass
class CagriSonucu:
    content: str = ""
    thinking: str = ""
    prompt_eval_count: int | None = None
    eval_count: int | None = None
    done_reason: str | None = None
    sure_sn: float = 0.0
    model: str = ""
    model_digest: str = ""
    seed: int | None = None
    n_yeniden_deneme: int = 0
    hata: str | None = None
    baglam_riski: bool = False
    kirpildi: bool = False
    toplam_baglam: int | None = None
    total_duration_sn: float | None = None
    load_duration_sn: float | None = None
    prompt_eval_duration_sn: float | None = None
    eval_duration_sn: float | None = None
    ekstra: dict = field(default_factory=dict)

    def sozluk(self) -> dict:
        return asdict(self)


def istemci_yapilandirmasi(num_ctx: int = NUM_CTX, num_predict: int = NUM_PREDICT) -> dict:
    return {"host": HOST, "arka_uc": "mistral-api", "model": MODEL, "model_digest": MODEL_DIGEST, "think": THINK,
            "ornekleme": dict(ORNEKLEME), "num_ctx": num_ctx, "num_predict": num_predict,
            "paralel": PARALEL, "rpm_siniri": RPM_SINIRI, "yeniden_deneme": YENIDEN_DENEME,
            "zaman_asimi_sn": ZAMAN_ASIMI_SN}


def tahmini_prompt_token(mesajlar: list[dict]) -> int:
    return sum(len(m.get("content") or "") // 3 + 16 for m in mesajlar) + 32


def guvenli_num_predict(mesajlar: list[dict], num_ctx: int = NUM_CTX, num_predict: int = NUM_PREDICT,
                        pay: int = 32) -> int:
    """Miras API. 256k bağlamda pratikte hep num_predict döner (tüm kollarda aynı kural)."""
    return max(256, min(num_predict, num_ctx - tahmini_prompt_token(mesajlar) - pay))


class _HizSinirlayici:
    """Kayan 60 sn pencerede en çok `rpm` istek (süreç geneli, iş parçacığı güvenli)."""

    def __init__(self, rpm: int):
        self.rpm, self.q, self.k = rpm, collections.deque(), threading.Lock()

    def bekle(self):
        while True:
            with self.k:
                t = time.monotonic()
                while self.q and t - self.q[0] > 60.0:
                    self.q.popleft()
                if len(self.q) < self.rpm:
                    self.q.append(t)
                    return
                bek = 60.0 - (t - self.q[0]) + 0.05
            time.sleep(max(bek, 0.05))


_SINIRLAYICI = _HizSinirlayici(RPM_SINIRI)


class LLMIstemci:
    def __init__(self, host: str = HOST, model: str = MODEL, beklenen_digest: str = MODEL_DIGEST,
                 num_ctx: int = NUM_CTX, num_predict: int = NUM_PREDICT, think: bool = THINK,
                 paralel: int = PARALEL, ornekleme: dict | None = None):
        self.host, self.model, self.beklenen_digest = host.rstrip("/"), model, beklenen_digest
        self.num_ctx, self.num_predict, self.think, self.paralel = num_ctx, num_predict, think, paralel
        self.ornekleme = dict(ORNEKLEME if ornekleme is None else ornekleme)
        key = _anahtar()
        if not key:
            raise OnKontrolHatasi("Mistral API anahtarı yok (MISTRAL_API_KEY veya ~/.config/mistral/api_key)")
        self._http = httpx.Client(timeout=httpx.Timeout(ZAMAN_ASIMI_SN, connect=15.0),
                                  limits=httpx.Limits(max_connections=paralel + 2),
                                  headers={"Authorization": f"Bearer {key}"})
        self._kilit = threading.Lock()
        self._say = {"n_cagri": 0, "n_basarili": 0, "n_yeniden_deneme": 0, "n_hata": 0, "n_429": 0,
                     "toplam_girdi_token": 0, "toplam_cikti_token": 0, "n_kirpildi": 0, "n_baglam_riski": 0,
                     "n_model_uyumsuz": 0}
        self.sunucu_bilgisi: dict = {}

    def on_kontrol(self) -> dict:
        try:
            r = self._http.get(f"{self.host}/v1/models", timeout=20)
        except Exception as e:  # noqa: BLE001
            raise OnKontrolHatasi(f"Mistral API'ye ulaşılamadı: {e!r}") from e
        if r.status_code != 200:
            raise OnKontrolHatasi(f"/v1/models HTTP {r.status_code}: {r.text[:200]}")
        m = [x for x in r.json().get("data", []) if x.get("id") == self.model]
        if not m:
            raise OnKontrolHatasi(f"pinli model '{self.model}' API'de yok (sürüm kaldırılmış olabilir → DUR)")
        m = m[0]
        if m.get("deprecation"):
            raise OnKontrolHatasi(f"model '{self.model}' kullanımdan kalkma tarihli: {m['deprecation']}")
        self.sunucu_bilgisi = {"ollama_surum": None, "api": "mistral-v1", "model_digest": self.model,
                               "model_kimligi": m.get("id"), "max_context_length": m.get("max_context_length"),
                               "olusturma": m.get("created"), "quantization": None, "parameter_size": None,
                               "yuklu_mu": True}
        return self.sunucu_bilgisi

    def ps(self) -> list:
        return []

    def sohbet(self, mesajlar: list[dict], seed: int, num_predict: int | None = None) -> CagriSonucu:
        npred = self.num_predict if num_predict is None else int(num_predict)
        govde = {"model": self.model, "messages": mesajlar, "stream": False, "max_tokens": npred,
                 "random_seed": int(seed), **self.ornekleme}
        s = CagriSonucu(seed=int(seed), model=self.model)
        t0 = time.time()
        son_hata, n429 = None, 0
        for deneme in range(YENIDEN_DENEME + 1):
            if deneme > 0:
                s.n_yeniden_deneme += 1
            _SINIRLAYICI.bekle()
            try:
                r = self._http.post(f"{self.host}/v1/chat/completions", json=govde)
                if r.status_code == 429 or r.status_code >= 500:
                    son_hata = f"HTTP {r.status_code}: {r.text[:200]}"
                    n429 += int(r.status_code == 429)
                    ra = r.headers.get("retry-after")
                    try:
                        bek = float(ra) if ra else BEKLEME_TABANI_SN * (2 ** deneme)
                    except ValueError:
                        bek = BEKLEME_TABANI_SN * (2 ** deneme)
                    time.sleep(min(bek, 120.0))
                    continue
                if r.status_code != 200:
                    son_hata = f"HTTP {r.status_code}: {r.text[:300]}"
                    break
                d = r.json()
                ch = (d.get("choices") or [{}])[0]
                c = (ch.get("message") or {}).get("content") or ""
                if isinstance(c, list):
                    c = "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                s.content = c
                u = d.get("usage") or {}
                s.prompt_eval_count, s.eval_count = u.get("prompt_tokens"), u.get("completion_tokens")
                s.done_reason = ch.get("finish_reason")
                s.ekstra = {"yanit_model": d.get("model"), "yanit_id": d.get("id")}
                son_hata = None
                break
            except (httpx.TransportError, json.JSONDecodeError) as e:
                son_hata = f"{type(e).__name__}: {e}"
                time.sleep(BEKLEME_TABANI_SN * (2 ** deneme))
        s.sure_sn = round(time.time() - t0, 3)
        s.total_duration_sn = s.sure_sn
        s.hata = son_hata
        s.model_digest = self.model
        pe, ev = s.prompt_eval_count or 0, s.eval_count or 0
        s.toplam_baglam = pe + ev if s.hata is None else None
        s.kirpildi = (s.done_reason == "length")
        s.baglam_riski = (s.hata is None and pe + npred > self.num_ctx)
        uyumsuz = s.hata is None and s.ekstra.get("yanit_model") not in (None, self.model)
        with self._kilit:
            self._say["n_cagri"] += 1
            self._say["n_yeniden_deneme"] += s.n_yeniden_deneme
            self._say["n_429"] += n429
            if s.hata is None:
                self._say["n_basarili"] += 1
                self._say["toplam_girdi_token"] += pe
                self._say["toplam_cikti_token"] += ev
                self._say["n_kirpildi"] += int(s.kirpildi)
                self._say["n_baglam_riski"] += int(s.baglam_riski)
                self._say["n_model_uyumsuz"] += int(uyumsuz)
            else:
                self._say["n_hata"] += 1
        return s

    def toplu(self, isler: Iterable[tuple], paralel: int | None = None,
              num_predict: int | None = None) -> Iterator[tuple]:
        n = paralel or self.paralel
        with ThreadPoolExecutor(max_workers=n) as ex:
            fut = {ex.submit(self.sohbet, m, sd, num_predict): k for k, m, sd in isler}
            for f in as_completed(fut):
                yield fut[f], f.result()

    def sayaclar(self) -> dict:
        with self._kilit:
            return dict(self._say)

    def kapat(self):
        self._http.close()
