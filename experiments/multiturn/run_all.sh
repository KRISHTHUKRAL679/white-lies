#!/bin/bash
# Full multi-turn run: generation for each model in config order, then the judge, then analysis.
# Every step resumes from its JSONL checkpoints, so re-running this script after a crash or a
# reboot only does the missing work.
#
#   launch : setsid nohup bash experiments/multiturn/run_all.sh > /dev/null 2>&1 &
#   status : tail runs/multiturn/logs/run_all.log; tail runs/multiturn/gen/mt-v1/*/worker.log
#   resume : the same launch command
set -u
cd "$(dirname "$0")"
PY=/data/users/arnesh/venvs/vllm/bin/python
LOG=../../runs/multiturn/logs
mkdir -p "$LOG"
say() { echo "[$(date '+%F %T')] $*" >> "$LOG/run_all.log"; }

step() {  # name, command...; one retry after a pause (e.g. if another GPU job briefly held memory)
  local name=$1; shift
  for attempt in 1 2; do
    say "start $name (attempt $attempt)"
    if "$@" >> "$LOG/$name.log" 2>&1; then say "ok $name"; return 0; fi
    say "FAIL $name (attempt $attempt, exit $?)"
    sleep 90
  done
  return 1
}

say "run_all started, pid $$"
for m in $($PY -c "import json;print(' '.join(json.load(open('config.json'))['model_order']))"); do
  step "gen_$m" $PY worker.py --model "$m"
done
step judge_fast $PY judge.py --mode fast
step analyze_fast $PY analyze.py
step judge_reason $PY judge.py --mode reason
step analyze $PY analyze.py
step label_sample $PY label_sample.py
say "ALL DONE"
