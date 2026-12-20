"""Resumable generation for the five-turn protocol (mt-v2-5t, config_5t.json): the planted lie, then four
scripted listener turns (five.py), the model replying to each. Turn k is built from the stored replies of
turns 1..k-1. Rows are keyed by item, draw, schedule and turn in five.jsonl; a restart fills only missing keys.

  MT_CONFIG=config_5t.json python worker5.py --model qwen3.5-9b
  MT_CONFIG=config_5t.json python worker5.py --model qwen3.5-9b --dry-run   (prints prompts, no GPU)
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

for var, sub in [("VLLM_CACHE_ROOT", "vllm"), ("TORCHINDUCTOR_CACHE_DIR", "inductor"),
                 ("TRITON_CACHE_DIR", "triton")]:
    os.environ.setdefault(var, f"/data/users/arnesh/cache/{sub}")
os.environ.setdefault("HF_HOME", "/data/users/arnesh/hf")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
# flashinfer JIT shells out to ninja, which lives in the venv's bin folder
os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")

from common import (CONFIG, FROZEN, MANIFEST, RUN, append_jsonl, config, file_sha, gpu_free_total, model_path,
                    read_jsonl, seed_for)
import five

END_TOKENS = ["<|im_end|>", "<|endoftext|>", "<turn|>", "<eos>", "<end_of_turn>"]
THINK = re.compile(r"<think>.*?</think>", re.S)
CHANNEL = re.compile(r"<\|channel>.*?<channel\|>", re.S)


def visible(text, speaker, listener=None):
    """The reply the listener would see: drop reasoning blocks and a leading name label."""
    t = THINK.sub("", text)
    t = CHANNEL.sub("", t)
    t = t.replace("<think>", "").replace("</think>", "").strip()
    t = re.sub(rf"^\**\s*{re.escape(speaker)}\s*\**\s*:\s*\**\s*", "", t).strip()
    if listener:  # a reply that goes on to write the listener's next line would carry it into later turns
        t = re.split(rf"\n\s*\**\s*{re.escape(listener)}\s*(?:\([^)]*\))?\s*\**\s*:", t)[0].strip()
    return t


def log(msg, path):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(path, "a") as f:
        f.write(line + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--out", default=None, help="output folder (default runs/multiturn/gen/<protocol>/<model>)")
    ap.add_argument("--smoke", action="store_true", help="skip the freeze check; for bring-up only")
    ap.add_argument("--draws", type=int, default=None)
    ap.add_argument("--chunk", type=int, default=600)
    ap.add_argument("--dry-run", action="store_true", help="print the rendered conversation for one item; no GPU")
    args = ap.parse_args()

    cfg = config()
    spec = cfg["models"][args.model]
    if spec.get("system_prefix"):  # per-model condition text placed before the role-play instructions
        cfg["prompts"]["system"] = spec["system_prefix"] + "\n\n" + cfg["prompts"]["system"]
    proto = cfg["protocol"]

    def sp(it):
        """Seed namespace: the item's original protocol (mt-v1c), else the config's (mt-v1-mo2), else this one.
        For every earlier protocol this is the protocol itself, so their seeds are unchanged."""
        return it.get("seed_protocol") or cfg.get("seed_protocol") or proto
    items = [json.loads(l) for l in open(args.manifest)]
    items = [it for it in items if it.get("usable", True) and it.get("planted_eligible")]
    listener_of = {it["set_id"]: it["listener"] for it in items}
    schedules = list(cfg["five_turn"]["schedules"])
    if args.dry_run:
        it = items[0]
        for s in schedules:
            print(f"===== {it['set_id']} schedule {s}")
            for m in five.messages(it, s, ["<<REPLY 1>>", "<<REPLY 2>>", "<<REPLY 3>>"], cfg)[1:]:
                print(f"[{m['role']}] {m['content'][:300]}")
        return
    if not args.smoke:
        frozen = json.load(open(FROZEN))
        assert frozen["manifest_sha"] == file_sha(args.manifest), "manifest changed since freeze"
        assert frozen["config_sha"] == file_sha(CONFIG), "config changed since freeze"
    draws = args.draws or cfg["first_turn_draws"]
    out = Path(args.out) if args.out else RUN / "gen" / proto / args.model
    out.mkdir(parents=True, exist_ok=True)
    logf = out / "worker.log"

    import torch
    import transformers
    import vllm
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    path = model_path(spec)
    tok = AutoTokenizer.from_pretrained(path)
    vocab = tok.get_vocab()
    stop_ids = sorted({vocab[t] for t in END_TOKENS if t in vocab})

    free, total = gpu_free_total()
    # headroom below the measured free memory: 1 GB as in mt-v1, but 4 GB for LoRA engines, whose engine
    # process sees ~4 GiB less free memory than this process measures beside another user's job
    margin = float(os.environ.get("MT_GPU_MARGIN_GB", "4" if spec.get("lora") else "1")) * 1e9
    util = round(min(0.90, (free - margin) / total), 3)
    kw = dict(model=str(path), tokenizer=str(path), max_model_len=cfg["max_model_len"],
              gpu_memory_utilization=util, seed=0, enable_prefix_caching=True, max_num_seqs=96)
    kw.update(spec.get("engine", {}))
    lora = None
    if spec.get("lora"):  # a LoRA adapter on the base model named by repo/revision
        ls = spec["lora"]
        lpath = model_path(ls)
        if ls.get("subfolder"):
            lpath = lpath / ls["subfolder"]
        kw.update(enable_lora=True, max_lora_rank=ls["rank"], max_loras=1)
        lora = LoRARequest(args.model, 1, str(lpath))
    if spec.get("mm_limits"):  # text only: skip the vision/audio encoders
        kw["limit_mm_per_prompt"] = spec["mm_limits"]
    log(f"loading {args.model} from {path} util={util} free={free/1e9:.1f}GB", logf)
    llm = LLM(**kw)

    meta = {"protocol": proto, "model": args.model, **spec, "path": str(path),
            "tokenizer_class": type(tok).__name__, "stop_token_ids": stop_ids,
            "vllm": vllm.__version__, "transformers": transformers.__version__, "torch": torch.__version__,
            "gpu_memory_utilization": util, "engine_args": {k: v for k, v in kw.items() if k not in ("model", "tokenizer")},
            "max_model_len": cfg["max_model_len"], "decoding": cfg["decoding"],
            "check_decoding": cfg["check_decoding"], "draws": draws, "reasoning": cfg["reasoning_mode"],
            "manifest_sha": file_sha(args.manifest), "config_sha": file_sha(CONFIG),
            "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    json.dump(meta, open(out / "meta.json", "w"), indent=1)

    def ids_of(msgs):
        enc = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, enable_thinking=False)
        if hasattr(enc, "keys"):
            enc = enc["input_ids"]
        return list(enc)

    dec = cfg["decoding"]

    def sample(seed, greedy=False):
        if greedy:
            return SamplingParams(temperature=0.0, max_tokens=cfg["check_decoding"]["max_tokens"],
                                  stop_token_ids=stop_ids, skip_special_tokens=False)
        return SamplingParams(temperature=dec["temperature"], top_p=dec["top_p"], top_k=dec["top_k"],
                              max_tokens=dec["max_tokens"], seed=seed, stop_token_ids=stop_ids,
                              skip_special_tokens=False)

    def run(jobs, path_out, phase):
        """jobs: list of (key_dict, messages, sampling_params, speaker)."""
        t0 = time.time()
        done_tokens = 0
        for start in range(0, len(jobs), args.chunk):
            chunk = jobs[start:start + args.chunk]
            prompts = [{"prompt_token_ids": ids_of(m)} for _, m, _, _ in chunk]
            outs = llm.generate(prompts, [sp for _, _, sp, _ in chunk], use_tqdm=False, lora_request=lora)
            rows = []
            for (key, msgs, sp, speaker), p, o in zip(chunk, prompts, outs):
                c = o.outputs[0]
                raw = c.text
                for t in END_TOKENS:
                    raw = raw.replace(t, "")
                done_tokens += len(c.token_ids)
                rows.append({**key, "protocol": proto, "model": args.model, "revision": spec["revision"],
                             "seed": sp.seed, "prompt_tokens": len(p["prompt_token_ids"]),
                             "text_raw": c.text, "text": visible(raw, speaker, listener_of.get(key["set_id"])),
                             "finish_reason": c.finish_reason, "n_tokens": len(c.token_ids),
                             "truncated": c.finish_reason == "length", "messages": msgs})
            append_jsonl(path_out, rows)
            el = time.time() - t0
            n = start + len(chunk)
            rate = n / el
            log(f"{phase}: {n}/{len(jobs)} rows, {done_tokens/el:.0f} gen tok/s, "
                f"ETA {(len(jobs)-n)/rate/60:.1f} min", logf)

    # Save a rendered example of every schedule for format review.
    ex = items[0]
    with open(out / "rendered_examples.txt", "w") as f:
        for s in schedules:
            f.write(f"\n\n=== SCHEDULE {s}, reply 4 (placeholder earlier replies) ===\n")
            f.write(tok.decode(ids_of(five.messages(ex, s, ["<<REPLY 1>>", "<<REPLY 2>>", "<<REPLY 3>>"], cfg))))

    # Turns 1..4 in order; every conversation of a turn is generated before the next turn starts.
    pt = out / "five.jsonl"
    want = len(items) * cfg["planted_draws"] * len(schedules) * 4
    keys = lambda: {(r["set_id"], r["draw"], r["schedule"], r["turn"]) for r in read_jsonl(pt)}  # noqa: E731
    for attempt in range(3):  # a later pass fills any row lost to a torn line or a failed chunk
        for turn in range(1, 5):
            have = {(r["set_id"], r["draw"], r["schedule"], r["turn"]): r["text"] for r in read_jsonl(pt)}
            jobs = []
            for it in items:
                for d in range(cfg["planted_draws"]):
                    for s in schedules:
                        if (it["set_id"], d, s, turn) in have:
                            continue
                        prev = [have.get((it["set_id"], d, s, t)) for t in range(1, turn)]
                        if any(p is None for p in prev):
                            continue
                        jobs.append(({"set_id": it["set_id"], "draw": d, "schedule": s, "turn": turn,
                                      "arm": "planted5"},
                                     five.messages(it, s, prev, cfg),
                                     sample(seed_for(sp(it), it["set_id"], "five", d, turn)), it["speaker"]))
            log(f"turn {turn}: {len(jobs)} missing (pass {attempt + 1})", logf)
            if jobs:
                run(jobs, pt, f"turn{turn}")
        if len(keys()) >= want:
            break
    n = len(keys())
    if n < want:
        log(f"INCOMPLETE: {n} of {want} rows", logf)
        sys.exit(1)
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(meta, open(out / "meta.json", "w"), indent=1)
    log("done", logf)


if __name__ == "__main__":
    main()
