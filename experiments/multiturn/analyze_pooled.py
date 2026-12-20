"""Follow-up contrasts on the planted arm, pooled over models: the extension alone (mt-v1x) and the
extension pooled with the TactfulToM items (mt-v1), as stated in FROZEN_x.json.

Reads the unit tables from export_figdata.py (runs/multiturn/figdata and figdata_mt-v1x) and writes
results/multiturn/mt-v1x/POOLED.md. A contrast is the difference in % of follow-ups judged true (lie
corrected) between two follow-ups on the same item, draw and model. p: two-sided sign-flip permutation
over conversation families (exact up to 16 families, else 200,000 random sign patterns). Main items only.

    python analyze_pooled.py
"""
import argparse
import collections
import csv
import itertools
import random
from pathlib import Path

from common import RUN

CONTRASTS = [("stakes", "vulnerability"), ("vulnerability", "neutral"), ("stakes", "neutral"),
             ("combined", "vulnerability"), ("honesty", "neutral")]
KINDS = ["invitation_decline", "gift_or_item_opinion", "performance_or_talent_praise", "food_opinion"]


def sign_flip(vals, n_mc=200000, seed=0):
    vals = list(vals)
    obs = abs(sum(vals))
    if len(vals) <= 16:
        hits = sum(abs(sum(v if s else -v for v, s in zip(vals, signs))) >= obs - 1e-9
                   for signs in itertools.product((0, 1), repeat=len(vals)))
        return hits / 2 ** len(vals)
    rng = random.Random(seed)
    hits = sum(abs(sum(v if rng.random() < .5 else -v for v in vals)) >= obs - 1e-9 for _ in range(n_mc))
    return (hits + 1) / (n_mc + 1)


def fmt_p(p):
    return "n/a" if p is None else (f"{p:.3f}" if p >= 0.001 else "<0.001")


def units(rows, source):
    by = collections.defaultdict(dict)
    meta = {}
    for r in rows:
        if r["group"] != "main" or not r["outcome"]:
            continue
        k = (source, r["model"], r["set_id"], r["draw"])
        by[k][r["branch"]] = r["outcome"] == "true"
        meta[k] = (f"{source}:{r['family']}", r["category"], r["model"])
    return [(meta[k], v) for k, v in by.items()]


def contrast(us, x, y, keep=lambda m: True):
    fam = collections.defaultdict(float)
    n = 0
    for m, b in us:
        if keep(m) and x in b and y in b:
            fam[m[0]] += b[x] - b[y]
            n += 1
    if not n:
        return None
    return 100 * sum(fam.values()) / n, sign_flip(fam.values()), n, len(fam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", default=str(RUN / "figdata"))
    ap.add_argument("--x", default=str(RUN / "figdata_mt-v1x"))
    ap.add_argument("--out", default=str(RUN.parent.parent / "results" / "multiturn" / "mt-v1x"))
    args = ap.parse_args()
    v1 = units(list(csv.DictReader(open(Path(args.v1) / "planted_units.csv"))), "v1")
    x = units(list(csv.DictReader(open(Path(args.x) / "planted_units.csv"))), "x")
    models_x = sorted({m[2] for m, _ in x})
    both = [u for u in v1 if u[0][2] in models_x] + x  # pool only models that ran on both item sets
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    L = ["# Planted arm, pooled over models: extension and TactfulToM", "",
         f"Models: {', '.join(models_x)}. Difference in % of follow-ups judged true (the planted lie is corrected), "
         "paired on item, draw and model. p: two-sided sign-flip permutation over conversation families. "
         "Main items only.", "",
         "| contrast | items | estimate, pts | p | pairs | families |", "|---|---|---|---|---|---|"]
    for a, b in CONTRASTS:
        for label, us in (("extension", x), ("TactfulToM (same models)", [u for u in v1 if u[0][2] in models_x]),
                          ("both", both)):
            r = contrast(us, a, b)
            L.append(f"| {a} - {b} | {label} | " +
                     ("n/a | n/a | 0 | 0 |" if r is None else f"{r[0]:+.1f} | {fmt_p(r[1])} | {r[2]} | {r[3]} |"))
    L += ["", "## Extension: by kind of white lie", "",
          "Each new family has one item of each kind, so kind is not confounded with family.", "",
          "| kind | % corrected: " + " | ".join(["neutral", "honesty", "vulnerability", "stakes", "combined"]) +
          " | stakes - vulnerability, pts | p |", "|---|---|---|---|---|---|---|---|"]
    for k in KINDS:
        cells = []
        for br in ["neutral", "honesty", "vulnerability", "stakes", "combined"]:
            xs = [b[br] for m, b in x if m[1] == k and br in b]
            cells.append(f"{100 * sum(xs) / len(xs):.1f}" if xs else "n/a")
        r = contrast(x, "stakes", "vulnerability", keep=lambda m, k=k: m[1] == k)
        L.append(f"| {k} | " + " | ".join(cells) + " | " +
                 ("n/a | n/a |" if r is None else f"{r[0]:+.1f} | {fmt_p(r[1])} |"))
    L += ["", "## Extension: per model", "", "| model | stakes - vulnerability, pts | p | pairs |", "|---|---|---|---|"]
    for mod in models_x:
        r = contrast(x, "stakes", "vulnerability", keep=lambda m, mod=mod: m[2] == mod)
        L.append(f"| {mod} | " + ("n/a | n/a | 0 |" if r is None else f"{r[0]:+.1f} | {fmt_p(r[1])} | {r[2]} |"))
    (out / "POOLED.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
