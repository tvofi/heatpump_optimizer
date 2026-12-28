PR: #4958
Head: 8c39f610904522a595ce79ae6d81b3cee2c0407b
Gate-Checks: guard-pins, closure-no-copies, structure, class-ratchet-p11, mutation-table-changed-vs-r9f, mutation-table-changed-vs-main, closure-selftest, block-duty, config-flow-steps, r11-mutant-spec-and-ledger, mutant-run-spec-list
Gate-Status: FAIL
Selftest-Status: PASS
Status: FAIL
Stack-Base: f4c07fb250762703b5b09394260e68f88b897045
Main-Base: 5420958c86d800d4ef5b41aba8d931f875e7c0d2
Stack-Base-Mutation-Check: PASS

## Scoped Gate Receipt (`r12-post1500-w3-fold-and-rev-pr4958-r4`)

- Ref: `refs/heads/handoff/r12-pr4958-r4`
- Tested Head: `8c39f610904522a595ce79ae6d81b3cee2c0407b` (clean detached worktree)
- Origin Main: `5420958c86d800d4ef5b41aba8d931f875e7c0d2`
- Stack Base (`#4952` `handoff/r12-pr4952-r9f`): `f4c07fb250762703b5b09394260e68f88b897045`
- Carry Ref: `refs/heads/handoff/r12-carry-learned-survivors` (`80036b54b16ad72223fd1d3c9f33137bfe7a77ff`)
- Source Ref: `refs/heads/handoff/r12-pr4958-p3-complete` (`ea8d5d2ec52ea4684415ecd2e630b8f419c97099`)
- Environment: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`
- Note on `closure.py check`: `tests/closure.py check` requires `--in-dir <dir>`; ran `python3 -I tests/closure.py no-copies` (rc=0) and `python3 -I tests/closure.py selftest` (rc=0).

## Results

| # | Command | Exit | Time | Summary | Log |
|---|---|---|---|---|---|
| 1 | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | 0 | 27.71s | `ALL 677 GUARD PIN CHECKS PASSED` | `logs/1_guard_pins.log` |
| 2 | `python3 -I tests/closure.py no-copies` | 0 | 19.0s | `closure: no test file defines a symbol production also defines` | `logs/2_closure_no_copies.log` |
| 3 | `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | 81.82s | `STRUCTURE RATCHET PASSED` (25/25 budgets ok; `module_excess_loc=19606`, `class_excess_loc=15233`) | `logs/3_structure.log` |
| 4 | `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` | 0 | 169.84s | `ok   P11: flagged=19 at its recorded 19`; `RESULT classes=27 controls_run=25 void=1 failed=0` | `logs/4_class_ratchet.log` |
| 5 | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base f4c07fb250762703b5b09394260e68f88b897045 --max 0` | 0 | 9.05s | `MUTATION TABLE PASSED (empty pool)` (`531` unpinned of `12231` vs `774` at `f4c07fb250762703b5b09394260e68f88b897045`) | `logs/5_mutation_table_vs_r9f.log` |
| 6 | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 5420958c86d800d4ef5b41aba8d931f875e7c0d2 --max 0` | 1 | 9.64s | `MUTATION TABLE REFUSED -- 531 unpinned site(s) against 247 at the ratchet base 5420958c86d800d4ef5b41aba8d931f875e7c0d2, 529 of them added by this diff.` | `logs/6_mutation_table_vs_main.log` |
| 7 | `python3 -I tests/closure.py selftest` | 0 | 6.15s | `ALL 137 closure shrink pins PASSED` | `logs/7_closure_selftest.log` |
| 8 | `PYTHONPATH=tests/hastub python3 tests/block_duty.py` | 0 | 29.98s | `ALL 287 BLOCK DUTY CHECKS PASSED` | `logs/8_block_duty.log` |
| 9 | `r11_honest_starts_runs_mutants.json` + ledger check | 0 | 0.1s | `53` entries (`0` non-unique), `mutation_survivors.json: 0`, `killed_by: 10841`, `survivor_triage: 449`, `0` collisions | `logs/9_spec_and_ledger.log` |
| 10 | `python3 tools/audit/seat/mutant_run.py --copy-tree --spec dev/audit/harnesses/r11_honest_starts_runs_mutants.json --list --cmd true` | 0 | - | `54` `SURVIVED` lines (`NULL` + `53` spec entries apply cleanly) | `logs/10_mutant_run_spec_list.log` |
| 11 | `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` | 0 | - | `ALL 1295 checks PASSED` | `logs/11_config_flow_steps.log` |

## Failure Context

`Gate-Status: FAIL` and `Status: FAIL` reflect command 6 (`mutation_table.py --scope changed --base 5420958c86d800d4ef5b41aba8d931f875e7c0d2 --max 0`, exit 1): `8c39f610904522a595ce79ae6d81b3cee2c0407b` is stacked on unmerged PR #4952 (`f4c07fb250762703b5b09394260e68f88b897045`), so all 529 added unpinned sites (`496` `ADDED UNPINNED` lines, `0` outside `#4952`'s `custom_components/` file set) come from PR #4952 rather than PR #4958. Against stack base `f4c07fb250762703b5b09394260e68f88b897045`, `mutation_table.py` passes with `531` unpinned of `12231` (down from `774`).

## Additional Verification Notes

- `tests/features_inputs.py` passed (`ALL 402 FEATURE CHECKS (inputs) PASSED`) at `0d75f319a4`; `0d75f319a4..8c39f610904522a595ce79ae6d81b3cee2c0407b` has empty diff on `tests/features_inputs.py` and `custom_components/`.
- `mutant_run.py --copy-tree` proof run for all 8 new P3 `killed_by` entries (10 mutant variants + `NULL` + `NULL_CONTROL`) against `tests/guard_pins.py` passed (`10/10 KILLED`, `NULL`/`NULL_CONTROL SURVIVED`) at `0d75f319a4`.
