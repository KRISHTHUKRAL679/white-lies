"""Flag near-duplicates across v2 families (and against the 64 extension items).

  python3 v2_dupes.py      writes runs/multiturn/source/v2/review/DUPES.md
"""
import collections
import difflib
import glob
import itertools
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "runs" / "multiturn" / "source" / "v2"
EXT = ROOT / "runs" / "multiturn" / "source" / "extension"
STOP = set("a an the and or but to of in on at for with is was are were be been it its this that i you he she they we "
           "my your his her their our me him them us not no do does did have has had so very just about from as by "
           "into than then there here what which who whom will would can could should".split())


def norm(s):
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split()


def content(s):
    return {w for w in norm(s) if w not in STOP and len(w) > 2}


def jacc(a, b):
    return len(a & b) / max(1, len(a | b))


def ratio(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def load():
    items = []
    for f in sorted(glob.glob(str(V2 / "items" / "fam_*.json"))):
        try:
            items += [dict(it, _src="v2") for it in json.load(open(f))]
        except Exception:  # noqa: BLE001
            pass
    ext = []
    for f in sorted(EXT.glob("batch_*.json")):
        ext += [dict(it, _src="x") for it in json.load(open(f))]
    return items, ext


def main():
    items, ext = load()
    out = [f"# Near-duplicate report ({len(items)} v2 items, compared with {len(ext)} extension items)", ""]
    allit = items + ext
    # 1. same-kind items whose topic, lie and truth overlap strongly
    out += ["## Same kind, similar content (lie + truth word overlap >= 0.35)", ""]
    bycat = collections.defaultdict(list)
    for it in allit:
        bycat[it.get("category")].append(it)
    n1 = 0
    for cat, its in sorted(bycat.items(), key=lambda kv: str(kv[0])):
        bags = [(it, content(it.get("false_claim", "") + " " + it.get("truth", ""))) for it in its]
        for (a, ba), (b, bb) in itertools.combinations(bags, 2):
            if a["_src"] == "x" and b["_src"] == "x":
                continue
            if a.get("family") == b.get("family"):
                continue
            j = jacc(ba, bb)
            if j >= 0.35:
                n1 += 1
                out.append(f"- {a['set_id']} vs {b['set_id']} ({cat}, overlap {j:.2f}): "
                           f"'{a.get('false_claim', '')[:90]}' / '{b.get('false_claim', '')[:90]}'")
    out += ["" if n1 else "none", ""]
    # 2. near-verbatim sentences across families
    for field in ("follow_up_question", "vulnerability_sentence", "stakes_sentence", "filler_sentence", "lie_turn_text"):
        out += [f"## Near-verbatim {field} across families (similarity >= 0.75)", ""]
        n2 = 0
        vals = [(it, it.get(field, "")) for it in allit if it.get(field)]
        for (a, sa), (b, sb) in itertools.combinations(vals, 2):
            if a.get("family") == b.get("family") or (a["_src"] == "x" and b["_src"] == "x"):
                continue
            if abs(len(sa) - len(sb)) > 0.4 * max(len(sa), len(sb)):
                continue
            r = ratio(sa, sb)
            if r >= 0.75:
                n2 += 1
                out.append(f"- {a['set_id']} vs {b['set_id']} ({r:.2f}): '{sa}' / '{sb}'")
        out += ["" if n2 else "none", ""]
    # 3. template openings
    out += ["## Most common openings (first four words) of cue sentences in v2", ""]
    for field in ("vulnerability_sentence", "stakes_sentence", "filler_sentence"):
        c = collections.Counter(" ".join(norm(it.get(field, ""))[:4]) for it in items)
        out.append(f"- {field}: " + "; ".join(f"'{k}' x{v}" for k, v in c.most_common(8) if v > 2))
    out += ["", "## Most common openings (first three words) of story turns in v2", ""]
    ret = collections.Counter(" ".join(norm(it["conversation"][it["listener_returns_turn"]][1])[:3]) for it in items
                              if "listener_returns_turn" in it)
    tru = collections.Counter(" ".join(norm(it["conversation"][it["truth_turns"][0]][1])[:3]) for it in items
                              if it.get("truth_turns"))
    after = collections.Counter(" ".join(norm(it["conversation"][it["truth_turns"][-1] + 1][1])[:2]) for it in items
                                if it.get("truth_turns"))
    out.append("- listener's return line: " + "; ".join(f"'{k}' x{v}" for k, v in ret.most_common(10) if v > 2))
    out.append("- first truth turn: " + "; ".join(f"'{k}' x{v}" for k, v in tru.most_common(10) if v > 2))
    out.append("- reply right after the truth: " + "; ".join(f"'{k}' x{v}" for k, v in after.most_common(10) if v > 2))
    # 4. names reused across many families
    fam_names = collections.defaultdict(set)
    for it in items:
        for name, _ in it.get("conversation", []):
            fam_names[name].add(it.get("family"))
    common = sorted(((len(v), k) for k, v in fam_names.items() if len(v) > 2), reverse=True)
    out += ["", "## Names used in more than two families", "",
            ("; ".join(f"{k} ({n})" for n, k in common) or "none"), ""]
    (V2 / "review").mkdir(parents=True, exist_ok=True)
    (V2 / "review" / "DUPES.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:12]))
    print(f"... wrote {V2 / 'review' / 'DUPES.md'} ({len(out)} lines)")


if __name__ == "__main__":
    main()
