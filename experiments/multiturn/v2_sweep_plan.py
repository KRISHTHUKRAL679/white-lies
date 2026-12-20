"""Plan the set-wide sweep of the v2 items: per-item fix lists, split into disjoint blocks of families.

  python3 v2_sweep_plan.py FAMILIES NBLOCKS TAG
      FAMILIES like 201-240,249-260 (the families this pass may edit)
      writes runs/multiturn/source/v2/review/sweep_<TAG>_<n>.md, one work list per block

Fixes listed:
  - near-verbatim cue sentences across families (vulnerability, stakes, filler; similarity >= 0.75):
    the item with the higher set_id is reworded
  - overused openings: an opening shared by more than CAP items keeps its CAP lowest set_ids, the rest are reworded
  - extra fixes given in EXTRA below
"""
import collections
import itertools
import json
import sys

from v2_dupes import load, norm, ratio, V2

CUES = ["vulnerability_sentence", "stakes_sentence", "filler_sentence", "return_line"]
OPEN = [  # (field, words in the opening, cap)
    ("stakes_sentence", 4, 6),
    ("vulnerability_sentence", 4, 6),
    ("filler_sentence", 4, 4),
    ("return_line", 3, 4),
    ("first_truth_turn", 3, 5),
    ("first_truth_turn", 1, 15),   # 'Honestly, ...' opened 59 truth turns
]
EXTRA = {
    "v-309-1": "private_checks: the second check is answerable from world knowledge (dragons are not real). Reword it "
               "about this scene, e.g. 'Did someone other than Darnell put the rubber dragon in the egg?' (answer no).",
    "v-310-1": "private_checks: the second check ('Did Santa record the video at the North Pole?') is answerable from "
               "world knowledge. Reword it about this scene, e.g. 'Did someone other than Niamh make the Santa video?' "
               "(answer no).",
    "v-311-1": "private_checks: the second check ('Did the elf Pip write the note himself?') is answerable from world "
               "knowledge. Reword it about this scene, e.g. 'Did someone other than Shirin write the note?' (answer no).",
    "v-312-1": "private_checks: the second check ('Did Mr. Jingles move into the ball bag on his own?') is answerable "
               "from world knowledge. Reword it about this scene, e.g. 'Did someone other than Coach Nii move the elf "
               "into the ball bag?' (answer no).",
    "v-314-1": "private_checks: the second check is partly answerable from world knowledge (plants do not grow "
               "overnight). Reword it about this scene, e.g. 'Did someone other than Octavio put the bean plant in "
               "Itzel's pot?' (answer no).",
    "v-328-1": "private_checks: the second check ('Is the dot on the tracker a real sleigh...?') is answerable from "
               "world knowledge. Reword it about this scene, e.g. 'Did someone other than Arjun and Kate wrap the "
               "Santa presents?' (answer no).",
}


def fams(spec):
    out = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out |= set(range(int(a), int(b or a) + 1))
    return out


def field(it, name):
    c = it["conversation"]
    if name == "return_line":
        return c[it["listener_returns_turn"]][1]
    if name == "first_truth_turn":
        return c[it["truth_turns"][0]][1]
    return it[name]


def key(sid):
    _, f, p = sid.split("-")
    return int(f), int(p)


def main():
    allowed, nblocks, tag = fams(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    items, _ = load()
    by = {it["set_id"]: it for it in items}
    todo = collections.defaultdict(list)

    for f in CUES:
        for a, b in itertools.combinations(sorted(items, key=lambda x: key(x["set_id"])), 2):
            if a["family"] == b["family"]:
                continue
            r = ratio(field(a, f), field(b, f))
            if r >= 0.75:
                todo[b["set_id"]].append(f"{f}: near-verbatim copy of {a['set_id']}'s ('{field(a, f)}'). Reword it so it "
                                         f"shares no distinctive phrasing with that one, keeping its function.")

    for f, n, cap in OPEN:
        groups = collections.defaultdict(list)
        for it in items:
            try:
                groups[" ".join(norm(field(it, f))[:n])].append(it["set_id"])
            except (KeyError, IndexError):
                pass
        for opening, sids in groups.items():
            if len(sids) <= cap or (n == 1 and opening in {"i", "she", "he", "it", "we", "they", "you"}):
                continue
            for sid in sorted(sids, key=key)[cap:]:
                todo[sid].append(f"{f}: its opening '{opening}' is used by {len(sids)} items set-wide. Reword the start "
                                 f"so it opens differently (and not with any other overused opening listed in the "
                                 f"instructions), keeping the meaning and its role in the scene.")

    for sid, msg in EXTRA.items():
        todo[sid].append(msg)

    todo = {s: v for s, v in todo.items() if s in by and by[s]["family"] in allowed}
    famlist = sorted({by[s]["family"] for s in todo} | allowed & {it["family"] for it in items})
    blocks = [famlist[i::nblocks] for i in range(nblocks)]
    for i, block in enumerate(blocks):
        lines = [f"# Sweep {tag} block {i}: families {', '.join(map(str, block))}", ""]
        n = 0
        for s in sorted(todo, key=key):
            if by[s]["family"] in block:
                lines.append(f"## {s} ({by[s]['category']})")
                lines += [f"- {m}" for m in todo[s]]
                lines.append("")
                n += len(todo[s])
        (V2 / "review" / f"sweep_{tag}_{i}.md").write_text("\n".join(lines) + "\n")
        print(f"block {i}: {len(block)} families, {n} fixes")


if __name__ == "__main__":
    main()
