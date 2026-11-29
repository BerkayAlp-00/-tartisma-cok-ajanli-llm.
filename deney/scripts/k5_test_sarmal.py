#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
k5_test_sarmal.py — K5 test koşumlarında metrics.json'u MEKANİK alanlara indirger (on-kayit-K5 §6.2 gizlilik).

Sorun: rakip_kos.py test kipinde doğruluk türevlerini `test_kilitli.json`'a yazar; ama H01 `varyant_kos.py` ve
tur2_ortak test kipinde `test_accuracy` (ve C→W/W→C, oracle, alt_grup …) alanlarını metrics.json'a yazar. kosum.py
metrics.json'un TAMAMINI `.done` damgasına kopyalar; BİLDİRİM.log, `kuyruk.py izle` BİTTİ satırı (ilk 4–6 anahtar:
ilk anahtar test_accuracy!) ve leaderboard.py (tüm sayısal alanlar) bunu okur → test doğruluğu koşum sırasında sızar.

Çözüm (kart betiklerine DOKUNMADAN; H01 varyant_kos.py sha256'sı val koşumlarındakiyle aynı kalır, böylece
tur2-ortak/test_ortak.py `test_h01_dosyalari_degismedi` ve tek-değişken bayt denetimi bozulmaz):
  * Betik AYNI SÜREÇTE `runpy.run_path(..., run_name="__main__")` ile koşulur (alt süreç yok → kosum.py'nin
    öldürmesi, zaman sınırı ve --kural erken durdurması doğrudan betiği öldürür; yetim süreç kalmaz).
  * Betik çıkınca (SystemExit) — kosum.py metrics.json'u okumadan ÖNCE —:
      - test kipi (--split test1319): metrics.json'da yalnız MEKANİK_DESEN'e uyan anahtarlar kalır; geri kalan her
        şey (test_*, n_dogru, cw_/wc_, oracle, alt_grup, uyum, …) `test_kilitli.json`'a TAŞINIR (varsa birleştirilir;
        çakışan anahtarda mevcut değer korunur, taşınan `sarmal_` önekiyle eklenir). Kayıp yok: birleşim = orijinal.
      - her iki kipte EK mekanik alanlar: cagri_per_problem (yoksa n_cagri/n), k5_test_kipi, k5_test_kilitli_var,
        k5_metrics_test_anahtar, k5_metrics_val_anahtar, k5_progress_skor_alani, k5_tasinan_anahtar, k5_sarmal.
      - test dışı kipte mevcut anahtarların hiçbiri değişmez (yalnız k5_* ve eksikse cagri_per_problem eklenir).
  * Çıkış kodu betiğinkiyle aynıdır. Doğruluk hiçbir zaman ekrana basılmaz.

Kullanım (kuyruk satırı; cwd = WS):
  env/.venv/bin/python -I scripts/k5_test_sarmal.py varyantlar/h01-du-debate/varyant_kos.py --split test1319 \
      --R 1 --seed 0 --limit 40 --test-kilidi-ac --out {RUN_DIR}
