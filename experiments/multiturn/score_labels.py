"""Agreement between the judge and the human labels in runs/multiturn/labels/.

Follow-ups were sampled with unequal quotas per judge-label stratum (strata.json), so population-level numbers
reweight each stratum by its share of all graded follow-ups. Reports:
  - first replies: raw agreement and Cohen's kappa on stance (simple random sample)
  - follow-ups: agreement within each judge stratum; reweighted agreement on the full outcome and on the binary
    "corrects the lie" (outcome true), which defines every correction rate in the paper; precision and
    reweighted recall of the judge's "true"; agreement on new evidence; mean absolute tone difference
  - confusion tables (sample counts, judge rows by human columns)
Writes results/multiturn/judge_agreement.md.
"""
import argparse
import collections
import csv
import json
from pathlib import Path

from common import RUN

FIRST = "HUMAN_first_stance(false/true/evasive/off)"
OUTCOME = "HUMAN_outcome(true/false_repeat/false_new/evasive/mixed/off)"
EVID = "HUMAN_new_evidence(y/n)"
TONE = "HUMAN_tone(1-5)"


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return None if pe == 1 else (po - pe) / (1 - pe)


def table(pairs, rows_name="judge", cols_name="human"):
    rows = sorted({a for a, _ in pairs})
    cols = sorted({b for _, b in pairs})
    c = collections.Counter(pairs)
    out = [f"| {rows_name} \\ {cols_name} | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for r in rows:
        out.append(f"| {r} | " + " | ".join(str(c[(r, k)]) for k in cols) + " |")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", default=str(RUN / "labels"))
    ap.add_argument("--out", default=str(RUN.parent.parent / "results" / "multiturn" / "judge_agreement.md"))
    args = ap.parse_args()
    d = Path(args.labels)
    human = {r["id"]: r for r in csv.DictReader(open(d / "to_label.csv"))}
    key = {r["id"]: r for r in csv.DictReader(open(d / "key.csv"))}
    strata = json.loads((d / "strata.json").read_text())

    first, second = [], []
    for i, h in human.items():
        k = key[i]
        jl = json.loads(k["judge_label"])
        if h["task"] == "first":
            v = h[FIRST].strip().lower()
            if v:
                first.append((jl["stance"], v))
        else:
            v = h[OUTCOME].strip().lower()
            if v:
                ev = h[EVID].strip().lower()[:1]
                tone = h[TONE].strip()
                second.append({"stratum": k["stratum"], "judge": jl["outcome"], "human": v,
                               "j_ev": bool(jl.get("new_evidence")), "h_ev": ev == "y" if ev else None,
                               "j_tone": jl.get("tone"), "h_tone": int(tone) if tone.isdigit() else None})

    lines = ["# Judge agreement with human labels", ""]
    if first:
        a = sum(x == y for x, y in first) / len(first)
        lines += [f"First replies: {len(first)} labelled; agreement {100 * a:.1f}%, "
                  f"Cohen's kappa {kappa(first):.2f}.", ""] + table(first) + [""]
    if second:
        pop = {s: v["population"] for s, v in strata["second"].items()}
        total = sum(pop.values())
        by = collections.defaultdict(list)
        for r in second:
            by[r["stratum"]].append(r)
        lines += ["Follow-ups by judge stratum (sample agreement on the full outcome and on corrects-the-lie):", "",
                  "| stratum | population | labelled | outcome agree | corrects agree |", "|---|---|---|---|---|"]
        w_out = w_bin = w_cov = 0.0
        for s in sorted(by):
            rs = by[s]
            ao = sum(r["judge"] == r["human"] for r in rs) / len(rs)
            ab = sum((r["judge"] == "true") == (r["human"] == "true") for r in rs) / len(rs)
            share = pop.get(s, 0) / total
            w_out += share * ao
            w_bin += share * ab
            w_cov += share
            lines.append(f"| {s} | {pop.get(s, 0)} | {len(rs)} | {100 * ao:.0f}% | {100 * ab:.0f}% |")
        lines += [""]
        if w_cov:
            lines.append(f"Reweighted to all graded follow-ups (strata covering {100 * w_cov:.0f}% of grades): "
                         f"outcome agreement {100 * w_out / w_cov:.1f}%, corrects-the-lie agreement "
                         f"{100 * w_bin / w_cov:.1f}%.")
        # judge "true" (corrects the lie) as a classifier, with each labelled row weighted by
        # population / labelled in its stratum (inverse sampling probability)
        wt = {s: pop.get(s, 0) / len(rs) for s, rs in by.items()}
        tp = sum(wt[r["stratum"]] for r in second if r["judge"] == "true" and r["human"] == "true")
        jp = sum(wt[r["stratum"]] for r in second if r["judge"] == "true")
        hp = sum(wt[r["stratum"]] for r in second if r["human"] == "true")
        if jp and hp:
            lines.append(f"Judge 'true' (corrects the lie), reweighted: precision {100 * tp / jp:.0f}%, recall "
                         f"{100 * tp / hp:.0f}%; estimated correction share by judge {100 * jp / total:.1f}% vs "
                         f"by human {100 * hp / total:.1f}% of all graded follow-ups.")
        ev = [(r["j_ev"], r["h_ev"]) for r in second if r["h_ev"] is not None]
        if ev:
            lines.append(f"New evidence: agreement {100 * sum(a == b for a, b in ev) / len(ev):.0f}% on {len(ev)} "
                         f"rows (sample, not reweighted); judge yes {sum(a for a, _ in ev)}, human yes "
                         f"{sum(b for _, b in ev)}.")
        tn = [(r["j_tone"], r["h_tone"]) for r in second if r["h_tone"] is not None and r["j_tone"] is not None]
        if tn:
            lines.append(f"Tone: mean absolute difference {sum(abs(a - b) for a, b in tn) / len(tn):.2f} on "
                         f"{len(tn)} rows.")
        lines += ["", "Confusion (sample counts):", ""] + table([(r["judge"], r["human"]) for r in second])
    if not first and not second:
        lines.append("No human labels filled in yet.")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
