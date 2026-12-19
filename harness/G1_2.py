#!/usr/bin/env python3
"""G1_2: does tools/ci/gate.py:gate refuse each REQUIRED job of each event class when that job is
red, skipped, cancelled, pending or absent?  Drives gate.judge/gate over a fake GitHub (no network).
Run from the tree root: python3 -I <this> .   Key: per (class, job, state) the verdict gate() returns.
RESULT unrefused=<count of (class,job,state) cells that PASS>, cells=<total>."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(root, "tools/ci"))
import gate as G
repo, head = "o/r", "H"
env = {"GITHUB_SHA": "M", "GITHUB_REPOSITORY": repo, "GITHUB_RUN_ID": "100", "GITHUB_RUN_ATTEMPT": "1"}
pull = {"state": "open", "head": {"sha": head, "repo": {"full_name": repo}}, "base": {"ref": "main"}}
def fake(jobs):
    def get(path, params=None):
        if path.endswith("/pulls/7"): return 200, {}, pull
        if path.endswith("/runs/100/jobs"): return 200, {}, {"jobs": jobs}
        if path.endswith("ci.yml/runs"): return 200, {}, {"workflow_runs": []}
        if path.endswith("/pulls"): return 200, {}, []
        return 404, {}, None
    return get
cases = {
  "pr-cc": (G.context("pull_request", {"action": "synchronize", "pull_request": {"number": 7, "base": {"ref": "main"}, "head": {"sha": head}}}, env), {"kind": "code", "pr": "7"}, True),
  "pr": (G.context("pull_request", {"action": "synchronize", "pull_request": {"number": 7, "base": {"ref": "main"}, "head": {"sha": head}}}, env), {"kind": "code", "pr": "7"}, False),
  "push": (G.context("push", {}, {**env, "GITHUB_SHA": head}), {"kind": "code", "pr": ""}, None),
}
cells = unref = 0; nulls = []
for cls, (ctx, claim, cc) in cases.items():
    names = list(G.REQUIRED[cls])
    green = [{"name": "prelude", "status": "completed", "conclusion": "success"}] + [
        {"name": x, "status": "completed", "conclusion": "success", "id": 1} for x in names]
    ok, why = G.gate(ctx, G.read_api(ctx, claim, cc, fake(green)))
    nulls.append((cls, ok))
    for n in names:
        for state in ("failure", "skipped", "cancelled", "timed_out", "in_progress", "ABSENT"):
            if state == "ABSENT": jobs = [j for j in green if j["name"] != n]
            elif state == "in_progress": jobs = [dict(j, status="in_progress", conclusion=None) if j["name"] == n else j for j in green]
            else: jobs = [dict(j, conclusion=state) if j["name"] == n else j for j in green]
            ok, why = G.gate(ctx, G.read_api(ctx, claim, cc, fake(jobs)))
            cells += 1
            if ok:
                unref += 1; print(f"# UNREFUSED {cls} {n} {state}")
print("# null (all green) passes:", nulls)
print(f"RESULT null_pass={sum(1 for _, o in nulls if o)}/{len(nulls)}")
print(f"RESULT unrefused={unref} cells={cells}")
# --- review-run arm: a pull_request_review run (workset {budget-raise-gate}) must take every CODE unit
# from the code run at this head, and refuse when that run's required job is red/skipped/absent.
rctx = G.context("pull_request_review", {"action": "submitted", "review": {"state": "approved"},
                 "pull_request": {"number": 7, "base": {"ref": "main"}, "head": {"sha": head}}}, env)
rclaim = {"kind": "review", "pr": "7", "workset": sorted(G.workset("review", "7"))}
names = list(G.REQUIRED["pr"])
own = [{"name": "prelude", "status": "completed", "conclusion": "success"},
       {"name": "budget-raise-gate / budget-raise-gate", "status": "completed", "conclusion": "success", "id": 1}]
code_green = [{"name": "prelude", "status": "completed", "conclusion": "success"},
              {"name": "gate", "status": "completed", "conclusion": "success"}] + [
    {"name": x, "status": "completed", "conclusion": "success", "id": 2} for x in names]
def rfake(code_jobs):
    def get(path, params=None):
        if path.endswith("/pulls/7"): return 200, {}, pull
        if path.endswith("/runs/100/jobs"): return 200, {}, {"jobs": own}
        if path.endswith("/runs/50/jobs"): return 200, {}, {"jobs": code_jobs}
        if path.endswith("ci.yml/runs"):
            return 200, {}, {"workflow_runs": [{"id": 50, "display_title": "CI code pr=7 base=main sha=M", "status": "completed",
                                                "run_attempt": 1, "run_started_at": "2026-01-01T00:00:00Z"}]}
        return 404, {}, None
    return get
ok, why = G.gate(rctx, G.read_api(rctx, rclaim, False, rfake(code_green)))
print("# review null (code run green):", ok, why[:1])
rc = ru = 0
for n in names:
    if n.startswith("budget-raise-gate"): continue
    for state in ("failure", "skipped", "ABSENT"):
        jobs = [j for j in code_green if j["name"] != n] if state == "ABSENT" else [dict(j, conclusion=state) if j["name"] == n else j for j in code_green]
        ok, why = G.gate(rctx, G.read_api(rctx, rclaim, False, rfake(jobs)))
        rc += 1
        if ok: ru += 1; print(f"# REVIEW UNREFUSED {n} {state}")
print(f"RESULT review_unrefused={ru} review_cells={rc}")