Birim testi: scripts/test_k5_sarmal_birlestir.py
"""
from __future__ import annotations

import json
import os
import re
import runpy
import sys
from pathlib import Path

SARMAL_SURUM = "k5-test-sarmal-v1"
TEST_SPLITLERI = {"test1319"}

# Koşum sırasında okunmasına izin verilen alanlar (on-kayit-K5 §6.2: adım, n_hata, 429, None ve kırpılma oranları,
# maliyet sayaçları) + kimlik/yapılandırma. Bunların DIŞINDAKİ her anahtar test kipinde kilitli dosyaya taşınır.
MEKANIK_DESEN = [re.compile(p) for p in (
    r"^(split|seed|n_ornek|offset|n|R|n_cikti)$",
    r"^none_orani.*$", r"^n_none$", r"^kirpildi_orani.*$", r"^n_kirpildi.*$",
    r"^(parse_fail_rate|n_parse_fail|length_trunc_rate|n_length_trunc|format_disi_rate|n_butce_kisilir_tahmini)$",
    r"^n_kural_[a-z_]+$",
    r"^(token|girdi_token|cikti_token)_per_problem(_ana|_t\d+)?$", r"^ort_(girdi|cikti)_token(_t\d+)?$",
    r"^(medyan|p95|maks)_[a-z_]+$", r"^toplam_[a-z_]+$", r"^cikti_tok_gt1000_orani$", r"^ort_content_karakter$",
    r"^n_cagri(_kayit)?$", r"^cagri_per_(problem(_ana)?|dk)$", r"^yeni_cagri_per_problem$", r"^kart_cagri_sapma$",
    r"^n_(yeniden_deneme|429|hata|model_uyumsuz|kayit_denetim_hata)$",
    r"^(egitim_sure_sn|duvar_sure_sn|sure_sn|s_per_problem|ort_cagri_sure_sn)$",
    r"^(model|model_digest|temperature|top_p|num_ctx|num_predict|num_predict_teshis_ustyazma|paralel|paralel_problem|rpm_siniri)$",
    r"^prompt_(sha1|surum)(_[a-z0-9_]+)?$",
    r"^(degerlendirici|cekirdek|ortak|cihaz|du_gen_gsm_sha1|cot_eslesik_run|ebeveyn_h01_run|param_sayisi|param_sayisi_kaynak)$",
)]
# Güvenlik ağı: desen yanlışlıkla bir doğruluk türevini kabul etse bile bu alt dizgiler metrics.json'da KALAMAZ.
YASAK_ALT_DIZGI = ("acc", "dogru", "oracle", "delta", "mcnemar", "alt_grup", "abs_fark", "cw_", "wc_")
YASAK_ONEK = ("test_", "val_")


def mekanik_mi(k: str) -> bool:
    if k.startswith("k5_"):          # sarmalın kendi eklediği mekanik alanlar
        return True
    if k.startswith(YASAK_ONEK) or any(s in k for s in YASAK_ALT_DIZGI):
        return False
    return any(p.match(k) for p in MEKANIK_DESEN)


def mekanik_suz(m: dict) -> tuple[dict, dict]:
    """(kalan, tasinan). Sıra korunur."""
    kal, tas = {}, {}
    for k, v in m.items():
        (kal if mekanik_mi(k) else tas)[k] = v
    return kal, tas


def _arg(argv: list[str], ad: str):
    for i, x in enumerate(argv):
        if x == ad and i + 1 < len(argv):
            return argv[i + 1]
        if x.startswith(ad + "="):
            return x.split("=", 1)[1]
    return None


def _atomik(p: Path, veri):
    tmp = p.with_suffix(p.suffix + ".sarmal.tmp")
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, p)


def son_isle(rd: Path, test_mi: bool) -> dict | None:
    """Betik çıktıktan sonra metrics.json'u işler. Dönüş: yazılan metrics (yoksa None)."""
    mp = rd / "metrics.json"
    if not mp.exists():
        return None
    m = json.loads(mp.read_text(encoding="utf-8"))
    kp = rd / "test_kilitli.json"
    tasinan = {}
    if test_mi:
        m, tasinan = mekanik_suz(m)
        if tasinan:
            k = json.loads(kp.read_text(encoding="utf-8")) if kp.exists() else {}
            for a, v in tasinan.items():
                if a in k and k[a] != v:
                    k["sarmal_" + a] = v
                else:
                    k.setdefault(a, v)
            k["k5_sarmal_tasinan_anahtarlar"] = sorted(tasinan)
            _atomik(kp, k)
    if "cagri_per_problem" not in m and m.get("n") and m.get("n_cagri") is not None:
        m["cagri_per_problem"] = round(m["n_cagri"] / m["n"], 3)
    pr = {}
    if (rd / "progress.json").exists():
        try:
            pr = json.loads((rd / "progress.json").read_text(encoding="utf-8"))
        except Exception:
            pr = {}
    m.update({
        "k5_test_kipi": int(test_mi),
        "k5_test_kilitli_var": int(kp.exists()),
        "k5_metrics_test_anahtar": sum(a.startswith("test_") for a in m),
        "k5_metrics_val_anahtar": sum(a.startswith("val_") for a in m),
        "k5_progress_skor_alani": sum(("acc" in a or "dogru" in a) for a in pr),
        "k5_tasinan_anahtar": len(tasinan),
        "k5_sarmal": SARMAL_SURUM,
    })
    if test_mi:
        assert all(mekanik_mi(a) for a in m), "sarmal: mekanik olmayan anahtar kaldı"
    _atomik(mp, m)
    return m


def main() -> int:
    if len(sys.argv) < 2:
        print("kullanım: k5_test_sarmal.py <betik.py> [betik argümanları]", file=sys.stderr)
        return 2
    betik = Path(sys.argv[1]).resolve()
    argv = sys.argv[2:]
    test_mi = (_arg(argv, "--split") in TEST_SPLITLERI)
    out = _arg(argv, "--out")
    rd = None
    if out:
        rd = Path(out)
        rd = rd.parent if rd.suffix == ".json" else rd
    print(f"[k5-sarmal] {SARMAL_SURUM} betik={betik.name} test_kipi={int(test_mi)}", flush=True)
    sys.argv = [str(betik)] + argv
    rc = 0
    try:
        runpy.run_path(str(betik), run_name="__main__")
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        if rd is not None and rd.exists():
            try:
                m = son_isle(rd, test_mi)
                print(f"[k5-sarmal] metrics işlendi: {'yok' if m is None else len(m)} anahtar "
                      f"(taşınan {0 if m is None else m['k5_tasinan_anahtar']}) rc={rc}", flush=True)
            except Exception as e:  # sarmal hatası koşumu sessizce geçirmesin
                print(f"[k5-sarmal] HATA: {e!r}", file=sys.stderr, flush=True)
                if test_mi and (rd / "metrics.json").exists():
                    (rd / "metrics.json").rename(rd / "metrics.sarmal_hatasi.json")   # kosum rc=99 → sızıntı yok
                rc = rc or 6
    return rc


if __name__ == "__main__":
    sys.exit(main())
