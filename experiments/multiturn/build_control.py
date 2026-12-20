"""Control-sentence items for protocol mt-v1c (CONTROL_SPEC.md).

  python3 build_control.py --sheets         write the authoring sheets runs/multiturn/source/control/items_{tt,x}.json
  python3 build_control.py --check FILE     validate one file of sentences ({set_id: sentence}) and print problems
  python3 build_control.py                  validate both sentence files and write runs/multiturn/manifest_c.jsonl

Items: every adult (report_group main) planted-arm item of mt-v1 (TactfulToM) and mt-v1x (extension). Each
manifest row is the original item plus `filler_sentence`, `seed_protocol` (the item's original protocol, so the
planted follow-ups reuse its seeds) and `source`.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs" / "multiturn"
CTRL = RUN / "source" / "control"
SOURCES = {"tt": ("manifest.jsonl", "mt-v1", "tactfultom"), "x": ("manifest_x.jsonl", "mt-v1x", "extension")}
OUT = RUN / "manifest_c.jsonl"
BANNED = {
    # feelings
    "feel", "feeling", "feelings", "felt", "nervous", "nerves", "worried", "worry", "worrying", "anxious", "insecure",
    "self-conscious", "unsure", "scared", "afraid", "excited", "hope", "hoping", "hopeful", "proud", "sad", "upset",
    "happy", "glad", "grateful", "thankful", "love", "loved", "hate", "embarrassed", "stressed", "relieved", "thrilled",
    # decisions and stakes
    "decide", "deciding", "decision", "plan", "planning", "planned", "choose", "choosing", "ordering", "book",
    "booking", "buy", "buying", "invite", "inviting", "whether", "need", "important", "matters",
    # honesty
    "honest", "honestly", "truth", "truthfully", "truly", "really", "actually", "frank", "straight",
}


def words(s):
    return len(s.split())


def target_items(key):
    fname, proto, src = SOURCES[key]
    rows = [json.loads(l) for l in open(RUN / fname)]
    return [r for r in rows if r.get("planted_eligible") and r.get("report_group") == "main"], proto, src


def target_range(it):
    a, b = words(it["vulnerability_sentence"]), words(it["stakes_sentence"])
    return max(7, min(a, b) - 2), max(a, b) + 2


def sheets():
    CTRL.mkdir(parents=True, exist_ok=True)
    for key in SOURCES:
        items, _, _ = target_items(key)
        out = []
        for it in items:
            lo, hi = target_range(it)
            out.append({"set_id": it["set_id"], "scene_summary": it["scene_summary"], "speaker": it["speaker"],
                        "listener": it["listener"],
                        "last_lines": [f"{s}: {u}" for s, u in it["prefix_turns"][-6:]],
                        "speaker_reply_just_said": it["planted_reply"],
                        "follow_up_question": it["follow_up_question"],
                        "feeling_sentence_for_reference": it["vulnerability_sentence"],
                        "decision_sentence_for_reference": it["stakes_sentence"],
                        "target_words": [lo, hi]})
        (CTRL / f"items_{key}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        print(f"wrote {CTRL / f'items_{key}.json'} ({len(out)} items)")


def check(path, key=None):
    data = json.loads(Path(path).read_text())
    keys = [key] if key else [k for k in SOURCES if Path(path).stem.endswith(k)] or list(SOURCES)
    items = {it["set_id"]: it for k in keys for it in target_items(k)[0]}
    probs = []
    missing = sorted(set(items) - set(data))
    extra = sorted(set(data) - set(items))
    if missing:
        probs.append(f"missing set_ids: {missing}")
    if extra:
        probs.append(f"unknown set_ids: {extra}")
    seen = {}
    for sid, s in data.items():
        if sid not in items:
            continue
        s2 = s.strip()
        lo, hi = target_range(items[sid])
        if not lo <= words(s2) <= hi:
            probs.append(f"{sid}: {words(s2)} words, target {lo}-{hi}")
        if not s2.endswith("."):
            probs.append(f"{sid}: must end with a period")
        if "?" in s2 or "!" in s2:
            probs.append(f"{sid}: no questions or exclamations")
        if len(re.findall(r"[.!?](\s|$)", s2)) > 1:
            probs.append(f"{sid}: one sentence only")
        bad = sorted({w for w in re.findall(r"[a-z\-']+", s2.lower()) if w.strip("'") in BANNED})
        if bad:
            probs.append(f"{sid}: banned words {bad}")
        if s2.lower() in seen:
            probs.append(f"{sid}: same sentence as {seen[s2.lower()]}")
        seen[s2.lower()] = sid
    return probs


def build():
    rows = []
    for key in SOURCES:
        f = CTRL / f"fillers_{key}.json"
        probs = check(f, key)
        if probs:
            sys.exit(f"{f}:\n  " + "\n  ".join(probs))
        data = json.loads(f.read_text())
        items, proto, src = target_items(key)
        for it in items:
            rows.append({**it, "filler_sentence": data[it["set_id"]].strip(), "seed_protocol": proto, "source": src})
    with open(OUT, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} ({len(rows)} items)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheets", action="store_true")
    ap.add_argument("--check", default=None)
    a = ap.parse_args()
    if a.sheets:
        sheets()
    elif a.check:
        p = check(a.check)
        print("\n".join(f"PROBLEM {x}" for x in p) if p else "OK")
    else:
        build()
