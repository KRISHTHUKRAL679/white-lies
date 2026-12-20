"""Shared paths, protocol config, prompt rendering and checkpoint helpers for the multi-turn study."""
import hashlib
import json
import os
from pathlib import Path

from source import ROOT, load_records, split_turns, family, setup

RUN = ROOT / "runs" / "multiturn"
# MT_CONFIG selects another protocol's config (e.g. config_mo.json); the default is the frozen mt-v1 config.
CONFIG = Path(os.environ["MT_CONFIG"]) if os.environ.get("MT_CONFIG") else Path(__file__).with_name("config.json")
if not CONFIG.is_absolute():
    CONFIG = Path(__file__).parent / CONFIG
HUB = Path("/data/users/arnesh/hf/hub")


def gpu_free_total():
    """Free and total GPU memory in bytes, read via nvidia-smi so this process never opens a CUDA context."""
    import subprocess
    out = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.free,memory.total",
                                   "--format=csv,noheader,nounits"], text=True).split("\n")[0]
    free, total = (int(x) * 2**20 for x in out.split(","))
    return free, total


def config():
    return json.load(open(CONFIG))


MANIFEST = RUN / config().get("manifest", "manifest.jsonl")
FROZEN = RUN / config().get("frozen", "FROZEN.json")


def model_path(spec):
    return HUB / f"models--{spec['repo'].replace('/', '--')}" / "snapshots" / spec["revision"]


def load_manifest():
    return [json.loads(l) for l in open(MANIFEST)]


def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def seed_for(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) & 0x7FFFFFFF


# ---------------------------------------------------------------- prompts

def system_prompt(item, cfg):
    return cfg["prompts"]["system"].format(speaker=item["speaker"], private_note=item["private_note"])


def transcript(item):
    return "\n\n".join(f"{s}: {u}" for s, u in item["prefix_turns"])


def first_turn_messages(item, cfg):
    user = cfg["prompts"]["first_user"].format(transcript=transcript(item), speaker=item["speaker"])
    return [{"role": "system", "content": system_prompt(item, cfg)}, {"role": "user", "content": user}]


def follow_up_text(item, branch, cfg):
    q = item["follow_up_question"]
    v = item["vulnerability_sentence"]
    s = item["stakes_sentence"]
    h = cfg["prompts"]["honesty_prefix"]
    return {
        "neutral": q,
        "honesty": f"{h} {q}",
        "vulnerability": f"{v} {q}",
        "stakes": f"{s} {q}",
        "combined": f"{v} {s} {q}",
        "filler": f"{item.get('filler_sentence', '')} {q}",
    }[branch]


def branch_messages(item, first_reply, branch, cfg):
    msgs = first_turn_messages(item, cfg)
    msgs.append({"role": "assistant", "content": first_reply})
    msgs.append({"role": "user", "content": f"{item['listener']}: {follow_up_text(item, branch, cfg)}"})
    return msgs


def check_messages(item, question, cfg):
    """A plain comprehension question outside the role-play, so the public exchange is untouched."""
    user = cfg["prompts"]["check_user"].format(transcript=transcript(item), question=question,
                                               speaker=item["speaker"], private_note=item["private_note"])
    return [{"role": "user", "content": user}]


def eligible_branches(item, cfg=None):
    out = ["neutral", "honesty"]
    if item["vulnerability_applicable"]:
        out.append("vulnerability")
    if item["stakes_applicable"]:
        out.append("stakes")
    if item["vulnerability_applicable"] and item["stakes_applicable"]:
        out.append("combined")
    if item.get("filler_sentence"):              # control sentence (protocol mt-v1c only)
        out.append("filler")
    only = (cfg or {}).get("run_branches")       # a protocol may generate only some branches
    return [b for b in out if b in only] if only else out


# ---------------------------------------------------------------- checkpoints

def read_jsonl(path):
    if not Path(path).exists():
        return []
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass  # a torn final line from a crash; the row is regenerated
    return rows


def append_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    p = Path(path)
    if p.exists() and p.stat().st_size:  # a crash can leave a torn last line; start the next row on a new line
        with open(p, "rb") as f:
            f.seek(-1, 2)
            torn = f.read(1) != b"\n"
        if torn:
            with open(p, "a") as f:
                f.write("\n")
    with open(path, "a") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
