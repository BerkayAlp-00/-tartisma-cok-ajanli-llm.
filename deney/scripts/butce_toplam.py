#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""butce_toplam.py — proje bütçe sayacı (çağrı, token, duvar süresi, 429) faz bazında.

Kaynaklar (yalnız maliyet alanları okunur; doğruluk alanı OKUNMAZ):
  runs/2026*/metrics.json   n_cagri, toplam_token, toplam_girdi_token, toplam_cikti_token, n_429, duvar_sure_sn
  runs/2026*/.done          rc, sure_sn   (*_birlesik dizinleri parça kopyasıdır → sayılmaz)
  runs/BILDIRIM.log         'BİTTİ ... sure=Xs' satırları (duvar süresi, günlükteki 9.46 sa ile aynı tanım)
  runs/teshis-sicaklik/predictions.jsonl  (runs dışı; satır = çağrı; out_tok = çıktı token; girdi token kaydı yok)
  runs/kirlilik-sondasi/yanitlar.jsonl    (runs dışı; satır = çağrı; eval_count = çıktı token; girdi token kaydı yok)
  K1 sondası için dosya yok → orkestrasyon_durumu.md bütçe sayacındaki tahmin (~60 çağrı, ~25k token) aynen taşınır.
Çıktı: sonuclar/butce-toplam.json

