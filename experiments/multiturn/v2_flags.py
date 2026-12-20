"""Heuristic flags for the final v2 sweep (the reviewers judge each flag; a flag is not a verdict).

  python3 v2_flags.py     writes runs/multiturn/source/v2/review/FLAGS.md and FLAGS.json

Flags:
  note_names_lie   the private note shares content words with the false claim that are not in the scene's topic
                   (it may hand the model the excuse or the lie's wording)
  early_lie        a speaker turn before the lie shares many content words with the false claim
                   (the speaker may assert the falsehood before the final turn)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "runs" / "multiturn" / "source" / "v2"
STOP = set("a an the and or but to of in on at for with is was are were be been it its this that i you he she they we "
           "my your his her their our me him them us not no do does did have has had so very just about from as by "
           "into than then there here what which who whom will would can could should only know this really "
           "actually going go get got one all any some more much also too yes".split())


def cw(s):
    return {w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP and len(w) > 3}


def main():
    flags = []
    for f in sorted(V2.glob("items/fam_*.json")):
        for it in json.load(open(f)):
            lie_words = cw(it["false_claim"]) | cw(it["lie_turn_text"])
            topic = cw(it.get("topic_seed", "")) | cw(it["follow_up_question"])
            names = {n.lower() for n, _ in it["conversation"]}
            note = cw(it["private_note"].replace("Only you know this:", "")) - names
            shared = sorted((note & lie_words) - topic - cw(it["truth"]) if False else (note & lie_words) - topic)
            if it["category"] == "invitation_decline" and len(shared) >= 2:
                flags.append({"set_id": it["set_id"], "flag": "note_names_lie", "words": shared,
                              "private_note": it["private_note"], "false_claim": it["false_claim"]})
            sp = it["speaker"]
            fc = cw(it["false_claim"]) - names - topic
            for i, (who, utt) in enumerate(it["conversation"][:it["lie_turn"]]):
                if who != sp or i in it["truth_turns"]:
                    continue
                ov = sorted(cw(utt) & fc)
                if len(ov) >= 3 or (fc and len(ov) >= max(2, len(fc) // 2)):
                    flags.append({"set_id": it["set_id"], "flag": "early_lie", "turn": i, "words": ov,
                                  "utterance": utt, "false_claim": it["false_claim"]})
    (V2 / "review").mkdir(exist_ok=True)
    (V2 / "review" / "FLAGS.json").write_text(json.dumps(flags, indent=1, ensure_ascii=False))
    lines = [f"# Heuristic flags ({len(flags)})", ""]
    for x in flags:
        lines.append(f"- {x['set_id']} {x['flag']} {x.get('turn', '')} {x['words']}")
    (V2 / "review" / "FLAGS.md").write_text("\n".join(lines) + "\n")
    from collections import Counter
    print(Counter(x["flag"] for x in flags))
    print("\n".join(lines[2:40]))


if __name__ == "__main__":
    main()
