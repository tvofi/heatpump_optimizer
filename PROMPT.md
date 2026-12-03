CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-hotfix-solve-cost, at head 3a4380aad6893dd9728a72156283824f0da30d71. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=R11-HOTFIX-SOLVE-COST role=fixer dimension=- model=opus seat=fixer-r11-hotfix-solve-cost
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch 3a4380aad6893dd9728a72156283824f0da30d71 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-hotfix-solve-cost before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-hotfix-solve-cost, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). If you must stop on a question, first push `BLOCKED.md` with a `Question:` line to refs/heads/handoff-wip/r11-hotfix-solve-cost, even with no code. Then push the code to refs/heads/handoff/r11-hotfix-solve-cost, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-hotfix-solve-cost <body.md>`, which pushes refs/heads/handoff-body/r11-hotfix-solve-cost; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-hotfix-solve-cost`. When body_push.sh exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-hotfix-solve-cost and stop; the relay folds the carries and re-runs body_push.sh. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-hotfix-solve-cost and refs/heads/handoff-wip/r11-hotfix-solve-cost-body. Never work around a hook or a refusal; report it in your result instead.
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


Valid `Carry:` targets (live consumers of R11-HOTFIX-SOLVE-COST: groups after it or sharing its files): R11-CLOSEOUT-CLEANUP, R11-OUTSIDE-START-APPROACH, R11-OUTSIDE-DHW-SHORT-CHARGE, R11-OUTSIDE-HYBRID-SOURCE, R11-OWNER-WOOD-COST-SAVING, R11-SEAM-solver-coopt, R11-RECUT-cop-ask-band

Approved design (decision 0014): design.md at 344738bb57a073655b6ef0d41d265780d5548884, the design/r11-hotfix-solve-cost tip (`git fetch origin 344738bb57a073655b6ef0d41d265780d5548884 && git show 344738bb57a073655b6ef0d41d265780d5548884:design.md`).
