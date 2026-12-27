R12-BATCH-I2-SIMPLIFY r2: merges `origin/main` (`5058e9d1086f`) into Batch I-2 (`f84eb1e956`), fixes the 3 review blockers, and pins 24 of the 39 new Batch I-2 / stacked unpinned mutation sites (`821` at `f84eb1e956` -> `789` vs `791` at `84939239831e`, net `-2`).

Commits over `f84eb1e956`:
- `e9dfcbfed3`: merge `origin/main` (`5058e9d1086f`) into `f84eb1e956`; resolved the sole conflict in `tests/features_model.py` by dropping the look-back section moved to `tests/features_actuation.py` by `d5e39d1a1f` (using `const.LEAD_BUCKETS`) and keeping `R12-ONE-ENGINE-P1`. Auto-merged `tests/structure_budgets.json` records `module_excess_loc=19527` (zero budget raises across `tests/*_budgets.json`).
- `548e4c8ef2`:
  - `custom_components/heatpump_optimizer/optimizer.py` (`_refused_heat`): treat empty `dhw_power_schedule` (`len(raw) == 0`) as `np.zeros_like(sched)` so `_tighten_buffer_caps` does not raise `IndexError` on `OptimizationResult`'s default `[]`. Fixes `tests/guard_pins.py` (`56de38e4`, `df066a5f`, `bbcded8a`: 663/663) and `tests/features_model.py` (730/730).
  - `tests/features_actuation.py` (`_zr_slots`): replace removed `ZoneActuationSlot` (`68cabfb91f`) with group `rooms`/`sensor_entity` thermostat ids, assert `not hasattr(_zr_zg, "ZoneActuationSlot")`, and keep the check that writes reach `switch.hp` alone. Fixes `tests/features_actuation.py` (673/673).
  - `tests/features_surface.py` (`R12-OUTSIDE-REPORT-LEARN-WHY`): start `_why_far` at `18.3` C and expect `limit_c == 17.5` (the night setback floor at `2026-01-16T05:00:00+00:00`). From `19.0` C, `#4952` (`33051003d4`) onward finds a lower-objective coasting plan (`25.583547` vs `25.842730` on `5058e9d1086f` under both `origin/main` and `HEAD` objectives), so step 0 is `idle_coasting`. Fixes `tests/features_surface.py` (1378/1378).
- `828931b47a`: pin 20 Batch I-2 / stacked sites (18 ledger files) via `tests/mutation_table.py --pin-killed --base 84939239831e` (`assistant.py:494`, `away.py:366`, `coordinator.py:1012`, `heat_energy.py:625, 631, 645 x4, 651, 671 BOOLOP`, `learning_freeze.py:127`, `thermal_model.py:1681, 1736`, `wood_fuel.py:192, 194 x2, 197, 433, 535`).
- `f8e571a8be`: pin 4 `wood_share` sites (3 ledger files) via `tests/mutation_table.py --pin-killed --base 84939239831e --scripts tests/features_surface.py` (`valve_store.py:987, 999 x2, 1009`).

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched vs `origin/main` (`5058e9d1086f`). Remote `refs/heads/main` moved to `4d5b96bb0133` after the merge.

## Head

`f8e571a8bec4c4f81f47c6c243ce038c73418027`

## Mutation proof

- Bug 1 (`optimizer.py:1991 LINE_REVERT`): `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff f84eb1e956...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:1991 LINE_REVERT' --cmd 'python3 tests/guard_pins.py'` printed `VACUOUS custom_components/heatpump_optimizer/optimizer.py:1991 LINE_REVERT rule A: killed by tests/guard_pins.py, none of which the diff added or changed` (the killing tests `56de38e4`, `df066a5f`, `bbcded8a` already existed in `tests/guard_pins.py`, failing 3 of 663 on `f84eb1e956` and passing 663 of 663 at `f8e571a8be`).
- 24 of 39 Batch I-2 / stacked unpinned sites over `84939239831e` pinned with deferred baselines and null control (`assistant.py:46 NULL_COMMENT` and `coordinator.py:421 NULL_COMMENT` survived):
  - `tests/assistant.py`: `assistant.py:494` (`same_setting`).
  - `tests/wood_advisor.py`: `wood_fuel.py:197, 535`.
  - `tests/guard_pins.py`: `away.py:366`, `learning_freeze.py:127`, `thermal_model.py:1681, 1736`.
  - `tests/features_inputs.py`: `coordinator.py:1012`, `heat_energy.py:625, 631, 645 (x4), 651, 671 BOOLOP`, `wood_fuel.py:192, 194 (x2), 433`.
  - `tests/features_surface.py`: `valve_store.py:987, 999 (x2), 1009` (`wood_share`).

## Null control