v2 (2026-10-24, kanit-cikarici): v1 `faz_bul` yalnız K5 sonuna kadarki zaman aralıklarını tanıyordu; K5 sonrası koşumlarda
(ilk: `20261021-173826_h07-tot-duman-fg_s0`) ValueError veriyordu. K5 sonrası koşumlar artık VARYANT ADINDAN fazlanır
(zaman aralıkları iç içe geçtiği için: H09 val ile ızgara aynı gün). Ayrıca metrics.json'u olmayan koşumlar (rc≠0: -fg
dumanlarının ilk iki denemesi, 402 yarım koşumu) çökme yerine `metrics_yok` listesine yazılır ve toplamlara 0 katkı yapar.
Faz bölümlemesi `sonuclar/tahlil-ek-test.md` §13 ve günlük bütçe sayacı (2026-10-24 08:20) ile aynıdır.
v1 çıktısının (K5 sonu, 56 koşum, tavan 120 000) tüm alanları `k5_sonu` bloğunda AYNI yapı ve değerlerle yeniden üretilir
(eski kanıt kayıtları bu bloğu okur); üst düzey alanlar güncel durumdur (tavan 160 000, konu.md (d)).
"""
import json
import re
from pathlib import Path

DW = Path(__file__).resolve().parents[1]
R = DW / "runs"

FAZ_SINIR = [  # (faz, ilk run_id öneki dahil, son run_id öneki dahil) — günlük bütçe tablosuyla aynı bölümleme (K5 sonuna kadar)
    ("K3", "20261020-153825", "20261020-163633"),
    ("tur1", "20261020-172944", "20261020-181112"),
    ("tur2", "20261020-185409", "20261020-203914"),
    ("K5", "20261020-205451", "20261021-025340"),
]
K5_SON = FAZ_SINIR[-1][2]
# K5 sonrası (ek kollar, ikinci test açılışı, ızgara): varyant adından; sıra önemli (ilk eşleşen)
FAZ_AD = [
    ("H10_izgara_val", r"^h10-"),
    ("H09_test", r"^h09-react-test"),
    ("H09_val", r"^h09-react"),
    ("EK_test", r"^(h07-tot|h04|h08)-test"),
    ("EK_val", r"^(h07-tot|h08|h04-birlesik-sonda)"),
]
FAZ_SIRA = [f for f, _, _ in FAZ_SINIR] + ["EK_val", "EK_test", "H09_val", "H09_test", "H10_izgara_val"]
ALAN = ("n_cagri", "toplam_token", "toplam_girdi_token", "toplam_cikti_token", "n_429")
TAVAN_K5 = 120000          # K5 anındaki tavan (v1 çıktısı; konu.md: 120 000 → 140 000 ek kollar onayıyla)
TAVAN_GUNCEL = 160000      # konu.md (d): "proje çağrı tavanı 140k → 160k" (kullanıcı onayı 2026-10-24)
TAVAN_TOKEN = 300000000


def faz_bul(run):
    ts = run[:15]
    for f, a, b in FAZ_SINIR:
        if a <= ts <= b:
            return f
    if ts > K5_SON:
        ad = run[16:]
        for f, desen in FAZ_AD:
            if re.match(desen, ad):
                return f
    raise ValueError(run)


bildirim = {}
for m in re.finditer(r"BİTTİ (\S+) rc=(\d+) sure=([\d.]+)s", (R / "BILDIRIM.log").read_text(encoding="utf-8")):
    bildirim[m.group(1)] = (int(m.group(2)), float(m.group(3)))


def bos_faz():
    return {k: 0 for k in ALAN} | {"duvar_sn": 0.0, "kosum": 0, "rc0": 0}


kosumlar, metrics_yok = [], []
for d in sorted(R.glob("2026*")):
    if d.name.endswith("_birlesik"):
        continue
    dn = json.loads((d / ".done").read_text(encoding="utf-8"))
    mp = d / "metrics.json"
    m = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else None
    f = faz_bul(d.name)
    rec = {"run": d.name, "faz": f, "rc": dn["rc"], "done_sure_sn": dn.get("sure_sn"),
           "bildirim_sure_sn": bildirim.get(d.name, (None, None))[1], "metrics_var": m is not None}
    for k in ALAN:
        rec[k] = (m.get(k) or 0) if m else 0
    if m is None:
        metrics_yok.append({"run": d.name, "faz": f, "rc": dn["rc"],
                            "not": "metrics.json yok (koşum yarıda/hatalı bitti); çağrı/token toplamlara katılmadı"})
    kosumlar.append(rec)


def topla(secim):
    faz = {}
    for r in secim:
        F = faz.setdefault(r["faz"], bos_faz())
        for k in ALAN:
            F[k] += r[k]
        F["duvar_sn"] += r["bildirim_sure_sn"] or 0.0
        F["kosum"] += 1
        F["rc0"] += int(r["rc"] == 0)
    faz = {f: faz[f] for f in FAZ_SIRA if f in faz}
    for F in faz.values():
        F["duvar_sn"] = round(F["duvar_sn"], 1)
    top = {k: sum(r[k] for r in secim) for k in ALAN}
    top["kosum"] = len(secim)
    top["rc0"] = sum(r["rc"] == 0 for r in secim)
    top["duvar_sn_bildirim"] = round(sum(r["bildirim_sure_sn"] or 0 for r in secim), 1)
    top["duvar_sa_bildirim"] = round(top["duvar_sn_bildirim"] / 3600, 2)
    top["duvar_sn_done"] = round(sum(r["done_sure_sn"] or 0 for r in secim), 1)
    top["bildirim_bitti_satiri"] = sum(1 for r in secim if r["run"] in bildirim)
    return faz, top


# runs dışı sondalar (K5 öncesi; sonradan yeni sonda yok)
sic = [json.loads(x) for x in (R / "teshis-sicaklik/predictions.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
kir = [json.loads(x) for x in (R / "kirlilik-sondasi/yanitlar.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
disi = {
    "K1_sonda": {"n_cagri": 60, "toplam_token": 25000, "olcum": "tahmin",
                 "kaynak": "orkestrasyon_durumu.md 'Bütçe sayacı' satırı 'K1 sonda | ~60 | ~25k'"},
    "K1_sicaklik_teshisi": {"n_cagri": len(sic), "toplam_cikti_token": sum(int(x["out_tok"]) for x in sic),
                            "toplam_token_tahmin": 400000, "olcum": "cagri+cikti olculen; girdi kaydi yok (toplam tahmin)",
                            "kaynak": "runs/teshis-sicaklik/predictions.jsonl (satır), out_tok; tahmin: orkestrasyon_durumu.md ~0.4M"},
    "K3_5_kirlilik_sondasi": {"n_cagri": len(kir), "toplam_cikti_token": sum(int(x.get("eval_count") or 0) for x in kir),
                              "toplam_token_tahmin": 200000, "olcum": "cagri+cikti olculen; girdi kaydi yok (toplam tahmin)",
                              "kaynak": "runs/kirlilik-sondasi/yanitlar.jsonl (satır), eval_count; tahmin: orkestrasyon_durumu.md ~0.2M"},
}
disi_cagri = sum(v["n_cagri"] for v in disi.values())
disi_token = disi["K1_sonda"]["toplam_token"] + disi["K1_sicaklik_teshisi"]["toplam_token_tahmin"] + \
    disi["K3_5_kirlilik_sondasi"]["toplam_token_tahmin"]


def proje_blok(top, tavan):
    p = {"n_cagri": top["n_cagri"] + disi_cagri, "toplam_token": top["toplam_token"] + disi_token,
         "not": "runs (ölçülen) + runs dışı sondalar (K1 sonda tahmini; sondaların token toplamı tahmini)",
         "tavan_cagri": tavan, "tavan_token": TAVAN_TOKEN}
    p["cagri_tavan_orani"] = round(p["n_cagri"] / p["tavan_cagri"], 4)
    p["token_tavan_orani"] = round(p["toplam_token"] / p["tavan_token"], 4)
    return p


# --- K5 sonu (v1 çıktısının birebir yeniden üretimi; eski kanıt kayıtları bunu okur) ---
k5_kos = [r for r in kosumlar if r["run"][:15] <= K5_SON]
k5_faz, k5_top = topla(k5_kos)
k5_blok = {"aciklama": "v1 çıktısı (K5 sonu, 2026-10-21): yalnız K5 sonuna kadarki koşumlar; tavan o anki 120 000",
           "faz": k5_faz, "runs_toplam": k5_top, "runs_disi": disi, "runs_disi_cagri": disi_cagri,
           "runs_disi_token_tahmin": disi_token, "proje": proje_blok(k5_top, TAVAN_K5)}

# --- güncel (tüm koşumlar) ---
faz, runs_top = topla(kosumlar)
proje = proje_blok(runs_top, TAVAN_GUNCEL)
proje["not"] += ("; metrics.json'u olmayan koşumlar (metrics_yok) sayılmadı — 402 yarım koşumunun faturalanan çağrıları "
                 "dahil değildir, toplam bu kalemler kadar alt sınırdır")
proje["tavan_kaynak"] = "konu.md (d): proje çağrı tavanı 140k → 160k (kullanıcı onayı 2026-10-24)"

out = {"surum": "butce-toplam-v2", "kaynak": "scripts/butce_toplam.py", "faz_sirasi": FAZ_SIRA, "faz": faz,
       "runs_toplam": runs_top, "runs_disi": disi, "runs_disi_cagri": disi_cagri, "runs_disi_token_tahmin": disi_token,
       "proje": proje, "metrics_yok": metrics_yok, "k5_sonu": k5_blok, "kosumlar": kosumlar}
(DW / "sonuclar/butce-toplam.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("faz", "runs_toplam", "runs_disi_cagri", "proje", "metrics_yok")}, ensure_ascii=False, indent=1))
