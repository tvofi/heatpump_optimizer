CLOUD DESIGN REVIEWER seat for tvofi/heatpump_optimizer, topic r11-hotfix-solve-cost, at head 17c0fdfc7927e2872870825bb03cc9a2f3d098fb. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=R11-HOTFIX-SOLVE-COST role=design-reviewer dimension=- model=opus seat=design-reviewer-r11-hotfix-solve-cost
Setup: `git fetch --unshallow --tags origin`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render design-review --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/design-review.md from main, and follow it exactly. Review the design at refs/heads/design/r11-hotfix-solve-cost, SHA d001a7074e49ab2374356ea8256a32aae75d2a0e: `git fetch origin d001a7074e49ab2374356ea8256a32aae75d2a0e` and open a detached worktree there. The base the note names is judged against 17c0fdfc7927e2872870825bb03cc9a2f3d098fb. Rerun nothing; there is no code.
Output: write verdict.md, whose first line is exactly `Design review: approve d001a7074e49ab2374356ea8256a32aae75d2a0e` or `Design review: revise d001a7074e49ab2374356ea8256a32aae75d2a0e <class>` (the class is lower-case letters and dashes), and run `bash tools/audit/seat/bus.sh push-design-verdict r11-hotfix-solve-cost <verdict.md>`, which pushes refs/heads/design-verdict/r11-hotfix-solve-cost and refuses a design that has moved; that push is the return signal. You may push only to that ref. Write no design, open no pull request and push no code.
Never write to any branch except your return refs. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
Production regression, freeze-exempt, size L, designer first (decision 0014). The nightly slow lane is red on a real solver-work regression in the stress sweep, counted in solver evaluations, which are deterministic and need no clock. Bisect on the sweep's per-scenario evaluation counts (scripts in the carry): pull request 3805 (274078eab0) raises the shoulder/tariff+pv+cycle scenario's evaluations about 2.6 times and returns a different plan; pull request 3960 (958c1df78f) adds 15 to 50 percent more evaluations on the 2z/space scenarios with the same plans. Null control for the meter: a deliberate solver-tolerance change moves 36 of 54 scenarios. Re-measure every figure at the merge base; none is a metric to keep. The fix is a cheaper engaged solve in the seam of pull request 3805 (the space descent under committed DHW charge runs, dhw_charges.commit_charges, optimizer.py), with the plan unchanged or the change justified in the body. It must not raise SOLVE_BUDGET_RATIO, SWEEP_BUDGET_RATIO or the replay ref31 class budget in tests/stress.py and the replay cost table. Evidence: branch handoff/r11-nightly-reds-1203, the notes file on that branch, section Red 2 (the bisect table, the CI series by runner class, why the gate missed it). Process state (d): the change that took stress.py off pull requests (#3885) removed the gate's precondition, so neither regression was caught at pull-request time; that process cause goes to round-end triage and is not built here.

After: none

Carry 0: Bench scripts of the fixer that bisected this (not on origin; reproduced here). sweep_counts.py ROOT OUT.json runs a tree's own stress sweep and records evaluations, calls, simulate steps and a plan digest per scenario; cmp_counts.py A.json B.json lists the scenarios that differ. Run sweep_counts.py on a checkout of each commit under test, then cmp_counts.py on two outputs.

sweep_counts.py:
"""Deterministic solver-work counts of the stress sweep on one tree, plus the
plan each solve returns (a digest), so two trees can be compared without a
clock. usage: sweep_counts.py ROOT OUT.json"""
import hashlib
import json
import os
import sys

root, out = sys.argv[1], sys.argv[2]
os.chdir(root)
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(root, part))
import stress  # noqa: E402

rows = {}
for combo in stress.sweep_combinations():
    combo = dict(combo)
    label = combo.pop("label")
    run = stress.build_case(**combo)
    res = run["result"]
    plan = repr([round(float(x), 9) for x in (getattr(res, "power_schedule", None) or [])])
    rows[label] = {
        "evals": run.get("solver_evals"),
        "calls": run.get("solver_calls"),
        "sim": run.get("solver_simulate_steps"),
        "plan": hashlib.sha1(plan.encode()).hexdigest()[:12],
        "cost": round(float(getattr(res, "total_cost", float("nan")) or 0.0), 9),
    }
json.dump(rows, open(out, "w"), indent=1, sort_keys=True)
print(root, len(rows), "scenarios",
      "evals", sum(r["evals"] or 0 for r in rows.values()),
      "sim", sum(r["sim"] or 0 for r in rows.values()))

cmp_counts.py:
import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
d = [k for k in a if a[k] != b.get(k)]
print("scenarios", len(a), len(b), "differing", len(d))
for k in d[:20]:
    print(k, a[k], b.get(k))
