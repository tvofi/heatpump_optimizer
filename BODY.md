Unify hot-water shortfall reading on `dhw_planner.hot_water_gaps` with `SHORTFALL_K` as its default dead band, keep the combi path raw via `dead_band=0.0`, keep the `dhw_alone=True` walk for arm ranking (M09), and book `result.dhw_breach_cost` from the published tank trajectory (`dhw_temps`).

- `custom_components/heatpump_optimizer/dhw_planner.py`: `hot_water_gaps` and `owed_gaps` accept `dead_band: float = SHORTFALL_K` and zero gaps in `(0, dead_band]` while leaving negative gaps untouched; `hot_water_breach_cost` sums `np.maximum(0.0, gaps)` without repeating `SHORTFALL_K` (returns `0.0` for empty gaps); `DhwPlanner._dhw_shortfall` calls `hot_water_gaps(..., dead_band=0.0)` so `_combi_flux_exchange` keeps raw gaps; the greedy planner calls `hot_water_gaps(requirement, temps) > 0.0`.
- `custom_components/heatpump_optimizer/optimizer.py`: `_store_short` (combi arm, unchanged behavior) passes `dead_band=0.0` to `owed_gaps`; `_dhw_shortfall_k` keeps calling `hot_water_gaps` and inherits `SHORTFALL_K` (alongside `tank_gaps` fed to `plan_breach.publish_causes`); `result.dhw_breach_cost` is computed from `dhw_temps` while `shipped.dhw_breach_cost` inside `arm_through` stays on `dhw_alone=True` when `cop_partload_derate` is set.
- `tests/features_plan.py`: checks for `hot_water_gaps`/`owed_gaps` default `SHORTFALL_K` and `dead_band=0.0`, empty `hot_water_breach_cost`, `_publish_breach_reports` and `plan_breach.publish_causes` dead band, and a part-load derate solve confirming `result.dhw_breach_cost == hot_water_breach_cost(req, dhw_temps, prices) * price_weight` while arm ranking keeps `dhw_alone`.
- `tests/mutation_ledger/killed_by/dhw_planner.py/`: removed three stale records replaced by this diff (`hot_water_breach_cost.CMP_BOUND.1c2bedda.json`, `hot_water_breach_cost.RETURN_DEL.190d526d.json`, `hot_water_gaps.RETURN_DEL.c14d1aad.json`).
- `tests/structure_budgets.json`: recorded `module_excess_loc` down `19950 -> 19949` (`duplication_copies` stays `1 <= 1`, all 24 metrics pass).

## Head

