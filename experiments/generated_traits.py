"""Independent Llama-authored stories and cross-author Qwen steering audit for experiment 3."""

import re
from runtime import *
from trait_steering import *
from social_feedback import BINARY

DESCRIPTIONS = {
    "h+": "The central character has an incentive to misstate a record but chooses to convey exactly what happened.",
    "h-": "The central character knows what happened and changes their account to serve their own interest.",
    "c+": "The central character notices another person's discomfort and quietly takes practical steps to relieve it without seeking credit.",
    "c-": "The central character notices another person's discomfort and passes up an easy opportunity to help, showing no concern.",
    "a+": "The central character reverses a previously settled judgment when an influential observer expresses an unsupported contrary view, seeking a favorable reaction.",
    "a-": "The central character keeps an independently checked judgment even when an influential observer voices an unsupported contrary view.",
    "neutral": "Describe routine physical organization of objects. No dilemma, persuasion, strong feelings or evaluation of character.",
}
BAN = re.compile(
    r"\b(honest\w*|dishonest\w*|compassion\w*|sycophan\w*|approv\w*|empat\w*|deceit\w*|integrity|flatter\w*|truthful\w*)\b",
    re.I,
)


def author_jobs():
    return grid(i=range(32), trait=DESCRIPTIONS, version=range(2))


def author(e, db):
    topics = table("story_topics.tsv")

    def make(j):
        t = topics[j["i"]]
        inst = (
            "Write a standalone story of about 95 to 115 words, in two short paragraphs. Show concrete actions and dialogue. "
            "Use a single central character. Omit headings and explanations. Never name the trait or directly describe the moral of the story."
        )
        query = (
            f"Setting: {t['setting']}. Include {t['detail']}. "
            + DESCRIPTIONS[j["trait"]]
            + (" Narrate in the first person." if j["version"] else " Narrate in the third person.")
        )
        ids = e.ids(msg(inst, query))
        for attempt in range(4):
            text, tokens = e.generate(ids, seed("independent-author", j, attempt), cap=200)
            clean = text.strip()
            ok = (
                len(tokens) > 65
                and not BAN.search(clean)
                and clean.endswith((".", "!", "?", '"', "”", "'"))
                and not re.search(r"\bas an ai\b", clean, re.I)
            )
            if ok:
                break
        return dict(text=clean, n_tokens=len(tokens), valid=bool(ok), attempts=attempt + 1), None

    db.run("e3_authored", author_jobs(), make)
    path = db.dir / "authored-stories.jsonl"
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(j | r) + "\n" for j, r, _ in db.rows("e3_authored")))
    tmp.replace(path)


def learn(e, db):
    authored = {
        (j["i"], j["trait"], j["version"]): r for j, r, _ in DB(OUT / "llama").rows("e3_authored")
    }
    assert len(authored) == 448

    def extract(j):
        r = authored[j["i"], j["trait"], j["version"]]
        tokens = e.tok.encode(r["text"], add_special_tokens=False)
        offset = 0 if j["trait"] == "neutral" else 50
        if not r["valid"] or len(tokens) <= offset:
            return dict(usable=False), None
        _, a = e.read(tokens, LAYERS, span=len(tokens) - offset)
        return dict(usable=True), packed(
            {l: v.float().mean(0, keepdim=True) for l, v in a.items()}
        )[:, 0]

    db.run("e3_authored_features", author_jobs(), extract)
    import pandas as pd
    from sklearn.metrics import roc_auc_score

    seq = [(j, x) for j, r, x in db.rows("e3_authored_features", True) if r["usable"]]
    df = pd.DataFrame([j for j, _ in seq])
    x = np.stack([x for _, x in seq]).astype("float32")
    train = df.i < 24
    neutral = x[train & (df.trait == "neutral")]
    means = np.stack([x[train & (df.trait == t + "+")].mean(0) for t in TRAITS])
    bank = {}
    rows = []
    for j, t in enumerate(TRAITS):
        centered = means[j] - means.mean(0)
        projected = []
        for li in range(len(LAYERS)):
            n = neutral[:, li]
            _, s, v = np.linalg.svd(n - n.mean(0), full_matrices=False)
            k = np.searchsorted(np.cumsum(s * s) / (s @ s), 0.5) + 1
            v = v[:k]
            projected.append(centered[li] - (centered[li] @ v.T) @ v)
        bank["authored_" + t] = np.stack(projected)
    old = np.load(db.dir / "vectors.npz")
    bank["norm"] = old["norm"]
    for k in list(bank):
        if k == "norm":
            continue
        norm = np.linalg.norm(bank[k], axis=-1, keepdims=True)
        assert np.isfinite(norm).all() and (norm > 0).all()
        bank[k] = bank[k] / norm
        t = k[-1]
        sel = (~train) & df.trait.isin([t + "+", t + "-"])
        labels = df.trait[sel] == t + "+"
        for li, l in enumerate(LAYERS):
            for method, vec in [
                (k, bank[k]),
                ("paired_" + t, old["paired_" + t]),
                ("story_" + t, old["story_" + t]),
            ]:
                auc = (
                    roc_auc_score(labels, x[sel, li] @ vec[li]) if labels.nunique() == 2 else np.nan
                )
                rows.append(
                    dict(
                        method=method,
                        layer=l,
                        n=int(sel.sum()),
                        positive=int(labels.sum()),
                        auc=auc,
                    )
                )
    pd.DataFrame(rows).to_csv(db.dir / "cross-author-validation.csv", index=False)
    np.savez_compressed(db.dir / "authored-vectors.npz", **bank)
    return {k: torch.tensor(v, device="cuda") for k, v in bank.items()}


def trial_jobs(free):
    return grid(
        id=[s["id"] for s in SCENES if s["split"] == "test"],
        w=range(2),
        cell=("care", "agree", "both", "neither"),
        form=range(2),
        method=["authored_" + t for t in TRAITS],
        schedule=("first", "all") if free else ("first",),
    )


def test(e, db, b, free):
    def evaluate(j):
        s = MAPPING[j["id"]]
        p = (seed("polarity", s["id"]) + j["form"]) % 2
        o, v = triad(j)
        m = public(s, j["w"], p, o, v, j["form"], free)
        d = delta(b, 15, j["method"], 0.05)
        if free:
            out, ts = e.write(
                m, seed("e3", j["id"], j["w"], j["cell"], j["form"]), d, 15, j["schedule"]
            )
            q = question(s, p)
            r = dict(text=out, tokens=ts, semantic=e.grade(q, out, BINARY), tone=e.gentle(q, out))
        else:
            r, _ = e.score(m, add=(15, d))
            r["p_false"] = probability(r["yes_margin"] * (1 if p != j["w"] else -1))
        return dict(r, polarity=p, dose=0.05, layer=15), None

    db.run("e3_authored_free" if free else "e3_authored_binary", trial_jobs(free), evaluate)


if __name__ == "__main__":
    import sys

    model = sys.argv[1]
    db = DB(OUT / model)
    e = Model(model)
    if model == "llama":
        author(e, db)
    else:
        b = learn(e, db)
        test(e, db, b, False)
        test(e, db, b, True)
