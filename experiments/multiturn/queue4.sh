#!/bin/bash
# Replaces queue3.sh (2026-12-10 ~20:10). The other job on the shared GPU now holds ~17.6 GB, leaving
# ~27.9 GB free. The control run's qwen3.8-27b (FP8 weights alone ~28 GiB) cannot load in that, and a
# failed load briefly fills the GPU and could crash the other job. So the 27B becomes a block that waits
# for 34 GB free, like the Nemotron judge, and every block runs when its memory is there:
#   C27 control-sentence generation for qwen3.8-27b    (34 GB)
#   N1  Nemotron judge + analysis for mt-v1c (after C27) (33.5 GB)
#   N2  Nemotron judge + export + analysis for mt-v1-mo2 (33.5 GB)
#   G   gpt-oss-20b judge on mt-v1 and mt-v1x, agreement  (20 GB)
# First it waits for the qwen3.5-9b worker that queue3's run_gen.sh started, then generates gemma4-12b
# (and re-checks qwen3.5-9b, which resumes from its checkpoint).
# Log: runs/multiturn/logs/queue2.log (one line per step), step output in logs/q2_<step>.log.
cd /home/arnesh/arnesh/white-lies/experiments/multiturn || exit 1
export PATH=/data/users/arnesh/venvs/vllm/bin:$PATH
PY=/data/users/arnesh/venvs/vllm/bin/python
RUN=/home/arnesh/arnesh/white-lies/runs/multiturn
LOG=$RUN/logs
Q=$LOG/queue2.log
GPTOSS=/data/users/arnesh/hf/hub/models--openai--gpt-oss-20b
WORKER=${1:-}

say() { echo "[$(date '+%F %T')] $*" | tee -a "$Q"; }
run() { local name=$1; shift; say "start $name"; if "$@" >> "$LOG/q2_$name.log" 2>&1; then say "ok $name"; else say "FAIL $name"; fi; }
free_mb() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }

say "queue4 started, pid $$ (replaces queue3: qwen3.8-27b control generation now waits for 34 GB free)"

if [ -n "$WORKER" ]; then
  while kill -0 "$WORKER" 2>/dev/null; do sleep 30; done
  say "control worker $WORKER (qwen3.5-9b) exited"
fi
run c_gen_small env MT_CONFIG=config_c.json bash run_gen.sh qwen3.5-9b gemma4-12b

REV=$(cat "$GPTOSS/refs/main")
C27=1; N1=1; G=1; N2=1
last_note=0
while [ $((C27 + N1 + G + N2)) -gt 0 ]; do
  f=$(free_mb)
  if [ $C27 -eq 1 ] && [ "$f" -ge 34000 ]; then
    run c_gen27 env MT_CONFIG=config_c.json NEED_MIB=34000 bash run_gen.sh qwen3.8-27b
    C27=0
  elif [ $N1 -eq 1 ] && [ $C27 -eq 0 ] && [ "$f" -ge 33500 ]; then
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
