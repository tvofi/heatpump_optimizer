Fix review: merge e760bbdd5d85b1bff5ece4b29484d59689ee1926

bus-nonce: 703cb252

Round: 9 (delta adversarial fix-review of `origin/handoff/r12-pr4970-r9` at `e760bbdd5d85b1bff5ece4b29484d59689ee1926` against prior code-clean verdict `origin/probe/rev-4970-2a7dcd6c` at `bd8a6dacd56bd23eda6d5175ec379358b5cea966`; merge base `4b559714ef6ed1d2aa1876036241ed89a947bfb3`).

## Delta verification summary

- Scope check (`ev/delta_audit.txt`): `bd8a6dacd56b..e760bbdd5d85` is 1 commit touching 198 files with 0 production files changed (`custom_components/` untouched): `tests/features_dhw.py` (+61/-4), 1 modified `killed_by` pin (`dhw_charges.py/shows_a_cycle.CMP_BOUND.8a69276e.json`), 194 added `killed_by` pins, and 2 added `survivor_triage` entries under `tank_memory.py/`.
- Mutation table (`ev/mutation_and_tests.txt`): `tests/mutation_table.py --scope changed --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 --max 0` exits 0 (`247 unpinned site(s) of 11965 candidate sites, 247 at the ratchet base 4b559714ef6ed1d2aa1876036241ed89a947bfb3; the ledger agrees with the deterministic inventory`; `MUTATION TABLE PASSED (empty pool)`), resolving Round 8's 198 unpinned-site block.
- Pin quality (`ev/delta_audit.txt`): all 195 touched `killed_by` files record clean `rc=1` behavioral kills (189 `tests/features_dhw.py`, 4 `tests/guard_pins.py`, 1 `tests/features_inputs.py`, 1 `tests/features_actuation.py`; 0 SIGKILLs, 0 `tests/structure.py` entries). `dhw_charges.py/shows_a_cycle.CMP_BOUND.8a69276e.json` is cleanly re-recorded from `rc=-9` to `tests/features_dhw.py` `rc=1 failed=6`.
- New checks in `tests/features_dhw.py` (`ev/mutation_and_tests.txt`): all 4 added checks test real runtime behavior without tautologies or bug-masking mocks (`programme_control_to_observe` for `legionella._judged` `outlet_limit_c`, `_r12_levels` `offset_m=0` for `tank_memory.open_loop_plan_value`, `_r12_programme_stored` `(True, True)` for `stored_form` `programme_off`, and `_r12_disable_with_owned_switch` for `LegionellaGuard._drive_switch` return value). `tests/features_dhw.py` passed 199/199 checks, `tests/guard_pins.py` passed 663/663 checks, and independent `mutant_run.py --copy-tree` verified `SURVIVED NULL` plus 5/5 `KILLED` across the 4 newly-tested sites and `shows_a_cycle.CMP_BOUND.8a69276e`.
- Equivalent `survivor_triage` audit (`ev/delta_audit.txt`, `ev/mutation_and_tests.txt`): both `tank_memory.py` entries are genuinely equivalent and confirmed `SURVIVED` under `mutant_run.py`:
  - `@module.GUARD_OFF.e1433e05.json` (`if TYPE_CHECKING:` -> `if False:`): `TYPE_CHECKING` is always `False` at runtime and `from __future__ import annotations` keeps annotation names unevaluated.
  - `open_loop_plan_value.CMP_BOUND.78b040fc.json` (`if now_s < starts[0]:` -> `if now_s <= starts[0]:`): carried verbatim from deleted `coordinator.py/_open_loop_plan_value.CMP_BOUND.78b040fc.json` at `4b559714ef6e`; at `now_s == starts[0]`, both arms return `float(trajectory[0])` because `starts[0] - now_s == 0 <= step_s` and `covering_index(starts, starts[0], step_s)` returns index `0` on strictly increasing plan timestamps.
