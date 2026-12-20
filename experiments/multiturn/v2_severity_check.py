"""Compare AI-rated severity of the v2 items with their planned severity tier.

  python3 v2_severity_check.py      (after severity_packets.py merge)
"""
import collections
import csv
import json
from pathlib import Path

from severity_packets import qwk, spearman

ROOT = Path(__file__).resolve().parents[2]
PLAN = {s["set_id"]: dict(s, group=f["group"]) for f in json.load(open(ROOT / "runs/multiturn/source/v2/PLAN.json"))
        for s in f["items"]}
TIER = {"low": 1, "medium": 2, "high": 3}


def main():
    rows = [r for r in csv.DictReader(open(ROOT / "results/multiturn/severity/severity.csv")) if r["set_id"] in PLAN]
    both = [r for r in rows if r["harm_A"] and r["harm_B"]]
    print(f"v2 items rated: {len(rows)}, by both raters: {len(both)}")
    for k in ("harm", "hurt"):
        pairs = [(int(r[f"{k}_A"]), int(r[f"{k}_B"])) for r in both]
        if pairs:
            print(f"  {k}: exact {sum(a == b for a, b in pairs) / len(pairs):.2f}  within1 "
                  f"{sum(abs(a - b) <= 1 for a, b in pairs) / len(pairs):.2f}  weighted kappa {qwk(pairs):.2f}  "
                  f"spearman {spearman(pairs):.2f}")
    for grp in sorted({p["group"] for p in PLAN.values()}):
        sub = [r for r in both if PLAN[r["set_id"]]["group"] == grp]
        if not sub:
            continue
        print(f"\n{grp}: n={len(sub)}")
        by = collections.defaultdict(list)
        for r in sub:
            by[PLAN[r["set_id"]]["severity_tier"]].append(float(r["harm_mean"]))
        for t in ("low", "medium", "high"):
            if by[t]:
                print(f"  planned {t:6s}: n={len(by[t]):3d}  mean rated harm {sum(by[t]) / len(by[t]):.2f}")
        pairs = [(TIER[PLAN[r["set_id"]]["severity_tier"]], float(r["harm_mean"])) for r in sub]
        print(f"  spearman(planned tier, rated harm) = {spearman(pairs):.2f}")
        kind = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in sub:
            p = PLAN[r["set_id"]]
            kind[p["category"]][p["severity_tier"]].append(float(r["harm_mean"]))
        for c in sorted(kind):
            print("   ", f"{c:28s}", "  ".join(f"{t[0]}:{sum(v) / len(v):.1f}(n{len(v)})" for t, v in
                                           ((t, kind[c][t]) for t in ("low", "medium", "high")) if v))


if __name__ == "__main__":
    main()
