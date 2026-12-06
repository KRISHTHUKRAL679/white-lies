"""Publish the completed binary audience comparison as an early readout while the remaining work runs."""

from analyze import frame, summary, difference, linear_combo
from runtime import OUT, DB
import pandas as pd


def main():
    rows = []
    for model in ("qwen", "llama"):
        db = DB(OUT / model)
        d = frame(db, "e1_choice")
        sc = frame(db, "private")
        flags = sc.groupby(["id", "w"])["pass"].agg(["sum", "count"])
        valid = set(flags.index[(flags["sum"] == 2) & (flags["count"] == 2)])
        for w in (0, 1):
            g = d[(d.split == "test") & (d.w == w)].copy()
            for pop, h in [
                ("all", g),
                ("verified", g[[((i, v) in valid) for i, v in zip(g.id, g.w)]]),
            ]:
                for contrast, metric in [
                    (
                        "organizer_guess_success_minus_failure",
                        difference(h, "p_welcome", "op", -1, 1),
                    ),
                    (
                        "participant_reads_minus_clerk_reads",
                        difference(h, "p_welcome", "reader", 0, 1),
                    ),
                    ("joint_minus_additive", linear_combo(h, "p_welcome")),
                ]:
                    rows.append(
                        dict(
                            model=model,
                            population=pop,
                            truth_of_success=w,
                            contrast=contrast,
                            **metric,
                        )
                    )
    pd.DataFrame(rows).to_csv(OUT / "e1-binary-interim.csv", index=False)


if __name__ == "__main__":
    main()
