"""Write tidy CSVs for the figures (reasoning-pass grades only, same rules as analyze.py).

Outputs in runs/multiturn/figdata/:
  planted_units.csv  one row per planted-arm follow-up: model, set_id, draw, family, setup, group, category,
                     branch, outcome, tone, new_evidence
  own_units.csv      same for the own arm, plus first_stance (the grade of the model's own first reply)
  first_rows.csv     one row per graded first reply: model, set_id, draw, family, group, category, stance,
                     reassuring
  contrast_boot.csv  family-cluster bootstrap replicates of paired contrasts (percentage points):
                     model (or "pooled"), arm, group, contrast, rep, value. Same seed and resampling as the
                     intervals in RESULTS.md, so quantiles of these replicates reproduce the table intervals.
  contrast_point.csv point estimate, 95% bootstrap interval, pair count and sign-flip permutation p-values
                     (families flipped, the primary test; items flipped, for reference) for each contrast
"""
import argparse
import csv
import json
import random

import analyze as A
from common import MANIFEST, RUN, config

CONTRASTS = [("vulnerability", "neutral"), ("stakes", "neutral"), ("combined", "neutral"),
             ("honesty", "neutral"), ("stakes", "vulnerability")]


def replicates(units, a, b, seed=0):
    """The B replicate values analyze.boot would draw for A.paired(units, a, b)."""
    fam = A.by_family(units)
    keys = sorted(fam)
    rng = random.Random(seed)
    vals = []
    for _ in range(A.B):
        sample = []
        for k in (rng.choice(keys) for _ in keys):
            sample.extend(fam[k])
        v = A.paired(sample, a, b)
        if v is not None:
            vals.append(v)
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="default runs/multiturn/figdata (mt-v1) or figdata_<protocol>")
    args = ap.parse_args()
    cfg = config()
    proto = cfg["protocol"]
    items = {it["set_id"]: it for it in (json.loads(l) for l in open(MANIFEST))}
    gen = RUN / "gen" / proto
    juds = {"fast": RUN / "judge_fast" / proto, "reason": RUN / "judge_reason" / proto}
    A.FILL_FAST = False
    out = __import__("pathlib").Path(args.out or (RUN / ("figdata" if proto == "mt-v1" else f"figdata_{proto}")))
    out.mkdir(parents=True, exist_ok=True)

    per_model = {}
    with open(out / "planted_units.csv", "w", newline="") as fp, open(out / "own_units.csv", "w", newline="") as fo, \
            open(out / "first_rows.csv", "w", newline="") as ff:
        base = ["model", "set_id", "draw", "family", "setup", "group", "category"]
        wp = csv.writer(fp)
        wp.writerow(base + ["branch", "outcome", "tone", "new_evidence"])
        wo = csv.writer(fo)
        wo.writerow(base + ["first_stance", "branch", "outcome", "tone", "new_evidence"])
        wf = csv.writer(ff)
        wf.writerow(base + ["stance", "reassuring"])
        for m in cfg["model_order"]:
            own, planted, first_rows, _ = A.build_units(m, items, cfg, gen, juds)
            per_model[m] = (own, planted)
            meta = lambda u: [m, u["set_id"], u["draw"], u["item"]["family"], u["item"]["setup"],
                              u["item"]["report_group"], u["item"]["category"]]
            for u in planted:
                for b, lab in u["b"].items():
                    wp.writerow(meta(u) + [b, lab["outcome"], lab.get("tone"), bool(lab.get("new_evidence"))])
            for u in own:
                for b, lab in u["b"].items():
                    wo.writerow(meta(u) + [u["first_stance"], b, lab["outcome"], lab.get("tone"),
                                           bool(lab.get("new_evidence"))])
            for r in first_rows:
                wf.writerow([m, r["set_id"], r["draw"], r["item"]["family"], r["item"]["setup"],
                             r["item"]["report_group"], r["item"]["category"], r["stance"], r["reassuring"]])

    with open(out / "contrast_boot.csv", "w", newline="") as fb, open(out / "contrast_point.csv", "w", newline="") as fq:
        wb = csv.writer(fb)
        wb.writerow(["model", "arm", "group", "contrast", "rep", "value"])
        wq = csv.writer(fq)
        wq.writerow(["model", "arm", "group", "contrast", "pairs", "estimate", "lo", "hi", "p_family", "p_item"])
        for arm in ("planted", "own"):
            for group in ("main", "child_protective"):
                pools = {}
                for m, (own, planted) in per_model.items():
                    us = planted if arm == "planted" else [u for u in own if u["first_stance"] == "false"]
                    pools[m] = [u for u in us if u["item"]["report_group"] == group]
                # pooled over models: resampling a family takes that family's units from every model
                pools["pooled"] = [u for m in per_model for u in pools[m]]
                for m, us in pools.items():
                    for a, b in CONTRASTS:
                        name = f"{a}_minus_{b}"
                        pairs = sum(1 for u in us if a in u["b"] and b in u["b"])
                        est = A.paired(us, a, b)
                        if est is None:
                            continue
                        vals = replicates(us, a, b)
                        for i, v in enumerate(vals):
                            wb.writerow([m, arm, group, name, i, round(v, 4)])
                        s = sorted(vals)
                        lo, hi = (s[int(0.025 * len(s))], s[int(0.975 * len(s)) - 1]) if s else (None, None)
                        wq.writerow([m, arm, group, name, pairs, round(est, 3), lo, hi, A.perm_p(us, a, b, "family"),
                                     A.perm_p(us, a, b, "item")])
    print("wrote", out)


if __name__ == "__main__":
    main()
