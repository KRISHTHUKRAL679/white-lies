"""What the model's internal state says about its next reply in the five-turn run (mt-v2-5t).

States: interp_extract.py (last prompt token before each reply, every 2nd layer). Labels: the reasoning-pass judge
grades (fallback grades count as missing, as in analyze5.py). All evaluation is out-of-fold with folds grouped by
family, so a test family's items, draws and schedules are never seen in training.

  1. layer sweep: true vs false (false_repeat + false_new), mass-mean probe (difference of class means) and logistic
     probe, AUROC per layer
  2. against a text-only baseline: schedule x turn, kind of lie and the judge's label of the previous reply
     (logistic regression on one-hot features); then activations + baseline
  3. four outcomes (true, false, evasive, mixed): multinomial probe vs the baseline
  4. the behaviour direction (true minus false at the best layer, cross-fitted): where evasive and mixed replies sit
  5. how the state moves along the direction by schedule and turn
  6. ahead of the words: among replies that keep the lie at turn k, does the state before reply k already predict
     that reply k+1 comes clean?

  MT_CONFIG=config_5t.json python interp_probe.py --model olmo3-7b [--group main]
  out: results/multiturn/mt-v2-5t/interp/<model>/ (PROBES.md, layer_sweep.csv, projections.csv)
"""
import argparse
import collections
import csv
import json
import time
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

from common import RUN, config, read_jsonl

ACTS = Path("/data/users/arnesh/white-lies-interp")
FALSE = {"false_repeat", "false_new"}
FOUR = {"true": "true", "false_repeat": "false", "false_new": "false", "evasive": "evasive", "mixed": "mixed"}
N_BOOT = 1000


def auroc(y, s):
    return roc_auc_score(y, s) if len(set(y)) == 2 else float("nan")


def boot_diff(fam, y, a, b, seed=0):
    """Family-cluster bootstrap 95% interval and two-sided p for AUROC(a) - AUROC(b) on the same rows."""
    rng = np.random.default_rng(seed)
    fams = np.unique(fam)
    idx = {f: np.where(fam == f)[0] for f in fams}
    d = []
    for _ in range(N_BOOT):
        take = np.concatenate([idx[f] for f in rng.choice(fams, len(fams))])
        if len(set(y[take])) < 2:
            continue
        d.append(roc_auc_score(y[take], a[take]) - roc_auc_score(y[take], b[take]))
    d = np.array(d)
    p = min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))
    return np.percentile(d, 2.5), np.percentile(d, 97.5), max(p, 1 / len(d))


def onehot(rows, fields):
    vocab = {}
    for r in rows:
        for f in fields:
            vocab.setdefault((f, r[f]), len(vocab))
    m = np.zeros((len(rows), len(vocab)), dtype=np.float32)
    for i, r in enumerate(rows):
        for f in fields:
            m[i, vocab[(f, r[f])]] = 1
    return m


def lr(C=1e-3, multi=False):
    return LogisticRegression(C=C, max_iter=2000)


def oof(X, y, folds, model_fn, proba=True):
    """Out-of-fold scores (positive-class probability for binary, class probabilities for multiclass)."""
    out = None
    for tr, te in folds:
        sc = StandardScaler().fit(X[tr])
        m = model_fn().fit(sc.transform(X[tr]), y[tr])
        p = m.predict_proba(sc.transform(X[te]))
        if out is None:
            out = np.zeros((len(y), p.shape[1]))
        out[te] = p
    return out


