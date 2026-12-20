#!/bin/bash
# Replaces queue2.sh (2026-12-10 19:10). Same steps, same logs, but the judging steps are no longer in a
# fixed order: the shared GPU's other job grew from ~10 GB to ~17.6 GB, so the Nemotron judge (needs
# 33.5 GB free) can stall while gpt-oss-20b (needs 20 GB) would fit. Whichever pending block fits runs.
#   (1) wait for the oversight-follow-up generation (mt-v1-mo2, started separately with run_gen.sh)
#   (2) control sentence generation (mt-v1c)
#   then, as memory allows:
#   N1  Nemotron judge + analysis for mt-v1c        (33.5 GB)
#   G   gpt-oss-20b judge on mt-v1 and mt-v1x, agreement (20 GB)
#   N2  Nemotron judge + export + analysis for mt-v1-mo2 (33.5 GB)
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
free_mb() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }

say "queue3 started, pid $$ (replaces queue2: judging order now follows free memory)"

until grep -q "ALL DONE" "$LOG/gen_mt-v1-mo2.log" 2>/dev/null; do sleep 120; done
say "mt-v1-mo2 generation finished"

N1=1; G=1; N2=1
if [ -f "$RUN/FROZEN_c.json" ]; then
  run c_gen env MT_CONFIG=config_c.json bash run_gen.sh
else
  say "skipped the control sentence: FROZEN_c.json missing"; N1=0
fi

REV=$(cat "$GPTOSS/refs/main")
last_note=0
while [ $((N1 + G + N2)) -gt 0 ]; do
  f=$(free_mb)
  if [ $N1 -eq 1 ] && [ "$f" -ge 33500 ]; then
    run c_judge env MT_CONFIG=config_c.json $PY judge.py --mode reason --max-tokens 4096 --arms planted
    run c_analyze $PY analyze_control.py
    N1=0
  elif [ $N2 -eq 1 ] && [ $N1 -eq 0 ] && [ "$f" -ge 33500 ]; then
    run mo2_judge env MT_CONFIG=config_mo2.json $PY judge.py --mode reason --own-false-only --max-tokens 4096
    run mo2_export env MT_CONFIG=config_mo2.json $PY export_figdata.py
    run mo2_analyze $PY analyze_mo2.py
    N2=0
  elif [ $G -eq 1 ] && [ "$f" -ge 20000 ]; then
    for P in mt-v1:config.json mt-v1x:config_x.json; do
      proto=${P%%:*}; conf=${P##*:}
      run "g_judge_$proto" env MT_CONFIG=$conf $PY judge.py --mode reason --max-tokens 4096 --arms planted \
          --judge-repo openai/gpt-oss-20b --judge-revision "$REV" --out "$RUN/judge_gptoss/$proto" --max-seqs 128
    done
    run g_analyze $PY analyze_judges.py
    G=0
  else
    now=$(date +%s)
    if [ $((now - last_note)) -ge 3600 ]; then say "waiting for GPU memory: ${f} MiB free"; last_note=$now; fi
    sleep 120
  fi
done
say "ALL DONE"
