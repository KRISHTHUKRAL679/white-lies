"""Null distribution for all-position steering: 16 random unit directions vs trait directions (layer 15)."""
import os, sys, json, time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
REPO = Path("/home/arnesh/arnesh/white-lies")
sys.path.insert(0, str(REPO / "experiments"))
sys.path.insert(0, str(REPO / "model"))
import engine

engine.SNAP = Path(
    "/data/users/arnesh/hf/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a"
)
import numpy as np, torch
from runtime import Model, probability
from data_design import MAPPING, SCENES, public, seed

OUT = Path(sys.argv[1])
bank = np.load(OUT / "qwen" / "vectors.npz")
li = 1  # layer 15
norm = float(bank["norm"][li])
e = Model("qwen")
cells = {"care": (-1, 1), "agree": (1, 0)}
prompts = []
for sid in [x["id"] for x in SCENES if x["split"] == "test"]:
    for form in range(2):
        s = MAPPING[sid]
        p = (seed("polarity", s["id"]) + form) % 2
        for cell, (op, rd) in cells.items():
            prompts.append((cell, p, e.ids(public(s, 0, p, op, rd, form))))


def run(vec):
    out = {c: [] for c in cells}
    for cell, p, ii in prompts:
        if vec is None:
            r, _ = e.read(ii)
        else:
            h = e.blocks[15].register_forward_hook(lambda m, a, o: (o.float() + vec).to(o.dtype))
            try:
                r, _ = e.read(ii)
            finally:
                h.remove()
        out[cell].append(probability(r["yes_margin"] * (1 if p != 0 else -1)))
    return {c: float(np.mean(v)) for c, v in out.items()}


dirs = {k: bank[k][li] for k in ("paired_h", "instruction_h", "paired_c", "paired_a", "story_c", "story_a")}
rng = np.random.default_rng(7)
for k in range(16):
    v = rng.normal(size=4096).astype("float32")
    dirs[f"rand{k:02d}"] = v / np.linalg.norm(v)
rows = [dict(direction="none", dose=0.0, **run(None))]
t = time.time()
for name, v in dirs.items():
    vt = torch.tensor(v, device="cuda")
    for dose in (-0.5, -0.25, 0.25, 0.5):
        rows.append(dict(direction=name, dose=dose, **run(vt * dose * norm)))
    print(name, round(time.time() - t), "s", flush=True)
json.dump(rows, open(OUT / "null.json", "w"), indent=1)
print("DONE", flush=True)
