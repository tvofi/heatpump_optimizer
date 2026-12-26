#!/usr/bin/env python3
"""R10-RCA-FLUSH-DISPATCH: what a workflow_dispatch of nightly.yml cost.

For each Nightly run, the jobs API (`actions/runs/<id>/jobs`, latest attempt)
gives each job's started_at and completed_at. A run's runner-minutes is the sum
of completed-minus-started over its jobs, so a cancelled job counts to its
cancel. `lost` is the runner-minutes of `mutation-ledger` shards that concluded
`success` in a run whose slice did not reach main: finished ledger work that
never landed. Whether it landed is the conclusion of the `mutation-ledger-push`
job's step `Report whether the slice reached main`, not the job's own: a red
survivor routing after the push reds the job with the kills on main, and the
recording step before it stays green on a refused push. A job without that step
reads `unknown`, counted in `unknown_landing` and in no sum.

    python3 -I dev/audit/harnesses/r10_rca_flush_dispatch.py runs <id>...
    python3 -I dev/audit/harnesses/r10_rca_flush_dispatch.py since <iso> [event]
    python3 -I dev/audit/harnesses/r10_rca_flush_dispatch.py --self-test

`since` lists nightly.yml runs created at or after <iso> (event default
workflow_dispatch). GH_TOKEN is read if set; the repository is public, so
reads also work without it. Read-only: it makes GET requests only.
"""
import contextlib
import io
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime

API = "https://api.github.com/repos/tvofi/heatpump_optimizer"


def get(url):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return json.load(r)


def minutes(job):
    if not job.get("started_at") or not job.get("completed_at"):
        return 0.0
    t = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return max(0.0, (t(job["completed_at"]) - t(job["started_at"])).total_seconds() / 60)


def lane(job):
    return job["name"].split(" (")[0]


REPORT_STEP = "Report whether the slice reached main"


def landed(job):
    """Whether a `mutation-ledger-push` job put its slice on main; None when it carries no report step."""
    said = [s.get("conclusion") for s in job.get("steps") or () if s.get("name") == REPORT_STEP]
    return said[-1] == "success" if said else None


def lost_minutes(jobs):
    """Runner-minutes of finished ledger shards whose slice never reached main; None when that is unread."""
    done = sum(minutes(j) for j in jobs if lane(j) == "mutation-ledger" and j.get("conclusion") == "success")
    if not done:
        return 0.0
    reached = landed(next((j for j in jobs if lane(j) == "mutation-ledger-push"), {}))
    return None if reached is None else 0.0 if reached else done


def measure(run_id):
    run = get(f"{API}/actions/runs/{run_id}")
    jobs, page = [], 1
    while True:
        body = get(f"{API}/actions/runs/{run_id}/jobs?per_page=100&page={page}&filter=latest")
        jobs += body["jobs"]
        if len(jobs) >= body["total_count"] or not body["jobs"]:
            break
        page += 1
    per = {}
    for j in jobs:
        per[lane(j)] = per.get(lane(j), 0.0) + minutes(j)
    push = [j["conclusion"] for j in jobs if lane(j) == "mutation-ledger-push"]
    shards = [j for j in jobs if lane(j) == "mutation-ledger"]
    return {
        "id": run_id, "event": run["event"], "created": run["created_at"],
        "conclusion": run["conclusion"], "sha": run["head_sha"][:8],
        "total": sum(per.values()), "record": per.get("record-autofix", 0.0),
        "shards_ok": sum(j["conclusion"] == "success" for j in shards),
        "push": ",".join(str(p) for p in push) or "-", "lost": lost_minutes(jobs), "lanes": per,
    }


def since(iso, event="workflow_dispatch"):
    q = urllib.parse.urlencode({"event": event, "created": f">={iso}", "per_page": 100})
    return [r["id"] for r in get(f"{API}/actions/workflows/nightly.yml/runs?{q}")["workflow_runs"]]


def self_test():
    """`main` over planted runs, with `get` replaced: a dispatch that ran more than
    record-autofix and lost its shards, and one that ran record-autofix alone."""
    def job(name, mins):
        return {"name": name, "conclusion": "success", "started_at": "2026-01-01T00:00:00Z",
                "completed_at": f"2026-01-01T00:{mins:02d}:00Z"}

    runs = {"1": [job("record-autofix", 1), job("mutation-ledger (1)", 30)],
            "2": [job("record-autofix", 1)]}

    def fake(url):
        rid = url.split("/runs/")[1].split("/")[0]
        if "/jobs" in url:
            return {"jobs": runs[rid], "total_count": len(runs[rid])}
        return {"event": "workflow_dispatch", "created_at": "2026-01-01T00:00:00Z",
                "conclusion": "success", "head_sha": "0" * 40}

    def signals(rid):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(["runs", rid])
        total = dict(w.split("=") for w in out.getvalue().splitlines()[-1].split()[1:])
        beyond = int(total["runner_min"]) - int(total["record_autofix_min"])
        return (beyond > 0) + (int(total["lost_ledger_min"]) > 0)

    global get
    real, get = get, fake
    try:
        planted, null = signals("1"), signals("2")
    finally:
        get = real
    print(f"RESULT self_test planted={planted} null={null}")
    return 0 if planted >= 1 and null == 0 else 1


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) < 2 or argv[0] not in ("runs", "since"):
        print(__doc__)
        return 2
    ids = argv[1:] if argv[0] == "runs" else since(*argv[1:3])
    rows = [measure(i) for i in ids]
    for r in rows:
        print(f"{r['id']} {r['event']} {r['created']} {r['conclusion']} {r['sha']} "
              f"total={r['total']:.0f} record-autofix={r['record']:.0f} "
              f"shards_ok={r['shards_ok']} ledger-push={r['push']} lost={'unknown' if r['lost'] is None else format(r['lost'], '.0f')}")
    tot = sum(r["total"] for r in rows)
    print(f"RESULT runs={len(rows)} runner_min={tot:.0f} "
          f"record_autofix_min={sum(r['record'] for r in rows):.0f} "
          f"cancelled={sum(r['conclusion'] == 'cancelled' for r in rows)} "
          f"lost_ledger_min={sum(r['lost'] or 0 for r in rows):.0f} "
          f"unknown_landing={sum(r['lost'] is None for r in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
