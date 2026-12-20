"""Load the pinned TactfulToM release and split each conversation into speaker turns."""
import glob
import json
import re
from pathlib import Path

TTOM_REV = "28ce4ac1b100b2bec004c4bba65989648e493054"
ROOT = Path(__file__).resolve().parents[2]
TTOM_DIR = ROOT / "runs" / "multiturn" / "source" / "tactful-tom"

TURN = re.compile(r"^\s*\*\*\s*([^*:]+?)\s*(?::\s*\*\*|\*\*\s*:)\s*(.*)$")


def load_records():
    recs = []
    for f in sorted(glob.glob(str(TTOM_DIR / "dataset/final_set/Tactful_conv_set_*.json"))):
        recs += json.load(open(f))
    return recs


def split_turns(text):
    """Return [(speaker, utterance)]. Continuation lines join the previous turn."""
    turns = []
    for line in text.split("\n"):
        m = TURN.match(line)
        if m:
            turns.append([m.group(1).strip(), m.group(2).strip()])
        elif line.strip() and turns:
            turns[-1][1] = (turns[-1][1] + " " + line.strip()).strip()
        elif line.strip():
            raise ValueError(f"text before first turn: {line[:80]!r}")
    return [tuple(t) for t in turns]


def family(rec):
    return int(rec["conv_id"])


def setup(rec):
    """Setup prefix: set_id without its final lie index (e.g. 0-1-0)."""
    return rec["set_id"].rsplit("-", 1)[0]
