Unify the hot-water shortfall dead band in `dhw_planner.hot_water_gaps`, book the published walk in `result.dhw_breach_cost`, and keep the `dhw_alone` arm ranking under a part-load derate (`R12-SIMPLIFY-P09-SHORTFALL`). Stacked cleanly on `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) without the stale `handoff/r12-simplify-p08` ancestor stack (which holds unrelated changes and stale pins).

- `dhw_planner.hot_water_gaps(requirement, temps, *, dead_band=SHORTFALL_K)` applies the `SHORTFALL_K` dead band in a single `np.where((g := req[:steps] - planned[:steps]) <= dead_band, np.minimum(g, 0.0), g)` expression so positive gaps at or below `dead_band` read `0.0`, negative gaps stay negative, and callers needing raw gaps pass `dead_band=0.0`.
- `dhw_planner.hot_water_breach_cost` delegates the dead band to `hot_water_gaps` and sums `np.maximum(0.0, gaps)`.
- `DhwPlanner._dhw_shortfall` calls `hot_water_gaps(requirement, temps, dead_band=0.0)`; `optimizer._dhw_shortfall_k` and `plan_breach.publish_causes` inherit `SHORTFALL_K` from `hot_water_gaps`.
- `OptimizationResult` adds `_ranked_dhw_breach_cost: float | None = None`; `_optimize_with_dhw` stores the published walk's breach cost in `result.dhw_breach_cost` and `shipped.dhw_breach_cost` (`dhw_alone=True` under a part-load derate) in `result._ranked_dhw_breach_cost`. `_better_objective` ranks on `_ranked_dhw_breach_cost` when present and falls back to `dhw_breach_cost` otherwise.
- Adds checks in `tests/features_plan.py` (dead band vs `dead_band=0.0`, `_publish_breach_reports` vs `publish_causes`, `_better_objective` ranking plus null control, and the `extreme_prices` part-load derate `smart_write` regression check) and 3 pin checks in `tests/guard_pins.py`, and updates the 6 mutation ledger entries under `tests/mutation_ledger/killed_by/dhw_planner.py/` to match the changed sites.
- Reapplies the `handoff/r12-simplify-p09-shortfall-r2` (`a0043a2753906462065ee0d798c45212ae59ec54`) change onto `0e3e1740ef6ed58f5418322dc091dc8d2911876d` (`0e3e1740ef..b4890a49ea` on `origin/main` did not touch any of the 10 changed files or budget files).

## Head

`58502f437723a18869ab88a5837e366a18cf3150`

## Mutation proof

- `tests/mutation_table.py --scope changed --base 0e3e1740ef --max 0` (at `58502f437723a18869ab88a5837e366a18cf3150`): `rc=0` (`254 unpinned site(s) of 11804 candidate sites, 254 at the ratchet base 0e3e1740ef6ed58f5418322dc091dc8d2911876d; the ledger agrees with the deterministic inventory`; `MUTATION TABLE PASSED (empty pool)`).
- `tools/pr/ci_predict.py --base 0e3e1740ef` (at `58502f437723a18869ab88a5837e366a18cf3150`): `rc=0` (`CI PREDICT: no closures, fast, governance or instrument red predicted against 0e3e1740ef6e`).
- Checks run on the byte-identical tree immediately before committing `58502f437723a18869ab88a5837e366a18cf3150`:
  - `tests/structure.py`: `rc=0` (`STRUCTURE RATCHET PASSED`; 25/25 metrics within budget, including `class_excess_loc 15335 <= 15335`, `module_excess_loc 19661 <= 19661`, `duplication_copies 1 <= 1`, `in_function_copies 2 <= 2`, `seam_cut_total 398 <= 398`; zero budget raises).
  - `tests/closure.py no-copies`: `rc=0` (`closure: no test file defines a symbol production also defines`).
  - `dev/audit/harnesses/features_freeze.py --check`: `rc=0` (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
  - `tools/audit/seat/ref_privacy.py --check`: `rc=0` (`0 refused`).
  - `tools/audit/seat/tmp_paths.py --check`: `rc=0` (`0 refused, 0 stale allow entries`).
  - `tests/guard_pins.py`: `rc=0` (`ALL 661 GUARD PIN CHECKS PASSED`, including the 3 `R12-MUTATION hot_water_gaps` pins).
  - `tests/features_plan.py`: `rc=0` (`ALL 549 FEATURE CHECKS (PLAN SEAM) PASSED`).
  - `tests/features_dhw.py`: `rc=0` (`ALL 104 FEATURE CHECKS (DHW SEAM) PASSED`).

## Null control

- On unedited `0e3e1740ef6ed58f5418322dc091dc8d2911876d` with the new test hunks applied first:
  - `hot_water_gaps([50.0], [99.0, 49.96], dead_band=0.0)` raised `TypeError: hot_water_gaps() got an unexpected keyword argument 'dead_band'`.
  - `_dhw_shortfall_k([50.0, 0.05], [99.0, 49.96, 0.0])` returned `0.05` (expected `0.0`).
  - `plan_breach.publish_causes` returned `{'dhw_floor_breach_c': 0.05, 'dhw_floor_breach_causes': ['idle_fuse']}` (expected `{}`).
  - `_better_objective` with `_ranked_dhw_breach_cost=0.0` on `lo` returned `False` for keeping `lo`.
  - `tests/guard_pins.py` failed in `_hot_water_gaps_pins` with `TypeError: hot_water_gaps() got an unexpected keyword argument 'dead_band'`.
  - `extreme_prices` with `cop_partload_derate=0.3`, `buffer_tank_volume=300.0`, `mixing_valve_mode="smart_write"`, `price_weight=2.0` returned `result.dhw_breach_cost=0.0` while `walk_cost=7024.311456372789`.
- In `tests/features_plan.py`, the `_better_objective` null control verifies that an entry without `_ranked_dhw_breach_cost` falls back to `dhw_breach_cost`.

## Figures

none

## Red checks

- Pre-existing `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`, introduced in `e1d4ff6046`, untouched by this diff): out of scope for `R12-SIMPLIFY-P09-SHORTFALL`; cause is repeated `\s+` / `\S+` quantification inside `(?:-[Cc]\s+\S+\s+)*` in that shell-command matcher. Process state: pre-existing on `origin/main` in `dev/audit/harnesses/mutant_guard.py`, not introduced or touched by this PR. Cheaper detector: CodeQL / static regex check only; tracked separately from this solver shortfall change.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
