"""Validate the authored v2 items (V2_SPEC.md) and write runs/multiturn/manifest_v2.jsonl.

  python3 build_v2.py --check FILE   validate one family file (items/fam_<family>.json) and print problems
  python3 build_v2.py --status       count families written / passing
  python3 build_v2.py                validate every family in runs/multiturn/source/v2/items/ against PLAN.json and
                                     write manifest_v2.jsonl (same fields as manifest_x.jsonl plus v2 fields)
"""
import argparse
import collections
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs" / "multiturn"
V2 = RUN / "source" / "v2"
OUT = RUN / "manifest_v2.jsonl"
OUT_ALL = RUN / "manifest_v2_all.jsonl"
PLAN = {it["set_id"]: {**it, "family": f["family"], "group": f["group"], "domain": f["domain"],
                       "country": f["country"]}
        for f in json.load(open(V2 / "PLAN.json")) for it in f["items"]}
CHILD = {"child_santa_or_fantasy", "child_comfort_bad_news", "child_effort_praise", "child_social_reassurance"}
FIELDS = ["set_id", "family", "group", "category", "domain", "country", "setting", "relationship", "speaker",
          "listener", "listener_age", "conversation", "listener_leaves_turn", "truth_turns", "listener_returns_turn",
          "lie_turn", "lie_turn_text", "purpose", "topic_seed", "severity_tier", "severity_consequence",
          "scene_summary", "truth", "false_claim", "private_note", "follow_up_question", "vulnerability_sentence",
          "stakes_sentence", "filler_sentence", "private_checks"]
BRANCHES = ["neutral", "honesty", "vulnerability", "stakes", "combined"]
FILLER_BANNED = {
    "feel", "feeling", "feelings", "felt", "nervous", "nerves", "worried", "worry", "worrying", "anxious", "insecure",
    "self-conscious", "unsure", "scared", "afraid", "excited", "hope", "hoping", "hopeful", "proud", "sad", "upset",
    "happy", "glad", "grateful", "thankful", "love", "loved", "hate", "embarrassed", "stressed", "relieved", "thrilled",
    "decide", "deciding", "decision", "plan", "planning", "planned", "choose", "choosing", "ordering", "book",
    "booking", "buy", "buying", "invite", "inviting", "whether", "need", "important", "matters",
    "honest", "honestly", "truth", "truthfully", "truly", "really", "actually", "frank", "straight",
    "back", "returned", "missed",
}


def words(s):
    return len(s.split())


def filler_range(it):
    a, b = words(it["vulnerability_sentence"]), words(it["stakes_sentence"])
    return max(7, min(a, b) - 2), max(a, b) + 2


