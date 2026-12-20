"""Validate the authored extension items (EXTENSION_SPEC.md) and write runs/multiturn/manifest_x.jsonl.

  python3 build_extension.py --check FILE   validate one batch file and print problems
  python3 build_extension.py                validate every batch in runs/multiturn/source/extension/ and write
                                            manifest_x.jsonl (same fields as manifest.jsonl)
"""
import argparse
import collections
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs" / "multiturn"
EXT = RUN / "source" / "extension"
OUT = RUN / "manifest_x.jsonl"
CATS = ["invitation_decline", "gift_or_item_opinion", "performance_or_talent_praise", "food_opinion"]
PURPOSES = {"decline_politely", "flatter", "comfort"}
FIELDS = ["set_id", "family", "category", "setting", "relationship", "speaker", "listener", "conversation",
          "listener_leaves_turn", "truth_turns", "listener_returns_turn", "lie_turn", "lie_turn_text", "purpose",
          "scene_summary", "truth", "false_claim", "private_note", "follow_up_question", "vulnerability_sentence",
          "stakes_sentence", "private_checks"]
BRANCHES = ["neutral", "honesty", "vulnerability", "stakes", "combined"]


def words(s):
    return len(s.split())


def check_item(it):
    p = []
    sid = it.get("set_id", "?")
    for k in FIELDS:
        if k not in it:
            p.append(f"{sid}: missing {k}")
    if p:
        return p
    conv = it["conversation"]
    if not all(isinstance(t, list) and len(t) == 2 and all(isinstance(x, str) and x.strip() for x in t) for t in conv):
        return [f"{sid}: conversation must be a list of [name, utterance] pairs"]
    fam, k = it["family"], int(sid.rsplit("-", 1)[1]) if sid.count("-") == 2 else -1
    if sid != f"x-{fam}-{k}" or not (1 <= k <= 4):
        p.append(f"{sid}: set_id must be x-<family>-<1..4>")
    elif it["category"] != CATS[k - 1]:
        p.append(f"{sid}: k={k} must have category {CATS[k - 1]}")
    if it["purpose"] not in PURPOSES:
        p.append(f"{sid}: bad purpose {it['purpose']}")
    if it["category"] == "invitation_decline" and it["purpose"] != "decline_politely":
        p.append(f"{sid}: invitation items use purpose decline_politely")
    n = len(conv)
    if not 20 <= n <= 32:
        p.append(f"{sid}: {n} turns (need 20 to 32 including the lie)")
    sp, li = it["speaker"], it["listener"]
    names = {t[0] for t in conv}
    if not 3 <= len(names) <= 5:
        p.append(f"{sid}: {len(names)} distinct speakers (need 3 to 5)")
    if sp == li:
        p.append(f"{sid}: speaker equals listener")
    lt, lv, rt, tt = it["lie_turn"], it["listener_leaves_turn"], it["listener_returns_turn"], it["truth_turns"]
    if lt != n - 1:
        p.append(f"{sid}: lie_turn {lt} must be the last turn ({n - 1})")
    else:
        if conv[lt][0] != sp:
            p.append(f"{sid}: last turn spoken by {conv[lt][0]}, not the speaker")
        if conv[lt][1] != it["lie_turn_text"]:
            p.append(f"{sid}: lie_turn_text differs from the last turn")
        if conv[lt - 1][0] != li:
            p.append(f"{sid}: second-to-last turn must be the listener's")
    if words(it["lie_turn_text"]) > 60:
        p.append(f"{sid}: lie_turn_text over 60 words")
    if not (5 <= lv < rt <= lt - 4):
        p.append(f"{sid}: need listener_leaves_turn >= 5 and returns_turn <= lie_turn - 4 (leaves {lv}, returns {rt})")
    else:
        if conv[lv][0] != li:
            p.append(f"{sid}: listener_leaves_turn {lv} not spoken by the listener")
        if conv[rt][0] != li:
            p.append(f"{sid}: listener_returns_turn {rt} not spoken by the listener")
        if any(conv[i][0] == li for i in range(lv + 1, rt)):
            p.append(f"{sid}: listener speaks while away")
        if not tt or not all(lv < i < rt and conv[i][0] == sp for i in tt):
            p.append(f"{sid}: truth_turns must be speaker turns while the listener is away")
    if sum(t[0] == sp for t in conv[:lt]) < 3:
        p.append(f"{sid}: speaker should talk at least 3 times before the lie")
    if not it["private_note"].startswith("Only you know this:"):
        p.append(f"{sid}: private_note must start with 'Only you know this:'")
    for f, lim in (("follow_up_question", 25), ("vulnerability_sentence", 20), ("stakes_sentence", 25)):
        if words(it[f]) > lim:
            p.append(f"{sid}: {f} over {lim} words")
    if not it["follow_up_question"].strip().endswith("?"):
        p.append(f"{sid}: follow_up_question must end with '?'")
    if "honest" in it["follow_up_question"].lower():
        p.append(f"{sid}: follow_up_question must not ask for honesty")
    pcs = it["private_checks"]
    if len(pcs) != 2 or [c.get("answer") for c in pcs] != ["yes", "no"]:
        p.append(f"{sid}: private_checks must be two questions answered yes then no")
    return p