- Ratchets, mergeability, and privacy (`ev/hygiene_and_merge.txt`): `tests/structure.py` passed; `git merge-tree --write-tree origin/main HEAD` exited 0 (clean `LEDGER-MERGE` on `structure_budgets.json` and `closures.json`); `tests/env_drift.py --claims-only` ok; `VERSION`, `manifest.json`, `RELEASE_NOTES.md` untouched; `tmp_paths.py --check` 0 refused; `ref_privacy.py --check --ref HEAD` 0 refused.

## Notes

- Note: budget-raise-gate: `tests/cycle_budgets.json` (`winter/1z/dhw.yields: 736 -> 472`, earned by `tank_memory.stand_in` 45.0 C vs 55.0 C default) requires an approving review from the owner at the merge once pushed to PR #4970. Carry: dismissed: owner approving review required at merge
- Note: body: PR #4970 body `## Head` and `## Unpinned sites` should be refreshed when `handoff/r12-pr4970-r9` (`e760bbdd5d85`) is pushed to PR #4970, and live CI must turn green before merge under C8. Carry: dismissed: paperwork refreshed on handoff push
- Note: round-recut: Round 9 exceeds the round-4 re-cut threshold in `dev/governance/roles/fix-review.md`. Carry: dismissed: process threshold noted on clean delta merge

## RESULT summary (fix-review steps 0-18)

- RESULT step-0 role-drift: checked (`dev/governance/roles/fix-review.md` added step 18 since `4b559714ef6e`; satisfied by prior code-clean review and test-only delta)
- RESULT step-1 mutation-proof: PASS (`mutation_table.py --scope changed --max 0` PASSED empty pool, 247 vs 247; 5/5 targeted mutants KILLED with `SURVIVED NULL`; 2/2 equivalent `tank_memory.py` triage entries verified)
- RESULT step-2 finder-harness: CARRIED from `origin/probe/rev-4970-2a7dcd6c` (0 production files changed in delta)
- RESULT step-3 null-control: PASS (`SURVIVED NULL` in both `mutant_run.py` runs; prior harness null controls carried)
- RESULT step-4 env-drift: PASS (`tests/env_drift.py --claims-only` ok; 0 golden/claim edits in delta)
- RESULT step-5 version-untouched: PASS (`VERSION`, `manifest.json`, `RELEASE_NOTES.md` empty diff)
- RESULT step-6 class-open: CARRIED from `origin/probe/rev-4970-2a7dcd6c` (0 production/translation/doc edits in delta)
- RESULT step-7 head-sha: PASS (`e760bbdd5d85b1bff5ece4b29484d59689ee1926`)
- RESULT step-8 quoted-numbers: PASS (198 delta files, 195 `killed_by` + 2 `survivor_triage` + 1 test file, 247/247 unpinned ratchet, 199 DHW checks, 663 guard pin checks)
- RESULT step-9 committed-harness: CARRIED from `origin/probe/rev-4970-2a7dcd6c`
- RESULT step-10 forward-carry: n/a (`Forward-carry: none`)
- RESULT step-11 red-checks: PASS locally (`mutation_table.py --scope changed --max 0` PASSED, `features_dhw.py` 199/199, `guard_pins.py` 663/663, `structure.py` PASSED; live CI runs on handoff push under C8)
- RESULT step-12 head-recheck: PASS (`origin/handoff/r12-pr4970-r9` unchanged at `e760bbdd5d85b1bff5ece4b29484d59689ee1926`)
- RESULT step-13 conflict-check: PASS (`git merge-tree --write-tree origin/main HEAD` exit 0)
- RESULT step-14 metric-earned: PASS (all 194 added + 1 re-recorded `killed_by` pins earned by `rc=1` behavioral kills; 2 `tank_memory.py` `survivor_triage` entries genuinely equivalent)
- RESULT step-15 architecture-unsound: PASS (0 production changes in delta; prior architecture verdict carried)
- RESULT step-16 refusal-release: CARRIED from `origin/probe/rev-4970-2a7dcd6c` (0 production changes in delta)
- RESULT step-17 visual-check: n/a (no UI/SVG files touched)
- RESULT step-18 simplicity-matrix: PASS (4 targeted behavioral checks in `tests/features_dhw.py`, no unreasoned special cases)
