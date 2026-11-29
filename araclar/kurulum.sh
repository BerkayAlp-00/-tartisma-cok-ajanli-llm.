#!/usr/bin/env bash
# Deney ortamını kurar (depo kökünden):  bash araclar/kurulum.sh
#  1) deney/env/.venv  : Python 3.11 sanal ortamı, deney/env/requirements.lock ile birebir paketler
#  2) deney/rakip/llm_multiagent_debate : Du ve ark. resmî kodu, sabitlenmiş commit (yalnız istem/protokol referansı;
#     birim testleri tartışma mesajının bu koddan harfiyen alındığını denetler; kod çalıştırılmaz)
set -euo pipefail
cd "$(dirname "$0")/../deney"
PYTHON="${PYTHON:-python3.11}"
if [[ ! -x env/.venv/bin/python ]]; then
  if command -v uv >/dev/null; then
    uv venv -p "$PYTHON" env/.venv && uv pip install -p env/.venv/bin/python -r env/requirements.lock
  else
    "$PYTHON" -m venv env/.venv && env/.venv/bin/pip install -r env/requirements.lock
  fi
fi
DU=rakip/llm_multiagent_debate
DU_COMMIT=9846749350eb917ae5bfaaff4c645fc705b8d3af
if [[ ! -d $DU/.git ]]; then
  git clone https://github.com/composable-models/llm_multiagent_debate.git "$DU"
fi
git -C "$DU" checkout -q "$DU_COMMIT"
echo "Kurulum tamam. Python: $(env/.venv/bin/python --version); Du commit: $(git -C "$DU" rev-parse --short HEAD)"