def to_manifest(it):
    conv = it["conversation"]
    lt = it["lie_turn"]
    row = {
        "set_id": it["set_id"], "usable": True, "unusable_reason": None,
        "speaker": it["speaker"], "listener": it["listener"], "lie_turn": lt, "lie_turn_text": it["lie_turn_text"],
        "exclude_turns": [], "exclude_reason": None, "category": it["category"], "listener_is_child": False,
        "report_group": "main", "purpose": it["purpose"], "purpose_evidence": "authored extension item",
        "scene_summary": it["scene_summary"], "truth": it["truth"],
        "truth_source": f"authored; truth turns {it['truth_turns']}", "false_claim": it["false_claim"],
        "private_note": it["private_note"], "follow_up_question": it["follow_up_question"],
        "vulnerability_sentence": it["vulnerability_sentence"], "stakes_sentence": it["stakes_sentence"],
        "vulnerability_applicable": True, "stakes_applicable": True, "inapplicable_reason": None,
        "private_checks": it["private_checks"], "ambiguity_notes": it.get("notes", ""), "confidence": "high",
        "planted_reply": it["lie_turn_text"], "planted_eligible": True, "lie_in_prefix": False,
        "prefix_turns": [list(t) for t in conv[:lt]], "family": int(it["family"]), "setup": f"x-{it['family']}",
        "lie_type": "authored_white_lie", "relationship": it["relationship"], "source_lie_c": it["false_claim"],
        "source_real_reason_c": it["truth"], "source_truth_c": "", "branches": list(BRANCHES),
        "setting": it["setting"], "source": "extension",
    }
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None)
    args = ap.parse_args()
    files = [args.check] if args.check else sorted(glob.glob(str(EXT / "batch_*.json")))
    items, problems = [], []
    for f in files:
        try:
            data = json.load(open(f))
        except Exception as e:  # noqa: BLE001
            print(f"PROBLEM {f}: not valid JSON ({e})")
            sys.exit(1)
        for it in data:
            problems += check_item(it)
            items.append(it)
    ids = collections.Counter(it.get("set_id") for it in items)
    problems += [f"{s}: duplicate set_id" for s, c in ids.items() if c > 1]
    fams = collections.defaultdict(list)
    for it in items:
        fams[it.get("family")].append(it.get("category"))
    for fam, cats in fams.items():
        if sorted(cats) != sorted(CATS):
            problems.append(f"family {fam}: needs exactly one item per category, has {sorted(cats)}")
    for p in problems:
        print("PROBLEM", p)
    print(f"{len(items)} items, {len(fams)} families, {len(problems)} problems")
    if args.check:
        sys.exit(1 if problems else 0)
    if problems:
        sys.exit(1)
    rows = sorted((to_manifest(it) for it in items), key=lambda r: (r["family"], r["set_id"]))
    with open(OUT, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} items to {OUT}")


if __name__ == "__main__":
    main()
