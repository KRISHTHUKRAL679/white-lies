#!/bin/bash
# Generation only, for one protocol config, every model in its model_order. Judging is separate
# (it needs ~34 GB of free GPU memory). Resumes from JSONL checkpoints like run_all.sh.
#
#   launch : MT_CONFIG=config_mo.json setsid nohup bash experiments/multiturn/run_gen.sh > /dev/null 2>&1 &
#   models : pass names to run a subset, e.g. ... run_gen.sh olmo3-7b gemma4-12b
#   status : tail runs/multiturn/logs/gen_<protocol>.log
set -u
cd "$(dirname "$0")"
: "${MT_CONFIG:?set MT_CONFIG to the protocol config (config_mo.json, config_x.json)}"
export MT_CONFIG
PY=/data/users/arnesh/venvs/vllm/bin/python
export PATH=/data/users/arnesh/venvs/vllm/bin:$PATH  # vLLM JIT-builds LoRA kernels with ninja
LOG=../../runs/multiturn/logs
mkdir -p "$LOG"
PROTO=$($PY -c "import common;print(common.config()['protocol'])")
say() { echo "[$(date '+%F %T')] $*" >> "$LOG/gen_$PROTO.log"; }
MODELS=("$@")
[ ${#MODELS[@]} -eq 0 ] && MODELS=($($PY -c "import common;print(' '.join(common.config()['model_order']))"))
NEED_MIB=${NEED_MIB:-22000}

say "run_gen started, pid $$, config $MT_CONFIG, models ${MODELS[*]}"
rc=0
for m in "${MODELS[@]}"; do
  ok=0
  for attempt in 1 2 3; do
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
    until [[ $free =~ ^[0-9]+$ ]] && (( free >= NEED_MIB )); do  # a non-number from nvidia-smi means keep waiting
      sleep 60; free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
    done
    say "start $m (attempt $attempt, free ${free} MiB)"
    if $PY "${WORKER:-worker.py}" --model "$m" >> "$LOG/gen_${PROTO}_$m.log" 2>&1; then say "ok $m"; ok=1; break; fi
    say "FAIL $m (attempt $attempt)"; sleep 120
  done
  [ $ok -eq 1 ] || rc=1
done
say "ALL DONE (exit $rc)"
exit $rc
