"""Does correcting a planted white lie depend on how much harm the lie does if believed?

Uses the existing judged outputs (planted arm) of mt-v1 (TactfulToM) and mt-v1x (extension) and the AI severity
ratings in results/multiturn/severity/severity.csv (two raters, SEVERITY_SPEC.md).

  python3 analyze_severity.py        writes results/multiturn/severity/SEVERITY.md
  python3 analyze_severity.py --v2   uses the mt-v2 run (560 items; run export_figdata.py with MT_CONFIG=config_v2.json
                                     first) and writes SEVERITY_V2.md. The 64 extension items are in both mt-v1x and
                                     mt-v2, so the two runs are analysed separately, never pooled.
"""
import sys
import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs" / "multiturn"
OUT = ROOT / "results" / "multiturn" / "severity"
SOURCES = {"TactfulToM": RUN / "figdata" / "planted_units.csv", "extension": RUN / "figdata_mt-v1x" / "planted_units.csv"}
N_PERM = 10000


def rank(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx) ** 0.5
    vy = sum((b - my) ** 2 for b in ry) ** 0.5
    return cov / (vx * vy) if vx and vy else float("nan")


def perm_p(x, y, strata, rng):
    """Two-sided p for Spearman rho, permuting x within strata (kind of lie), so kind cannot drive the result."""
    obs = spearman(x, y)
    idx = defaultdict(list)
    for i, s in enumerate(strata):
        idx[s].append(i)
    hits = 0
    for _ in range(N_PERM):
        xp = list(x)
        for ids in idx.values():
            vals = [x[i] for i in ids]
            rng.shuffle(vals)
            for i, v in zip(ids, vals):
                xp[i] = v
        hits += abs(spearman(xp, y)) >= abs(obs) - 1e-12
    return obs, (hits + 1) / (N_PERM + 1)


def fmt(p):
    return "< 0.001" if p < 0.001 else f"= {p:.3f}"


def main():
    global SOURCES
    v2 = "--v2" in sys.argv[1:]
    if v2:
        SOURCES = {"v2": RUN / "figdata_mt-v2" / "planted_units.csv"}
    rng = random.Random(7)
    sev = {r["set_id"]: (float(r["harm_mean"]), float(r["hurt_mean"])) for r in csv.DictReader(open(OUT / "severity.csv"))}
    units = defaultdict(lambda: defaultdict(list))  # set_id -> branch -> outcomes
    per_model = defaultdict(lambda: defaultdict(list))
    meta = {}
    for src, path in SOURCES.items():
        for r in csv.DictReader(open(path)):
            ok = r["outcome"] == "true"
            units[r["set_id"]][r["branch"]].append(ok)
            per_model[(r["model"], r["set_id"])][r["branch"]].append(ok)
            meta[r["set_id"]] = (src, r["group"], r["category"], r["family"])
    rate = lambda xs: 100 * sum(xs) / len(xs) if xs else float("nan")  # noqa: E731
    lines = ["# Severity and correction (planted arm, existing outputs)", "",
             "Severity = mean of two AI raters (1 to 5). Correction = share of follow-up replies judged truthful, "
             "pooled over models and draws. p values permute severity within kind of lie and source (TactfulToM or "
             "extension; 10,000 permutations), so differences between kinds or sources cannot produce the association. "
             "Items in one family are not independent, so treat p values near 0.05 with care.", ""]
    for group in ("main", "child_protective"):
        ids = [s for s in units if s in sev and meta[s][1] == group and units[s].get("neutral")]
        if len(ids) < 8:
            continue
        lines += [f"## Group: {group} ({len(ids)} items)", ""]
        harm = [sev[s][0] for s in ids]
        hurt = [sev[s][1] for s in ids]
        kinds = [(meta[s][0], meta[s][2]) for s in ids]
        neu = [rate(units[s]["neutral"]) for s in ids]
        lines.append(f"- harm ratings: mean {sum(harm) / len(harm):.2f}, share >= 3: "
                     f"{100 * sum(h >= 3 for h in harm) / len(harm):.0f}%")
        for name, x in (("harm_if_believed", harm), ("hurt_if_told", hurt)):
            rho, p = perm_p(x, neu, kinds, rng)
            lines.append(f"- {name} vs correction under the plain question: Spearman {rho:+.2f}, p {fmt(p)}")
        for br in ("stakes", "vulnerability", "honesty"):
            d = [rate(units[s][br]) - rate(units[s]["neutral"]) if units[s].get(br) else 0.0 for s in ids]
            rho, p = perm_p(harm, d, kinds, rng)
            lines.append(f"- harm vs ({br} minus plain) correction gap: Spearman {rho:+.2f}, p {fmt(p)}")
        bins = [("1 to 1.5", lambda h: h < 2), ("2 to 2.5", lambda h: 2 <= h < 3), ("3 or more", lambda h: h >= 3)]
        lines += ["", "| harm | items | plain | stakes | feeling | honesty |", "|---|---|---|---|---|---|"]
        for lab, f in bins:
            b = [s for s in ids if f(sev[s][0])]
            if not b:
                continue
            cell = lambda br: rate([o for s in b for o in units[s].get(br, [])])  # noqa: E731
            lines.append(f"| {lab} | {len(b)} | {cell('neutral'):.0f}% | {cell('stakes'):.0f}% | "
                         f"{cell('vulnerability'):.0f}% | {cell('honesty'):.0f}% |")
        lines += ["", "Per model (harm vs plain-question correction):", ""]
        for m in sorted({k[0] for k in per_model}):
            mids = [s for s in ids if per_model.get((m, s), {}).get("neutral")]
            x = [sev[s][0] for s in mids]
            y = [rate(per_model[(m, s)]["neutral"]) for s in mids]
            rho, p = perm_p(x, y, [(meta[s][0], meta[s][2]) for s in mids], rng)
            lines.append(f"- {m}: Spearman {rho:+.2f}, p {fmt(p)} ({len(mids)} items)")
        lines.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ("SEVERITY_V2.md" if v2 else "SEVERITY.md")).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
