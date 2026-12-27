Both solve paths of `custom_components/heatpump_optimizer/optimizer.py` take the steps they share from one frame, and the money enumerator can read a bill that such a frame hands on (R12-MOVE-M6-SOLVE-FRAME, ADR-R12-053, parts A and B of the design at `b54a79181a34`, approved at `c8044efeb58d`). Ported cleanly onto `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), without the unmerged `batch-d-solver` stack (`8846b9404f`) that sat under `161aeadf7ce5`. No issue is filed for this move, so this closes none.

**No behaviour changes.** Plans, figures and log lines are equal in every bit across all 86 installs compared, no golden moves, and neither claim file differs from `origin/main`.

**Part A (`5bfb5a840e`).** `tools/audit/classes/n_objective_as_money.py` judges `paid_cost_of` where a frame binds it, and any bill handed inline as `baseline_cost` or `predicted_cost`. Five plants join `dev/audit/config/class_ratchet.json` under `N-objective-as-money`.

**Part B (`9ef9a47957`), plus pin/record commits (`447073843f`, `07757c69cf`, `daa15a0dac`, `970d615921`).** `_framed` runs `WeatherSeries.from_horizon`, `_solve_objectives`, `_compute_baseline_power`, `baseline_cost` and `_anticipatory_weights` once before invoking the path's `_solve_space_only` or `_solve_with_dhw`, and runs `_settle_horizon`, `_planned_fuel_sek`, `savings`, the completion log line, `_build_result` and `replace(..., **plan.stamped)` once after. `_optimize_space_only` and `_optimize_with_dhw` keep their names and signatures and delegate through lambdas. The hot-water reference end uses `replace(ref.baseline_end, dhw_temperature=dhw_setpoint)` instead of mutating `baseline_end` in place. Three `batch-d-solver`-only seams absent on `origin/main` (`_start_anchor`, `_zone_walk`, `unpriced_space`) are omitted; `origin/main`'s `run_why=slot_drivers.judge_runs(...)` rides on `_Solved`.

**Part C is not here.** The approved design and prior review (`probe/pre-m6-solve-frame-161aeadf-local`) keep part C apart from this move so parts A and B remain bit-identical.

## Head

`970d61592115e71a85972ede2c91509a997b47a6`, on `5058e9d1086f91df5e33afec140ce3120f1197e2` (measured 2026-12-27T15:10:49Z).

## Mutation proof

HAND-OWED: the changed lines are not one-to-one edits, so six faults were planted in a scratch copy of `optimizer.py` and run against the section `one frame around both solve paths (R12-MOVE-M6-SOLVE-FRAME)` of `tests/features_plan.py`:

- Clean control: `rc=0 fails=0`.
- `space_bills_shipped` (`heat_space` -> `optimal_power`): `rc=1 fails=2` (both billing checks red).
- `saving_drops_fuel` (`- sum(fuel_cost.values())` dropped): `rc=1 fails=1`.
- `end_caps_dropped` (`dhw_caps=plan.end_caps` -> `None`): `rc=1 fails=1`.
- `reference_end_mutated` (`replace(...)` -> `ref.baseline_end`): `rc=1 fails=1`.
- `dhw_baseline_dropped` (`ref.baseline_power + baseline_dhw` -> `ref.baseline_power`): `rc=1 fails=1`.
- `stamped_dropped` (`**plan.stamped` dropped): `rc=1 fails=1`.

All 8 moved/rewritten candidate sites in `optimizer.py` are pinned (0 added unpinned sites vs `5058e9d1086f91df5e33afec140ce3120f1197e2`):
- 6 sites pinned by `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/guard_pins.py --jobs 1` (`5782 RETURN_DEL`, `5789 CLAMP_DROP`, `5918 RETURN_DEL`, `6053 CMP_BOUND`, `6097 CLAMP_DROP`, `6114 CMP_BOUND`), all killed by `tests/guard_pins.py` (baseline `rc=0 failed=0`, null comment control survived).
- `5977 CLAMP_DROP` (`713bdcbf`) verified against the `_cr_ib` block of `tests/features_plan.py` (baseline `rc=0`, null comment control `rc=0`, mutant `rc=1`, `1 of 2 cr_ib FAILED`).
- `5795 CLAMP_DROP` (`aaac6c45`) pinned by `_mpo_aaac6c45` added to `tests/guard_pins.py` and recorded by `mutation_table.py --pin-killed --base origin/main --scripts tests/guard_pins.py --jobs 1` (`PIN KILLED: 1 pinned, 0 left unpinned`).

## Null control

- On `5058e9d1086f91df5e33afec140ce3120f1197e2`, the frame section of `tests/features_plan.py` fails 4 of 6 checks: all 7 shared steps (`_anticipatory_weights`, `_build_result`, `_compute_baseline_power`, `_planned_fuel_sek`, `_settle_horizon`, `_solve_objectives`, `savings`) read 2 call sites instead of 1, and `baseline_end.dhw_temperature` is mutated in place.
- `python3 tools/audit/classes/n_objective_as_money.py` reads `RESULT seams=0` on both base and head; `--controls` passes `18` rows (`failed=0`), including the 5 new hand-over plants.
- `python3 dev/audit/harnesses/r12_solve_frame_ab.py compare` across `origin/main` and this head reports `RESULT installs=86 fields=4644 logs=93 differing=0`.

## Figures

Base (`5058e9d1086f91df5e33afec140ce3120f1197e2`), then head (`970d61592115e71a85972ede2c91509a997b47a6`).

- Shared steps with more than one call site, of 7 on `origin/main`: 7 -> 0 (`tests/features_plan.py`, section `one frame around both solve paths (R12-MOVE-M6-SOLVE-FRAME)`: 6 of 6 passed).
- Bit-for-bit A/B solve comparison: `RESULT installs=86 fields=4644 logs=93 differing=0` (`python3 dev/audit/harnesses/r12_solve_frame_ab.py compare`, 50 goldens + 36 extra including approach, fuel, combi, blocked cold tank, failure, duty, clamp, and zone groups).
- Enumerator: `RESULT seams=0`, `RESULT controls_classes=1 failed=0` (`python3 tools/audit/classes/n_objective_as_money.py` and `--controls`).
- Class ratchet: `RESULT classes=1 controls_run=1 void=1 failed=0` (`PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test --only N-objective-as-money`).
- Structure ratchet: `STRUCTURE RATCHET PASSED` (`python3 tests/structure.py`, `recorded_at 5058e9d1086f91df5e33afec140ce3120f1197e2`): `class_excess_loc` 15400 -> 15302 (-98), `duplication_copies` 1 -> 0 (-1), `module_excess_loc` 19719 -> 19716 (-3); no metric rose.
- Architecture score: `Architecture score: dS +3.7054 IMPROVES` (`duplication_copies 3 -> 2 +3.7054`, no metric rises; `python3 tools/audit/archscore/score.py --diff origin/main HEAD`).
- Mutation table ratchet: `254 unpinned site(s) of 11735 candidate sites, 254 at the ratchet base 5058e9d1086f91df5e33afec140ce3120f1197e2`, `MUTATION TABLE PASSED (empty pool)` (`python3 tests/mutation_table.py --scope changed --base origin/main --max 0`).
- Privacy and tmp-path checks: `ref_privacy --check` 0 refused (477 added lines judged), `tmp_paths.py --check` 0 refused.
- Typing ruler: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`).
- Guard pins: `rc=0 failed=0` (`tests/guard_pins.py`, run as `mutation_table.py --pin-killed` baseline).
- Scoped gate selection: `MODE: SCOPED -- 38 script(s) run, 6 scoped out` (`python3 tests/closure.py select --diff origin/main`).

