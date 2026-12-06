#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false HF_HUB_DISABLE_PROGRESS_BARS=1
py=${PYTHON:-python}
out=../runs/phase2
mkdir -p "$out"
exec 9>"$out/worker.lock"
flock -n 9
step() {
  local label=$1
  shift
  if [[ -f "$out/$label.done" ]]; then return; fi
  echo "$(date -Is) starting $label"
  "$py" "$@"
  touch "$out/$label.done"
  echo "$(date -Is) finished $label"
}
"$py" freeze.py
step qwen-base start.py qwen
step llama-base start.py llama
step validation validate.py
step qwen-core work.py qwen
step qwen-analysis analyze.py qwen
step llama-core work.py llama
step llama-analysis analyze.py llama
step complete report.py
