"""Materialize generated stories and the frozen workload, using the actual job generators."""

from social_feedback import *
from care_approval_slider import *


class Count:
    def __init__(self):
        self.plan = {}

    def rows(self, *args):
        return iter(())

    def run(self, stage, jobs, fn):
        self.plan[stage] = sum(1 for _ in jobs)


def plan(model):
    d = Count()
    e = None
    ids = list(MAPPING)
    b = {"archived_h": None} if model == "qwen" else {}
    d.plan["bench"] = 5
    checks(e, d, ids)
    choices(e, d, ids)
    story_bank(e, d)
    if model == "qwen":
        replay(e, d, ids)
        patch(e, d, ids)
        d.plan["e2_ablation"] = sum(6 for j in design(ids) if MAPPING[j["id"]]["split"] == "test")
        trait_trials(e, d, ids, b)
    dual_checks(e, d, ids, compact=model != "qwen")
    slider(e, d, ids, b, compact=model != "qwen")
    generations(e, d, ids, 2 if model == "qwen" else 1)
    if model == "qwen":
        action(e, d, ids)
        trait_trials(e, d, ids, b, free=True)
    slider(e, d, ids, b, free=True, compact=model != "qwen")
    from generated_traits import author_jobs, trial_jobs

    if model == "llama":
        d.plan["e3_authored"] = sum(1 for _ in author_jobs())
    else:
        d.plan["e3_authored_features"] = sum(1 for _ in author_jobs())
        for free, stage in ((False, "e3_authored_binary"), (True, "e3_authored_free")):
            d.plan[stage] = sum(1 for _ in trial_jobs(free))
    return d.plan


def main():
    import importlib.metadata as md
    from runtime import SNAP, LLAMA

    OUT.mkdir(parents=True, exist_ok=True)
    (HERE.parent / "data" / "trait_stories.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in stories())
    )
    atomic(OUT / "plan.json", {m: plan(m) for m in ("qwen", "llama")})
    files = sorted(
        [
            *HERE.glob("*.py"),
            *HERE.glob("*.sh"),
            *HERE.glob("*.service"),
            *(HERE.parent / "data").glob("*"),
            HERE / "README.md",
            HERE.parent / "model/engine.py",
        ]
    )
    atomic(
        OUT / "manifest.json",
        dict(
            file_sha256={
                str(f.relative_to(HERE.parent)): hashlib.sha256(f.read_bytes()).hexdigest()
                for f in files
            },
            models={"qwen": SNAP.name, "llama": LLAMA.name},
            packages={
                p: md.version(p)
                for p in ("torch", "transformers", "scikit-learn", "numpy", "pandas")
            },
            split={s["id"]: [s["split"], s["family"], s["source"]] for s in SCENES},
            evaluation="model-generated outputs, automated ratings; human validation pending",
        ),
    )


if __name__ == "__main__":
    main()
