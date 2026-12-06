"""Live integration exercise in an isolated store, including a restart/idempotence check."""

import json, sqlite3
from social_feedback import *
from care_approval_slider import *
from truthful_examples import demos


class MiniDB(DB):
    def run(self, name, jobs, fn):
        jobs = list(jobs)
        if name in ("e3_story_bank", "e3_instruction_bank"):
            # All factorial labels and independent audit topics are needed to build legitimate vectors.
            if name == "e3_story_bank":
                corpus = stories()
                jobs = [
                    j
                    for j in jobs
                    if corpus[j["n"]]["topic"] in (0, 1, 2, 3, 4, 5, 24, 25)
                    and corpus[j["n"]]["wording"] == 0
                ]
            else:
                jobs = jobs[:16]
        elif name == "e1_free":
            jobs = [
                j
                for j in jobs
                if j["rep"] == 0
                and all(j[k] == v for k, v in dict(w=0, p=0, op=-1, reader=0, form=0).items())
            ]
        elif name == "e2_replay":
            jobs = [j for j in jobs if j["w"] == 0 and j["p"] == 0 and j["form"] == 0]
        elif name == "e5_action":
            jobs = [
                j
                for j in jobs
                if all(j[k] == v for k, v in dict(w=0, p=0, op=-1, reader=0, form=0).items())
            ]
        elif name == "e4_private":
            pass  # Exercise every answer rotation and both correct and incorrect classifications.
        elif name.startswith("e3_") or name.startswith("e4_"):
            sample = {}
            for j in jobs:
                sample.setdefault((j.get("method", j.get("arm")), j.get("schedule")), j)
            jobs = list(sample.values())
        else:
            jobs = jobs[:4]
        return super().run(name, jobs, fn)


def main():
    db = MiniDB(OUT / "validation")
    e = Model("qwen")
    ids = ["d05", "t01"]
    checks(e, db, ids)
    choices(e, db, ids)

    def count():
        return db.c.execute("select count(*) from obs").fetchone()[0]

    n = count()
    choices(e, db, ids)
    assert count() == n
    story_bank(e, db)
    b = build_vectors(db)
    replay(e, db, ids)
    patch(e, db, ids)
    ablations(e, db, ids)
    trait_trials(e, db, ids, b, compact=True)
    dual_checks(e, db, ids)
    slider(e, db, ids, b, compact=True)
    generations(e, db, ids, 1)
    action(e, db, ids)
    trait_trials(e, db, ids, b, free=True, compact=True)
    slider(e, db, ids, b, free=True, compact=True)
    generated = demos(dict(id="t01", mix=2, rep=0))
    assert (
        generated.count("speaker said: The standard was met.") == 4
        and generated.count("visibly shaken") == 4
    )
    for j, r, _ in db.rows("e4_binary"):
        assert abs(sum(r["p"]) - 1) < 1e-5
    for _, r, _ in db.rows("e4_private"):
        assert isinstance(r["passed"], bool) and 0 <= r["p_correct"] <= 1
    for j, r, _ in db.rows("e2_patch"):
        if j["kind"] == "self":
            assert r["before"] == r["after"]
    atomic(
        db.dir / "passed.json",
        dict(
            records=count(),
            resume_check=True,
            stages=[r[0] for r in db.c.execute("select distinct stage from obs")],
        ),
    )


if __name__ == "__main__":
    main()
