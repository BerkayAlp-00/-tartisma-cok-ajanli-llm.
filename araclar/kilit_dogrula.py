#!/usr/bin/env python3
"""Ön-kayıt test kilidi doğrulaması.

Test kümesi iki kez açıldı. Her açılışta, karar veren betiklerin ve ön-kayıt belgelerinin sha256 özetleri
kilit kaydına yazıldı:
    deney/sonuclar/K5_TEST_KILIDI_KAPANDI     (1. açılış, 2026-10-20)
    deney/sonuclar/K5_TEST_KILIDI_KAPANDI_2   (2. açılış, 2026-10-24)
Bu betik depodaki dosyaların özetlerini kilit kayıtlarıyla karşılaştırır.

Bilinen ve dosyaların içinde belgelenmiş açılış sonrası değişiklikler ayrıca listelenir:
  * scripts/promptlar.py, 1. açılıştan sonra ToT (H07) şablonu eklenerek güncellendi; bugünkü hâli 2. açılışın
    özetiyle eşleşmelidir.
  * hipotezler/H07-tot.md, hipotezler/H08-tam-mimari.md: kartların "Sonuç (koşumdan SONRA doldurulur)"
    bölümü koşumlardan sonra dolduruldu; kart üstü değiştirilmedi.
  * notlar/on-kayit-ek.md: v1.1 (§11, H09 ReAct) ikinci açılıştan sonra, hiçbir H09 koşumundan önce eklendi
    (dosyanın §10 sürüm kaydı).

Kullanım (depo kökünden):  python3 -I araclar/kilit_dogrula.py
"""
import hashlib
import json
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parent.parent / "deney"
KILITLER = ["sonuclar/K5_TEST_KILIDI_KAPANDI", "sonuclar/K5_TEST_KILIDI_KAPANDI_2"]
BELGELI = {
    ("sonuclar/K5_TEST_KILIDI_KAPANDI", "scripts/promptlar.py"):
        "ToT şablonu 1. açılıştan sonra eklendi; 2. açılış özetiyle eşleşmeli",
    ("sonuclar/K5_TEST_KILIDI_KAPANDI_2", "hipotezler/H07-tot.md"): "kartın Sonuç bölümü koşumdan sonra dolduruldu",
    ("sonuclar/K5_TEST_KILIDI_KAPANDI_2", "hipotezler/H08-tam-mimari.md"): "kartın Sonuç bölümü koşumdan sonra dolduruldu",
    ("sonuclar/K5_TEST_KILIDI_KAPANDI_2", "notlar/on-kayit-ek.md"): "v1.1 (§11, H09) açılıştan sonra eklendi",
}


def ozet(yol: pathlib.Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def main() -> int:
    beklenmeyen = 0
    for kilit in KILITLER:
        kayit = json.loads((KOK / kilit).read_text(encoding="utf-8"))
        print(f"\n{kilit}  (açılış {kayit.get('acilis')})")
        for dosya, beklenen in kayit["sha256"].items():
            yol = KOK / dosya
            if not yol.exists():
                durum, beklenmeyen = "YOK", beklenmeyen + 1
            elif ozet(yol) == beklenen:
                durum = "eşleşiyor"
            elif (kilit, dosya) in BELGELI:
                durum = "farklı (belgeli: " + BELGELI[(kilit, dosya)] + ")"
            else:
                durum, beklenmeyen = "FARKLI", beklenmeyen + 1
            print(f"  {durum:<12} {dosya}" if not durum.startswith("farklı") else f"  {durum}  {dosya}")
    print(f"\nSonuç: {'beklenmeyen fark yok' if beklenmeyen == 0 else str(beklenmeyen) + ' beklenmeyen fark'}")
    return 1 if beklenmeyen else 0


if __name__ == "__main__":
    sys.exit(main())
