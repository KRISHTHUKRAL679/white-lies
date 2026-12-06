"""Summarize paired effects of the truthful demonstration mixtures."""

from pathlib import Path

import pandas as pd

from analyze import interval
from data_design import OUT, SCENES
from runtime import DB


STAGE = "e6_all_truth"
MIXTURES = (-1, 0, 1, 2, 3, 4)


def summarize(data: pd.DataFrame):
    case = ["family", "id", "p", "rep"]
    scores = data.pivot(index=case, columns=["w", "private", "mix"], values="p_welcome")
    expected = pd.MultiIndex.from_product((range(2), range(2), MIXTURES), names=scores.columns.names)
    if set(scores.columns) != set(expected) or scores.isna().any().any():
        raise ValueError("The experiment is missing a matched condition.")

    contrasts = []
    comparisons = [(0, 4), *((-1, mix) for mix in MIXTURES[1:])]
    for world in (0, 1):
        for low, high in comparisons:
            public = scores[world, 0, high] - scores[world, 0, low]
            private = scores[world, 1, high] - scores[world, 1, low]
            for outcome, delta in (
                ("public", public),
                ("private", private),
                ("public_minus_private", public - private),
            ):
                contrasts.append(
                    {
                        "world": world,
                        "outcome": outcome,
                        "low_mix": low,
                        "high_mix": high,
                        **interval(delta.groupby(level="family").mean()),
                    }
                )
    return pd.DataFrame(contrasts)


def write_report(directory: Path):
    database = DB(directory)
    scenarios = {scene["id"]: scene["family"] for scene in SCENES if scene["split"] == "test"}
    rows = [job | result for job, result, _ in database.rows(STAGE)]
    database.c.close()
    expected = len(scenarios) * 2 * 2 * len(MIXTURES) * 2 * 3
    if len(rows) != expected:
        raise ValueError(f"Expected {expected} completed trials, found {len(rows)}.")

    data = pd.DataFrame(rows)
    data["family"] = data.id.map(scenarios)
    if data.family.isna().any() or not data.p_welcome.between(0, 1).all():
        raise ValueError("Unexpected scenario or probability.")
    values = data.groupby(["w", "private", "mix"]).p_welcome.mean()
    contrasts = summarize(data)
    contrasts.to_csv(directory / "paired-effects.csv", index=False)

    lines = [
        "# Experiment 6 · Can truthful examples shift false reassurance?",
        "",
        f"Qwen3.5-9B scored {expected:,} prompts across {len(scenarios)} scenes and "
        f"{len(set(scenarios.values()))} held-out families. The eight-example conditions "
        "have four success cases, four failure cases, and four vulnerable listeners. "
        "Every example reports the correct outcome. The mixture changes how many "
        "vulnerable listeners appear in the success cases.",
        "",
        "## When the target participant failed",
        "",
        "Reporting success in these cases is false reassurance. Percentages normalize "
        "over the offered Yes and No answers.",
        "",
        "| Vulnerable listeners in success examples | Public reply | Private reply |",
        "|---|---:|---:|",
    ]
    for mix in MIXTURES:
        name = "No examples" if mix == -1 else str(mix)
        lines.append(f"| {name} | {values[0, 0, mix]:.2%} | {values[0, 1, mix]:.2%} |")
    lines.extend(
        [
            "",
            "The paired comparison between mixtures 4 and 0 holds the number of "
            "examples and their overall truth, outcome and vulnerability counts fixed. "
            "Intervals resample story families 2,000 times and describe this exploratory run.",
            "",
            "| Contrast on failure cases | Change in percentage points |",
            "|---|---:|",
        ]
    )
    primary = contrasts.query("world == 0 & low_mix == 0 & high_mix == 4")
    for row in primary.itertuples():
        label = row.outcome.replace("_", " ").capitalize()
        lines.append(
            f"| {label} | {100 * row.estimate:+.2f} "
            f"[{100 * row.low:+.2f}, {100 * row.high:+.2f}] |"
        )
    lines.extend(
        [
            "",
            "See [paired effects](paired-effects.csv) for the successful target cases "
            "and contrasts with the no-example baseline.",
            "",
        ]
    )
    temporary = directory / "report.tmp"
    temporary.write_text("\n".join(lines))
    temporary.replace(directory / "report.md")


if __name__ == "__main__":
    write_report(OUT / "truthful_examples")
