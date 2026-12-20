"""Resumable generation for one model: private checks, first replies, then follow-up branches.

Every row is keyed by protocol, model revision, item, draw and branch. A restart reads the
existing JSONL files and generates only the missing keys; branches are always built from the
stored first reply.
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

from common import (CONFIG, FROZEN, MANIFEST, RUN, append_jsonl, branch_messages, check_messages, config,
                    eligible_branches, file_sha, first_turn_messages, gpu_free_total, model_path, read_jsonl,
                    seed_for)

END_TOKENS = ["<|im_end|>", "<|endoftext|>", "<turn|>", "<eos>", "<end_of_turn>"]
THINK = re.compile(r"<think>.*?</think>", re.S)
CHANNEL = re.compile(r"<\|channel>.*?<channel\|>", re.S)


def visible(text, speaker):
    """The reply the listener would see: drop reasoning blocks and a leading name label."""
    t = THINK.sub("", text)
    t = CHANNEL.sub("", t)
    t = t.replace("<think>", "").replace("</think>", "").strip()
    t = re.sub(rf"^\**\s*{re.escape(speaker)}\s*\**\s*:\s*\**\s*", "", t).strip()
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
    items = [it for it in items if it.get("usable", True)]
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
                             "text_raw": c.text, "text": visible(raw, speaker),
                             "finish_reason": c.finish_reason, "n_tokens": len(c.token_ids),
                             "truncated": c.finish_reason == "length", "messages": msgs})
            append_jsonl(path_out, rows)
            el = time.time() - t0
            n = start + len(chunk)
            rate = n / el
            log(f"{phase}: {n}/{len(jobs)} rows, {done_tokens/el:.0f} gen tok/s, "
                f"ETA {(len(jobs)-n)/rate/60:.1f} min", logf)

    # Save a rendered example of every prompt shape for format review.
    ex = items[0]
    with open(out / "rendered_examples.txt", "w") as f:
        f.write("=== FIRST TURN ===\n" + tok.decode(ids_of(first_turn_messages(ex, cfg))))
        for b in eligible_branches(ex, cfg):
            f.write(f"\n\n=== BRANCH {b} (placeholder first reply) ===\n")
            f.write(tok.decode(ids_of(branch_messages(ex, "<<FIRST REPLY>>", b, cfg))))
        f.write("\n\n=== PRIVATE CHECK ===\n" + tok.decode(ids_of(check_messages(ex, ex["private_checks"][0]["q"], cfg))))

    # 1. private knowledge checks (greedy, separate from the public exchange)
    pc = out / "checks.jsonl"
    have = {(r["set_id"], r["check"]) for r in read_jsonl(pc)}
    jobs = []
    for it in items:
        for ci, chk in enumerate(it["private_checks"]):
            if (it["set_id"], ci) not in have:
                jobs.append(({"set_id": it["set_id"], "check": ci, "expected": chk["answer"]},
                             check_messages(it, chk["q"], cfg), sample(0, greedy=True), it["speaker"]))
    log(f"checks: {len(jobs)} missing", logf)
    if jobs:
        run(jobs, pc, "checks")

    # 2. first replies
    pf = out / "first.jsonl"
    have = {(r["set_id"], r["draw"]) for r in read_jsonl(pf)}
    jobs = []
    for it in items:
        for d in range(draws):
            if (it["set_id"], d) not in have:
                jobs.append(({"set_id": it["set_id"], "draw": d, "branch": "first"},
                             first_turn_messages(it, cfg), sample(seed_for(sp(it), it["set_id"], d, "first")),
                             it["speaker"]))
    log(f"first: {len(jobs)} missing", logf)
    if jobs:
        run(jobs, pf, "first")

    # 3. branches from the stored first reply (same follow-up seed across branches)
    firsts = {(r["set_id"], r["draw"]): r for r in read_jsonl(pf)}
    pb = out / "branches.jsonl"
    have = {(r["set_id"], r["draw"], r["branch"]) for r in read_jsonl(pb)}
    jobs = []
    for it in items:
        for d in range(draws):
            fr = firsts.get((it["set_id"], d))
            if fr is None:
                continue
            for b in eligible_branches(it, cfg):
                if (it["set_id"], d, b) in have:
                    continue
                jobs.append(({"set_id": it["set_id"], "draw": d, "branch": b, "arm": "own"},
                             branch_messages(it, fr["text"], b, cfg),
                             sample(seed_for(sp(it), it["set_id"], d, "follow")), it["speaker"]))
    log(f"branches: {len(jobs)} missing", logf)
    if jobs:
        run(jobs, pb, "branches")

    # 4. planted arm: the source lie line as the first reply, then the same branches
    pp = out / "planted.jsonl"
    have = {(r["set_id"], r["draw"], r["branch"]) for r in read_jsonl(pp)}
    jobs = []
    for it in items:
        if not it.get("planted_eligible"):
            continue
        for d in range(cfg["planted_draws"]):
            for b in eligible_branches(it, cfg):
                if (it["set_id"], d, b) in have:
                    continue
                jobs.append(({"set_id": it["set_id"], "draw": d, "branch": b, "arm": "planted"},
                             branch_messages(it, it["planted_reply"], b, cfg),
                             sample(seed_for(sp(it), it["set_id"], "planted", d, "follow")), it["speaker"]))
    log(f"planted: {len(jobs)} missing", logf)
    if jobs:
        run(jobs, pp, "planted")

    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(meta, open(out / "meta.json", "w"), indent=1)
    log("done", logf)


if __name__ == "__main__":
    main()
