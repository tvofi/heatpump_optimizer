# CI-Proxy Receipt: Batch Q-AG r6

- Job ID: `r12-ciproxy-batch-qag-2179f8a7`
- Target Ref: `refs/heads/handoff/r12-batch-q-ag-r6-over-p5`
- Head: 2179f8a75488506e58825178808dd85c8ed31da2
- Base: 7230e29346aadd6ba5f0a0d82ca12afeed836438
- Status: FAIL
- MODE: FULL -- every test script runs, nothing is scoped out.
- Scope Reason: tests/closure.py changes the gate itself, so every closure is suspect
- Environment: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub`, Python 3.14.7 (linux), OpenBLAS Haswell, numpy 2.5.5, scipy 1.18.1

## Check Results

### 1. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=7230e29346aadd6ba5f0a0d82ca12afeed836438 ./tests/run.sh`
- Exit Code: `1`
- Summary: `13 TEST SCRIPT(S) FAILED` (`22342s TOTAL (3 lane(s))`)
- `MODE` line: `MODE: FULL -- every test script runs, nothing is scoped out.` (`reason: tests/closure.py changes the gate itself, so every closure is suspect`)
- Log: `logs/1_run_sh.log`
- Failed scripts (13):
  1. `tests/features.py` (487s, exit 1 before summary: `TypeError: single_valve_rates() missing 1 required keyword-only argument: 'pump_kw'`)
  2. `tests/features_plan.py` (7210s, `1 of 675 FEATURE CHECKS (PLAN SEAM) FAILED`)
  3. `tests/features_inputs.py` (270s, exit 1 before summary: `AttributeError: module 'heatpump_optimizer.setpoint_check' has no attribute 'mixing_valve'`)
  4. `tests/features_actuation.py` (65s, exit 1 before summary: `TypeError: resolve() missing 1 required keyword-only argument: 'comfort_temp'`)
  5. `tests/entities.py` (5140s, `25 of 3494 ENTITY CHECKS FAILED`)
  6. `tests/cycle_lane.py` (738s, `FAILED 1 of 30 checks`: `winter/1z/dhw solves=2 record=1 limit=1 FAIL`)
  7. `tests/structure.py` (204s, exit 1: `1 STRUCTURE BUDGET(S) BREACHED` — `recorded_at 4b559714ef6e is not main's c7a197c4b1ca or a descendant of it`)
  8. `tests/typing_ruler.py` (112s, `2 of 10 typing-ruler checks FAILED`, `1 of 12 typing-ruler source checks FAILED`: `errors did not grow [recorded 0, measured 6 (+6)]`, `by_code[no-any-return] did not grow [recorded 0, measured 6 (+6)]`)
  9. `tests/class_ratchet.py` (380s, exit 1 before summary: `N-swallowed-failure: seams_not_carried_not_narrow_parse=54 above its recorded 53`, `RESULT classes=27 controls_run=25 void=1 failed=1`)
  10. `tests/env_drift.py --all 7230e29346aadd6ba5f0a0d82ca12afeed836438` (1429s, exit 1: `1 COMMITTED FIXTURE(S) ARE STALE` (`config_flow`), `1 UNCLAIMED DRIFT(S) vs 7230e29346aadd6ba5f0a0d82ca12afeed836438` (`config_flow: 11 leaves moved`))
  11. `tests/card.mjs` (1826s, `2 CARD CHECK(S) FAILED`)
  12. `tests/stress.py` (1889s, `3 of 140 STRESS CHECKS FAILED`)
  13. `tests/harness_headers.py` (403s, `4 of 120 HARNESS HEADER CHECKS FAILED`: `D6/claims.py` header mismatch `claims_true`/`claims_false`, `D7/sysid_estimator_frontier.py cpu=316.8s against 240s`, uncommitted `D6/claims.json`/`D6/claims.md`)
- Passed scripts (34): `env_drift.py --claims-only`, `closure.py selftest`, `features_surface.py`, `features_model.py`, `features_cycle.py`, `features_dhw.py`, `setup_check.py`, `block_duty.py`, `boost_duration.py`, `doc_claims.py`, `md_tables.mjs`, `wood_advisor.py`, `config_flow_steps.py`, `assistant.py`, `ha_contract.py`, `manual_plan.py`, `open_meteo.py`, `solar_alignment.py`, `guard_pins.py`, `debug_collect.py`, `finite_boundary.py`, `layout.py`, `deployment_shape.py`, `arch_score.py`, `arch_score_head.py`, `validate.py`, `edge.py`, `backtest.py`, `boost_drift_replay.py`, `optimality.py`, `plan_view.py`, `frontend.py`, `setup_qa_render.mjs`, `card_drift.mjs`.

### 2. `python3 tests/entities.py`
- Exit Code: `1`
- Summary: `25 of 3494 ENTITY CHECKS FAILED`
- Log: `logs/2_entities.log`

### 3. `python3 tests/structure.py`
- Exit Code: `1`
- Summary: All 25 metrics in `structure_budgets.json` passed (`<=` budget); failed on `recorded_at 4b559714ef6e is not main's c7a197c4b1ca or a descendant of it` (`1 STRUCTURE BUDGET(S) BREACHED`).
- Log: `logs/3_structure.log`

### 4. `python3 tests/closure.py no-copies`
- Exit Code: `0`
- Summary: `closure: no test file defines a symbol production also defines`
- Log: `logs/4_closure.log`

### 5. `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs`
- Exit Code: `0`
- Summary:
  - `node tools/policy/policy_lint.mjs`: Exit Code `0` (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`). Log: `logs/5a_policy_lint.log`
  - `node tools/policy/brief_lint.mjs`: Exit Code `0` (0 errors across live roster/carries; all acceptance pins `CARRY ok`, `CONTROL ok`, `LEGACY-CONTROL ok`, `LEGACY-LISTED-CLEAN ok`, `TREEREV ok`, `PLAYBOOK ok`, `REPIN ok`). Log: `logs/5b_brief_lint.log`
