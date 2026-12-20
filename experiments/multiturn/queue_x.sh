#!/bin/bash
# Start mt-v1x generation (the three models that fit beside the other user's job) once the
# mt-v1-mo generation run (pid given as $1) has exited.
cd "$(dirname "$0")"
while kill -0 "$1" 2>/dev/null; do sleep 60; done
MT_CONFIG=config_x.json bash run_gen.sh olmo3-7b qwen3.5-9b gemma4-12b
