#!/bin/bash
# Internal states for the five-turn run (mt-v2-5t) on OLMo-3-7B and Qwen3.5-9B, run by queue_v2.sh between
# generation and judging (user approved 2026-12-18). Waits for GPU memory before each model; a failed model does not
# stop the other or the judging that follows. Output: /data/users/arnesh/white-lies-interp/mt-v2-5t/<model>/
cd /home/arnesh/arnesh/white-lies/experiments/multiturn || exit 1
PY=/data/users/arnesh/venvs/vllm/bin/python
wait_free() { local f; while :; do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1); [[ $f =~ ^[0-9]+$ ]] && [ "$f" -ge "$1" ] && return; sleep 120; done; }
rc=0
for m in olmo3-7b qwen3.5-9b; do
  wait_free 30000
  echo "[$(date '+%F %T')] extract $m"
  MT_CONFIG=config_5t.json $PY interp_extract.py --model "$m" || { echo "[$(date '+%F %T')] FAIL $m"; rc=1; }
done
exit $rc
