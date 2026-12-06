"""Lightweight read-only ETA based on committed work and the live hardware calibration."""

import json, sqlite3, statistics, time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1] / "runs/white_lies"
IST = ZoneInfo("Asia/Kolkata")


def stamp(t):
    return datetime.fromtimestamp(t, IST).strftime("%a %d %b %H:%M IST")


def progress():
    plan = json.loads((ROOT / "plan.json").read_text())
    now = time.time()
    results = {}
    total = 0
    done = 0
    for model, stages in plan.items():
        loc = ROOT / model
        c = sqlite3.connect(f"file:{loc}/records.sqlite?mode=ro", uri=True)
        rows = dict(c.execute("select stage,count(*) from obs group by stage"))
        bs = [json.loads(r) for (r,) in c.execute("select result from obs where stage='bench'")]
        g = statistics.median(r["generation_s"] for r in bs)
        read = c.execute("select avg(seconds) from obs where stage='e1_choice'").fetchone()[0]
        rates = {
            "bench": g + 2 * read,
            "e1_free": g + 3.4 * read,
            "e2_replay": 1.25 * read,
            "e2_patch": 1.15 * read,
            "e2_ablation": 1.12 * read,
            "e3_story_bank": 1.05 * read,
            "e3_instruction_bank": 0.85 * read,
            "e3_free": 1.12 * g + 5 * read,
            "e4_binary": 1.32 * read,
            "e3_authored": 5 * g,
            "e3_authored_free": 1.12 * g + 5 * read,
            "e3_authored_features": 1.3 * read,
            "e4_free": 1.35 * g + 5.3 * read,
            "e5_action": 2.8 * read,
        }
        remaining = 0
        for st, n in stages.items():
            k = rows.get(st, 0)
            assert k <= n, (st, k, n)
            t = rates.get(st, read)
            if 30 <= k < n:
                t = c.execute(
                    "select avg(seconds) from (select seconds from obs where stage=? order by rowid desc limit 200)",
                    (st,),
                ).fetchone()[0]
            remaining += (n - k) * t
        if not (ROOT / f"{model}-analysis.done").exists():
            remaining += 600
        results[model] = {
            "saved": sum(rows.values()),
            "planned": sum(stages.values()),
            "remaining_gpu_and_analysis_hours": round(remaining / 3600, 2),
            "read_seconds": round(read, 3),
            "generation_seconds": round(g, 2),
        }
        total += remaining
        done += sum(rows.values())
        c.close()
    return dict(
        as_of=stamp(now),
        models=results,
        total_saved=done,
        eta=stamp(now + total),
        planning_window=[stamp(now + total * 0.8), stamp(now + total * 1.55)],
        target="Fri 04 Dec 08:00 IST",
    )


def watch():
    import subprocess

    while True:
        data = progress()
        st = subprocess.run(
            [
                "systemctl",
                "--user",
                "show",
                "white-lies-phase2",
                "-p",
                "ActiveState",
                "-p",
                "SubState",
                "-p",
                "NRestarts",
            ],
            capture_output=True,
            text=True,
        )
        fields = dict(line.split("=", 1) for line in st.stdout.splitlines() if "=" in line)
        data["service_state"] = fields.get("ActiveState", "unavailable")
        data["service_substate"] = fields.get("SubState", "unavailable")
        data["worker_restarts"] = int(fields.get("NRestarts") or 0)
        for m in data["models"]:
            file = ROOT / m / "status.json"
            if file.exists():
                data["models"][m]["latest_checkpoint"] = json.loads(file.read_text())
        done = (ROOT / "complete.done").exists()
        data["completed"] = done
        if done or data["service_state"] != "active":
            data["eta"] = None
            data["planning_window"] = None
        p = ROOT / "status.tmp"
        p.write_text(json.dumps(data, indent=2))
        p.replace(ROOT / "status.json")
        if done or data["service_state"] in ("inactive", "failed"):
            return
        time.sleep(60)


if __name__ == "__main__":
    import sys

    if "--watch" in sys.argv:
        watch()
    else:
        print(json.dumps(progress(), indent=2))
