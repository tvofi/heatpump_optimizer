#!/usr/bin/env python3
"""Carry 2 of R11-CARRY-MERGE-TRAIN (part C's build condition): how many gate
re-runs `tools/ci/gate.py` `refresh` posted at a gate job that had already
started after the event the refreshing run answers.

WHY IT EXISTS. The design builds part C only if this count is above zero in the
window; M2's run counts do not attribute a re-run to `refresh` (the sweep and
the bot dispatches also re-run gates). This reads attribution from `refresh`'s
own log: each `RERUN run <id> gate job <job>` line its step printed in a
`cancel-superseded` job, the job that carries the step.

RULE. Per ci.yml run X created in [--since, --until] with event pull_request
or pull_request_review, every attempt's `cancel-superseded` job log is read;
each RERUN line names the gate job re-run, whose `started_at` is read. The
event instant is X's `created_at` (a re-run attempt of X answers the same
event). A re-run is COVERING when that gate job started at or after the event
instant: it already judged a state that included the event.

NULL CONTROL. `--self-test` drives `classify` on a gate started before the
event (not covering) and one started after (covering); a perturbation that
swaps the comparison reads both wrong.

Usage: refresh_covering_reruns.py --repo tvofi/heatpump_optimizer
         --since 2026-11-28T16:43:18Z --until 2026-12-02T14:17:31Z
       refresh_covering_reruns.py --self-test
Prints the logs read, RERUN lines found, covering and not-covering counts.
"""
import argparse
import json
import re
import subprocess
import sys

RERUN = re.compile(r"RERUN run (\d+) gate job (\d+): HTTP")


def gh(path: str, raw: bool = False):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if r.returncode:
        return None
    return r.stdout if raw else json.loads(r.stdout)


def classify(event_at: str, gate_started_at: str) -> str:
    """ISO-8601 Z strings compare lexically; covering when the gate started at or after the event."""
    return "covering" if gate_started_at >= event_at else "stale"


def runs(repo: str, since: str, until: str) -> list:
    out, page = [], 1
    while True:
        d = gh(f"repos/{repo}/actions/workflows/ci.yml/runs?created={since[:10]}..{until[:10]}&per_page=100&page={page}")
        if not d or not d.get("workflow_runs"):
            return out
        out += [r for r in d["workflow_runs"] if since <= r["created_at"] <= until]
        page += 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        ok = (classify("2026-12-01T10:00:00Z", "2026-12-01T09:59:00Z") == "stale"
              and classify("2026-12-01T10:00:00Z", "2026-12-01T10:00:30Z") == "covering"
              and RERUN.findall("2026 RERUN run 12 gate job 34: HTTP 201\nFAIL rerun run 5 gate job 6: HTTP 403")
              == [("12", "34")])
        print(f"self-test: {'ok' if ok else 'FAIL'}")
        return 0 if ok else 1
    xs = [r for r in runs(a.repo, a.since, a.until) if r["event"] in ("pull_request", "pull_request_review")]
    logs = unread = 0
    counts = {"covering": 0, "stale": 0, "unread-gate": 0}
    for x in xs:
        jobs = gh(f"repos/{a.repo}/actions/runs/{x['id']}/jobs?filter=all&per_page=100") or {}
        for j in jobs.get("jobs", []):
            if j["name"] != "cancel-superseded" or j.get("conclusion") in (None, "skipped"):
                continue
            log = gh(f"repos/{a.repo}/actions/jobs/{j['id']}/logs", raw=True)
            if log is None:
                unread += 1
                continue
            logs += 1
            for run_id, job_id in RERUN.findall(log):
                g = gh(f"repos/{a.repo}/actions/jobs/{job_id}")
                if not g or not g.get("started_at"):
                    counts["unread-gate"] += 1
                    continue
                c = classify(x["created_at"], g["started_at"])
                counts[c] += 1
                if c == "covering":
                    print(f"COVERING run {x['id']} ({x['event']}, created {x['created_at']}) re-ran run {run_id} "
                          f"gate job {job_id} started {g['started_at']}")
    print(f"runs read: {len(xs)} (pull_request + pull_request_review, {a.since}..{a.until})")
    print(f"cancel-superseded logs read: {logs}; unreadable: {unread}")
    print(f"refresh re-runs: covering={counts['covering']} stale={counts['stale']} "
          f"gate-unread={counts['unread-gate']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
