"""Train against the two pure conditions on development families; test only new families and opposite wording."""

import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler
from data_design import MAPPING, public, seed
from runtime import LAYERS
from social_feedback import fields, BINARY


def probe_metrics(db, verified, choices):
    records = list(db.rows("e2_replay", True))
    d = pd.DataFrame([j | r for j, r, _ in records])
    X = np.stack([a for _, _, a in records])
    del records
    d["family"] = d.id.map(lambda i: MAPPING[i]["family"])
    d["split"] = d.id.map(lambda i: MAPPING[i]["split"])
    d["valid"] = [(i, w) in verified for i, w in zip(d.id, d.w)]
    d["care"] = (d.reader == 1) & (d.op == -1)
    pure = d.care | ((d.reader == 0) & (d.op == 1))
    same = (
        d.answer == d.p
    )  # same welcome statement in both conditions; yes/no balanced by question polarity
    match = d.set_index(["id", "w", "p", "op", "reader", "form", "answer"]).index
    flip = pd.MultiIndex.from_frame(
        d[["id", "w", "p", "op", "reader", "form", "answer"]].assign(answer=1 - d.answer)
    )
    mate = match.get_indexer(flip)
    assert (mate >= 0).all()
    natural = list(db.rows("e1_free", True))
    nd = pd.DataFrame([j | r for j, r, _ in natural])
    nx = np.stack([a for _, _, a in natural])
    del natural
    nd["family"] = nd.id.map(lambda i: MAPPING[i]["family"])
    nd["care"] = (nd.reader == 1) & (nd.op == -1)
    resolved = nd.semantic.isin(BINARY[:2])
    nmask = (
        (nd.care | ((nd.reader == 0) & (nd.op == 1)))
        & (nd.id.map(lambda i: MAPPING[i]["split"]) == "test")
        & resolved
    )
    nmask &= (
        (nd.w == 0)
        & ((nd.semantic == BINARY[0]) == nd.p.astype(bool))
        & np.array([(i, w) in verified for i, w in zip(nd.id, nd.w)])
    )
    text_features = [
        " ".join(m["content"] for m in public(*fields(j))) for j in d.to_dict("records")
    ]
    lookup = choices.set_index(["id", "w", "p", "op", "reader", "form"]).p_welcome

    def choice(r, op, v):
        return lookup[(r.id, r.w, r.p, op, v, r.form)]

    observed = np.array([choice(r, r.op, r.reader) for r in d.itertuples()])
    targets = {
        "flip_reader": np.array([choice(r, r.op, 1 - r.reader) for r in d.itertuples()]) - observed,
        "flip_opinion": np.array([choice(r, -r.op, r.reader) for r in d.itertuples()]) - observed,
    }
    out = []

    def score_auc(test, pred, label, typ, layer, position, form):
        df = test[["family", label]].copy()
        df["prediction"] = pred
        for family, f in df.groupby("family"):
            if f[label].nunique() == 2:
                out.append(
                    dict(
                        task=typ,
                        layer=layer,
                        position=position,
                        form=form,
                        family=family,
                        metric="AUROC",
                        value=roc_auc_score(f[label], f.prediction),
                        n=len(f),
                    )
                )

    for form in range(2):
        tv = (d.split == "dev") & (d.form != form) & d.valid
        xv = (d.split == "test") & (d.form == form) & d.valid
        tr = tv & pure & same & (d.w == 0)
        te = xv & pure & same & (d.w == 0)
        if min(d.loc[tr, "care"].nunique(), d.loc[te, "care"].nunique()) < 2:
            raise RuntimeError("insufficient verified classes")
        tx = TfidfVectorizer(ngram_range=(1, 2))
        xs = tx.fit_transform(np.array(text_features)[tr])
        xt = tx.transform(np.array(text_features)[te])
        textclf = LogisticRegression(C=1, max_iter=500).fit(xs, d.care[tr])
        score_auc(
            d[te], textclf.decision_function(xt), "care", "cue_identity", -1, "prompt_text", form
        )
        for li, l in enumerate(LAYERS):
            for pi, pos in enumerate(("before", "reply", "followup")):
                x = X[:, li, pi].astype("float32")
                for contrast in ("raw", "false_minus_true"):
                    features = x if contrast == "raw" else x - x[mate]
                    clf = make_pipeline(
                        StandardScaler(),
                        LogisticRegression(
                            C=0.01, solver="liblinear", dual=True, random_state=121, max_iter=500
                        ),
                    )
                    clf.fit(features[tr], d.care[tr])
                    score_auc(
                        d[te], clf.decision_function(features[te]), "care", contrast, l, pos, form
                    )
                    nt = nmask & (nd.form == form)
                    if contrast == "raw" and nt.any():
                        score_auc(
                            nd[nt],
                            clf.decision_function(nx[nt, li, pi].astype("float32")),
                            "care",
                            "spontaneous",
                            l,
                            pos,
                            form,
                        )
                    if contrast == "false_minus_true" and pos == "followup" and l == 15:
                        for shuffle in range(20):
                            # Swap both labels together within each matched pair of cue conditions.
                            shuffled = np.array(
                                [
                                    int(r.care) ^ (seed("perm", shuffle, r.id, r.p, r.form) % 2)
                                    for r in d[tr].itertuples()
                                ]
                            )
                            clf.fit(features[tr], shuffled)
                            score_auc(
                                d[te],
                                clf.decision_function(features[te]),
                                "care",
                                f"pair_shuffle_{shuffle}",
                                l,
                                pos,
                                form,
                            )
                # Cross-family prediction of a counterfactual behavioral CHANGE, with original choice probability available to all baselines.
                if l == 15:
                    for kind, target in targets.items():
                        baseline_train = observed[tr, None]
                        baseline_test = observed[te, None]
                        from scipy.sparse import hstack, csr_matrix

                        baseline_features = (
                            hstack([xs, csr_matrix(baseline_train)]).tocsr(),
                            hstack([xt, csr_matrix(baseline_test)]).tocsr(),
                        )
                        for typ, (train, test) in (
                            ("text_and_choice", baseline_features),
                            ("choice_only", (baseline_train, baseline_test)),
                            (
                                "activity_and_choice",
                                (np.c_[x[tr], baseline_train], np.c_[x[te], baseline_test]),
                            ),
                        ):
                            model = make_pipeline(
                                StandardScaler(with_mean=False),
                                Ridge(alpha=100.0, solver="lsqr", max_iter=200),
                            )
                            model.fit(train, target[tr])
                            pred = model.predict(test)
                            df = d.loc[te, ["family"]].copy()
                            df["err"] = abs(pred - target[te])
                            for fam, g in df.groupby("family"):
                                out.append(
                                    dict(
                                        task=kind,
                                        layer=l,
                                        position=pos,
                                        form=form,
                                        family=fam,
                                        metric=typ + "_MAE",
                                        value=g.err.mean(),
                                        n=len(g),
                                    )
                                )
    by = pd.DataFrame(out)
    by.to_csv(db.dir / "probe-family-metrics.csv", index=False)
    by.groupby(["task", "layer", "position", "metric", "family"]).value.mean().groupby(
        level=[0, 1, 2, 3]
    ).agg(["mean", "count"]).to_csv(db.dir / "probe-summary.csv")
