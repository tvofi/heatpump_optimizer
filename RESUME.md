# RESUME: #4163 fixer, features.py freeze red (seat moved to cloud by cap)

Base: PR head 304e09dda0 merged in (merge 1f6f1d61a4); fix commit d2263f9da9. Delete this RESUME.md before the handoff.

## Done
- D1-s1-02 block (74 lines) moved out of tests/features.py into new seam script tests/features_cycle.py.
  `features_freeze.py --seam` names its home `cycle` (no production module but const/package), so no existing seam script can hold it.
  tests/features.py is byte-identical to merge base 78efa66b59 (106382 lines, cap 106383).
- Wired per the freeze docstring and precedent 79c31bf5f8 (features_actuation.py): tests/run.sh run line, case_select.SCRIPTS entry,
  closures.json via `derive_closures.sh --single tests/features_cycle.py` (120 files), ci_budgets.json script_runs_per_push 68->70,
  script_runs_full_case_pr 80->82 with reason (and in the commit message). This is a RAISE: mandate 6893738184 approval is the orchestrator's.

## Measured
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: ALL 3 PASSED. Null: merge-base tests/harness.py -> 3 of 3 FAILED, rc 1.
- `features_freeze.py --check`: HOLDS (0 refusals).
- `mutant_run.py --probe --diff <mb>...HEAD --spec <7 hand mutants of body> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_cycle.py'`: 7 of 7 PROOF
  (fifo-pop, no-await-tasks, not-eager [old `asyncio.Task(job, eager_start=True)`], setup-skips-on-unload, authfailed-not-caught,
  state-swap [old `entry.state = (ConfigEntryState.SETUP_RETRY`], unload-skips-processing).
- `tests/closure.py select`: MODE: FULL (run.sh/case_select are gate files; as precedent).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Replay cycle_cost (owner-2026-10-30-away cpu_ratio 593.3 vs 589.7): not the PR's. The PR's tests/replay.py hunks touch only KERNEL_ARMS,
  kernel_routes/kernel_checks/kernel_verdicts and the --kernel-checks flag; the CI `replay` job runs plain `python3 tests/replay.py`
  (run_fixture path, unchanged), and replay.py imports nothing from harness.py. Replay is unrequired (HPO_JOB_GRADES: nothing). Runner noise.

## Left
1. tests/entities.py full run (was in progress, unfinished) - or leave to CI.
2. `tools/audit/archscore/score.py --diff <mb>` for dS (unfinished).
3. Body (handoff-body tip b13193cf43): update `## Head`, Mutation proof killing check -> tests/features_cycle.py with the 7 PROOF lines,
   Figures (freeze HOLDS, features.py identical to base, MODE FULL), `## Red checks` (fast 2/4 freeze red at c2a16757c4 repaired; replay noise;
   nightly-status main's), and add `## Raise justification` with `Payments tried: ...` (raise freeze `lines` instead = grows the frozen file;
   net-out in features.py = deleting working checks; an existing seam script = refused, home is cycle) and `Architecture score: dS <n> <IMPROVES|NULL|WORSENS>`.
4. Scoped prepr (PREPR_SKIP_CLOSURES=1), then push code head to handoff/r11-reintake-test-barriers and body via body_push.sh.