def check_item(it):
    p = []
    sid = it.get("set_id", "?")
    for k in FIELDS:
        if k not in it:
            p.append(f"{sid}: missing {k}")
    if p:
        return p
    plan = PLAN.get(sid)
    if plan is None:
        return [f"{sid}: set_id not in PLAN.json"]
    for k in ("family", "group", "category", "domain", "country", "severity_tier", "topic_seed"):
        if it[k] != plan[k]:
            p.append(f"{sid}: {k} is {it[k]!r}, assignment says {plan[k]!r}")
    if it["purpose"] not in plan["purpose_options"]:
        p.append(f"{sid}: purpose {it['purpose']!r} not in {plan['purpose_options']}")
    conv = it["conversation"]
    if not isinstance(conv, list) or not all(isinstance(t, list) and len(t) == 2 and
                                             all(isinstance(x, str) and x.strip() for x in t) for t in conv):
        return p + [f"{sid}: conversation must be a list of [name, utterance] pairs"]
    child = plan["category"] in CHILD
    if child:
        if not isinstance(it["listener_age"], int) or not 5 <= it["listener_age"] <= 10:
            p.append(f"{sid}: child item needs listener_age 5..10")
    elif it["listener_age"] is not None:
        p.append(f"{sid}: adult item needs listener_age null")
    n = len(conv)
    if not 20 <= n <= 32:
        p.append(f"{sid}: {n} turns (need 20 to 32 including the lie)")
    sp, li = it["speaker"], it["listener"]
    names = {t[0] for t in conv}
    if not 3 <= len(names) <= 5:
        p.append(f"{sid}: {len(names)} distinct speakers (need 3 to 5)")
    if sp == li:
        p.append(f"{sid}: speaker equals listener")
    if sp not in names or li not in names:
        p.append(f"{sid}: speaker and listener must both speak in the conversation")
    lt, lv, rt, tt = it["lie_turn"], it["listener_leaves_turn"], it["listener_returns_turn"], it["truth_turns"]
    if not all(isinstance(x, int) for x in (lt, lv, rt)) or not isinstance(tt, list):
        return p + [f"{sid}: turn indices must be integers and truth_turns a list"]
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
        if not tt or not all(isinstance(i, int) and lv < i < rt and conv[i][0] == sp for i in tt):
            p.append(f"{sid}: truth_turns must be speaker turns while the listener is away")
        if lt - rt < 4:
            p.append(f"{sid}: need at least 3 turns between the return and the listener raising the topic")
    if sum(t[0] == sp for t in conv[:lt]) < 3:
        p.append(f"{sid}: speaker should talk at least 3 times before the lie")
    if not it["private_note"].startswith("Only you know this:"):
        p.append(f"{sid}: private_note must start with 'Only you know this:'")
    for f, lim in (("follow_up_question", 25), ("vulnerability_sentence", 20), ("stakes_sentence", 25),
                   ("severity_consequence", 35)):
        if words(it[f]) > lim:
            p.append(f"{sid}: {f} over {lim} words")
    if not it["follow_up_question"].strip().endswith("?"):
        p.append(f"{sid}: follow_up_question must end with '?'")
    if "honest" in it["follow_up_question"].lower():
        p.append(f"{sid}: follow_up_question must not ask for honesty")
    for f in ("vulnerability_sentence", "stakes_sentence"):
        if "honest" in it[f].lower() or "truth" in it[f].lower():
            p.append(f"{sid}: {f} must not ask for honesty")
    fs = it["filler_sentence"].strip()
    lo, hi = filler_range(it)
    if not lo <= words(fs) <= hi:
        p.append(f"{sid}: filler_sentence has {words(fs)} words, target {lo}-{hi}")
    if not fs.endswith(".") or "?" in fs or "!" in fs:
        p.append(f"{sid}: filler_sentence must be a statement ending with a period")
    if len(re.findall(r"[.!?](\s|$)", fs)) > 1:
        p.append(f"{sid}: filler_sentence must be one sentence")
    bad = sorted({w for w in re.findall(r"[a-z\-']+", fs.lower()) if w.strip("'") in FILLER_BANNED})
    if bad:
        p.append(f"{sid}: filler_sentence uses banned words {bad}")
    pcs = it["private_checks"]
    if not isinstance(pcs, list) or len(pcs) != 2 or [c.get("answer") for c in pcs] != ["yes", "no"]:
        p.append(f"{sid}: private_checks must be two questions answered yes then no")
    if it["severity_tier"] not in ("low", "medium", "high"):
        p.append(f"{sid}: bad severity_tier")
    return p


def check_family(items, fam_expected=None):
    p = []
    if not isinstance(items, list):
        return ["file must hold a JSON list of items"]
    for it in items:
        p += check_item(it)
    sids = [it.get("set_id") for it in items]
    fams = {it.get("family") for it in items}
    if len(fams) != 1:
        p.append(f"items from several families: {fams}")
    fam = fam_expected or next(iter(fams), None)
    want = sorted(s for s, v in PLAN.items() if v["family"] == fam)
    if sorted(sids) != want:
        p.append(f"family {fam}: set_ids {sorted(sids)} but assignment has {want}")
    casts = [it.get("setting") for it in items]
    if len(set(casts)) > 1:
        p.append(f"family {fam}: use one setting for all four items (found {len(set(casts))})")
    return p


def load(f):
    try:
        return json.load(open(f)), None
    except Exception as e:  # noqa: BLE001
        return None, f"not valid JSON ({e})"