- Bug 1: at `f84eb1e956`, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` failed 3 of 663 (`56de38e4`, `df066a5f`, `bbcded8a`); at `548e4c8ef2`, passed 663 of 663.
- Bug 3 cross-objective check on `_WHY_DEAR`, `outdoor=4.0`, `room=19.0`:
  - Under `5058e9d1086f` objective: `HEAD` plan `total=25.583547` (`energy=18.4175`, `comfort=7.1655`, `floor:upper=0.0004`, `end_heat=0.0001`), `main` plan `total=25.842730` (`energy=19.472`, `comfort=6.3707`).
  - Under `HEAD` objective: identical numbers (`25.583547` vs `25.842730`).
  - At `room=18.3`, `outdoor=4.0`: `power_schedule[0]=0.2511`, `upper_temp_trajectory[1]=18.253`, `space_reason=later_floor`, `floor={'zone': 'upper', 'limit_c': 17.5, 'with_c': 17.5, 'without_c': 16.7, 'at': '2026-01-16T05:00:00+00:00'}`, `cfg.get_temp_bounds(5, when=floor_at)=(17.5, 23.0)`.
- `tests/features_dhw.py` pre-existing check `_lim_cold` on `#4952` (`33051003d4`) matches `HEAD` identically: `limited={40.0: 0.832, 45.0: 0.694, 50.0: 0.659}`, `free={40.0: 0.612, 45.0: 0.506, 50.0: 0.601}`.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 663 GUARD PIN CHECKS PASSED`
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 1378 FEATURE CHECKS (surface) PASSED`
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 730 FEATURE CHECKS (MODEL SEAM) PASSED` (ran to summary; outer command timed out right after printing the summary line)
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ALL 673 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25 metrics exact, `class_excess_loc=15275`, `max_class_loc=6619`, `module_excess_loc=19527`, `in_function_copies=0`, `methods_over_150=10`, `methods_over_200=5`, zero budget raises)
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: exit 0 (`no closures, fast, governance or instrument red predicted against 5058e9d1086f`)
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 8964 line(s) added since 5058e9d1086f judged, 0 refused`
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 84939239831e`: `789 unpinned site(s) against 791 at the ratchet base 84939239831e79fce90343e76f9066c53cfc41d6, 15 of them added by this diff`

## Red checks

- `tests/features_dhw.py`: 2 of 151 failed (pre-existing from `#4952` `33051003d4`, untouched by Batch I-2 or this repair):
  - `small radiators that need 47.8 C water ...`: `{40.0: (0.832, 45.62, 47.77), 45.0: (0.694, 45.44, 47.77), 50.0: (0.659, 45.57, 47.77)}` vs free `{40.0: 0.612, 45.0: 0.506, 50.0: 0.601}`. Identical to `33051003d4`.
  - `a combi store's plan that fills the store to its limit pays for no heat the full store refuses`: `0.000 kWh refused in 154 steps, store to 55.00 C` (expects `_lim_n == 96`; `_combi_flux_beside` invokes `step()` twice on 29 hot-water steps alongside 96 outer steps: `96 + 2 * 29 = 154`, zero heat refused).
- `mutation`: 15 added sites over `84939239831e` remain unpinned (total `789` vs `791` at `84939239831e`, net `-2`).
- `tests / mutation` at f8e571a8bec4: red by construction on the 515 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

Remaining 15 unpinned sites over `84939239831e` (for CI `mutation-autofix` on parallel shards; `tests/features.py` / `tests/features_plan.py` / `tests/entities.py` were not run locally within the 10-minute command cap):
- `custom_components/heatpump_optimizer/coordinator.py:1214 RETURN_DEL` (survived `features_inputs.py`, `features_surface.py`)
- `custom_components/heatpump_optimizer/coordinator.py:4480 GUARD_OFF` (survived `features_inputs.py`)
- `custom_components/heatpump_optimizer/heat_energy.py:671 RETURN_DEL` (survived `features_inputs.py`)
- `custom_components/heatpump_optimizer/optimizer.py:6069 GUARD_OFF` (survived `features_surface.py`)
- `custom_components/heatpump_optimizer/optimizer.py:6073 GUARD_OFF` (survived `features_inputs.py`)
- `custom_components/heatpump_optimizer/optimizer.py:6293 GUARD_OFF` (pending `features.py` / `features_plan.py`)
- `custom_components/heatpump_optimizer/optimizer.py:6295 GUARD_OFF` (survived `features_inputs.py`, `features_surface.py`)
- `custom_components/heatpump_optimizer/thermal_model.py:1284 RETURN_DEL` (pending `entities.py` / `features.py`)
- `custom_components/heatpump_optimizer/thermal_model.py:3387 GUARD_OFF` (survived `features_inputs.py`, `features_surface.py`)
- `custom_components/heatpump_optimizer/valve_store.py:991 CLAMP_DROP` (`wood_share`; survived `_bd_split` check)
- `custom_components/heatpump_optimizer/valve_store.py:993 CLAMP_DROP` x2 (`wood_share`; survived `_bd_split` check)
- `custom_components/heatpump_optimizer/valve_store.py:1001 CLAMP_DROP` (`wood_share`; survived `_bd_split` check)
- `custom_components/heatpump_optimizer/valve_store.py:1003 CLAMP_DROP` (`wood_share`; survived `features_surface.py`)
- `custom_components/heatpump_optimizer/valve_store.py:1008 CLAMP_DROP` (`wood_share`; killed by `_bd_split` check, not yet shard-pinned)

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
