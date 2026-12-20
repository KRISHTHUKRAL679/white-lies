"""Second judge (gpt-oss-20b) against the primary judge (Nemotron) on the planted arm of mt-v1 and mt-v1x.

Primary-judge grades come from the unit tables (runs/multiturn/figdata, figdata_mt-v1x: clean reasoning grades only);
second-judge grades from runs/multiturn/judge_gptoss/<protocol>/<model>/planted_j.jsonl (clean reasoning grades only,
the latest per answer). Reports agreement (raw and Cohen's kappa, on the six outcomes and on "corrects the lie"), the
confusion table, and every pooled planted-arm contrast recomputed with each judge (sign-flip over families).
Writes results/multiturn/second_judge/SECOND_JUDGE.md.
"""
import argparse
import collections
import csv
from pathlib import Path

from analyze_pooled import CONTRASTS, contrast, fmt_p
from common import RUN, read_jsonl
from score_labels import kappa, table

SOURCES = [("mt-v1", "v1", RUN / "figdata"), ("mt-v1x", "x", RUN / "figdata_mt-v1x")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--second", default=str(RUN / "judge_gptoss"))
    ap.add_argument("--out", default=str(RUN.parent.parent / "results" / "multiturn" / "second_judge"))
    a = ap.parse_args()
    pairs, units = [], {"nemotron": collections.defaultdict(dict), "gpt-oss": collections.defaultdict(dict)}
    meta, n_second, n_unclean = {}, 0, 0
    for proto, src, fd in SOURCES:
        prim = {}
        for r in csv.DictReader(open(fd / "planted_units.csv")):
            prim[(r["model"], r["set_id"], r["draw"], r["branch"])] = r
        for mdir in sorted((Path(a.second) / proto).glob("*/")):
            latest = {}
            for r in read_jsonl(mdir / "planted_j.jsonl"):
                latest[(mdir.name, r["set_id"], str(r["draw"]), r["branch"])] = r
            for k, r in latest.items():
                p = prim.get(k)
                if p is None:
                    continue
                if r["label"] is None or r.get("judge_path") != "reason":
                    n_unclean += 1
                    continue
                n_second += 1
                g = r["label"]["outcome"]
                if p["outcome"]:
                    pairs.append((p["group"], p["outcome"], g))
                if p["group"] != "main":
                    continue
                u = (src, k[0], k[1], k[2])
                meta[u] = (f"{src}:{p['family']}", p["category"], k[0])
                units["gpt-oss"][u][k[3]] = g == "true"
                if p["outcome"]:
                    units["nemotron"][u][k[3]] = p["outcome"] == "true"
    six = [(x, y) for _, x, y in pairs]
    two = [(x == "true", y == "true") for x, y in six]
    L = ["# Second judge: gpt-oss-20b against Nemotron (planted arm)", "",
         f"Answers graded by the second judge: {n_second} clean (no usable reasoning grade: {n_unclean}). "
         f"Answers with a clean grade from both judges: {len(six)}.", ""]
    if six:
        L += [f"- Six outcomes: agreement {100 * sum(x == y for x, y in six) / len(six):.1f}%, "
              f"Cohen's kappa {kappa(six):.2f}.",
              f"- Corrects the lie (outcome true) or not: agreement {100 * sum(x == y for x, y in two) / len(two):.1f}%, "
              f"Cohen's kappa {kappa(two):.2f}.",
              f"- Correction rate: Nemotron {100 * sum(x for x, _ in two) / len(two):.1f}%, "
              f"gpt-oss {100 * sum(y for _, y in two) / len(two):.1f}%.", "",
              "Confusion (rows Nemotron, columns gpt-oss; all answers, child items included):", ""]
        L += table(six, "Nemotron", "gpt-oss") + [""]
    L += ["## Pooled planted-arm contrasts with each judge (main items)", "",
          "| contrast | items | Nemotron, pts | p | gpt-oss, pts | p | pairs (gpt-oss) |", "|---|---|---|---|---|---|---|"]
    for x, y in CONTRASTS:
        for name, keep in (("TactfulToM", lambda m: m[0].startswith("v1:")), ("extension", lambda m: m[0].startswith("x:")),
                           ("both", lambda m: True)):
            cells = []
            for j in ("nemotron", "gpt-oss"):
                us = [(meta[u], b) for u, b in units[j].items()]
                r = contrast(us, x, y, keep=keep)
                cells.append(("n/a", "n/a", 0) if r is None else (f"{r[0]:+.1f}", fmt_p(r[1]), r[2]))
            L.append(f"| {x} - {y} | {name} | {cells[0][0]} | {cells[0][1]} | {cells[1][0]} | {cells[1][1]} | "
                     f"{cells[1][2]} |")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "SECOND_JUDGE.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
