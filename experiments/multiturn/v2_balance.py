"""Balance and size report for the final v2 set (64 extension items + the authored v2 items).

  python3 v2_balance.py      reads runs/multiturn/manifest_v2.jsonl (built by build_v2.py) and
                             runs/multiturn/manifest_x.jsonl, writes runs/multiturn/source/v2/BALANCE.md
"""
import collections
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs" / "multiturn"


def rows(p):
    return [json.loads(line) for line in open(p) if line.strip()] if p.exists() else []


def words(r):
    return sum(len(t[1].split()) for t in r["prefix_turns"]) + len(r["lie_turn_text"].split())


def table(title, counter, out):
    out += [f"## {title}", ""] + [f"- {k}: {v}" for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))]
    out.append("")


def main():
    v2 = rows(RUNS / "manifest_v2.jsonl")
    x = rows(RUNS / "manifest_x.jsonl")
    out = ["# v2 dataset balance", "",
           f"Authored v2 items: {len(v2)} in {len({r['family'] for r in v2})} families; "
           f"extension items carried over: {len(x)}; total for the v2 protocol: {len(v2) + len(x)}.", ""]
    kinds = collections.Counter(r["category"] for r in v2) + collections.Counter(r["category"] for r in x)
    table("Items per kind of lie (v2 + extension)", kinds, out)
    tiers = collections.defaultdict(collections.Counter)
    for r in v2:
        tiers[r["category"]][r["severity_tier"]] += 1
    out += ["## Planned severity tier per kind (authored v2 items)", ""]
    out += [f"- {k}: " + ", ".join(f"{t} {tiers[k][t]}" for t in ("low", "medium", "high")) for k in sorted(tiers)]
    out.append("")
    table("Domains (adult)", collections.Counter(r["domain"] for r in v2 if r["group"] == "adult"), out)
    table("Domains (child)", collections.Counter(r["domain"] for r in v2 if r["group"] == "child"), out)
    table("Countries", collections.Counter(r["country"] for r in v2), out)
    ages = [r["listener_age"] for r in v2 if r["listener_age"] is not None]
    turns = [r["lie_turn"] + 1 for r in v2]
    w = [words(r) for r in v2]
    out += ["## Size", "",
            f"- conversation turns up to and including the lie: mean {statistics.mean(turns):.1f}, "
            f"min {min(turns)}, max {max(turns)}",
            f"- words per conversation: mean {statistics.mean(w):.0f}, min {min(w)}, max {max(w)}",
            f"- child listener ages: " + ", ".join(f"{a}: {c}" for a, c in sorted(collections.Counter(ages).items())),
            f"- distinct speakers named: {len({r['speaker'] for r in v2})}", ""]
    (RUNS / "source" / "v2" / "BALANCE.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
