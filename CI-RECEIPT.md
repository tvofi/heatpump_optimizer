PR: #4964
Head: 9ccce04a6ab22299bb327945402bd2c98099e2f0
Status: PASS
Gate-Status: PASS
Base: 0e416f880c488d0d67600b2907b38a4f490a7830
Origin-Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Source-Ref: refs/heads/handoff/r12-pr4964-r5
Checks: structure,closure_selftest,closure_no_copies,closure_affected,mutation_table,ref_privacy,tmp_paths,rules_sync,policy_lint_budgets,md_tables,env_drift_claims,n_objective_as_money,n_objective_as_money_controls,features_freeze,config_flow_steps,guard_pins,features_dhw,features_cycle,features_plan,features,doc_claims

## Environment

- Python: 3.14.7 (`scipy 1.18.1`, `numpy 2.5.5`)
- Node: v22.23.5
- Mode: detached worktree at `9ccce04a6ab22299bb327945402bd2c98099e2f0`, `PYTHONPATH=<wt>/tests/hastub` for integration test scripts
- Note: logs under `logs/` replace the worktree path prefix with `<wt>/` and the venv prefix with `<venv>/`

## Check Results

| Check | Command | Exit | Summary | Log |
| --- | --- | --- | --- | --- |
| `structure` | `python3 tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_selftest` | `python3 tests/closure.py selftest` | `0` | `ALL 137 closure shrink pins PASSED` | `logs/closure_selftest.log` |
| `closure_no_copies` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `closure_affected` | `python3 tests/closure.py affected --diff origin/main` | `0` | `CASE: FULL -- tests/closures.json changes the gate itself, so every closure is suspect` (74 changed files listed) | `logs/closure_affected.log` |
| `mutation_table` | `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` | `0` | `MUTATION TABLE PASSED (empty pool)` (247 unpinned of 11830 candidate sites, 247 at base `0e416f880c488d0d67600b2907b38a4f490a7830`) | `logs/mutation_table.log` |
| `ref_privacy` | `python3 -I tools/audit/seat/ref_privacy.py --check` | `0` | `38 file(s) with a push site, 14 guarded, 812 line(s) added since 0e416f880c48 judged, 0 refused` | `logs/ref_privacy.log` |
| `tmp_paths` | `python3 -I tools/audit/seat/tmp_paths.py --check` | `0` | `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 0e416f880c48` | `logs/tmp_paths.log` |
| `rules_sync` | `node tools/policy/rules_sync.mjs --check` | `0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync.log` |
| `policy_lint_budgets` | `node tools/policy/policy_lint.mjs --budgets` | `0` | `always-loaded: ~3595/3849; corpus: ~71409/71988; role fixer ~6247/6352; role record ~7128/7905; role policy ~9858/10458` | `logs/policy_lint_budgets.log` |
| `md_tables` | `node tests/md_tables.mjs` | `0` | `doc_files_checked=8`, `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0` | `logs/md_tables.log` |
| `env_drift_claims` | `python3 tests/env_drift.py --claims-only origin/main` | `0` | `claims hygiene: origin/main ok` | `logs/env_drift_claims.log` |
| `n_objective_as_money` | `python3 tools/audit/classes/n_objective_as_money.py` | `0` | `RESULT seams=0` | `logs/n_objective_as_money.log` |
| `n_objective_as_money_controls` | `python3 tools/audit/classes/n_objective_as_money.py --controls` | `0` | `RESULT controls_classes=1 failed=0` | `logs/n_objective_as_money_controls.log` |
| `features_freeze` | `python3 dev/audit/harnesses/features_freeze.py --check` | `0` | `FEATURES FREEZE: HOLDS (0 refusal(s))` | `logs/features_freeze.log` |
| `config_flow_steps` | `python3 tests/config_flow_steps.py` | `0` | `ALL 1302 checks PASSED` | `logs/config_flow_steps.log` |
| `guard_pins` | `python3 tests/guard_pins.py` | `0` | `ALL 662 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `features_dhw` | `python3 tests/features_dhw.py` | `0` | `ALL 104 FEATURE CHECKS (DHW SEAM) PASSED` | `logs/features_dhw.log` |
| `features_cycle` | `python3 tests/features_cycle.py` | `0` | `ALL 92 FEATURE CHECKS (CYCLE SEAM) PASSED` | `logs/features_cycle.log` |
| `features_plan` | `python3 tests/features_plan.py` | `0` | `ALL 566 FEATURE CHECKS (PLAN SEAM) PASSED` | `logs/features_plan.log` |
| `features` | `python3 tests/features.py` | `PASS*` | `ALL 6438 FEATURE CHECKS PASSED` (0 `FAIL ` lines) | `logs/features.log` |
| `doc_claims` | `python3 tests/doc_claims.py` | `PASS*` | `ALL 490 checks PASSED` (0 `FAIL ` lines) | `logs/doc_claims.log` |

`*` `features.py` and `doc_claims.py` outlived the 600s foreground shell wrapper and continued running until process exit; neither kept a separate `.rc` file, so completion is recorded from process exit plus the final `ALL ... PASSED` line and zero `FAIL ` lines in each log. `features_plan.py` was launched via `setsid` with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` and recorded literal exit code `0`.

## Not Run in This Scoped Run

`tests/closures.json` changes trigger `CASE: FULL` on `origin/main` (`logs/closure_affected.log`). This scoped CI run did not execute `tests/entities.py`, `tests/features_inputs.py`, `tests/features_actuation.py`, `tests/features_surface.py`, `tests/features_model.py`, `tests/env_drift.py --all`, `tests/golden.py`, or the remaining full-suite scripts.
