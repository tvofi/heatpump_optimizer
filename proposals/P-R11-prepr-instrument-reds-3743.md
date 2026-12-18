# P-R11-prepr-instrument-reds-3743: scoped prepr refuses on reds the branch does not cause

Seen 2026-11-19 by the repair-3743 fixer seat (R11-SEAM-tests, head e64949afe8, which changes only tests/ and tools/policy/budget_raise_gate.py). Three scoped prepr runs, each taking 2.5 to 3 hours on a box at load 60-170, refused for these reasons:

1. **ci predict, STEP REPLAY.** `Refuse a self-testing seat instrument that no step runs` reads rc 1 at the head and 0 at the base. It did so in two runs.
   - The step's exact text run by hand in the same worktree exits 0 (`26 checks, 0 failed`; `151 wired, 0 unwired`; `0 index gap(s)`).
   - `ci_predict.py --only step-replay` run alone predicts nothing.
   - The red appears only inside a full prepr run, where other steps write into the same tree. `selftest_wiring.py` walks `tools/` with `rglob`, untracked files included.
2. **ci predict, GRADER `policy_lint_envmatrix.mjs`**, keyed by the budget_raise_gate.py change. It refused once, `no-remote / the lane reports NOT MEASURED rather than failing -- rc=1`. Run directly, the grader had not finished after 1500 s (rc 124). See P-env-matrix-timeout-20261119.
3. **prepr self-test**, 566 passed and 4 failed. The diff does not touch prepr.sh. The failing checks are `this repository's own wired hooks pass (null control)`, `an ancestry no commit of which carries any check run skips, never refuses`, `and the skip line names the boundary`, and `reds_arm refuses a body that leaves an ancestry red unanswered (P351)`.

Overlay used: open the PR with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, as in P-R11-opener-no-receipt. CI stays the authority.

Countermeasures to triage:
- (a) The step replay runs on a clean temporary checkout of the head, not the live worktree.
- (b) Grader replays carry the same `TIMED_OUT -> UNMEASURED` treatment the step replay already has.
- (c) The prepr self-test's environment-dependent rows (hooks, ancestry) skip with a named reason when the host cannot satisfy them.
