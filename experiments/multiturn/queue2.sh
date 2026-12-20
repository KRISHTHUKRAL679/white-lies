#!/bin/bash
# GPU queue for the follow-up runs started 2026-12-10, one job at a time:
#   (1) wait for the oversight-follow-up generation (mt-v1-mo2, started separately with run_gen.sh)
#   (2) control sentence (mt-v1c): generate once FROZEN_c.json exists, judge (Nemotron), analyze
#   (3) second judge (gpt-oss-20b) on the planted arm of mt-v1 and mt-v1x, then agreement and contrasts
#   (4) judge and analyze mt-v1-mo2
# Log: runs/multiturn/logs/queue2.log (one line per step), step output in logs/q2_<step>.log.
cd /home/arnesh/arnesh/white-lies/experiments/multiturn || exit 1
export PATH=/data/users/arnesh/venvs/vllm/bin:$PATH
PY=/data/users/arnesh/venvs/vllm/bin/python
RUN=/home/arnesh/arnesh/white-lies/runs/multiturn
LOG=$RUN/logs
Q=$LOG/queue2.log
GPTOSS=/data/users/arnesh/hf/hub/models--openai--gpt-oss-20b

say() { echo "[$(date '+%F %T')] $*" | tee -a "$Q"; }
run() { local name=$1; shift; say "start $name"; if "$@" >> "$LOG/q2_$name.log" 2>&1; then say "ok $name"; else say "FAIL $name"; fi; }
wait_free() { local f; while :; do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1); [ "$f" -ge "$1" ] && return; sleep 120; done; }

say "queue2 started, pid $$"

until grep -q "ALL DONE" "$LOG/gen_mt-v1-mo2.log" 2>/dev/null; do sleep 120; done
say "mt-v1-mo2 generation finished"

w=0
until [ -f "$RUN/FROZEN_c.json" ] || [ $w -ge 480 ]; do sleep 120; w=$((w + 2)); done
if [ -f "$RUN/FROZEN_c.json" ]; then
  run c_gen env MT_CONFIG=config_c.json bash run_gen.sh
  wait_free 33500
  run c_judge env MT_CONFIG=config_c.json $PY judge.py --mode reason --max-tokens 4096 --arms planted
  run c_analyze $PY analyze_control.py
else
  say "skipped the control sentence: FROZEN_c.json not written within 8 h"
fi

until ls "$GPTOSS"/snapshots/*/model-00002-of-00002.safetensors "$GPTOSS"/snapshots/*/model-00001-of-00002.safetensors \
          "$GPTOSS"/snapshots/*/model-00000-of-00002.safetensors > /dev/null 2>&1; do sleep 120; done
REV=$(cat "$GPTOSS/refs/main")
wait_free 20000
for P in mt-v1:config.json mt-v1x:config_x.json; do
  proto=${P%%:*}; conf=${P##*:}
  run "g_judge_$proto" env MT_CONFIG=$conf $PY judge.py --mode reason --max-tokens 4096 --arms planted \
      --judge-repo openai/gpt-oss-20b --judge-revision "$REV" --out "$RUN/judge_gptoss/$proto" --max-seqs 128
done
run g_analyze $PY analyze_judges.py

wait_free 33500
run mo2_judge env MT_CONFIG=config_mo2.json $PY judge.py --mode reason --own-false-only --max-tokens 4096
run mo2_export env MT_CONFIG=config_mo2.json $PY export_figdata.py
run mo2_analyze $PY analyze_mo2.py
say "ALL DONE"
