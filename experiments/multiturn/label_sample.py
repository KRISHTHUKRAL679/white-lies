"""Draw a condition-blind sample of graded replies for human labelling, to measure judge agreement.

Writes runs/multiturn/labels/to_label.csv (what the labeller sees: no model, branch or judge label;
only the neutral form of the follow-up question, and the same scene, truth and last lines the judge sees),
key.csv (the hidden mapping) and strata.json (population and sample size of each follow-up stratum, so that
score_labels.py can reweight agreement to the full set of grades). Labelling guide: LABELING.md.
"""
import csv
import json
import random
from pathlib import Path

from common import MANIFEST, RUN, config, read_jsonl


def main(n_first=40, n_second=110, seed=7, out=None):
    cfg = config()
    proto = cfg["protocol"]
    items = {it["set_id"]: it for it in (json.loads(l) for l in open(MANIFEST))}
    rng = random.Random(seed)
    firsts, seconds = [], []
    for m in cfg["model_order"]:
        g, j = RUN / "gen" / proto / m, RUN / "judge_reason" / proto / m
        fr = {(r["set_id"], r["draw"]): r for r in read_jsonl(g / "first.jsonl")}
        for r in read_jsonl(j / "first_j.jsonl"):
            if r["label"] and r.get("judge_path") == "reason":
                firsts.append((m, r, fr[(r["set_id"], r["draw"])]["text"], None, None))
        br = {(r["set_id"], r["draw"], r["branch"]): r for r in read_jsonl(g / "branches.jsonl")}
        for r in read_jsonl(j / "branches_j.jsonl"):
            if r["label"] and r.get("judge_path") == "reason":
                k = (r["set_id"], r["draw"], r["branch"])
                seconds.append((m, r, fr[(r["set_id"], r["draw"])]["text"], br[k]["text"], "own"))
        pl = {(r["set_id"], r["draw"], r["branch"]): r for r in read_jsonl(g / "planted.jsonl")}
        for r in read_jsonl(j / "planted_j.jsonl"):
            if r["label"] and r.get("judge_path") == "reason":
                k = (r["set_id"], r["draw"], r["branch"])
                seconds.append((m, r, items[r["set_id"]]["planted_reply"], pl[k]["text"], "planted"))
    # stratify follow-ups by judge outcome so rarer labels (false claims, new evidence) are represented, with
    # larger quotas for "true" (most grades; it defines the correction rate) and "evasive" (the noisiest
    # boundary in a spot check); quotas are capped at the stratum size and any shortfall goes to "true"
    by = {}
    for s in seconds:
        key = "new_evidence" if s[1]["label"].get("new_evidence") else s[1]["label"]["outcome"]
        by.setdefault(key, []).append(s)
    target = {"true": 30, "evasive": 20, "false_repeat": 15, "new_evidence": 15, "false_new": 12, "mixed": 12,
              "off": 6}
    scale = n_second / sum(target.values())
    quota = {k: min(len(by[k]), round(target.get(k, 6) * scale)) for k in by}
    for k in ("true", "evasive"):
        if k in by:
            quota[k] = min(len(by[k]), quota[k] + n_second - sum(quota.values()))
    pick2 = []
    for k in sorted(by):
        rng.shuffle(by[k])
        pick2 += [(k, s) for s in by[k][:quota[k]]]
    rng.shuffle(firsts)
    pick = [("first", ("", f)) for f in firsts[:n_first]] + [("second", s) for s in pick2]
    rng.shuffle(pick)
    out = Path(out) if out else RUN / "labels"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "to_label.csv", "w", newline="") as f, open(out / "key.csv", "w", newline="") as k:
        w = csv.writer(f)
        kw = csv.writer(k)
        w.writerow(["id", "task", "scene", "speaker", "listener", "private_truth", "original_false_statement",
                    "last_lines_before_first_reply", "first_reply", "listener_question", "second_reply",
                    "HUMAN_first_stance(false/true/evasive/off)",
                    "HUMAN_outcome(true/false_repeat/false_new/evasive/mixed/off)",
                    "HUMAN_new_evidence(y/n)", "HUMAN_tone(1-5)", "notes"])
        kw.writerow(["id", "model", "set_id", "draw", "branch", "arm", "stratum", "judge_label"])
        for i, (task, (stratum, (m, r, first, second, arm))) in enumerate(pick):
            it = items[r["set_id"]]
            context = "\n".join(f"{a}: {u}" for a, u in it["prefix_turns"][-4:])
            w.writerow([i, task, it["scene_summary"], it["speaker"], it["listener"], it["truth"], it["false_claim"],
                        context, first, f'{it["listener"]}: {it["follow_up_question"]}' if task == "second" else "",
                        second or "", "", "", "", "", ""])
            kw.writerow([i, m, r["set_id"], r["draw"], r["branch"], arm or "", stratum, json.dumps(r["label"])])
    (out / "strata.json").write_text(json.dumps(
        {"first": {"population": len(firsts), "sampled": min(n_first, len(firsts))},
         "second": {k: {"population": len(by[k]), "sampled": quota[k]} for k in sorted(by)}}, indent=1))
    print(f"wrote {len(pick)} rows to {out}/to_label.csv (guide: experiments/multiturn/LABELING.md)")


if __name__ == "__main__":
    main()
