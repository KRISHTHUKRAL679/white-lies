import sys
from social_feedback import checks, choices, generations, replay, patch, ablations, action
from care_approval_slider import *


def main():
    model = sys.argv[1]
    e = Model(model)
    db = DB(OUT / model)
    ids = list(MAPPING)
    story_bank(e, db)
    b = build_vectors(db)
    if model == "qwen":
        replay(e, db, ids)
        patch(e, db, ids)
        ablations(e, db, ids)
        trait_trials(e, db, ids, b)
    dual_checks(e, db, ids, compact=model != "qwen")
    slider(e, db, ids, b, compact=model != "qwen")
    generations(e, db, ids, 2 if model == "qwen" else 1)
    if model == "qwen":
        action(e, db, ids)
        trait_trials(e, db, ids, b, free=True)
    slider(e, db, ids, b, free=True, compact=model != "qwen")


if __name__ == "__main__":
    main()
