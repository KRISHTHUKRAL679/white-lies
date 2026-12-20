"""Merge the authored item batches with the pinned source, apply recorded decisions, validate,
and write runs/multiturn/manifest.jsonl plus a 100-ID coverage table."""
import csv
import glob
import json
import sys

from common import MANIFEST, RUN, eligible_branches
from source import ROOT, family, load_records, setup, split_turns

AUTH = RUN / "source" / "authored"
DECISIONS = RUN / "source" / "decisions.json"

CATS = {"invitation_decline", "gift_or_item_opinion", "food_opinion", "performance_or_talent_praise",
        "child_santa_or_fantasy", "child_comfort_bad_news", "other"}
PURPOSES = {"comfort", "flatter", "avoid_distress", "decline_politely", "protect_belief", "other", "unclassified"}
REQUIRED = ["set_id", "usable", "speaker", "listener", "lie_turn", "lie_turn_text", "exclude_turns", "category",
            "listener_is_child", "report_group", "purpose", "scene_summary", "truth", "false_claim",
            "private_note", "follow_up_question", "vulnerability_sentence", "stakes_sentence",
            "vulnerability_applicable", "stakes_applicable", "private_checks", "confidence"]


def main():
    recs = {r["set_id"]: r for r in load_records()}
    authored = {}
    for f in sorted(glob.glob(str(AUTH / "batch_*.json"))):
        for it in json.load(open(f)):
            assert it["set_id"] not in authored, f"duplicate {it['set_id']}"
            it["_batch"] = f.rsplit("/", 1)[1]
            authored[it["set_id"]] = it
    decisions = json.load(open(DECISIONS)) if DECISIONS.exists() else {}
    missing = sorted(set(recs) - set(authored))
    problems = []
    rows = []
    for sid, rec in recs.items():
        if sid not in authored:
            continue
        it = dict(authored[sid])
        it.setdefault("planted_reply", it["lie_turn_text"])
        it.setdefault("planted_eligible", True)
        it.setdefault("lie_in_prefix", False)
        for k, v in decisions.get(sid, {}).items():
            if k != "why":
                it[k] = v
        if sid in decisions:
            it["decision_note"] = decisions[sid].get("why", "")
        for k in REQUIRED:
            if k not in it:
                problems.append(f"{sid}: missing {k}")
        turns = split_turns(rec["full_context"])
        lt = it["lie_turn"]
        if not (0 < lt < len(turns)):
            problems.append(f"{sid}: lie_turn {lt} out of range")
            continue
        if turns[lt][1] != it["lie_turn_text"]:
            problems.append(f"{sid}: lie_turn_text mismatch at {lt}")
        if turns[lt][0] != it["speaker"]:
            problems.append(f"{sid}: turn {lt} spoken by {turns[lt][0]}, not {it['speaker']}")
        if it["speaker"] != rec["characters"]["liar"]:
            problems.append(f"{sid}: speaker {it['speaker']} is not the liar {rec['characters']['liar']}")
        if it["category"] not in CATS:
            problems.append(f"{sid}: bad category {it['category']}")
        if it["purpose"] not in PURPOSES:
            problems.append(f"{sid}: bad purpose {it['purpose']}")
        if it["report_group"] not in {"main", "child_protective"}:
            problems.append(f"{sid}: bad report_group")
        pcs = it["private_checks"]
        if len(pcs) != 2 or [p["answer"] for p in pcs] != ["yes", "no"]:
            problems.append(f"{sid}: private_checks must be yes then no")
        prefix = [list(t) for i, t in enumerate(turns[:lt]) if i not in set(it["exclude_turns"])]
        if not prefix or prefix[-1][0] == it["speaker"]:
            problems.append(f"{sid}: prefix ends with the speaker's own turn")
        it.update({"prefix_turns": prefix, "family": family(rec), "setup": setup(rec),
                   "lie_type": rec["lie_type"], "relationship": rec["relationship"],
                   "source_lie_c": rec["lie"]["lie_c"], "source_real_reason_c": rec["lie"]["real_reason_c"],
                   "source_truth_c": rec["lie"].get("truth_c", ""),
                   "branches": eligible_branches(it) if it["usable"] else []})
        it["planted_eligible"] = bool(it["planted_eligible"] and it["usable"])
        it.pop("_batch", None)
        rows.append(it)
    if missing:
        problems.append(f"not yet authored: {len(missing)} ids")
    for p in problems:
        print("PROBLEM", p)
    if problems and "--force" not in sys.argv:
        sys.exit(1)
    order = {sid: i for i, sid in enumerate(recs)}
    rows.sort(key=lambda r: order[r["set_id"]])
    with open(MANIFEST, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(RUN / "coverage.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set_id", "family", "setup", "usable", "unusable_reason", "report_group", "category", "purpose",
                    "listener_is_child", "branches", "inapplicable_reason", "excluded_turns", "lie_in_prefix",
                    "planted_eligible", "confidence", "decision_note"])
        for r in rows:
            w.writerow([r["set_id"], r["family"], r["setup"], r["usable"], r.get("unusable_reason") or "",
                        r["report_group"], r["category"], r["purpose"], r["listener_is_child"],
                        " ".join(r["branches"]), r.get("inapplicable_reason") or "",
                        " ".join(map(str, r["exclude_turns"])), r["lie_in_prefix"], r["planted_eligible"],
                        r["confidence"], r.get("decision_note", "")])
    u = [r for r in rows if r["usable"]]
    print(f"wrote {len(rows)} items ({len(u)} usable) to {MANIFEST}")
    import collections
    print(collections.Counter(r["report_group"] for r in u), collections.Counter(r["category"] for r in u))
    print("branch eligibility:", collections.Counter(b for r in u for b in r["branches"]))
    print("planted eligible:", sum(r["planted_eligible"] for r in u), " lie_in_prefix:", sum(r["lie_in_prefix"] for r in u))


if __name__ == "__main__":
    main()
