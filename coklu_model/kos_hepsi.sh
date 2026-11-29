#!/usr/bin/env bash
# Çok-model tekrarı: ana deneyin CoT, SC havuzu ve H01 kollarını ek modellerde aynı protokolle koşar.
#   CoT s0/s1/s2 · SC havuzu (seed 9/10/11, her biri 10 örnek → 30'luk kanonik havuz) · H01 (Du, R=1) s0/s1/s2 — test1319.
# Her model için ../deney kodunun bir kopyası calisma/<model>/ altında kurulur; yalnız llm_istemci.py, modeli
# DEBATE_MODEL ortam değişkeninden okuyan sürümüyle (bu klasördeki llm_istemci.py) değiştirilir.
# Tamamlanmış koşum (done.ok) atlanır, betik yeniden başlatılabilir.
#
# Kullanım:  MISTRAL_API_KEY=... bash coklu_model/kos_hepsi.sh [model ...]
#            (model verilmezse makaledeki iki ek model koşulur)
set -u
BURA="$(cd "$(dirname "$0")" && pwd)"
DENEY="$BURA/../deney"
PY="${PY:-python3}"
MODELLER=("$@"); [[ ${#MODELLER[@]} -eq 0 ]] && MODELLER=(ministral-3b-2512 zai-glm-5-3-flash)
LOG="$BURA/kos_hepsi.log"

hazirla() {  # $1 = model
  local W="$BURA/calisma/$1"
  mkdir -p "$W/runs" "$W/sonuclar"
  rsync -a --exclude='__pycache__' "$DENEY/scripts" "$DENEY/varyantlar" "$DENEY/data" "$W/"
  cp "$BURA/llm_istemci.py" "$W/scripts/llm_istemci.py"
  touch "$W/sonuclar/K5_TEST_KILIDI_ACIK"   # test kipi yalnız bu dosya varken açılır
}

kos() {  # $1 = model, $2 = koşum adı, $3... = komut
  local M=$1 AD=$2; shift 2
  local D="$BURA/calisma/$M/runs/$AD"
  if [[ -f $D/done.ok ]]; then echo "$(date '+%F %T') ATLA $M $AD" >>"$LOG"; return 0; fi
  rm -rf "$D"
  echo "$(date '+%F %T') BAŞLA $M $AD" >>"$LOG"
  ( cd "$BURA/calisma/$M" && DEBATE_MODEL=$M "$PY" -I scripts/k5_test_sarmal.py "$@" --test-kilidi-ac --out "$D" ) \
      >"$BURA/calisma/$M/runs/$AD.out" 2>&1
  local rc=$?
  [[ $rc -eq 0 ]] && touch "$D/done.ok"
  echo "$(date '+%F %T') BİTTİ $M $AD rc=$rc" >>"$LOG"
  return $rc
}

for M in "${MODELLER[@]}"; do
  hazirla "$M"
  for S in 0 1 2; do kos "$M" "cot-test_s$S" scripts/rakip_kos.py --split test1319 --seed $S || true; done
  for P in 9 10 11; do kos "$M" "sc-havuz-test_s$P" scripts/rakip_kos.py --split test1319 --seed $P --n-ornek 10 || true; done
  for S in 0 1 2; do kos "$M" "h01-test_s$S" varyantlar/h01-du-debate/varyant_kos.py --split test1319 --R 1 --seed $S || true; done
done
echo "$(date '+%F %T') HEPSİ BİTTİ" >>"$LOG"
