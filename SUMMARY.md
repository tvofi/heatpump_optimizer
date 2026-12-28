# r12-post1500-w3-hotfix-runner-calibrated-limits-and-redos (nonce 49bfdc79)

- Base (`origin/main`): `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- Handoff head: `11731e3db048007b8f37828df842173a33dd9cc6`
- Handoff ref: `refs/heads/handoff/r12-hotfix-runner-calibrated-limits-and-redos`
- Body ref: `refs/heads/handoff-body/r12-hotfix-runner-calibrated-limits-and-redos`

## Scope and verification

1. `tests/stress.py` + `tests/stress_budgets.json`:
   - Added optional per-row `blas_ratios` selected by live OpenBLAS/threadpoolctl arch (`live_blas_arch`, `scenario_recorded_ratio`, `budget_table_problems` validation).
   - Unchanged: `SCENARIO_BUDGET_FACTOR=3.0`, `SCENARIO_STALE_FACTOR=3.5`, `SCENARIO_WORK_FACTOR=1.80`, `SCENARIO_KERNEL_FACTOR=1.80`, SkylakeX `ratio` (`69.09`, `70.67`).
   - Recorded measured Haswell ratios on clean `5316ce3584` (`OPENBLAS_CORETYPE=Haswell OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`): `winter/tariff+cycle` `229.15` (`3.32x`), `winter/tariff+pv+cycle` `233.1` (`3.30x`).
   - Dual-arch proof passed in both directions (null + over + stale + cross-arch) on both `OPENBLAS_CORETYPE=SkylakeX` and `Haswell`.
   - `budget_raise_gate.py file_raises` flags both new `blas_ratios.Haswell` keys as `FROZEN` (requires owner approval at merge).
2. `tests/replay.py`:
   - Keyed `install-away.json` `loop_cpu_ratio` by `loop_ref_ms` runner class (`COST_LOOP_CLASS_GAP_MS=10.0`, `COST_LOOP_RUNNER_CLASSES`, `COST_LOOP_CLASS_BUDGETS`, `derive_loop_cost_classes`).
   - Included PR #4982 job `161885683758` (`loop_ref_ms=81.76`, `loop_cpu_ratio=0.2685`) via `COST_LOOP_ONLY_DRAWS`; unharvested columns NOT fabricated: `run`, `event`, `created`, `jobname`, `ref_ms`, `cpu_ratio`, `peak_kib`.
   - `replay.controls()`: `53 checks, 0 failed` (`control:cycle_cost:loop_classes` passes clean and fires 2x doubled-loop red on all 4 classes: `lref83`, `lref116`, `lref133`, `lref159`).
   - `node tools/policy/field_coverage.mjs --only replay_cuts`: `FIELD COVERAGE ok`.
3. `tests/host_probe.py` + `.github/workflows/tests.yml` + `tests/gate_lock.py`:
   - Bumped `.github/workflows/tests.yml` `coverage` job outer `timeout-minutes` `90 -> 135`.
   - Added `runner_speed_factor`, `scaled_deadline_minutes`, `env_probe_s`, `record_probe_env` reusing `tests/ci_ratchet.py` `PROBE_REFERENCE_S`.
   - Calibrated `Measure the tree` active step deadline: `22.12s -> 60m`, `30s -> 81m`, `40s -> 108m`, `45s -> 122m`, `50s -> 130m`, `unset -> 90m`.
   - Scaled `tests/gate_lock.py` `wait_bound_for` when `HPO_PROBE_S` is set (`_wait_cases`: `9 checks, 0 failed`).
   - `tests/run.sh`: no per-script execution timeouts present.
   - `git merge-tree` vs `handoff/r12-owner-merge-methods-r3`: `.github/workflows/tests.yml` auto-merges cleanly (conflict only in `dev/governance/roles/standing-dispatch.md` on that branch).
4. `dev/audit/harnesses/mutant_guard.py`:
   - Replaced `_GIT_RESTORES` regex with O(n) token scanner `_has_git_restore` (CodeQL `py/redos` #89, #90).
   - `--self-test`: `MUTANT GUARD SELF-TEST PASSED` (3 adversarial 5000-repetition `git\t-C\t` inputs in `3.34 ms` total).
   - `--check`: `530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`.
5. `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
6. `node tools/policy/policy_lint.mjs --pr-body`: `PR-BODY: 0 error(s)`.