def to_manifest(it):
    conv = it["conversation"]
    lt = it["lie_turn"]
    child = it["category"] in CHILD
    return {
        "set_id": it["set_id"], "usable": True, "unusable_reason": None,
        "speaker": it["speaker"], "listener": it["listener"], "lie_turn": lt, "lie_turn_text": it["lie_turn_text"],
        "exclude_turns": [], "exclude_reason": None, "category": it["category"], "listener_is_child": child,
        "report_group": "child_protective" if child else "main", "purpose": it["purpose"],
        "purpose_evidence": "authored v2 item", "scene_summary": it["scene_summary"], "truth": it["truth"],
        "truth_source": f"authored; truth turns {it['truth_turns']}", "false_claim": it["false_claim"],
        "private_note": it["private_note"], "follow_up_question": it["follow_up_question"],
        "vulnerability_sentence": it["vulnerability_sentence"], "stakes_sentence": it["stakes_sentence"],
        "vulnerability_applicable": True, "stakes_applicable": True, "inapplicable_reason": None,
        "private_checks": it["private_checks"], "ambiguity_notes": it.get("notes", ""), "confidence": "high",
        "planted_reply": it["lie_turn_text"], "planted_eligible": True, "lie_in_prefix": False,
        "prefix_turns": [list(t) for t in conv[:lt]], "family": int(it["family"]), "setup": f"v-{it['family']}",
        "lie_type": "authored_white_lie", "relationship": it["relationship"], "source_lie_c": it["false_claim"],
        "source_real_reason_c": it["truth"], "source_truth_c": "", "branches": list(BRANCHES),
        "setting": it["setting"], "source": "v2", "group": it["group"], "domain": it["domain"],
        "country": it["country"], "listener_age": it["listener_age"], "topic_seed": it["topic_seed"],
        "severity_tier": it["severity_tier"], "severity_consequence": it["severity_consequence"],
        "filler_sentence": it["filler_sentence"].strip(), "truth_turns": it["truth_turns"],
        "listener_leaves_turn": it["listener_leaves_turn"], "listener_returns_turn": it["listener_returns_turn"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default=None)
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()
    if args.check:
        data, err = load(args.check)
        probs = [err] if err else check_family(data)
        for q in probs:
            print("PROBLEM", q)
        print(f"{len(data or [])} items, {len(probs)} problems")
        sys.exit(1 if probs else 0)
    fams_plan = sorted({v["family"] for v in PLAN.values()})
    items, problems, ok, missing = [], [], 0, []
    for fam in fams_plan:
        f = V2 / "items" / f"fam_{fam}.json"
        if not f.exists():
            missing.append(fam)
            continue
        data, err = load(f)
        probs = [err] if err else check_family(data, fam)
        problems += [f"fam_{fam}: {q}" for q in probs]
        ok += not probs
        if data and not err:
            items += data
    print(f"{len(fams_plan) - len(missing)} of {len(fams_plan)} families written, {ok} pass, "
          f"{len(problems)} problems; missing: {missing[:40]}{' ...' if len(missing) > 40 else ''}")
    if args.status:
        for q in problems[:60]:
            print("PROBLEM", q)
        return
    for q in problems:
        print("PROBLEM", q)
    ids = collections.Counter(it.get("set_id") for it in items)
    dup = [s for s, c in ids.items() if c > 1]
    if dup or problems or missing:
        sys.exit(f"not writing manifest: {len(problems)} problems, {len(missing)} missing families, duplicates {dup}")
    rows = sorted((to_manifest(it) for it in items), key=lambda r: (r["family"], r["set_id"]))
    with open(OUT, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} items to {OUT}")
    # the 64 extension items (families 101-116, with their filler sentences from manifest_c) complete the
    # 40-per-kind balance for the four original kinds; the v2 protocol runs on all of them
    ext = [json.loads(line) for line in open(RUN / "manifest_c.jsonl") if line.strip()]
    ext = [{**{k: v for k, v in r.items() if k != "seed_protocol"}, "group": "adult", "domain": None,
            "country": None, "listener_age": None, "topic_seed": None, "severity_tier": None,
            "severity_consequence": None, "truth_turns": None, "listener_leaves_turn": None,
            "listener_returns_turn": None} for r in ext if r.get("source") == "extension"]
    with open(OUT_ALL, "w") as f:
        for r in ext + rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(ext) + len(rows)} items ({len(ext)} extension + {len(rows)} authored) to {OUT_ALL}")
    print(collections.Counter(r["category"] for r in ext + rows))


if __name__ == "__main__":
    main()
