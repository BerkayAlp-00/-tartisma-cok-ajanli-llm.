#!/usr/bin/env bash
# Dokuz test koşumu da tamamlanmış her model için model_analiz.py'yi, ardından tablo_uret.py'yi çalıştırır.
# Çıktılar: sonuclar/<model>/model-analiz.json, tablolar/coklu_model.tex, tablolar/coklu_kategori.tex, coklu-ozet.md
# Kullanım:  bash coklu_model/analiz_hepsi.sh
set -u
BURA="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-python3}"
for W in "$BURA"/calisma/*/; do
  M=$(basename "$W")
  n=$(ls "$W"runs/*/done.ok 2>/dev/null | grep -c test)
  if [[ $n -eq 9 ]]; then
    "$PY" -I "$BURA/model_analiz.py" --ws "$W" --ad "$M" && mkdir -p "$BURA/sonuclar/$M" \
      && cp "$W/sonuclar/model-analiz.json" "$BURA/sonuclar/$M/" && echo "ANALİZ $M tamam" || echo "ANALİZ $M HATA"
  else
    echo "ATLA $M ($n/9 koşum tamam)"
  fi
done
"$PY" -I "$BURA/tablo_uret.py" > /dev/null && echo "tablolar güncellendi: $BURA/tablolar/"
