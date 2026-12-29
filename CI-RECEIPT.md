PR: #batch-v
Head: 211f64dcdcde194295dc57f7bbeb786ce8b61729
Status: FAIL
Checks: tests/run.sh,doc_claims,card_drift,structure,closure_no_copies,policy_lint,brief_lint,mutation_table
Base: 7230e29346aadd6ba5f0a0d82ca12afeed836438
Branch: origin/handoff/r12-batch-v-over-batch-p
MODE: FULL -- every test script runs, nothing is scoped out.

## Cloud CI-Proxy Certification (`r12-ciproxy-batch-v-211f64dc`)

- Head: `211f64dcdcde194295dc57f7bbeb786ce8b61729`
- Stacked parent base: `7230e29346aadd6ba5f0a0d82ca12afeed836438` (without merging `origin/main`)
- Environment: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub`, Python 3.14.7 (linux), Node v22.23.5, Intel Xeon 2.00GHz, OpenBLAS Haswell, numpy 2.6.0rc1, scipy 1.18.1
- Scoping reason: `.github/workflows/tests.yml` changes the gate itself, so every closure is suspect

## Command Exit Codes

| Command | Exit Code | Result / Summary | Log |
|---|---:|---|---|
| `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=7230e29346aadd6ba5f0a0d82ca12afeed836438 ./tests/run.sh` | `1` | `MODE: FULL`; 37 of 44 scripts passed, `7 TEST SCRIPT(S) FAILED` (17601s across 3 lanes) | `logs/run_sh.log` |
| `python3 tests/doc_claims.py` | `0` | `ALL 491 checks PASSED` (1059s via `run.sh` `lane_units` under identical env; prior standalone run also printed `ALL 491 checks PASSED`) | `logs/doc_claims.log` |
| `node tests/card_drift.mjs` | `0` | `card_drift: 26 state(s) moved and claimed, 24 identical` (note: `card_drift.mjs 7230e29346aadd6ba5f0a0d82ca12afeed836438` inside `run.sh` also passed in 22s) | `logs/card_drift.log` |
| `python3 tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` (115 counting rules, 30 ok lines; also passed inside `run.sh` in 107s) | `logs/structure.log` |
| `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs` | `0` | `policy_lint.mjs`: rc=0 (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins`); `brief_lint.mjs`: rc=0 (`REPIN ok`) | `logs/policy_lint.log`, `logs/brief_lint.log` |
| `python3 tests/mutation_table.py --scope changed --base 7230e29346aadd6ba5f0a0d82ca12afeed836438 --max 0` | `0` | `MUTATION TABLE PASSED (empty pool)` (1 production file in diff; 298 unpinned sites at base `7230e29346aadd6ba5f0a0d82ca12afeed836438`) | `logs/mutation_table.log` |

## `tests/run.sh` Failures (7 of 44 scripts)

1. `tests/features.py` (3742s): `5 of 6441 FEATURE CHECKS FAILED`
   - `a parameter call publishes one clamped snapshot before any await and leaves the snapshot it replaced whole (D7-s1-82)`
   - `a new nameplate heat loss re-anchors what was learned against the old one (#4927)` (`got (1.8, 50) want (0.9364169680087117, 50)`)
   - `every place the setup description homes a slot at is named in one of the card's box() declarations (#546)` (`homed but named in no box: ['upper_zone']`)
   - `a service write resetting both learners saves once, with both resets in it; either alone still saves once, and neither saves nothing` (`dhw_idle_min_temperature: 0`)
   - `#1523 class check: every learner feeder in coordinator.py and thermal_learning.py consults the freeze or carries a disposition, and no disposition is stale` (`stale ['sync_settings']; feeders 34`)
2. `tests/features_plan.py` (2822s): `1 of 675 FEATURE CHECKS (PLAN SEAM) FAILED`
   - `each step the two solve paths share has one call site; a step that is not found reads 0 and fails too` (`_compute_baseline_power: 2`)
3. `tests/features_actuation.py` (226s): exited 1 before summary
   - `AttributeError: <module 'heatpump_optimizer.coordinator' ...> does not have the attribute '_store_admitted'`
4. `tests/entities.py` (2720s): `7 of 3497 ENTITY CHECKS FAILED`
   - `no migrated module reads a key off a mapping outside a dispositioned site` (`STRAY [('thermal_learning.py', 'async_apply_param_edit')]`)
   - `the pragma cap is not slack: no exemption is pre-authorised` (`cap=9 measured=8`)
   - `and main() runs it before comparing anything` (NaN floor null control)
   - `R11 N-confounded-learner barrier` (`unlisted`: `settings_index.py::learned_note`, `thermal_learning.py::_sync_learned_settings`, `thermal_learning.py::async_apply_param_edit`; `stale`: `optimizer.py::HeatPumpOptimizer._solve_with_dhw.arm_through`, `thermal_learning.py::ThermalLearning.sync_settings`) and its two control checks
   - `a learner changes only through ThermalLearning's own methods` (`coordinator.py` passing `self._learned` to `thermal_learning.async_wait_for_keys` / `async_apply_param_edit`)
5. `tests/cycle_lane.py` (494s): `FAILED 1 of 30 checks`
   - `RESULT winter/1z/dhw solves=2 record=1 limit=1 FAIL`
6. `tests/stress.py` (2451s): `3 of 140 STRESS CHECKS FAILED`
   - `light_new/winter at 65.0x its reference vs its own budget 55.0x` (median 70.5x over 3 re-solves)
   - `report 69.1 ms vs reference solve 66.5 ms`
   - `the probed scenarios' memory peaks stay within their recorded budgets` (13 scenarios at 2.8-2.9 MiB vs recorded 1.8 MiB)
7. `tests/harness_headers.py` (438s): `14 of 120 HARNESS HEADER CHECKS FAILED`
   - `dev/audit/rounds/round3/D5/option_doc_coverage.py`: `wood_economics_doc_lines` `header='10' printed='9'`
   - `dev/audit/rounds/round4/D6/claims.py`: exited `rc=1` (12 header result checks printed `None`)
   - `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`: `cpu=341.9s against 240s (50% of its 480s bound)`