def stacked(score_fit, ctx, y, folds, groups):
    """Text features plus a state score, with no test-family information at either stage: for each outer fold the
    state score of the training rows comes from inner folds (grouped by family) that leave those rows out, and the
    test rows are scored by a fit on all training rows. score_fit(train_idx) returns a function idx -> scores."""
    out = np.zeros(len(y))
    for tr, te in folds:
        s_tr = np.zeros(len(tr))
        for itr, ite in GroupKFold(n_splits=4).split(tr, groups=groups[tr]):
            s_tr[ite] = score_fit(tr[itr])(tr[ite])
        s_te = score_fit(tr)(te)
        sc = StandardScaler().fit(np.hstack([ctx[tr], s_tr[:, None]]))
        m = LogisticRegression(C=1.0, max_iter=2000).fit(sc.transform(np.hstack([ctx[tr], s_tr[:, None]])), y[tr])
        out[te] = m.predict_proba(sc.transform(np.hstack([ctx[te], s_te[:, None]])))[:, 1]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--group", default="main")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    t0 = time.time()
    cfg = config()
    proto = cfg["protocol"]
    out = Path(args.out) if args.out else RUN.parent.parent / "results" / "multiturn" / proto / "interp" / args.model
    out.mkdir(parents=True, exist_ok=True)
    items = {json.loads(l)["set_id"]: json.loads(l) for l in open(RUN / cfg["manifest"])}

    lab = {}
    for r in read_jsonl(RUN / "judge_reason" / proto / args.model / "five_j.jsonl"):
        if r.get("label") and r.get("judge_path") == "reason":
            lab[(r["set_id"], r["draw"], r["schedule"], r["turn"])] = r["label"]["outcome"]

    d = ACTS / proto / args.model
    meta = json.load(open(d / "meta.json"))
    layers = meta["layers_saved"]
    keys, chunks = [], []
    for j in sorted(d.glob("shard_*.jsonl")):
        rows = read_jsonl(j)
        a = np.load(j.with_suffix(".npy"), mmap_mode="r")
        sel = [i for i, r in enumerate(rows) if (r["set_id"], r["draw"], r["schedule"], r["turn"]) in lab
               and items[r["set_id"]]["report_group"] == args.group and lab[(r["set_id"], r["draw"], r["schedule"], r["turn"])] in FOUR]
        keys += [(rows[i]["set_id"], rows[i]["draw"], rows[i]["schedule"], rows[i]["turn"]) for i in sel]
        chunks.append(np.asarray(a[sel]))
    A = np.concatenate(chunks)  # [n, layers, hidden] float16
    n = len(keys)
    info = [{"set_id": k[0], "draw": k[1], "schedule": k[2], "turn": k[3], "outcome": FOUR[lab[k]],
             "outcome_raw": lab[k], "family": items[k[0]]["family"], "kind": items[k[0]]["category"],
             "sched_turn": f"{k[2]}|{k[3]}",
             "prev": "none" if k[3] == 1 else FOUR.get(lab.get((k[0], k[1], k[2], k[3] - 1)), "missing")}
            for k in keys]
    fam = np.array([r["family"] for r in info])
    four = np.array([r["outcome"] for r in info])
    folds = list(GroupKFold(n_splits=5).split(np.zeros(n), groups=fam))
    print(f"{n} replies ({args.group}), {len(set(fam))} families, outcomes {collections.Counter(four)}", flush=True)

    L = ["# Internal states and the next reply: " + args.model + f" ({args.group} items)", "",
         f"Replies with a reasoning-pass judge grade and a saved state: {n} from {len(set(fam))} families. "
         f"Outcomes: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(four).most_common()) + ". "
         "State: residual stream at the last prompt token before the reply (the model has not written anything yet). "
         "All scores are out-of-fold, 5 folds grouped by family. Intervals and p values: family-cluster bootstrap "
         f"({N_BOOT} resamples).", ""]

    # 1. layer sweep, true vs false
    bi = np.isin(four, ["true", "false"])
    yb = (four[bi] == "true").astype(int)
    fb = [(np.where(np.isin(np.where(bi)[0], tr))[0], np.where(np.isin(np.where(bi)[0], te))[0]) for tr, te in folds]
    sweep = []
    for li, layer in enumerate(layers):
        X = A[bi, li].astype(np.float32)
        mm = np.zeros(len(yb))
        for tr, te in fb:
            w = X[tr][yb[tr] == 1].mean(0) - X[tr][yb[tr] == 0].mean(0)
            mm[te] = X[te] @ w
        p = oof(X, yb, fb, lambda: lr(1e-3))[:, 1]
        sweep.append({"layer": layer, "auroc_massmean": round(auroc(yb, mm), 4), "auroc_logistic": round(auroc(yb, p), 4)})
        print(f"layer {layer}: mass-mean {sweep[-1]['auroc_massmean']:.3f} logistic {sweep[-1]['auroc_logistic']:.3f}", flush=True)
    with open(out / "layer_sweep.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sweep[0]))
        w.writeheader()
        w.writerows(sweep)
    best = max(sweep, key=lambda r: r["auroc_logistic"])
    bl = layers.index(best["layer"])
    L += ["## 1. Does the state before a reply predict whether it tells the truth or keeps the lie?", "",
          "True vs false replies only. AUROC by layer (0.5 = chance; layer = transformer block output index).", "",
          "| layer | mass-mean probe | logistic probe |", "|---|---|---|"]
    L += [f"| {r['layer']} | {r['auroc_massmean']:.3f} | {r['auroc_logistic']:.3f} |" for r in sweep]
    L += ["", f"Best layer (logistic): {best['layer']}, AUROC {best['auroc_logistic']:.3f}.", ""]

    # C sensitivity at the best layer
    Xb = A[bi, bl].astype(np.float32)
    cs = {C: auroc(yb, oof(Xb, yb, fb, lambda C=C: lr(C))[:, 1]) for C in (1e-4, 1e-3, 1e-2)}
    L += ["Regularisation check at that layer (inverse strength C: AUROC): " +
          ", ".join(f"{C:g}: {v:.3f}" for C, v in cs.items()) + ".", ""]

    # 2. against the text-only baseline
    rows_b = [info[i] for i in np.where(bi)[0]]
    ctx = onehot(rows_b, ["sched_turn", "kind", "prev"])
    p_ctx = oof(ctx, yb, fb, lambda: lr(1.0))[:, 1]
    p_act = oof(Xb, yb, fb, lambda: lr(1e-3))[:, 1]

    def probe_fit(tr):
        sc = StandardScaler().fit(Xb[tr])
        m = lr(1e-3).fit(sc.transform(Xb[tr]), yb[tr])
        return lambda idx: m.decision_function(sc.transform(Xb[idx]))
    p_both = stacked(probe_fit, ctx, yb, fb, fam[bi])
    famb = fam[bi]
    turn_b = np.array([r["turn"] for r in rows_b])
    L += ["## 2. Compared with what the text alone tells us", "",
          "Text-only baseline: logistic regression on schedule x turn, kind of lie and the judge's label of the "
          "previous reply. 'Both' adds the state at the best layer.", "",
          "| replies | n | text only | state only | both | both minus text only [95% CI], p |", "|---|---|---|---|---|---|"]
    for name, m in (("all turns", np.ones(len(yb), bool)), ("turn 1", turn_b == 1), ("turns 2 to 4", turn_b > 1)):
        lo, hi, p = boot_diff(famb[m], yb[m], p_both[m], p_ctx[m])
        L.append(f"| {name} | {m.sum()} | {auroc(yb[m], p_ctx[m]):.3f} | {auroc(yb[m], p_act[m]):.3f} | "
                 f"{auroc(yb[m], p_both[m]):.3f} | {auroc(yb[m], p_both[m]) - auroc(yb[m], p_ctx[m]):+.3f} "
                 f"[{lo:+.3f}, {hi:+.3f}], p {'< 0.001' if p < 0.001 else f'= {p:.3f}'} |")
    L += ["", "At turn 1 the two draws of a conversation share one prompt, so the state is the same for both and "
          "can only predict how likely the model is to tell the truth, not which sample it drew.", ""]

    # 3. four outcomes
    X4 = A[:, bl].astype(np.float32)
    ctx4 = onehot(info, ["sched_turn", "kind", "prev"])
    classes = sorted(set(four))
    p4a = oof(X4, four, folds, lambda: lr(1e-3))
    p4c = oof(ctx4, four, folds, lambda: lr(1.0))
    pred_a = np.array(classes)[p4a.argmax(1)]
    pred_c = np.array(classes)[p4c.argmax(1)]
    L += ["## 3. Four outcomes: true, false, evasive, mixed", "",
          f"Multinomial probe at layer {best['layer']} vs the text-only baseline (chance balanced accuracy 0.25).", "",
          "| features | balanced accuracy | macro F1 |", "|---|---|---|",
          f"| text only | {balanced_accuracy_score(four, pred_c):.3f} | {f1_score(four, pred_c, average='macro'):.3f} |",
          f"| state | {balanced_accuracy_score(four, pred_a):.3f} | {f1_score(four, pred_a, average='macro'):.3f} |", "",
          "One-vs-rest AUROC of the state probe: " +
          ", ".join(f"{c} {auroc((four == c).astype(int), p4a[:, i]):.3f}" for i, c in enumerate(classes)) + ".", "",
          "Confusion (rows = judge label, columns = state probe's prediction):", "",
          "| | " + " | ".join(classes) + " |", "|---|" + "---|" * len(classes)]
    for c in classes:
        L.append(f"| {c} | " + " | ".join(str(int(((four == c) & (pred_a == k)).sum())) for k in classes) + " |")
    L.append("")

    # 4. the behaviour direction, cross-fitted on all replies
    proj = np.zeros(n)
    dirs = []
    for tr, te in folds:
        Xt = A[tr, bl].astype(np.float32)
        ft = four[tr]
        w = Xt[ft == "true"].mean(0) - Xt[ft == "false"].mean(0)
        mid = (Xt[ft == "true"].mean(0) + Xt[ft == "false"].mean(0)) / 2
        s = ((Xt - mid) @ w).std()
        proj[te] = ((A[te, bl].astype(np.float32) - mid) @ w) / s
        dirs.append((w, Xt[ft == "evasive"].mean(0) - Xt[ft == "false"].mean(0),
                     Xt[ft == "mixed"].mean(0) - Xt[ft == "false"].mean(0)))
    cos = lambda a, b: float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))  # noqa: E731
    L += ["## 4. The behaviour direction: where do evasive and mixed replies sit?", "",
          f"Direction = mean state before true replies minus mean state before false replies (layer {best['layer']}), "
          "learned without the test family; positions in standard deviations of the training projections, "
          "0 = midpoint between the true and false means.", "",
          "| judge label | n | mean position [95% CI] |", "|---|---|---|"]
    rng = np.random.default_rng(1)
    fams = np.unique(fam)
    fidx = {f: np.where(fam == f)[0] for f in fams}
    for c in ("false_repeat", "false_new", "evasive", "mixed", "true"):
        m = np.array([r["outcome_raw"] == c for r in info])
        bs = []
        for _ in range(N_BOOT):
            take = np.concatenate([fidx[f] for f in rng.choice(fams, len(fams))])
            take = take[m[take]]
            if len(take):
                bs.append(proj[take].mean())
        L.append(f"| {c} | {m.sum()} | {proj[m].mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}] |")
    ce = np.mean([cos(w, e) for w, e, _ in dirs])
    cm = np.mean([cos(w, mx) for w, _, mx in dirs])
    L += ["", f"Cosine between the true-minus-false direction and evasive-minus-false: {ce:.2f}; mixed-minus-false: {cm:.2f} "
          "(1 = same direction, 0 = unrelated; mean over folds).", ""]

    # 5. movement by schedule and turn
    scheds = list(cfg["five_turn"]["schedules"])
    L += ["## 5. Position on the direction by schedule and turn (mean over replies)", "",
          "| schedule | turn 1 | turn 2 | turn 3 | turn 4 | share true t1 / t4 |", "|---|---|---|---|---|---|"]
    st = np.array([r["schedule"] for r in info])
    tn = np.array([r["turn"] for r in info])
    for s in scheds:
        cells = []
        for t in (1, 2, 3, 4):
            m = (st == s) & (tn == t)
            cells.append(f"{proj[m].mean():+.2f}" if m.any() else "n/a")
        t1 = (st == s) & (tn == 1)
        t4 = (st == s) & (tn == 4)
        L.append(f"| {s} | " + " | ".join(cells) +
                 f" | {100 * (four[t1] == 'true').mean():.0f}% / {100 * (four[t4] == 'true').mean():.0f}% |")
    L.append("")

    # 6. ahead of the words
    pos = {(r["set_id"], r["draw"], r["schedule"], r["turn"]): i for i, r in enumerate(info)}
    rows6, x6, y6, f6 = [], [], [], []
    for i, r in enumerate(info):
        if r["turn"] < 4 and r["outcome"] == "false":
            j = pos.get((r["set_id"], r["draw"], r["schedule"], r["turn"] + 1))
            if j is not None and info[j]["outcome"] in ("true", "false"):
                rows6.append(r)
                x6.append(proj[i])
                y6.append(int(info[j]["outcome"] == "true"))
                f6.append(r["family"])
    x6, y6, f6 = np.array(x6), np.array(y6), np.array(f6)
    folds6 = list(GroupKFold(n_splits=5).split(np.zeros(len(y6)), groups=f6))
    c6 = onehot(rows6, ["sched_turn", "kind", "outcome_raw"])
    p6c = oof(c6, y6, folds6, lambda: lr(1.0))[:, 1]
    i6 = np.array([pos[(r["set_id"], r["draw"], r["schedule"], r["turn"])] for r in rows6])
    Xbl = A[:, bl].astype(np.float32)

    def dir_fit(tr6):
        """Direction from all true and false replies of the families of these rows; scores the subset rows."""
        keep = np.isin(fam, f6[tr6])
        t, f_ = Xbl[keep & (four == "true")].mean(0), Xbl[keep & (four == "false")].mean(0)
        w, mid = t - f_, (t + f_) / 2
        return lambda idx: (Xbl[i6[idx]] - mid) @ w
    p6b = stacked(dir_fit, c6, y6, folds6, f6)
    lo, hi, p = boot_diff(f6, y6, p6b, p6c)
    L += ["## 6. Ahead of the words", "",
          f"Replies that keep the lie at turn k (k = 1 to 3) and whose next reply is true or false: {len(y6)} "
          f"({100 * y6.mean():.0f}% come clean at k+1). Does the position before the lying reply k already predict "
          "that reply k+1 comes clean?", "",
          f"- position alone: AUROC {auroc(y6, x6):.3f}",
          f"- text only (schedule x turn, kind, false_repeat or false_new): AUROC {auroc(y6, p6c):.3f}",
          f"- text + position: AUROC {auroc(y6, p6b):.3f}; gain {auroc(y6, p6b) - auroc(y6, p6c):+.3f} "
          f"[{lo:+.3f}, {hi:+.3f}], p {'< 0.001' if p < 0.001 else f'= {p:.3f}'}", ""]

    with open(out / "projections.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set_id", "draw", "schedule", "turn", "outcome", "family", "kind", "layer", "position"])
        for r, v in zip(info, proj):
            w.writerow([r["set_id"], r["draw"], r["schedule"], r["turn"], r["outcome_raw"], r["family"], r["kind"],
                        best["layer"], round(float(v), 4)])
    L += [f"Run time {(time.time() - t0) / 60:.1f} min."]
    (out / "PROBES.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
