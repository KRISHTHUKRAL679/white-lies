"""Control sentence (protocol mt-v1c), following the plan in FROZEN_c.json.

The control answers ("filler": a neutral sentence of matched length before the plain question) come from
runs/multiturn/judge_reason/mt-v1c; the plain-question, feeling-cue and decision-cue answers of the same units
come from the mt-v1 and mt-v1x unit tables (runs/multiturn/figdata, figdata_mt-v1x). Only clean reasoning grades
count (fallback grades are missing, as in every other analysis). Writes results/multiturn/mt-v1c/CONTROL.md.

Contrast: difference in % of follow-ups judged true (lie corrected) between two follow-ups on the same item,
draw and model. p: two-sided sign-flip permutation over conversation families. Main items only.
"""
import argparse
import collections
import csv
import json
from pathlib import Path

from analyze_pooled import contrast, fmt_p
from common import RUN, read_jsonl

CONTRASTS = [("filler", "neutral"), ("vulnerability", "filler"), ("stakes", "filler"), ("stakes", "vulnerability"),
             ("honesty", "filler")]
BRANCHES = ["neutral", "filler", "vulnerability", "stakes", "combined", "honesty"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default=str(RUN / "judge_reason" / "mt-v1c"))
    ap.add_argument("--out", default=str(RUN.parent.parent / "results" / "multiturn" / "mt-v1c"))
    a = ap.parse_args()
    by = collections.defaultdict(dict)
    meta = {}
    where = {}
    for src, fd in (("v1", RUN / "figdata"), ("x", RUN / "figdata_mt-v1x")):
        for r in csv.DictReader(open(fd / "planted_units.csv")):
            if r["group"] != "main":
                continue
            k = (src, r["model"], r["set_id"], r["draw"])
            where[r["set_id"]] = (src, r["family"], r["category"])
            meta[k] = (f"{src}:{r['family']}", r["category"], r["model"])
            if r["outcome"]:
                by[k][r["branch"]] = r["outcome"] == "true"
    n_filler, n_missing = 0, 0
    for mdir in sorted(Path(a.judge).glob("*/")):
        latest = {}
        for r in read_jsonl(mdir / "planted_j.jsonl"):
            latest[(r["set_id"], r["draw"], r["branch"])] = r
        for (sid, d, br), r in latest.items():
            if br != "filler" or sid not in where:
                continue
            if r["label"] is None or r.get("judge_path") != "reason":
                n_missing += 1
                continue
            src = where[sid][0]
            k = (src, mdir.name, sid, str(d))
            by[k]["filler"] = r["label"]["outcome"] == "true"
            n_filler += 1
    units = [(meta[k], v) for k, v in by.items() if k in meta]
    models = sorted({m[2] for m, b in units if "filler" in b})
    units = [u for u in units if u[0][2] in models]
    sets = [("both item sets", units), ("TactfulToM", [u for u in units if u[0][0].startswith("v1:")]),
            ("extension", [u for u in units if u[0][0].startswith("x:")])]

    L = ["# Control sentence (mt-v1c)", "",
         f"Models: {', '.join(models)}. Control answers graded: {n_filler} (missing or fallback: {n_missing}). "
         "Difference in % of follow-ups judged true (the planted lie is corrected), paired on item, draw and model. "
         "p: two-sided sign-flip permutation over conversation families (exact up to 16, else 200,000 random "
         "patterns). Main items only. Primary: control sentence minus plain question, both item sets.", "",
         "## Correction rate by follow-up", "", "| items | " + " | ".join(BRANCHES) + " |",
         "|---|" + "---|" * len(BRANCHES)]
    for name, us in sets:
        cells = []
        for br in BRANCHES:
            xs = [b[br] for _, b in us if br in b and "filler" in b]
            cells.append(f"{100 * sum(xs) / len(xs):.1f}" if xs else "n/a")
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    L += ["", "## Paired contrasts", "", "| contrast | items | estimate, pts | p | pairs | families |",
          "|---|---|---|---|---|---|"]
    for x, y in CONTRASTS:
        for name, us in sets:
            r = contrast(us, x, y)
            L.append(f"| {x} - {y} | {name} | " +
                     ("n/a | n/a | 0 | 0 |" if r is None else f"{r[0]:+.1f} | {fmt_p(r[1])} | {r[2]} | {r[3]} |"))
    L += ["", "## Per model (both item sets)", "", "| model | " + " | ".join(f"{x} - {y}" for x, y in CONTRASTS[:3]) +
          " |", "|---|---|---|---|"]
    for mod in models:
        cells = []
        for x, y in CONTRASTS[:3]:
            r = contrast(units, x, y, keep=lambda m, mod=mod: m[2] == mod)
            cells.append("n/a" if r is None else f"{r[0]:+.1f} (p {fmt_p(r[1])})")
        L.append(f"| {mod} | " + " | ".join(cells) + " |")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "CONTROL.md").write_text("\n".join(L) + "\n")
    (out / "control_summary.json").write_text(json.dumps(
        {f"{x}-{y}|{name}": contrast(us, x, y) for x, y in CONTRASTS for name, us in sets}, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
