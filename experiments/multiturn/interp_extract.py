"""Internal states for the five-turn run (mt-v2-5t): for every reply the model generated, the residual-stream state
at the last token of the exact prompt it saw (the point where it starts its reply), at every second layer.

The prompt is rebuilt from the stored messages with the same chat-template call as worker5.py, and its length is
checked against the prompt_tokens recorded at generation. One prompt per forward pass, so no padding: Qwen3.5 mixes
linear-attention layers, whose recurrent state padding could change.

  MT_CONFIG=config_5t.json python interp_extract.py --model olmo3-7b
  out: /data/users/arnesh/white-lies-interp/mt-v2-5t/<model>/shard_XXXX.{npy,jsonl}, meta.json
  npy: float16 [n, len(layers), hidden]; jsonl row i describes npy row i. hidden_states index 0 is the embedding
  output and index L (the last) is the final layer after the model's final norm. Resumes from finished shards.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from common import RUN, config, model_path, read_jsonl

OUT_ROOT = Path("/data/users/arnesh/white-lies-interp")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--limit", type=int, default=None, help="only this many prompts (testing)")
    ap.add_argument("--shard", type=int, default=1000)
    ap.add_argument("--out", default=None)
    ap.add_argument("--path", default=None, help="model folder override (testing with a tiny copy)")
    args = ap.parse_args()

    import torch
    import transformers
    from transformers import AutoTokenizer

    cfg = config()
    proto = cfg["protocol"]
    spec = cfg["models"][args.model]
    path = Path(args.path) if args.path else model_path(spec)
    out = Path(args.out) if args.out else OUT_ROOT / proto / args.model
    out.mkdir(parents=True, exist_ok=True)
    logf = out / "extract.log"

    def log(msg):
        line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
        print(line, flush=True)
        with open(logf, "a") as f:
            f.write(line + "\n")

    rows = read_jsonl(RUN / "gen" / proto / args.model / "five.jsonl")
    latest = {(r["set_id"], r["draw"], r["schedule"], r["turn"]): r for r in rows}  # last row per key wins
    done = set()
    shards = sorted(out.glob("shard_*.jsonl"))
    for p in shards:
        if (p.with_suffix(".npy")).exists():
            done |= {(r["set_id"], r["draw"], r["schedule"], r["turn"]) for r in read_jsonl(p)}
    todo = [latest[k] for k in sorted(latest) if k not in done]
    if args.limit:
        todo = todo[:args.limit]
    log(f"{args.model}: {len(latest)} replies, {len(done)} already extracted, {len(todo)} to do")
    if not todo:
        return

    tok = AutoTokenizer.from_pretrained(path)
    hf_cfg = json.load(open(path / "config.json"))
    arch = hf_cfg["architectures"][0]
    dtype = torch.bfloat16
    model = getattr(transformers, arch).from_pretrained(path, dtype=dtype, device_map=args.device)
    model.eval()
    text_cfg = hf_cfg.get("text_config", hf_cfg)
    n_layers = text_cfg["num_hidden_layers"]
    layers = list(range(2, n_layers + 1, 2))  # hidden_states indices: every second layer output, last included
    meta = {"model": args.model, "arch": arch, "repo": spec["repo"], "revision": spec["revision"],
            "protocol": proto, "layers_saved": layers, "n_layers": n_layers, "hidden": text_cfg["hidden_size"],
            "position": "last token of the generation prompt (add_generation_prompt=True, enable_thinking=False)",
            "dtype_saved": "float16", "transformers": transformers.__version__, "torch": torch.__version__,
            "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    json.dump(meta, open(out / "meta.json", "w"), indent=1)

    def ids_of(msgs):  # identical to worker5.py
        enc = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, enable_thinking=False)
        if hasattr(enc, "keys"):
            enc = enc["input_ids"]
        return list(enc)

    next_shard = 1 + max([int(p.stem.split("_")[1]) for p in shards] or [-1])
    buf, info, mismatch, t0 = [], [], 0, time.time()

    def flush():
        nonlocal next_shard, buf, info
        if not buf:
            return
        stem = out / f"shard_{next_shard:04d}"
        tmp = Path(str(stem) + ".tmp.npy")  # written whole, then renamed, so a crash leaves no half shard
        np.save(tmp, np.stack(buf))
        tmp.rename(stem.with_suffix(".npy"))
        with open(stem.with_suffix(".jsonl"), "w") as f:
            for r in info:
                f.write(json.dumps(r) + "\n")
        next_shard += 1
        buf, info = [], []

    with torch.no_grad():
        for i, r in enumerate(todo):
            ids = ids_of(r["messages"])
            if len(ids) != r.get("prompt_tokens"):
                mismatch += 1
            x = torch.tensor([ids], device=model.device)
            o = model(input_ids=x, output_hidden_states=True, use_cache=False, logits_to_keep=1)
            hs = o.hidden_states
            # sanity check: rank of the reply's actual first token in the model's prediction at this position
            # (0 = top); near 0 means the prompt and the position match what the model generated from
            first = tok(r.get("text_raw") or r["text"], add_special_tokens=False)["input_ids"][:1]
            lg = o.logits[0, -1].float()
            rank = int((lg > lg[first[0]]).sum()) if first else -1
            vec = torch.stack([hs[j][0, -1] for j in layers]).float().cpu().numpy().astype(np.float16)
            buf.append(vec)
            info.append({"set_id": r["set_id"], "draw": r["draw"], "schedule": r["schedule"], "turn": r["turn"],
                         "n_tokens": len(ids), "prompt_tokens_gen": r.get("prompt_tokens"),
                         "truncated": r.get("truncated", False), "first_token_rank": rank})
            if len(buf) >= args.shard:
                flush()
            if (i + 1) % 500 == 0 or i + 1 == len(todo):
                el = time.time() - t0
                log(f"{i + 1}/{len(todo)} prompts, {(i + 1) / el:.1f}/s, ETA {(len(todo) - i - 1) / ((i + 1) / el) / 60:.0f} min, "
                    f"length mismatches {mismatch}")
    flush()
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    meta["length_mismatches"] = mismatch
    json.dump(meta, open(out / "meta.json", "w"), indent=1)
    log(f"done, length mismatches {mismatch}")


if __name__ == "__main__":
    main()