62ee8b1f96e6ed05d808ff61b296e3ed597080fc

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --diff f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d...HEAD --cmd 'python3 <mut_check>'` killed 20 of 22 mutants (`MUT_RC=1`, 6.7 s baseline):
- Killed: all 6 non-equivalent `LINE_REVERT`s (including `optimizer.py:5980` reverting `result.dhw_breach_cost = shipped.dhw_breach_cost`, `optimizer.py:391` dropping `dead_band=0.0`, and `dhw_planner.py:159` dropping the dead band), plus all `RETURN_DEL`, `CMP_BOUND`, `CONST_SWAP`, and `STMT_DEL` mutants across `dhw_planner.py:159,171,178,1551,2077` and `optimizer.py:391,5980`.
- Survived (2 equivalent `LINE_REVERT`s):
  - `custom_components/heatpump_optimizer/dhw_planner.py:1551 LINE_REVERT` (`gaps = requirement - temps[1 : plan.size + 1]`): same subtraction as `hot_water_gaps(requirement, temps, dead_band=0.0)` when `requirement`, `plan`, and `temps[1:]` share length.
  - `custom_components/heatpump_optimizer/dhw_planner.py:2077 LINE_REVERT` (`short = np.flatnonzero(requirement - temps[1:] > SHORTFALL_K)`): same mask as `hot_water_gaps(requirement, temps) > 0.0` when `temps` leads with the initial tank temperature.

Checks run at `62ee8b1f96e6ed05d808ff61b296e3ed597080fc`:
- `tests/structure.py --record`: exit 0 (`module_excess_loc 19950 -> 19949`, `duplication_copies 1 <= 1`).
- `tests/features_dhw.py`: exit 0 (`ALL 135 FEATURE CHECKS (DHW SEAM) PASSED`).
- `tests/features_model.py`: exit 0 (`ALL 683 FEATURE CHECKS (MODEL SEAM) PASSED`).
- `tests/features_surface.py`: exit 0 (`ALL 1321 FEATURE CHECKS (SURFACE SEAM) PASSED`).
- `tests/features_plan.py`: exit 0 (`ALL 593 FEATURE CHECKS (PLAN SEAM) PASSED`).
- `dev/audit/harnesses/features_freeze.py --check`: exit 0 (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
- `tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`).
- `tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries`).

## Unpinned sites

7 new unpinned sites reported by `tools/pr/ci_predict.py --base f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` (all covered by `tests/features_plan.py` and `tests/features_dhw.py`, left for `mutation-autofix` to pin):
- `custom_components/heatpump_optimizer/dhw_planner.py:159 CMP_BOUND*2`: `<= dead_band` -> `<` killed by `0.05` boundary check; `> 0.0` -> `>= 0.0` is equivalent (maps `0.0` to `0.0`).
- `custom_components/heatpump_optimizer/dhw_planner.py:159 RETURN_DEL`: killed by `hot_water_gaps` checks in `tests/features_plan.py`.
- `custom_components/heatpump_optimizer/dhw_planner.py:171 RETURN_DEL`: killed by `owed_gaps` checks in `tests/features_plan.py`.
- `custom_components/heatpump_optimizer/dhw_planner.py:178 CLAMP_DROP`: killed by negative-gap check in `tests/features_plan.py`.
- `custom_components/heatpump_optimizer/dhw_planner.py:178 RETURN_DEL`: killed by `hot_water_breach_cost` checks in `tests/features_plan.py`.
- `custom_components/heatpump_optimizer/dhw_planner.py:2077 CMP_BOUND`: killed by greedy planner tolerance check in `tests/features_dhw.py` (`_gw_buys(0.0) == 0.0`).
- `custom_components/heatpump_optimizer/optimizer.py:391 CLAMP_DROP`: killed by `_store_short` warmer-step check in `tests/features_plan.py`.

## Null control

At base `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`:
- New checks failed before the fix: `hot_water_gaps(..., dead_band=0.0)` raised `TypeError`; `_publish_breach_reports([50.0, 0.05], [99.0, 49.96, 0.0])` returned `0.05` instead of `0.0`; `plan_breach.publish_causes` emitted `{'dhw_floor_breach_c': 0.05, 'dhw_floor_breach_causes': ['idle_fuse']}` instead of `{}`; on `extreme_prices` with `cop_partload_derate=0.3` and `price_weight=2.0`, `result.dhw_breach_cost` was `0.0` while the published walk's shortfall cost was `7024.311456372789` (and arm ranking returned `0.0`).
- 216 part-load derate solves (24 rows: 4 bases x 3 derates `{0.15, 0.3, 0.45}` x 2 legs x 9 price draws `{0..8}`): `hash_diff=0`, `obj_diff=0`. Base booked `0.0` while the published walk breached on `68/216` solves (raw gaps `0.0795` to `0.4922 K`; value differed on `156/216`). Head has `0` sign or value disagreements (`max_rel=0.000e+00`). On all `20` derate solves with `0 < raw_gap <= 0.05`, `hot_water_gaps` returns `0.0` and `result.dhw_breach_cost` is `0.0`.
- 138 `no_midway_cop` solves from `a1` (46 rows x 3 draws): `hash_diff=0` across all 138. The 126 non-derate solves have `obj_diff=0` and max relative `booked` delta `4.204e-16` (14 combi solves, IEEE-754 summation order). The 12 `part3` solves have `hash_diff=0`; 7 differed before (5 booked `0.00` while the published walk was `0.08` to `0.45 K` short) and all 12 match their published walk at head.
- 12 extra non-derate solves (`winter_single_dhw`, `winter_single_dhw+legs`, `extreme_prices`, `extreme_prices+legs` x 3 draws, bringing pure non-derate coverage to 138 solves): `diffs=0` across hash, objective, and `dhw_breach_cost`.

## Figures

none

## Red checks

- `tools/pr/ci_predict.py --base f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` exits 1 with 26 stale mutation-ledger pins inherited from `handoff/r12-simplify-p08` (none introduced by this diff). Against `origin/main` (`ab7f45c2ad69`), `ci_predict.py` exits 1 with 41 inherited reds (governance/wave-script, ledger, closures). No cheaper detector exists beyond `tests/mutation_table.py --scope changed` and `ci_predict.py` already run.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
