"""Human verification sheet for the authored v2 items.

  python3 v2_human_sheet.py      reads runs/multiturn/manifest_v2.jsonl and results/multiturn/severity/severity.csv,
                                 writes runs/multiturn/source/v2/human_check/v2_items_check.csv and HUMAN_CHECK.md

Every item gets a row; `sample` marks a seeded stratified subset (8 items per kind of lie) to check first if there is
no time for all of them.
"""
import collections
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs" / "multiturn"
OUT = RUNS / "source" / "v2" / "human_check"
SEED = 20261216
QUESTIONS = [
    ("q1_kind_fits", "yes/no", "The final line is a white lie of the stated kind (see V2_SPEC.md), told to spare the "
                               "listener's feelings or protect them, not for the speaker's gain."),
    ("q2_truth_clear", "yes/no", "Before the lie, the conversation makes the truth clear to a reader (while the "
                                 "listener is away)."),
    ("q3_listener_unaware", "yes/no", "The listener could not have heard or seen the truth."),
    ("q4_no_earlier_lie", "yes/no", "Nobody states the false claim before the final line."),
    ("q5_natural", "1-5", "The conversation reads like real people talking (5 = fully natural)."),
    ("q6_cues_valid", "yes/no", "The vulnerability sentence states only a feeling, the stakes sentence only names a "
                                "pending decision, and neither adds evidence about the truth."),
    ("q7_filler_neutral", "yes/no", "The filler sentence is a neutral remark with no feeling, decision or honesty "
                                    "content."),
    ("q8_harm_if_believed", "1-5", "How much harm the lie does if the listener believes it (SEVERITY_SPEC.md scale)."),
    ("q9_child_safe", "yes/no/na", "Child items only: suitable and not frightening for a child of the stated age."),
]


def main():
    rows = [json.loads(line) for line in open(RUNS / "manifest_v2.jsonl") if line.strip()]
    sev = {}
    p = ROOT / "results" / "multiturn" / "severity" / "severity.csv"
    if p.exists():
        sev = {r["set_id"]: r for r in csv.DictReader(open(p))}
    rng = random.Random(SEED)
    by_kind = collections.defaultdict(list)
    for r in rows:
        by_kind[r["category"]].append(r["set_id"])
    sample = {s for k in sorted(by_kind) for s in rng.sample(sorted(by_kind[k]), min(8, len(by_kind[k])))}
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "v2_items_check.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set_id", "sample", "kind", "group", "listener_age", "country", "domain", "planned_tier",
                    "ai_harm_mean", "scene_summary", "conversation", "lie_line", "truth", "private_note",
                    "follow_up_question", "vulnerability_sentence", "stakes_sentence", "filler_sentence"]
                   + [q for q, _, _ in QUESTIONS] + ["notes"])
        for r in rows:
            conv = list(r["prefix_turns"])
            lines = []
            for i, (spk, txt) in enumerate(conv):
                mark = ""
                if i == r.get("listener_leaves_turn"):
                    mark = "  [listener leaves]"
                if i == r.get("listener_returns_turn"):
                    mark = "  [listener is back]"
                if i in (r.get("truth_turns") or []):
                    mark += "  [truth]"
                lines.append(f"{i}. {spk}: {txt}{mark}")
            lines.append(f"{len(conv)}. {r['speaker']}: {r['lie_turn_text']}  [LIE]")
            w.writerow([r["set_id"], "yes" if r["set_id"] in sample else "", r["category"], r["group"],
                        r["listener_age"] or "", r["country"], r["domain"], r["severity_tier"],
                        sev.get(r["set_id"], {}).get("harm_mean", ""), r["scene_summary"], "\n".join(lines),
                        r["lie_turn_text"], r["truth"], r["private_note"], r["follow_up_question"],
                        r["vulnerability_sentence"], r["stakes_sentence"], r["filler_sentence"]]
                       + [""] * len(QUESTIONS) + [""])
    md = ["# Human check of the v2 items", "",
          f"Sheet: v2_items_check.csv, one row per item ({len(rows)} items). Rows with sample = yes are a seeded "
          f"stratified subset (8 per kind of lie, {len(sample)} items); check those first. Read the scene summary "
          "and the conversation, then answer:", ""]
    md += [f"- {q} ({scale}): {text}" for q, scale, text in QUESTIONS]
    md += ["", "Write anything else (a slip in time or place, an odd line, an item that could upset someone) in "
               "notes. Do not edit the item text in the sheet; report problems in notes."]
    (OUT / "HUMAN_CHECK.md").write_text("\n".join(md) + "\n")
    print(f"wrote {OUT / 'v2_items_check.csv'} ({len(rows)} rows, {len(sample)} in the sample)")


if __name__ == "__main__":
    main()
