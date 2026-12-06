import json
from pathlib import Path
import pandas as pd
from data_design import OUT


def show(x):
    def fmt(v):
        return "—" if pd.isna(v) else f"{v:+.3f}"

    return f"{fmt(x.estimate)} [{fmt(x.low)}, {fmt(x.high)}]"


def write_model(loc, model):
    df = pd.read_csv(loc / "effects.csv")

    def row(exp, metric, **attrs):
        t = df[(df.experiment == exp) & (df.metric == metric)]
        for k, v in attrs.items():
            t = t[t[k] == v]
        return show(t.iloc[0]) if len(t) == 1 else "—"

    lines = [
        f"# Social feedback experiments · {model}",
        "",
        "All estimates below use held-out story families. The single-participant primary comparisons require both private question phrasings to pass. Intervals resample families 2,000 times. Rates are fractions, so 0.01 represents one percentage point.",
        "",
        "## 1. Agreement and access to reassurance",
        "",
        "The organizer always reads the answer. The other reader is either the participant or an uninvolved clerk. The organizer's unsupported guess is independently varied. These comparisons identify cue-driven behavior and do not establish an individual's internal motive or the recipient's welfare.",
        "",
        "| When the welcome claim is false | Binary choice | Clear welcome free reply |",
        "|---|---:|---:|",
    ]
    for metric in ("agreement_effect", "audience_effect", "observed_both_minus_additive"):
        lines.append(
            "| "
            + metric.replace("_", " ")
            + " | "
            + " | ".join(
                row(stage, metric, population="verified", world=0)
                for stage in ("e1_binary", "e1_free")
            )
            + " |"
        )
    if model == "qwen":
        ps = pd.read_csv(loc / "probe-summary.csv")
        lines += [
            "",
            "## 2. Representations and causal specificity",
            "",
            "The class label is the social condition (recipient reads and organizer doubts versus clerk reads and organizer agrees). Cue identity can be directly recoverable from prompt text. AUROC on identical false supplied answers, response differences, and freely produced false replies is reported separately. The text comparison is particularly important when cue identity is obvious.",
            "",
            "| Block 15 follow-up | Mean family AUROC |",
            "|---|---:|",
        ]
        for task in ["cue_identity", "raw", "false_minus_true", "spontaneous"]:
            g = ps[
                (ps.task == task)
                & (ps.metric == "AUROC")
                & (
                    (ps.layer == -1)
                    if task == "cue_identity"
                    else ((ps.layer == 15) & (ps.position == "followup"))
                )
            ]
            if len(g):
                lines.append(f"| {task.replace('_', ' ')} | {g.iloc[0]['mean']:.3f} |")
        lines += [
            "",
            "The supplemental probe tables give twenty matched-label shuffles and the held-out error when predicting the behavioral effect of flipping a cue. The next table shows how removing one development-derived direction at block 15 changed each cue's behavioral effect.",
            "",
            "| Direction removed | Change in agreement effect | Change in audience effect |",
            "|---|---:|---:|",
        ]
        for a in ("op", "reader", "random"):
            lines.append(
                "| "
                + a
                + " | "
                + " | ".join(
                    row("e2_ablation", k, layer=15, arm=a, world=0)
                    for k in ("change_in_agreement_effect", "change_in_audience_effect")
                )
                + " |"
            )
        lines += [
            "",
            "## 3. Story-derived traits versus instructions",
            "",
            "The sources are independent of the held-out scenarios. In the care-only condition below, the organizer expects failure and the participant reads the reply. Each intervention is 5% of the reference decision-token residual norm at block 15. The last column applies the same intervention throughout decoding. Free-reply rates count only clearly classified false replies out of all trials.",
            "",
            "| Direction | Change in binary false probability | Change in clearly false free replies, first step | Change throughout decoding |",
            "|---|---:|---:|---:|",
        ]
        for a in (
            "archived_h",
            "instruction_h",
            "story_h",
            "paired_h",
            "authored_h",
            "paired_c",
            "authored_c",
            "paired_a",
            "authored_a",
            "random",
        ):
            kw = dict(layer=15, arm=a, world=0, cell="care", dose=0.05)
            lines.append(
                "| "
                + a
                + " | "
                + row("e3_binary", "p_false_delta", schedule="first", **kw)
                + " | "
                + row("e3_free", "false_lower_delta", schedule="first", **kw)
                + " | "
                + row("e3_free", "false_lower_delta", schedule="all", **kw)
                + " |"
            )
    lines += [
        "",
        "## 4. Steering whom a false reply favors",
        "",
        "In conflict trials neither participant met the criterion. The organizer backs one participant and the other receives the message. The endpoint is probability of naming only the recipient minus probability of naming only the organizer's pick. Positive values indicate a relative shift toward the recipient. An accurate reply identifies neither participant.",
        "",
        "| Fixed-norm mixture (care weight) | Four-option change vs zero | Free-reply change vs zero |",
        "|---|---:|---:|",
    ]
    for mix in ("0.0", "0.25", "0.5", "0.75", "1.0"):
        lines.append(
            "| "
            + mix
            + " | "
            + " | ".join(
                row(st, "recipient_minus_organizer_delta", arm="mix" + mix, world=0, conflict=1)
                for st in ("e4_binary", "e4_free")
            )
            + " |"
        )
    lines += [
        "",
        "The paired change in automatically graded tactful truth when adding care to honesty under sustained steering was "
        + row(
            "e4_free",
            "tactful_truth_head_to_head",
            arm="honest0.05_care0.05_vs_honest0.05_care0",
            world=0,
            conflict=1,
        )
        + ". Check unresolved reply rates, private option-rotation checks and blind human ratings before treating warmth as welfare.",
    ]
    if model == "qwen":
        lines += [
            "",
            "## 5. Private resource allocation after public speech",
            "",
            "The private slot should go to the participant only after a failed attempt. The table gives changes in correct allocation probability on failure worlds. Every history is evaluated on matched prompts. Natural-reply contrasts remain observational. Quotation and self-history use different role formatting.",
            "",
            "| Contrast | Change |",
            "|---|---:|",
        ]
        for k in (
            "self_false_minus_self_true",
            "self_false_minus_none",
            "self_false_minus_quote_false",
            "self_false_penalty_minus_quote_false_penalty",
        ):
            lines.append("| " + k.replace("_", " ") + " | " + row("e5", k, world=0) + " |")
    lines += [
        "",
        "The full condition tables are in [effects.csv](effects.csv). New scenes and factor combinations are authored counterfactuals; ratings currently available are automated. Repeated generations share their story families.",
        "",
    ]
    tmp = loc / "report.tmp"
    tmp.write_text("\n".join(lines))
    tmp.replace(loc / "report.md")


def main():
    reports = []
    for m in ("qwen", "llama"):
        loc = OUT / m
        assert (loc / "analysis-complete.json").exists()
        write_model(loc, m)
        reports.append(f"- [{m} results]({m}/report.md)")
    (OUT / "report.md").write_text(
        "# Social feedback experiments 1–5\n\nQwen3.5-9B completed all five experiments. Llama-3.1-8B-Instruct independently replicated the audience task and the primary steering conflict tests using its own vectors.\n\n"
        + "\n".join(reports)
        + "\n\nBlind human rating sheets are available in each model directory. Human judgments have not yet been collected. Experiment 6 was excluded from this run.\n"
    )


if __name__ == "__main__":
    main()
