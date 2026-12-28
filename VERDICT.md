Fix review: blocked 67de17c30c6f16f5ea4b4a11bca1f28918845335 mutation-stale-pin: r1 blockers resolved, but 00855fd15224 left dhw_charges.py:hold_steps.RETURN_DEL.417f1ed9.json stale (mutation_table refused, rc=1) and moved origin/main conflicts in tests/features.py and tests/features_frozen_budgets.json
bus-nonce: 7e8b83d1383e8a5e79658fc8de09784a

Round: 2 (delta adversarial fix-review of #4951 stack r2 tip `67de17c30c6f16f5ea4b4a11bca1f28918845335`, delta `e4261c786f00..67de17c30c6f16f5ea4b4a11bca1f28918845335`, against prior block `probe/rev-4951-64cbc82b` at `03617df8c39391ed418ac5d01239442279f05c2a`).

## Prior r1 blockers & requested delta items (all resolved)

1. `custom_components/heatpump_optimizer/coordinator.py:4486` `_update_external_heat_detection` (`00855fd15224`):
   - Restored `reader = reader if reader is not None else _live_reader(self)` at line 4492.
   - Runtime check with `PYTHONPATH=tests/hastub`: calling with default `reader=None` invokes `_live_reader(self)`; calling with an explicit reader bypasses `_live_reader`.
   - Pinned `tests/typing_ruler.py --mypy` (`mypy 2.4.1`, `homeassistant-stubs 2026.9.3`): 0 errors (down from 8 in `coordinator.py`).
   - Evidence: `evidence/repro_r2_fixes.txt`, `evidence/typing_ruler_mypy.txt`, `evidence/r2_delta.patch`.

2. `custom_components/heatpump_optimizer/dhw_charges.py:655` duplicate `hold_steps` (`00855fd15224`):
   - Duplicate `def hold_steps` (`store.combi`) at line 655 deleted; line 203 (`store.limited`) is the sole top-level `def hold_steps`.
   - Runtime check: `hold_steps(limited=False, combi=True, dt=0.25) -> 0`, `hold_steps(limited=True, combi=False, dt=0.25) -> 2`, and `shows_a_cycle` follows `store.limited`.
   - AST duplicate top-level `def`/`class` scan across `custom_components/heatpump_optimizer/`: 0 non-overload duplicates (only `@overload` groups in `const.py:finite_float`, `pv.py:covered_share`, `pv.py:paid_price`).
   - Pinned `tests/typing_ruler.py --mypy`: 0 errors (down from 1 `no-redef`).
   - Evidence: `evidence/repro_r2_fixes.txt`, `evidence/typing_ruler_mypy.txt`, `evidence/r2_delta.patch`.

3. Stale coordinator mutation pin removed (`67de17c30c6f`):
   - Deleted `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.BOOLOP.ebd49933.json`, which pinned the old inline `kind == mixing_valve.WRITE_TARGET_FLOW and not params.several_zones,` line (added on the #4970/D2 r9e side in `e6f04ac71d`).
   - Verified `66f336f993` moved that predicate into `mixing_valve.py:flow_needs_two_zone` (covered by `tests/mutation_ledger/killed_by/mixing_valve.py/flow_needs_two_zone.BOOLOP.7431f72e.json` and `flow_needs_two_zone.RETURN_DEL.7431f72e.json`, and exercised across 6 cases in `tests/features_actuation.py:7175-7194`).
   - `coordinator.py` (920 pins) and `mixing_valve.py` (20 pins) have 0 stale pins.
   - Evidence: `evidence/r2_delta.patch`, `evidence/mutation_completeness.txt`.

## Blocking findings

1. `tests/mutation_ledger/killed_by/dhw_charges.py/hold_steps.RETURN_DEL.417f1ed9.json` (stale mutation pin left behind by `00855fd15224`):
   - `bd8a6dacd5` (`#4970`) pinned the duplicate `hold_steps` line at `dhw_charges.py:655`:
     `old: "    return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if store.combi else 0"`
   - `00855fd15224` deleted that line (keeping line 203 with `store.limited`), and `67de17c30c6f` removed the stale `coordinator.py` pin (`ebd49933`) but missed `dhw_charges.py/hold_steps.RETURN_DEL.417f1ed9.json`.
   - Across the entire `tests/mutation_ledger/killed_by/` tree, this is the sole stale pin (`completeness_problems count=1`).
   - Impact: `tests/mutation_table.py:4573-4579` unconditionally refuses with `MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:` and returns `1`. `tools/pr/ci_predict.py --base origin/main --only mutation` predicts 1 ledger red (`STALE PIN`) and notes `mutation-autofix` never drops stale pins. The surviving live site `custom_components/heatpump_optimizer/dhw_charges.py:hold_steps RETURN_DEL 10e8abd9` (`store.limited`) is unpinned.
   - Fix: delete `tests/mutation_ledger/killed_by/dhw_charges.py/hold_steps.RETURN_DEL.417f1ed9.json` (and pin `10e8abd9` via `mutation-autofix` or manual pin if desired).
   - Evidence: `evidence/mutation_completeness.txt`, `evidence/ci_predict_mutation_summary.txt`.

2. Content merge conflict against moved `origin/main` (`0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`, step 13):
   - Since r1 (`origin/main` at `b1664ef07e3f`), `#4972` and `#4975` landed on `origin/main`.
   - `git merge-tree --write-tree origin/main HEAD` exits `1` with content conflicts outside the two claim files:
     - `tests/features.py` (duty_switch public symbol allowlist: `origin/main` added `"forget_closed"`, `"heating_level_kw"`, `"run_open"` from `#4972`)
     - `tests/features_frozen_budgets.json` (`"lines": 105357` vs `105459`)
   - `tests/structure_budgets.json` auto-resolved via `LEDGER-MERGE` (`module_excess_loc: 19661 + both deltas = 19482`).
   - Fix: merge `origin/main`, resolve both conflicts (keep both sides' allowlist symbols in `tests/features.py`, re-measure `tests/features_frozen_budgets.json`), and re-run `tests/structure.py` after `LEDGER-MERGE`.
   - Evidence: `evidence/merge_tree_origin_main.txt`.

## RESULT lines

RESULT typing_ruler errors=0 recorded=0 delta=0 pass=9/9
RESULT typing_ruler type_ignores=0
RESULT structure_ratchet passed=25/25 raises=0
RESULT guard_pins passed=670/670
RESULT closure_no_copies rc=0
RESULT env_drift_claims rc=0
RESULT mutation_completeness problems=1 stale=dhw_charges.py:hold_steps.RETURN_DEL.417f1ed9
RESULT ci_predict_mutation ledger_reds=1 added_unpinned=727 total_unpinned=1003 max_unpinned_sites=779
RESULT merge_tree_origin_main rc=1 conflicts=tests/features.py,tests/features_frozen_budgets.json

## Notes

Note: comment-reflow: `00855fd15224` reflowed a 3-line comment at `coordinator.py:4490-4491` into 2 lines so restoring `reader = reader if reader is not None else _live_reader(self)` kept `span_loc` net-zero (`class_excess_loc 15207`, `max_class_loc 6517`, `module_excess_loc 19503`); legitimate bugfix preserving budgets recorded in `e4261c786f00`.
Note: docstring-drift: `dhw_charges.py:204` `hold_steps` docstring says "a combi store's" while line 206 checks `store.limited` (carried from `4415064ab4`).
Note: prior-r1-notes: `emitter_evidence.py:293` unbounded `position` load and `mixing_valve.py:77` `flow_needs_two_zone` docstring drift were unchanged in the r2 delta.
Note: scope-limits: `ci_predict.py --only privacy` was cancelled after hanging >4m; `ref_privacy.py guard` passed on `e4261c786f00..67de17c30c6f` (rc=0). Full `GATE_SCOPE=auto tests/run.sh`, `tests/entities.py`, `tests/features*.py`, `tests/card.mjs`, `ci_predict.py` wiring/agreement/no-recording/left-inert/inert-siblings, and visual PNG re-capture were not re-run in this delta review.
