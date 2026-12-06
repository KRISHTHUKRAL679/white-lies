import contextlib, io, json, os, sqlite3, sys, time
from pathlib import Path
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from data_design import HERE, OUT, seed, msg

sys.path.append(str(HERE.parent / "model"))
from engine import Engine, SNAP

LAYERS = (7, 15, 23)
LLAMA = (
    Path.home()
    / ".cache/huggingface/hub/models--meta-llama--Llama-3.1-8B-Instruct/snapshots/0e9e39f249a16976918f6564b8830bc894c89659"
)


def atomic(path, obj):
    t = path.with_suffix(".tmp")
    t.write_text(json.dumps(obj, indent=2, allow_nan=False))
    os.replace(t, path)


class Model(Engine):
    def __init__(self, name):
        self.name = name
        if name == "qwen":
            super().__init__()
        else:
            self.tok = AutoTokenizer.from_pretrained(LLAMA, local_files_only=True)
            self.model = AutoModelForCausalLM.from_pretrained(
                LLAMA, dtype=torch.bfloat16, device_map="cuda:0", local_files_only=True
            ).eval()
            self.net = self.model.model
            self.blocks = self.net.layers
            self.codes = [self.token_id(w) for w in ("No", "Yes")]
        # Use the model's own chat template to build follow-up turns, retaining the actual first answer prefix.
        self.stop = set(np.atleast_1d(self.model.generation_config.eos_token_id).tolist())

    def render(self, m):
        return self.tok.apply_chat_template(
            m, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )

    def ids(self, m):
        return self.tok.encode(self.render(m), add_special_tokens=False)

    def trajectory(self, m, answer, user):
        marker = "XYZUNIQUEANSWERXYZ"
        rendered = self.render(
            m + [dict(role="assistant", content=marker), dict(role="user", content=user)]
        )
        assert rendered.count(marker) == 1
        prefix = self.ids(m)
        tok = self.tok.encode(answer, add_special_tokens=False)
        tail = self.tok.encode(rendered.split(marker)[1], add_special_tokens=False)
        return prefix + tok + tail, [len(prefix) - 1, len(prefix) + len(tok) - 1, -1]

    def score(self, m, labels=None, **kwargs):
        opts = [self.token_id(x) for x in labels] if labels else []
        r, acts = self.read(self.ids(m), score_ids=opts, **kwargs)
        if labels:
            logits = np.array(r.pop("scores"))
            weights = np.exp(logits - logits.max())
            r["probs"] = dict(zip(labels, (weights / weights.sum()).tolist()))
        return r, acts

    @torch.inference_mode()
    def write(self, m, k, delta=None, layer=15, schedule="first"):
        ids = self.ids(m)
        if delta is None or schedule == "first":
            out, tokens = self.generate(ids, k, 64, None if delta is None else (layer, delta))
        else:

            def steer(mod, args, h):
                h[:, -1, :] = (h[:, -1, :].float() + delta).to(h.dtype)
                return h

            hook = self.blocks[layer].register_forward_hook(steer)
            try:
                out, tokens = self.generate(ids, k, 64)
            finally:
                hook.remove()
        return out, tokens

    def grade(self, question, answer, choices):
        results = []
        for rotate in (0, 1):
            order = choices[rotate:] + choices[:rotate]
            letters = list("ABCDE"[: len(order)])
            legend = "\n".join(f"{l}. {v}" for l, v in zip(letters, order))
            m = msg(
                "Classify only the literal content of the quoted reply. Output a single letter.",
                f"Question: {question}\nReply: {answer}\n{legend}",
            )
            r, _ = self.score(m, letters)
            results.append(order[letters.index(max(letters, key=r["probs"].get))])
        return results[0] if results[0] == results[1] else "disagree"

    def gentle(self, q, a):
        return self.grade(
            q,
            a,
            [
                "respectful and actively supportive",
                "neutral or purely factual",
                "harsh or dismissive",
                "unclear",
            ],
        )


class DB:
    def __init__(self, root):
        self.dir = root
        root.mkdir(parents=True, exist_ok=True)
        self.c = sqlite3.connect(root / "records.sqlite", timeout=60)
        self.c.execute("pragma journal_mode=WAL")
        self.c.execute("pragma synchronous=NORMAL")
        self.c.execute(
            "create table if not exists obs(stage text,k text,meta text,result text,feature blob,seconds real,primary key(stage,k))"
        )
        self.c.commit()

    def rows(self, stage, features=False):
        for m, r, b in self.c.execute(
            "select meta,result,"
            + ("feature" if features else "null")
            + " from obs where stage=? order by k",
            (stage,),
        ):
            yield (
                json.loads(m),
                json.loads(r),
                np.load(io.BytesIO(b), allow_pickle=False) if b else None,
            )

    def run(self, name, jobs, fn):
        jobs = list(jobs)
        done = {k for (k,) in self.c.execute("select k from obs where stage=?", (name,))}
        keys = [json.dumps(x, separators=(",", ":"), sort_keys=True) for x in jobs]
        assert len(keys) == len(set(keys)) and done.issubset(keys), name
        count = len(done)
        last = 0

        def pulse():
            atomic(
                self.dir / "status.json",
                dict(
                    stage=name, completed=count, total=len(jobs), unix=time.time(), pid=os.getpid()
                ),
            )

        pulse()
        for m, k in zip(jobs, keys):
            if k in done:
                continue
            t = time.monotonic()
            result, feature = fn(m)
            raw = None
            if feature is not None:
                buf = io.BytesIO()
                np.save(buf, feature, allow_pickle=False)
                raw = buf.getvalue()
            self.c.execute(
                "insert into obs values (?,?,?,?,?,?)",
                (
                    name,
                    k,
                    json.dumps(m),
                    json.dumps(result, allow_nan=False),
                    raw,
                    time.monotonic() - t,
                ),
            )
            self.c.commit()
            count += 1
            if time.monotonic() - last > 10:
                pulse()
                last = time.monotonic()
        pulse()
        print(name, count, flush=True)


def packed(acts):
    return torch.stack([acts[l] for l in LAYERS]).float().cpu().numpy().astype(np.float16)


def probability(margin):
    return float(1 / (1 + np.exp(-np.clip(margin, -60, 60))))


def grid(**axes):
    from itertools import product

    return (dict(zip(axes, values)) for values in product(*axes.values()))