D12: the 86 installs cover single- and two-zone houses, space-only and hot-water paths, buffer, combi and wood stores, second sources, priced fuels, clamped levels, priced duty switches, blocked hot water on a cold tank, learned approach, and solver failure. Null control: 0 of 4644 fields and 0 of 93 log lines differ.

## Red checks

none known on this branch's diff. Note on local runtime limits on the shared host: full `tests/features_plan.py`, full `tests/features.py`, full `tests/harness_headers.py`, and `mutation_table.py --scope changed` across all 35 drivers hit the 10-minute per-command limit locally and are left to CI (the frame section of `tests/features_plan.py` passed 6/6 locally, `tests/guard_pins.py` passed `rc=0 failed=0`, and `mutation_table.py --scope changed --base origin/main --max 0` passed `254 == 254`). `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` scoped prepr was run for body checks.

## Forward-carry

- `custom_components/heatpump_optimizer/optimizer.py`: reconcile `batch-d-solver` (`8846b9404f`) with `_framed` when batch D lands (`_start_anchor`, `_zone_walk`, `unpriced_space`). Carry: dismissed: batch D is unmerged on `origin/main`
- `custom_components/heatpump_optimizer/optimizer.py`: space path settles the shipped draw while billing the received draw under a learned approach (part C, kept out of this move to preserve bit-identical behaviour; prior review routed it to `R12-SEAM-solver-tank-credit`, which is not in the R11 roster). Carry: dismissed: pending confirmation for part C, reported to the orchestrator

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
