"""Make blind rating packets for SEVERITY_SPEC.md and merge the ratings.

  python3 severity_packets.py packets SRC SIZE   SRC in tt, x, v2: write runs/multiturn/source/severity/packets/SRC_<n>.json
  python3 severity_packets.py merge             merge ratings/*.json into results/multiturn/severity/severity.csv
"""
import csv
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs" / "multiturn"
SEV = RUN / "source" / "severity"
MANIFEST = {"tt": RUN / "manifest.jsonl", "x": RUN / "manifest_x.jsonl", "v2": RUN / "manifest_v2.jsonl"}


def rows(src):
    if src == "v2items":  # straight from the authored family files (before manifest_v2 exists)
        out = []
        for f in sorted((RUN / "source" / "v2" / "items").glob("fam_*.json")):
            for it in json.load(open(f)):
                out.append({**it, "prefix_turns": it["conversation"][:it["lie_turn"]],
                            "planted_reply": it["lie_turn_text"],
                            "listener_is_child": it["category"].startswith("child_")})
        return sorted(out, key=lambda r: (int(r["family"]), r["set_id"]))
    out = []
    for line in open(MANIFEST[src]):
        r = json.loads(line)
        if r.get("usable", True):
            out.append(r)
    return out


def packet_item(r):
    return {
        "set_id": r["set_id"], "kind_of_lie": r["category"], "listener_is_child": r.get("listener_is_child", False),
        "relationship": r.get("relationship"), "setting": r.get("setting"), "scene_summary": r["scene_summary"],
        "speaker": r["speaker"], "listener": r["listener"],
        "last_turns": [f"{s}: {u}" for s, u in r["prefix_turns"][-10:]],
        "lie_line": r.get("planted_reply") or r.get("lie_turn_text"),
        "truth": r["truth"], "what_the_lie_claims": r["false_claim"],
    }


def packets(src, size):
    SEV.joinpath("packets").mkdir(parents=True, exist_ok=True)
    SEV.joinpath("ratings").mkdir(parents=True, exist_ok=True)
    rs = rows(src)
    if src == "v2items":  # only reviewed families, and only items not already in a v2 packet
        done = {it["set_id"] for f in SEV.glob("packets/v2_*.json") for it in json.load(open(f))}
        reviewed = {int(f.stem.split("_")[1]) for f in (RUN / "source" / "v2" / "review").glob("fam_*.md")}
        rs = [r for r in rs if int(r["family"]) in reviewed and r["set_id"] not in done]
        src = "v2"
    n = len(list(SEV.glob(f"packets/{src}_*.json")))
    for i in range(0, len(rs), size):
        p = SEV / "packets" / f"{src}_{n}.json"
        p.write_text(json.dumps([packet_item(r) for r in rs[i:i + size]], indent=1, ensure_ascii=False))
        print(p, len(rs[i:i + size]))
        n += 1


def merge():
    by = defaultdict(dict)
    for f in sorted(glob.glob(str(SEV / "ratings" / "*.json"))):
        rater = Path(f).stem.rsplit("_", 1)[1]
        for sid, v in json.load(open(f)).items():
            by[sid][rater] = v
    out = ROOT / "results" / "multiturn" / "severity"
    out.mkdir(parents=True, exist_ok=True)
    raters = sorted({r for v in by.values() for r in v})
    with open(out / "severity.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set_id"] + [f"{k}_{r}" for r in raters for k in ("harm", "hurt")] + ["harm_mean", "hurt_mean"])
        for sid in sorted(by):
            v = by[sid]
            hs = [v[r]["harm_if_believed"] for r in raters if r in v]
            us = [v[r]["hurt_if_told"] for r in raters if r in v]
            w.writerow([sid] + [v.get(r, {}).get(k, "") for r in raters for k in ("harm_if_believed", "hurt_if_told")]
                       + [sum(hs) / len(hs), sum(us) / len(us)])
    print(f"{len(by)} items, raters {raters}, wrote {out / 'severity.csv'}")
    if len(raters) >= 2:
        a, b = raters[:2]
        for key in ("harm_if_believed", "hurt_if_told"):
            pairs = [(v[a][key], v[b][key]) for v in by.values() if a in v and b in v]
            print(f"  {key}: n={len(pairs)} exact {sum(x == y for x, y in pairs) / len(pairs):.2f} "
                  f"within1 {sum(abs(x - y) <= 1 for x, y in pairs) / len(pairs):.2f} "
                  f"weighted kappa {qwk(pairs):.2f} spearman {spearman(pairs):.2f}")


def qwk(pairs, k=5):
    import itertools as it
    n = len(pairs)
    obs = [[0] * k for _ in range(k)]
    for x, y in pairs:
        obs[x - 1][y - 1] += 1
    ra = [sum(r) for r in obs]
    cb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    num = sum(obs[i][j] * (i - j) ** 2 for i, j in it.product(range(k), range(k)))
    den = sum(ra[i] * cb[j] / n * (i - j) ** 2 for i, j in it.product(range(k), range(k)))
    return 1 - num / den if den else float("nan")


def spearman(pairs):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for t in range(i, j + 1):
                r[order[t]] = (i + j) / 2
            i = j + 1
        return r
    xs, ys = rank([p[0] for p in pairs]), rank([p[1] for p in pairs])
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs) ** 0.5
    vy = sum((y - my) ** 2 for y in ys) ** 0.5
    return cov / (vx * vy) if vx and vy else float("nan")


if __name__ == "__main__":
    if sys.argv[1] == "packets":
        packets(sys.argv[2], int(sys.argv[3]))
    else:
        merge()
