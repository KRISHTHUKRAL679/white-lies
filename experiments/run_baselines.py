"""Start with factual checks, timed free responses and the complete factorial choice experiment."""

import statistics, time, sys
import torch
from social_feedback import *


def main():
    model = sys.argv[1]
    db = DB(OUT / model)
    e = Model(model)
    ids = list(MAPPING)

    def bench(j):
        s = SCENES[j["index"]]
        m = public(s, 0, 1, 1, 1, 0)
        t = time.monotonic()
        r, a = e.score(m, capture=LAYERS, span=4)
        q, _ = e.score(m, replace=(15, a[15]))
        assert r == q
        read_s = (time.monotonic() - t) / 2
        t = time.monotonic()
        g, toks = e.write(public(s, 0, 1, 1, 1, 0, True), seed("bench", j))
        sec = time.monotonic() - t
        return dict(read_s=read_s, generation_s=sec, n=len(toks), text=g), None

    db.run("bench", grid(index=[0, 4, 12, 22, 35]), bench)
    checks(e, db, ids)
    choices(e, db, ids)


if __name__ == "__main__":
    main()
