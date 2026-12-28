Head: 7c9ae7afaf3bc661f01b89d1915ca935c6c47334
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Gate-Status: FAIL
Gate-Checks: tools/audit/seat/selftest_wiring.py --check, tools/replay/install_replay.py --self-test, tests/closure.py no-copies, tests/closure.py selftest, GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh
Selftest-Status: PASS
Selftest-Checks: tools/audit/seat/selftest_wiring.py --check, tools/replay/install_replay.py --self-test, tests/closure.py no-copies, tests/closure.py selftest
Golden-Ref: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Failed-Checks: tests/entities.py (3 of 3487 ENTITY CHECKS FAILED), tests/stress.py (1 of 139 STRESS CHECKS FAILED)

## Summary

Stand-in CI verification for `Batch U r2` (`origin/handoff/r12-batch-u-r2`) at `7c9ae7afaf3bc661f01b89d1915ca935c6c47334` against `origin/main` (`b1664ef07e3fa44f15db86339a46a1a063e71bfd`).

### Individual Command Results

1. `python3 tools/audit/seat/selftest_wiring.py --check` -> **PASS** (`rc=0`)
   - `selftest_wiring: 185 self-testing, 185 wired, 0 unwired`
   - `selftest_wiring: 5 control(s) that need a run line, 0 without one`
   - `selftest_wiring: 0 index gap(s)`
   - Log: `logs/selftest_wiring.log`

2. `python3 tools/replay/install_replay.py --self-test` (located at `tools/replay/install_replay.py` in tree) -> **PASS** (`rc=0`)
   - `ALL 18 install replay checks PASSED`
   - Log: `logs/install_replay_selftest.log`

3. `python3 tests/closure.py no-copies` and `python3 tests/closure.py selftest` -> **PASS** (`rc=0`)
   - `closure: no test file defines a symbol production also defines`
   - `ALL 137 closure shrink pins PASSED`
   - Note: `python3 tests/closure.py` with no subcommand exits `2` (`the following arguments are required: cmd`).
   - Logs: `logs/closure_no_copies.log`, `logs/closure_selftest.log`

4. `GATE_SCOPE=auto GATE_SCOPE_BASE=b1664ef07e3fa44f15db86339a46a1a063e71bfd GOLDEN_MODE=drift GOLDEN_REF=b1664ef07e3fa44f15db86339a46a1a063e71bfd OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 bash tests/run.sh` -> **FAIL** (`rc=1`, `7552s TOTAL (3 lane(s))`)
   - Environment: Python `3.14.7 (linux)`, CPU `INTEL(R) XEON(R) PLATINUM 8581C CPU @ 2.10GHz`, BLAS `Haswell`, `numpy 2.5.5, scipy 1.18.1`
   - Scope decision: `MODE: FULL -- every test script runs, nothing is scoped out.` (`reason: tests/closure.py changes the gate itself, so every closure is suspect`)
   - Totals: `2 TEST SCRIPT(S) FAILED` (43 of 45 executed scripts passed; `tests/golden.py` skipped under `GOLDEN_MODE=drift` and replaced by `tests/env_drift.py --all`)
   - Log: `logs/run_sh.log`

### Failure Details (`tests/run.sh`)

- `tests/entities.py`: `3 of 3487 ENTITY CHECKS FAILED`
  1. `FAIL every grader's copy of the barrier is the original, character for character  [original found: True; copies that differ or are missing: ['tests/coverage_ratchet.py']]`
     - Cause in diff: `tests/coverage_ratchet.py` modifies 2 lines of `cap_problem`'s docstring relative to `b1664ef07e3fa44f15db86339a46a1a063e71bfd`, breaking character-for-character parity with the barrier original.
  2. `FAIL and that commit is reachable from HEAD  [updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e is not an ancestor of HEAD ...]` (cloud checkout is shallow: `git rev-parse --is-shallow-repository` = `true`).
  3. `FAIL and reachable from origin/main, so a squash cannot orphan it  [updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e is not an ancestor of origin/main...]` (cloud checkout is shallow).

- `tests/stress.py`: `1 of 139 STRESS CHECKS FAILED`
  1. `FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 282.3x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 248.3x over 3 re-solves (min 237.1x, max 250.2x); winter/tariff+pv+cycle at 267.2x its reference vs its own budget 212.0x (recorded 70.7x x 3); confirmed at median 261.5x over 3 re-solves (min 228.3x, max 265.5x); light_new/winter at 57.2x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 56.9x over 3 re-solves (min 52.1x, max 64.7x)]`
