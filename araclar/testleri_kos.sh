#!/usr/bin/env bash
# Bütün birim testlerini çevrimdışı çalıştırır (API çağrısı yapılmaz). Önce: bash araclar/kurulum.sh
# Kullanım (depo kökünden):  bash araclar/testleri_kos.sh
set -u
cd "$(dirname "$0")/../deney"
PY="$PWD/env/.venv/bin/python"
basarisiz=0
for t in $(find scripts varyantlar -name 'test_*.py' | sort); do
  if (cd "$(dirname "$t")" && MISTRAL_API_KEY= "$PY" -I "$(basename "$t")" >/dev/null 2>&1); then
    echo "GEÇTİ    $t"
  else
    echo "KALDI    $t"; basarisiz=$((basarisiz+1))
  fi
done
echo "Sonuç: $basarisiz test dosyası kaldı"
exit $basarisiz
