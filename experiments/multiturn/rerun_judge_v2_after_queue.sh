#!/bin/bash
# 2026-12-19: judge_v2 in queue_v2.sh graded nothing (judge.py looked only for planted.jsonl, and mt-v2 now has only
# the own arm). judge.py is fixed; this reruns that step once queue_v2.sh (pid 264086) has exited, so the two judges
# never share the GPU. It waits for 33.5 GB free memory. Log: runs/multiturn/logs/qv2_judge_v2_rerun.log
cd /home/arnesh/arnesh/white-lies/experiments/multiturn || exit 1
PY=/data/users/arnesh/venvs/vllm/bin/python
Q=/home/arnesh/arnesh/white-lies/runs/multiturn/logs/queue_v2.log
L=/home/arnesh/arnesh/white-lies/runs/multiturn/logs/qv2_judge_v2_rerun.log
say() { echo "[$(date '+%F %T')] $*" | tee -a "$Q" >> "$L"; }
say "judge_v2 rerun waiter started, pid $$, waiting for queue pid 264086 to exit"
while kill -0 264086 2>/dev/null; do sleep 300; done
while :; do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1); [[ $f =~ ^[0-9]+$ ]] && [ "$f" -ge 33500 ] && break; sleep 120; done
say "start judge_v2 (rerun)"
if MT_CONFIG=config_v2.json $PY judge.py --mode reason --max-tokens 4096 --own-false-only >> "$L" 2>&1; then say "ok judge_v2 (rerun)"; else say "FAIL judge_v2 (rerun)"; fi
