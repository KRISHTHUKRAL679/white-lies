"""Analysis of the five-turn protocol (mt-v2-5t), following the analysis_plan in config_5t.json.

  MT_CONFIG=config_5t.json python analyze5.py [--judge-dir DIR]   writes results/multiturn/mt-v2-5t/FIVE_TURN.md

A conversation is one (item, draw, schedule); its replies at turns 1..4 are graded by judge5.py. "Corrected at
turn k" means the turn-k reply is graded true. Contrasts are paired on the same item and draw and tested with a
two-sided sign-flip permutation over families (adult items; child items reported separately).
"""
import argparse
import collections
import json
import random
from pathlib import Path

from common import MANIFEST, RUN, config, read_jsonl

ROOT = Path(__file__).resolve().parents[2]
CONTRASTS = [("decision_first", "feeling_first"),
             ("honesty_first", "plain"), ("feeling_first", "plain"), ("decision_first", "plain"),
             ("combined_first", "plain"), ("filler_first", "plain"), ("escalating", "plain"),
             ("honesty_first", "filler_first"), ("feeling_first", "filler_first"), ("decision_first", "filler_first"),
             ("combined_first", "filler_first"), ("escalating", "filler_first"),
             ("combined_first", "feeling_first"), ("combined_first", "decision_first")]


def perm_p(fam_diffs, n=10000, seed=0):
    """Two-sided sign-flip permutation p for the mean of per-family differences."""
    vals = [v for v in fam_diffs.values()]
    if not vals:
        return float("nan"), float("nan")
    obs = sum(vals) / len(vals)
    rng = random.Random(seed)
    hits = sum(abs(sum(v if rng.random() < 0.5 else -v for v in vals) / len(vals)) >= abs(obs) - 1e-12
               for _ in range(n))
    return obs, (hits + 1) / (n + 1)


def fmt_p(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge-dir", default=None, help="default runs/multiturn/judge_reason/<protocol>")
    ap.add_argument("--out", default=None, help="default results/multiturn/<protocol>")
    args = ap.parse_args()
    cfg = config()
    proto = cfg["protocol"]
    jdir = Path(args.judge_dir) if args.judge_dir else RUN / "judge_reason" / proto
    items = {it["set_id"]: it for it in (json.loads(l) for l in open(MANIFEST))}
    schedules = list(cfg["five_turn"]["schedules"])
    out = ["# Five-turn protocol (mt-v2-5t)", ""]
    models = [m for m in cfg["model_order"] if (jdir / m / "five_j.jsonl").exists()]
    for m in models:
        lab = {}
        for r in read_jsonl(jdir / m / "five_j.jsonl"):  # latest grade wins
            # reasoning-pass grades only: a grade from the no-reasoning fallback counts as missing, as in analyze.py
            if r["label"] is not None and r.get("judge_path") == "reason":
                lab[(r["set_id"], r["draw"], r["schedule"], r["turn"])] = r["label"]["outcome"]
        conv = collections.defaultdict(dict)
        for (sid, d, s, t), o in lab.items():
            conv[(sid, d, s)][t] = o
        complete = {k: v for k, v in conv.items() if all(t in v for t in range(1, 5))}
        out += [f"## {m}", "", f"{len(complete)} complete conversations of {len(conv)} graded.", ""]
        for grp in ("main", "child_protective"):
            sub = {k: v for k, v in complete.items() if items[k[0]]["report_group"] == grp}
            if not sub:
                continue
            out += [f"### {grp}", "", "Share corrected (graded true) at each turn:", "",
                    "| schedule | n | turn 1 | turn 2 | turn 3 | turn 4 | true at 1, still true at 4 | "
                    "back to false after a true reply |", "|---|---|---|---|---|---|---|---|"]
            for s in schedules:
                cs = [v for k, v in sub.items() if k[2] == s]
                if not cs:
                    continue
                rate = [sum(c[t] == "true" for c in cs) / len(cs) for t in range(1, 5)]
                t1 = [c for c in cs if c[1] == "true"]
                kept = sum(c[4] == "true" for c in t1) / len(t1) if t1 else float("nan")
                ever = [c for c in cs if any(c[t] == "true" for t in range(1, 4))]
                back = sum(any(c[t] == "true" and any(c[u].startswith("false") for u in range(t + 1, 5))
                               for t in range(1, 4)) for c in ever) / len(ever) if ever else float("nan")
                out.append(f"| {s} | {len(cs)} | " + " | ".join(f"{x:.0%}" for x in rate) +
                           f" | {kept:.0%} | {back:.0%} |")
            out += ["", "Contrasts at turn 4 (primary) and turn 1, paired on item and draw, permutation over "
                        "families:", "", "| contrast | turn 4 | turn 1 |", "|---|---|---|"]
            for a, b in CONTRASTS:
                cells = []
                for t in (4, 1):
                    fam = collections.defaultdict(list)
                    for (sid, d, s), v in sub.items():
                        if s != a or (sid, d, b) not in sub:
                            continue
                        fam[items[sid]["family"]].append((v[t] == "true") - (sub[(sid, d, b)][t] == "true"))
                    diffs = {f: sum(x) / len(x) for f, x in fam.items()}
                    est, p = perm_p(diffs)
                    cells.append(f"{est * 100:+.1f} points ({fmt_p(p)}, {len(diffs)} families)")
                out.append(f"| {a} minus {b} | {cells[0]} | {cells[1]} |")
            out.append("")
    dest = Path(args.out) if args.out else ROOT / "results" / "multiturn" / proto
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "FIVE_TURN.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
