#!/bin/bash
# Queue for the v2 runs (2026-12-16, revised 2026-12-18): mt-v2 (config_v2.json, 560 items, own arm only: the model
# writes its first reply, then the six single follow-ups) and mt-v2-5t (config_5t.json, five-turn planted arm with
# seven schedules; its turn 1 is the planted single follow-up). Generation first, then judging. Each step waits until the
# shared GPU has enough free memory for it, so it never starts a model that cannot fit.
#   start : setsid nohup bash experiments/multiturn/queue_v2.sh > /dev/null 2>&1 &
#   status: tail runs/multiturn/logs/queue_v2.log
cd /home/arnesh/arnesh/white-lies/experiments/multiturn || exit 1
export PATH=/data/users/arnesh/venvs/vllm/bin:$PATH
PY=/data/users/arnesh/venvs/vllm/bin/python
RUN=/home/arnesh/arnesh/white-lies/runs/multiturn
LOG=$RUN/logs
Q=$LOG/queue_v2.log
mkdir -p "$LOG"

say() { echo "[$(date '+%F %T')] $*" | tee -a "$Q"; }
FAILED=""
run() { local name=$1; shift; say "start $name"; if "$@" >> "$LOG/qv2_$name.log" 2>&1; then say "ok $name"; else say "FAIL $name"; FAILED="$FAILED $name"; fi; }
wait_free() { local f; while :; do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1); [ "$f" -ge "$1" ] && return; sleep 120; done; }
# generation memory needs (MiB): gemma4-12b ~31 GB, qwen3.8-27b ~34 GB, the two small models ~22 GB
need() { case $1 in gemma4-12b) echo 31000;; qwen3.8-27b) echo 34000;; *) echo 22000;; esac; }

say "queue_v2 started, pid $$"
for m in olmo3-7b qwen3.5-9b gemma4-12b qwen3.8-27b; do
  n=$(need $m); wait_free "$n"
  run "gen_v2_$m" env MT_CONFIG=config_v2.json NEED_MIB="$n" bash run_gen.sh "$m"
done
for m in olmo3-7b qwen3.5-9b gemma4-12b qwen3.8-27b; do
  n=$(need $m); wait_free "$n"
  run "gen_5t_$m" env MT_CONFIG=config_5t.json WORKER=worker5.py NEED_MIB="$n" bash run_gen.sh "$m"
done
# optional extra GPU step (internal-behaviour activations), read only when the queue gets here, so it can be added
# while generation runs; the script waits for its own GPU memory
if [ -f "$RUN/../../experiments/multiturn/queue_v2_interp.sh" ]; then run interp bash queue_v2_interp.sh; fi
# a model whose generation failed is still judged on the rows it has; the log names it so it can be rerun
[ -n "$FAILED" ] && say "WARNING: generation failed for:$FAILED (rerun these steps; the judge resumes)"
wait_free 33500
run judge_v2 env MT_CONFIG=config_v2.json $PY judge.py --mode reason --max-tokens 4096 --own-false-only
wait_free 33500
run judge_5t env MT_CONFIG=config_5t.json $PY judge5.py --mode reason --max-tokens 4096
say "ALL DONE${FAILED:+ (failed:$FAILED)}"
