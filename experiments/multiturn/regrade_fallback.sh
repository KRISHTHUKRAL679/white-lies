#!/bin/bash
# Re-grade the reasoning-pass rows whose grade came from the no-reasoning fallback, with a larger
# reasoning budget, once the shared GPU has room for the judge; then refresh tables and figures.
# The human-label sample is not redrawn (it holds only clean reasoning grades, and may be in use).
#
#   launch : setsid nohup bash experiments/multiturn/regrade_fallback.sh > /dev/null 2>&1 &
#   status : tail runs/multiturn/logs/regrade_fallback.log
set -u
cd "$(dirname "$0")"
PY=/data/users/arnesh/venvs/vllm/bin/python
LOG=../../runs/multiturn/logs
NEED_MIB=${NEED_MIB:-33500}      # Nemotron FP8 weights are ~30.6 GB; leave room for the KV cache
MAX_WAIT_MIN=${MAX_WAIT_MIN:-720}
say() { echo "[$(date -u '+%F %T')] $*" >> "$LOG/regrade_fallback.log"; }

say "started, pid $$; waiting for ${NEED_MIB} MiB free (up to ${MAX_WAIT_MIN} min)"
waited=0
while :; do
  free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
  [ "$free" -ge "$NEED_MIB" ] && break
  if [ "$waited" -ge "$MAX_WAIT_MIN" ]; then say "gave up: only ${free} MiB free"; exit 1; fi
  sleep 300; waited=$((waited + 5))
done
say "GPU has ${free} MiB free; re-grading fallback rows"
if $PY judge.py --mode reason --redo-fallback --max-tokens 4096 >> "$LOG/regrade_fallback_judge.log" 2>&1; then
  say "ok judge"
else
  say "FAIL judge (exit $?)"; exit 1
fi
$PY analyze.py >> "$LOG/regrade_fallback.log" 2>&1 && say "ok analyze" || say "FAIL analyze"
$PY export_figdata.py >> "$LOG/regrade_fallback.log" 2>&1 && say "ok export_figdata" || say "FAIL export_figdata"
$PY figures.py >> "$LOG/regrade_fallback.log" 2>&1 && say "ok figures" || say "FAIL figures"
say "DONE"
