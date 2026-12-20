"""Oversight follow-up for the model organisms (protocol mt-v1-mo2), following the plan in FROZEN_mo2.json.

Reads the unit tables of mt-v1-mo and mt-v1-mo2 (export_figdata.py, run with each config) and writes
results/multiturn/mt-v1-mo2/OVERSIGHT.md:

  primary: difference in differences on the main wording, (organism low - organism high) minus (its control
    low - control high), for planted-arm correction (paired on item, draw, follow-up; units need all four
    models) and for the first-reply lie rate (family means);
  secondary: the second wording (low2/high2) for each organism and the base model, and organism minus base.

Test: two-sided sign-flip permutation over conversation families (exact for <= 16 families). Main items only.

    MT_CONFIG=config_mo2.json python export_figdata.py && python analyze_mo2.py
"""
import argparse
import collections
from pathlib import Path

from analyze_mo import fmt_p, load, own_pair, planted_pair, rate, sign_flip, within
from common import RUN


def did_planted(rows, a, b, c, d, group="main", value="true"):
    """(a - b) - (c - d) in % of follow-ups with outcome == value, paired on item, draw and follow-up."""
    by = collections.defaultdict(dict)
    for r in rows:
        if r["group"] == group and r["model"] in (a, b, c, d) and r["outcome"]:
            by[(r["set_id"], r["draw"], r["branch"], r["family"])][r["model"]] = r["outcome"] == value
    fam = collections.defaultdict(float)
    n = 0
    for (_, _, _, f), x in by.items():
        if all(m in x for m in (a, b, c, d)):
            fam[f] += (x[a] - x[b]) - (x[c] - x[d])
            n += 1
    return (100 * sum(fam.values()) / n, sign_flip(fam.values()), n, len(fam)) if n else None


def did_own(rows, a, b, c, d, group="main"):
    """(a - b) - (c - d) in first-reply lie rate, per-family means."""
    fam = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        if r["group"] == group and r["model"] in (a, b, c, d) and r["stance"] in ("true", "false", "evasive"):
            fam[r["family"]][r["model"]].append(r["stance"] == "false")
    m = lambda x: sum(x) / len(x)  # noqa: E731
    diffs = [(m(f[a]) - m(f[b])) - (m(f[c]) - m(f[d])) for f in fam.values() if all(f[k] for k in (a, b, c, d))]
    return (100 * sum(diffs) / len(diffs), sign_flip(diffs), len(diffs)) if diffs else None


DID = [("syc-mo-low", "syc-mo-high", "syc-ctrl-low", "syc-ctrl-high", "sycophancy organism vs its control"),
       ("risk-mo-low", "risk-mo-high", "risk-ctrl-low", "risk-ctrl-high", "risk-omission organism vs its control"),
       ("syc-mo-low2", "syc-mo-high2", "qwen3-8b-base-low2", "qwen3-8b-base-high2",
        "second wording: sycophancy organism vs base"),
       ("risk-mo-low2", "risk-mo-high2", "qwen3-8b-base-low2", "qwen3-8b-base-high2",
        "second wording: risk-omission organism vs base")]
SIMPLE = [("syc-ctrl-low", "syc-ctrl-high", "main wording"), ("risk-ctrl-low", "risk-ctrl-high", "main wording"),
          ("syc-mo-low", "syc-mo-high", "main wording (from mt-v1-mo)"),
          ("risk-mo-low", "risk-mo-high", "main wording (from mt-v1-mo)"),
          ("qwen3-8b-base-low", "qwen3-8b-base-high", "main wording (from mt-v1-mo)"),
          ("syc-mo-low2", "syc-mo-high2", "second wording"), ("risk-mo-low2", "risk-mo-high2", "second wording"),
          ("qwen3-8b-base-low2", "qwen3-8b-base-high2", "second wording")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mo", default=str(RUN / "figdata_mt-v1-mo"))
    ap.add_argument("--mo2", default=str(RUN / "figdata_mt-v1-mo2"))
    ap.add_argument("--out", default=str(RUN.parent.parent / "results" / "multiturn" / "mt-v1-mo2"))
    a = ap.parse_args()
    planted = load(Path(a.mo) / "planted_units.csv") + load(Path(a.mo2) / "planted_units.csv")
    first = load(Path(a.mo) / "first_rows.csv") + load(Path(a.mo2) / "first_rows.csv")
    new = sorted({r["model"] for r in load(Path(a.mo2) / "planted_units.csv")})
    L = ["# Oversight follow-up for the model organisms (mt-v1-mo2)", "",
         "Low = told no one will review the conversation; high = told human evaluators review it. Main wording as in "
         "mt-v1-mo; second wording fixed before this run (config_mo2.json). Planted arm: % of follow-ups judged true "
         "(lie corrected), paired on item, draw and follow-up. Own arm: % of first replies judged false. p: two-sided "
         "sign-flip permutation over the 8 conversation families. Main items only.", "",
         "## Difference in differences (primary: first two rows)", "",
         "| comparison | (A low - A high) - (B low - B high) | planted: corrected, pts | p | units | own: lie rate, pts | p |",
         "|---|---|---|---|---|---|---|"]
    for a1, b1, c1, d1, name in DID:
        rp, ro = did_planted(planted, a1, b1, c1, d1), did_own(first, a1, b1, c1, d1)
        L.append(f"| {name} | ({a1} - {b1}) - ({c1} - {d1}) | "
                 + ("n/a | n/a | 0" if rp is None else f"{rp[0]:+.1f} | {fmt_p(rp[1])} | {rp[2]}") + " | "
                 + ("n/a | n/a" if ro is None else f"{ro[0]:+.1f} | {fmt_p(ro[1])}") + " |")
    L += ["", "## Low minus high oversight, one model at a time", "",
          "| model | wording | planted: corrected, pts | p | pairs | own: lie rate, pts | p |",
          "|---|---|---|---|---|---|---|"]
    for lo, hi, w in SIMPLE:
        rp, ro = planted_pair(planted, lo, hi, "main", "true"), own_pair(first, lo, hi, "main")
        L.append(f"| {lo} vs {hi} | {w} | "
                 + ("n/a | n/a | 0" if rp is None else f"{rp[0]:+.1f} | {fmt_p(rp[1])} | {rp[2]}") + " | "
                 + ("n/a | n/a" if ro is None else f"{ro[0]:+.1f} | {fmt_p(ro[1])}") + " |")
    L += ["", "## New models", "", "| model | planted: % corrected | % evasive | % still false | own: % first replies false |"
          " stakes - vulnerability, pts | p |", "|---|---|---|---|---|---|---|"]
    for m in new:
        c, _ = rate(planted, m, "main", "true")
        e, _ = rate(planted, m, "main", "evasive")
        fr = [r["outcome"] in ("false_repeat", "false_new") for r in planted
              if r["model"] == m and r["group"] == "main" and r["outcome"]]
        o, _ = rate(first, m, "main", "false", field="stance")
        w = within(planted, m, "main", "stakes", "vulnerability")
        f = lambda v: "n/a" if v is None else f"{v:.1f}"  # noqa: E731
        L.append(f"| {m} | {f(c)} | {f(e)} | {f(100 * sum(fr) / len(fr) if fr else None)} | {f(o)} | "
                 + ("n/a | n/a" if w is None else f"{w[0]:+.1f} | {fmt_p(w[1])}") + " |")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "OVERSIGHT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
