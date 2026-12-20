#!/bin/bash
# Replaces queue4.sh (2026-12-10 22:08). gemma4-12b's control-sentence generation failed three times at 20:10-20:25:
# bf16 weights 22.7 GiB plus 2.6 GiB KV for one 8192-token request need ~30 GB free, and only 27.9 GB was free
# (run_gen.sh's default check is 22 GB). queue4 then judged and analysed the control run on three models and started
# the mt-v1-mo2 judge; that judge was stopped while still loading (no grades written). This queue finishes the
# control run on all four models, then judges mt-v1-mo2.
# Log: runs/multiturn/logs/queue2.log (one line per step), step output in logs/q2_<step>.log.
cd /home/arnesh/arnesh/white-lies/experiments/multiturn || exit 1
export PATH=/data/users/arnesh/venvs/vllm/bin:$PATH
PY=/data/users/arnesh/venvs/vllm/bin/python
RUN=/home/arnesh/arnesh/white-lies/runs/multiturn
LOG=$RUN/logs
Q=$LOG/queue2.log

say() { echo "[$(date '+%F %T')] $*" | tee -a "$Q"; }
run() { local name=$1; shift; say "start $name"; if "$@" >> "$LOG/q2_$name.log" 2>&1; then say "ok $name"; else say "FAIL $name"; fi; }
wait_free() { local f; while :; do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1); [ "$f" -ge "$1" ] && return; sleep 120; done; }

say "queue5 started, pid $$ (gemma4-12b control generation needs ~31 GB free; then the mt-v1-mo2 judge)"

wait_free 31000
run c_gen_gemma env MT_CONFIG=config_c.json NEED_MIB=31000 bash run_gen.sh gemma4-12b
if grep -q "ok gemma4-12b" <(tail -n 3 "$LOG/gen_mt-v1c.log"); then
  wait_free 33500
  run c_judge2 env MT_CONFIG=config_c.json $PY judge.py --mode reason --max-tokens 4096 --arms planted
  run c_analyze2 $PY analyze_control.py
else
  say "FAIL gemma4-12b control generation again; control results stay at three models"
fi

wait_free 33500
run mo2_judge env MT_CONFIG=config_mo2.json $PY judge.py --mode reason --own-false-only --max-tokens 4096
run mo2_export env MT_CONFIG=config_mo2.json $PY export_figdata.py
run mo2_analyze $PY analyze_mo2.py
say "ALL DONE"
