Reapply the P09 hot-water shortfall dead-band unification cleanly onto `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), drop the stale `handoff/r12-simplify-p08` ancestor stack, fix the `derate-better-objective-regression` in `_better_objective`, and pin every changed mutation site under `tests/mutation_ledger/killed_by/dhw_planner.py/`.

- `dhw_planner.hot_water_gaps(requirement, temps, *, dead_band=SHORTFALL_K)` applies the `SHORTFALL_K` dead band as a single `np.where((g := req[:steps] - planned[:steps]) <= dead_band, np.minimum(g, 0.0), g)` expression so positive gaps at or below `dead_band` read `0.0`, negative gaps stay negative, and callers needing raw gaps pass `dead_band=0.0`. Removing the redundant `g > 0.0` side avoids a two-site `CMP_BOUND` anchor whose second site was equivalent.
- `dhw_planner.hot_water_breach_cost` delegates the dead band to `hot_water_gaps` and sums `np.maximum(0.0, gaps)`.
- `DhwPlanner._dhw_shortfall` calls `hot_water_gaps(requirement, temps, dead_band=0.0)`; `optimizer._dhw_shortfall_k` and `plan_breach.publish_causes` inherit `SHORTFALL_K` from `hot_water_gaps`.
- `OptimizationResult` adds `_ranked_dhw_breach_cost: float | None = None`; `_optimize_with_dhw` stores the published walk's breach cost in `result.dhw_breach_cost` and `shipped.dhw_breach_cost` (`dhw_alone=True` under a part-load derate) in `result._ranked_dhw_breach_cost`. `_better_objective` ranks on `_ranked_dhw_breach_cost` when present and falls back to `dhw_breach_cost` otherwise.
- Added 5 checks in `tests/features_plan.py` (dead band vs `dead_band=0.0`, `_publish_breach_reports` vs `publish_causes`, `_better_objective` ranking + null control, and the `extreme_prices` part-load derate `smart_write` regression check) and 3 pin checks in `tests/guard_pins.py`.

## Head

`a0043a2753906462065ee0d798c45212ae59ec54`

## Mutation proof

- `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/manual_plan.py --jobs 1`: pinned `dhw_planner.py:156 RETURN_DEL` (`fcc7a9e1`) and `dhw_planner.py:163 RETURN_DEL` (`3e147544`).
- `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/guard_pins.py --jobs 1`: `PIN KILLED: 3 pinned, 0 left unpinned` (`dhw_planner.py:156 CLAMP_DROP`, `dhw_planner.py:156 CMP_BOUND`, `dhw_planner.py:163 CLAMP_DROP`; baseline `rc=0 failed=0 22s`; null control `dhw_planner.py:115 NULL_COMMENT` survived).
- `python3 tests/mutation_table.py --scope changed --base origin/main --max 0`: `rc=0` (`254 unpinned site(s) of 11737 candidate sites, 254 at the ratchet base 5058e9d1086f91df5e33afec140ce3120f1197e2; MUTATION TABLE PASSED (empty pool)`).
- `tools/audit/seat/mutant_run.py --diff origin/main...HEAD --path custom_components/heatpump_optimizer/dhw_planner.py --cmd "python3 /tmp/p09_r2_fast.py" --timeout 60 --report-only`: killed 9 of 10 mutants; only `dhw_planner.py:1554 LINE_REVERT` (`gaps = requirement - temps[1 : plan.size + 1]`) survived (equivalent to `hot_water_gaps(requirement, temps, dead_band=0.0)`).
- `tools/audit/seat/mutant_run.py --diff origin/main...HEAD --path custom_components/heatpump_optimizer/optimizer.py --cmd "python3 /tmp/p09_r2_checks.py" --timeout 240 --report-only`: killed 3 of 4 mutants (`2198 STMT_DEL`, `6127 LINE_REVERT`, `6127 STMT_DEL`); only `optimizer.py:2745 STMT_DEL` survived because `getattr(plan, "_ranked_dhw_breach_cost", None)` supplies the same `None` default when the dataclass field declaration is removed.
- Regression repro (`extreme_prices` with `cop_partload_derate=0.3`, `buffer_tank_volume=300.0`, `mixing_valve_mode="smart_write"`, `price_weight=2.0`): `booked=7024.311456372789`, `walk=7024.311456372789`, `obj=284.3813560702629`, `arm_ranked=0.0`, `_better_objective` pairs `[(0.0, 7024.311456372789), (0.0, 7024.311456372789)]`.
- Scoped suite results at `a0043a2753`: `tests/structure.py` `rc=0` (all 25 metrics within budget: `class_excess_loc 15400 <= 15400`, `module_excess_loc 19719 <= 19719`, `duplication_copies 1 <= 1`, `in_function_copies 2 <= 2`, `seam_cut_total 400 <= 400`), `dev/audit/harnesses/features_freeze.py --check` `rc=0`, `tools/audit/seat/ref_privacy.py --check` `rc=0`, `tools/audit/seat/tmp_paths.py --check` `rc=0`, `tests/features_cycle.py` `rc=0` (91 checks), `tests/finite_boundary.py` `rc=0` (165 checks), `tests/manual_plan.py` `rc=0` (187 checks), `tests/guard_pins.py` `rc=0` (661 checks, before amending the 3 JSON ledger files), `tests/features_dhw.py` `rc=0` (104 checks, before amending the 3 JSON ledger files), `tools/pr/ci_predict.py --base origin/main` `rc=0` (0 reds predicted).

## Null control

- On `origin/main` (`5058e9d1086f`): all 5 new checks in `tests/features_plan.py` failed (`hot_water_gaps(..., dead_band=0.0)` raised `TypeError`; `_bp_report([50.0, 0.05], [99.0, 49.96, 0.0])` returned `0.05`; `_bp_cause_info` returned `{'dhw_floor_breach_c': 0.05, 'dhw_floor_breach_causes': ['idle_fuse']}`; `_better_objective` with `_ranked_dhw_breach_cost=0.0` returned `False` for keeping `lo`; derate `smart_write` repro returned `result.dhw_breach_cost=0.0` while `walk_cost=7024.311456372789`).
- `_better_objective` null control in `tests/features_plan.py`: an entry without `_ranked_dhw_breach_cost` falls back to `dhw_breach_cost` and ranks `285.0 + 0.0` ahead of `284.0 + 7024.3115`.
- Comment-only null control `dhw_planner.py:115 NULL_COMMENT` survived both `tests/manual_plan.py` and `tests/guard_pins.py` during `--pin-killed`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
