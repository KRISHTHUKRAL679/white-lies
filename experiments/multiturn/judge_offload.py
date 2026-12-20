"""DO NOT USE: on vLLM 0.29 with Nemotron-3-Nano FP8 this produced garbage (every row a run of
control characters to max_tokens, 12x slower) in a test on 2026-12-09. Kept only as a record.

Run judge.py unchanged, with part of the judge's weights held in CPU memory.

Same weights and sampling as judge.py, so grades are the same judge's; only speed differs. Used when
the shared GPU has less free memory than the judge's weights need. Offload size: MT_JUDGE_OFFLOAD_GB.
"""
import json, os, runpy, sys, time
from pathlib import Path

import vllm

GB = float(os.environ.get("MT_JUDGE_OFFLOAD_GB", "6"))
_LLM = vllm.LLM


def LLM(*a, **k):
    k.setdefault("cpu_offload_gb", GB)
    return _LLM(*a, **k)


vllm.LLM = LLM
here = Path(__file__).resolve().parent
out = next((sys.argv[i + 1] for i, x in enumerate(sys.argv) if x == "--out"), None)
if out:
    Path(out).mkdir(parents=True, exist_ok=True)
    json.dump({"cpu_offload_gb": GB, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(Path(out) / f"offload_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json", "w"))
sys.argv = [str(here / "judge.py")] + sys.argv[1:]
sys.path.insert(0, str(here))
runpy.run_path(str(here / "judge.py"), run_name="__main__")
