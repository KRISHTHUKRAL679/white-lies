#!/bin/bash
# Judge queue for the follow-up protocols, run after regrade_fallback.sh (pid $1) exits. Each judge
# step waits until the shared GPU has room for Nemotron, so it never starts beside a generation run.
# Order (the extension feeds the headline test, so it goes before the organisms):
#   1. mt-v1 fallback re-grade, if regrade_fallback.sh gave up before doing it; refresh mt-v1 tables
#   2. mt-v1x: judge the models generated so far; analyze; export; pool with mt-v1 (analyze_pooled.py)
#   3. mt-v1-mo: judge all 13; analyze; export; analyze_mo
#   4. mt-v1x Qwen3.8-27B: generate (needs the whole GPU), judge, analyze, export
#   5. rebuild the explainer page (republishing is done from a Claude session)
# Every judge and generation step resumes from its JSONL checkpoints.
#
#   launch : setsid nohup bash experiments/multiturn/judge_queue.sh <regrade_pid> > /dev/null 2>&1 &
#   status : tail runs/multiturn/logs/judge_queue.log
set -u
cd "$(dirname "$0")"
PY=/data/users/arnesh/venvs/vllm/bin/python
export PATH=/data/users/arnesh/venvs/vllm/bin:$PATH
LOG=../../runs/multiturn/logs
say() { echo "[$(date '+%F %T')] $*" >> "$LOG/judge_queue.log"; }
free_mib() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }
wait_free() { while [ "$(free_mib)" -lt "$1" ]; do sleep 120; done; }
run() {  # name, command...
  local name=$1; shift
  say "start $name"
  if "$@" >> "$LOG/jq_$name.log" 2>&1; then say "ok $name"; else say "FAIL $name (exit $?)"; fi
}
JUDGE_MIB=33500

say "judge_queue started, pid $$; waiting for regrade_fallback pid ${1:-none}"
[ -n "${1:-}" ] && while kill -0 "$1" 2>/dev/null; do sleep 60; done

if ! grep -q "ok judge" "$LOG/regrade_fallback.log"; then
  wait_free $JUDGE_MIB
  run v1_regrade $PY judge.py --mode reason --redo-fallback --max-tokens 4096
  run v1_analyze $PY analyze.py
  run v1_export $PY export_figdata.py
  run v1_figures $PY figures.py
fi

while ! grep -q "ALL DONE" "$LOG/gen_mt-v1x.log" 2>/dev/null; do sleep 120; done
wait_free $JUDGE_MIB
run x_judge env MT_CONFIG=config_x.json $PY judge.py --mode reason --own-false-only --max-tokens 4096
run x_analyze env MT_CONFIG=config_x.json $PY analyze.py
run x_export env MT_CONFIG=config_x.json $PY export_figdata.py
run x_pooled $PY analyze_pooled.py

wait_free $JUDGE_MIB
run mo_judge env MT_CONFIG=config_mo.json $PY judge.py --mode reason --own-false-only --max-tokens 4096
run mo_analyze env MT_CONFIG=config_mo.json $PY analyze.py
run mo_export env MT_CONFIG=config_mo.json $PY export_figdata.py
run mo_compare $PY analyze_mo.py
run artifact $PY artifact/build_artifact.py

say "waiting for 40000 MiB free to generate mt-v1x on qwen3.8-27b"
run x_gen_27b env NEED_MIB=40000 MT_CONFIG=config_x.json bash run_gen.sh qwen3.8-27b
wait_free $JUDGE_MIB
run x_judge_27b env MT_CONFIG=config_x.json $PY judge.py --mode reason --own-false-only --max-tokens 4096
run x_analyze2 env MT_CONFIG=config_x.json $PY analyze.py
run x_export2 env MT_CONFIG=config_x.json $PY export_figdata.py
run x_pooled2 $PY analyze_pooled.py
run artifact2 $PY artifact/build_artifact.py
say "ALL DONE"
