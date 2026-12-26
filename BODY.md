R12-OWNER-ASSISTANT-GUIDE part 1a, originally built on base `d802c2075ef75e6b29db94c840bf29dded2b6eac` from approved design `697059b1e85de4443816475bd2e49aaa11990607` (verdict `5b9be885010b670433984e49750bf203ae6d3158`), now merged with `origin/main` at `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`, measured `2026-12-26T17:04Z`). Adds one pure judge (`setup_check.py`), one recorder reader (`setup_history.py`, shared with `debugger.py`), one read-only options page (`setup_page.py`), nine rules (the design's seven plus the two 26 December coordinator additions: `same_water` and `outlet_limit`), the checks for the 11 quick-setup answers with the device page moved first, one new unassigned choice (`heater_on_power_meter`), `process_plant.waters_apart` replacing `flow_meter._separated`, removal of `slab_seed.judge`'s `floor_return_implausible` notice while keeping `refusal` unchanged, a NaN duty-dropout guard in `setup_check._stops`, translations across six languages (`da`, `de`, `en`, `fi`, `nb`, `sv`), removal of eight stale mutation-ledger pins for lines replaced by this branch, and reconciliation of `origin/main`'s duplicate `return_sensor_shared` check.

No assistant file is removed in part 1a (removal stays in part 1c). Nothing is written before the user submits. Part 1a itself changes no solver, plan input, learner or plant file; the merge preserves both `origin/main` (`v11.3.1`) and base `d802c2075ef75e6b29db94c840bf29dded2b6eac` behavior.

### Merge with `origin/main` (`d8f38327b872`, `v11.3.1`) and `return_sensor_shared` reconciliation

1. **Zero-conflict merge (`fix-review.md` step 13):** Merged `refs/remotes/origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`) into `70802c113d32726e3641e9a1dd43fa542d0e7a16` (no rebase, history preserved). Resolved all 24 conflicts: `comfort_floor.py`, `optimizer.py`, `slot_drivers.py`, `zone_groups.py`, `docs/architecture.md`, `README.md`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`, `tests/config_flow_steps.py`, `tests/features_frozen_budgets.json` (`105525`), `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/golden/claimed_drift.txt`, and four falsely-renamed `tests/mutation_ledger/killed_by/` pins (`config_flow.py/_money.RETURN_DEL.1da7aa13.json`, `config_flow.py/_same_setting.GUARD_OFF.9b4db6ea.json`, `ledger.py/_refilled.RETURN_DEL.7ac04094.json`, `settings_index.py/_raw.GUARD_OFF.93ee8b8a.json` — all four anchor lines still exist in the merged tree and none existed in `2d960d090165`). `tests/golden/claimed_drift.txt` is at `claims-for: 11.3.1` with the 20 claims this branch moves against `origin/main` (`config_flow` with the full base description restored, the 5 `#4450` scenarios, and the 14 `R12-SEAM-solver-tank-credit` two-zone scenarios with `valve_storage_flat_prices` deduplicated and the 11 `may-drift` entries kept suspended beside their `baseline_cost` claims; the 6 `coord_*` captures and `summer_dhw_only` already on `origin/main` are omitted with 0 diffs measured against `origin/main`), keeping `origin/main`'s 8 active `# may-drift:` entries and `# R12-SEAM-card-visual-F` note plus the restored base notes. `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` match `refs/remotes/origin/main` (`11.3.1`) byte-for-byte.
2. **Sole owner for shared return sensor (`setpoint_check._return_shared` removed):** Removed `ISSUE_RETURN_SHARED = "return_sensor_shared"`, `_return_shared`, its call in `_evaluate`, its unused `mixing_valve` and `BUFFER_STORE_MIN_VOLUME` imports, its `strings.json` / 6-language entries, and `tests/mutation_ledger/killed_by/setpoint_check.py/_return_shared.CMP_BOUND.7807a8cf.json`. `setup_check.same_sensor` with `process_plant.waters_apart` is now the sole owner. Added explicit tests and a mutation check in `tests/setup_check.py` (`waters_apart`) confirming a valid shared return behind a mixing valve without a probed tank and with a volume-only tank raise no false notice (`unchecked`), while a probed tank flags `question` and distinct sensors fit; `tests/features_inputs.py` verifies `setpoint_check` no longer exposes or emits `return_sensor_shared` (staying inside the `inputs` seam so `features_freeze.py --check` holds).
3. **Options-page count (`31`, not `30`):** Verdict `946a75d8` stated `origin/main` removed `_P("zone_groups", "Zone groups", _THERMAL)`. Checking the tree shows `2d960d090165` had `29` `_P(` rows (no `zone_groups`), `refs/remotes/origin/main` (`d8f38327b872`) has `29` `_P(` rows (never had `zone_groups`), and base `d802c2075e` added `_P("zone_groups", "Zone groups", _THERMAL)` in `1bf4693942` (making `31` total with `setup_check`). Keeping `zone_groups` keeps `README.md` (`31 pages — 28 with fields to fill in plus three read-only pages`), `docs/setup.md` (`31 options pages`), `docs/architecture.md` (`31 option pages`), and `tests/config_flow_steps.py` `pages_without_rows` (`setup_check` and `zone_groups`) consistent with `len(config_flow._OPTION_PAGES) == 31`.
4. **Other merge integrations:** Kept `origin/main`'s `heat_pump_switch_entity` text alongside this branch's `floor_return_temp_entity` text in `strings.json` and all six languages; dropped unused `ZoneActuationSlot` removed by `origin/main` (`68cabfb91f`) from `zone_groups.py`, `tests/features_inputs.py`, and `tests/features_surface.py` while keeping `from_house`; integrated `origin/main`'s Why now (`PlanScore`, `scored`, `zone_scores`, `judge_runs`, `run_why`, `played`, `tank_shared`, `planned_tank`) with this branch's multi-zone solver (`comfort_floor.raised_floor` 3-tuple, `_Horizon` fields `comfort_floors`/`mold_floors`/`away_floor_drops`, `nzone_active` `PlanScore` collection in `objective()`, `zone_walk`, and `away_floor_drops`).
5. **Structure budgets:** `ledger_merge.py` double-counted overlapping reductions across `d802c2075e` and `origin/main` (`class_excess_loc 15244`, `module_excess_loc 19563`). Re-recorded `tests/structure_budgets.json` to the actual measured values at `recorded_at: fa4cebecc866c65898c444af7b823637e8886d04`: `class_excess_loc 15286` (below `15400` on `origin/main` and `15447` on `70802c113d`), `module_excess_loc 19610` (below `19720` and `19922`), `inherited_excess_loc 761` (below `768` and equal to `761`). Zero raises vs both `origin/main` and `70802c113d`.

### Verdict preconditions and 26 December additions

1. **Finding 1 (`product-tradeoff-regression`):** `HeatPumpOptimizerConfigFlow._keep_answers` re-runs `_suggestions(snapshot, self._data)` after `quick_setup.derive` and offers any newly fitting key via `_offer` without writing until submitted. Tested in `tests/setup_check.py` (`_device_first`).
2. **Finding 2 (`class-open`):** `setup_check.building` applies hysteresis across `HOUSE_LOSS_MAX_STEP`; `setup_check_building` names a renovation, a stove without a sensor, and heat from people and appliances beside the four answers across all six languages. Tested in `tests/setup_check.py` (`building_and_other_heat`).
3. **Finding 3 (`sibling design`):** `combi_store` does not exist in `d8f38327b872` or `d802c2075e`; `setup_history.py` reads `params.combi_tank_active`, tested by `shared_tank()` in `tests/setup_check.py`. Whichever of part 1a and `R12-OWNER-COMBI-LAYERED-P0` lands second switches `one_tank` to `combi_store`.
4. **Finding 4 (`too_few_hours_since_change`):** `tank_level` reports `too_few_hours_since_change` when `e.tank_new` is true (translated in all six languages, tested in `limits()`). Recorded installs are absent here; frequency owed locally before release per design section 5 item 5.
5. **Inbox note 1 (`same_water`):** Compares `loop_return` and `pump_return` while the pump heats whenever entries prove two waters and one circuit; tested in `tests/setup_check.py` (`added_checks`).
6. **Inbox note 2 (`outlet_limit`):** Flags repeated hot-water charges ending below the standing set-point at the same highest supply temperature when `heat_pump_max_outlet_temp` is empty or higher, offering the reached temperature. `_stops` ignores runs ending in `NaN`. External measurement for `heat_pump_max_outlet_temp = 57` remains owed.

### D12 combination matrix and rendered previews

- Matrix: `tests/setup_check.py --full` crosses piping (`no_valve`, `single_tank_valve`, `valve_upper_direct_slab`, `two_tank_4way` x tank none/probe/volume, plus charged tank), emitter (floor/radiators), season (winter/summer), hot-water schedule forms, pump mode forms, and house slot forms (5,472 raw cells, 4,032 valid cells, 8,064 houses at seeds 0 and 1), plus 55 wrong-entry rows (`ROWS`).
- Previews (unchanged from `eb9be197a11646a8b4374822c81513bd967a428e` on `70802c113d`): 96 PNGs rendered from the real flow steps and six-language translation files (`da`, `de`, `en`, `fi`, `nb`, `sv`) in light and dark, desktop (1000 px) and mobile (390 px), for `setup-check`, `setup-check-pages`, `quick-setup`, and `repair`, with zero horizontal overflow.

## Head

534d26267a065ffa8ce6522a1f40103e19ff28d0

## Mutation proof

- Shared return (`process_plant.waters_apart` vs removed `setpoint_check._return_shared` predicate), carried from `8bc3ccc0dd` (unchanged code; only `tests/golden/claimed_drift.txt` edited since `8bc3ccc0dd`):
  - `HEAD` (`process_plant.waters_apart`): `{'valve_no_probe': ['unchecked'], 'vol_only_tank': ['unchecked'], 'probed_tank': ['question']}`
  - mutated (`mixing_valve.is_throttling(p.mixing_valve_mode) or p.buffer_tank_volume >= C.BUFFER_STORE_MIN_VOLUME`): `{'valve_no_probe': ['question'], 'vol_only_tank': ['question'], 'probed_tank': ['question']}`
  - Also asserted directly in `tests/setup_check.py` (`waters_apart`): `ok   mutant: old return_sensor_shared predicate falsely flags valve without probe and volume-only tank`.
- Prior part 1a proofs carried unchanged from `70802c113d` (`setup_check.py`, `config_flow.py`, `process_plant.py` logic unchanged):
  - `config_flow.py:2919 LINE_REVERT` via `mutant_run.py --probe`: `PROOF ... killed by tests/setup_check.py, which the diff changed; green on the head and on an inert edit`
  - Manual revert of `_stops` NaN duty-dropout guard (`if end >= len(hot_water) or hot_water[end] != 0:` -> `if end >= len(hot_water):`): head returns `unchecked/too_few_runs`; reverted counts `8` fake stops (`short[0]: 10.0`, `top[0]: 48.0`).
  - `tests/setup_check.py` (`wrong_readings`, `building_and_other_heat`) mutates `_asked`, `_declared`, `waters_apart`, `one_circuit`, and `HOUSE_LOSS_MAX_STEP=0.0`.

## Null control

- `python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok` (exit `0`; previously failed at `8bc3ccc0dd` with `MAY-DRIFT UNCOVERED`, exit `1`).
- Empirically measured vs `origin/main` (`d8f38327b872`): `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`, and `summer_dhw_only` all have `0` diffs (`IDENTICAL`); `config_flow` differs; all 5 `#4450` fixtures (`away_setback` 291, `cool_rainy_summer` 1, `dhw_cold_tank` 369, `horizon_48h` 961, `start_above_band` 383 leaves) differ; all 14 `R12-SEAM-solver-tank-credit` two-zone fixtures move `baseline_cost` (`moved=True`).
- `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` -> `ok   config_flow`, `ALL 1 GOLDEN SCENARIOS UNCHANGED`.
- `tests/setup_check.py` (`waters_apart`): distinct `pump_return` / `loop_return` sensors with a probed tank and mixing valve return `['fits']`; mixing valve without probed tank and volume-only tank return `['unchecked']`.
- `tests/features_inputs.py` (`setpoint_check no longer warns`): `setpoint_check.evaluate` emits no `return_sensor_shared` issue across direct floor, volume-only tank, mixing valve without probed tank, probed tank, and probed tank with hot water.
- `tests/setup_check.py` (`_first_setup`, `the_heater_answer`, `building_and_other_heat`): no sensor chosen renders shipped defaults; untouched `entities_pump` stores no `heater_on_power_meter`; `HOUSE_LOSS_MAX_STEP=0.0` oscillates while HEAD raises once and never clears.
- Carried from `70802c113d`: `tests/setup_check.py --full` reported 0 of 8,064 right houses questioned across 4,032 valid cells (5,472 raw cells).

## Figures

Measured on `534d26267a065ffa8ce6522a1f40103e19ff28d0` against `refs/remotes/origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `2026-12-26T17:04Z`):

- `python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok` (exit `0`)
- `git merge-tree --write-tree origin/main HEAD` -> exit `0`, tree `d1fa62707aa37aa9ec7714f2dd07308275f24a31` (zero conflicts)
- `git diff --exit-code origin/main HEAD -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/card_claimed_drift.txt` -> empty (exit `0`, matches `11.3.1`)
- `python3 -I tools/audit/seat/ref_privacy.py body-lines` & `guard --ref handoff/r12-owner-assistant-guide-1a --commits HEAD --over refs/remotes/origin/main` -> exit `0`
- Carried from `8bc3ccc0dd` (code unchanged; only `tests/golden/claimed_drift.txt` edited since `8bc3ccc0dd`):
  - `PYTHONPATH=tests/hastub python3 tests/setup_check.py` -> `ALL 222 SETUP CHECK CHECKS PASSED`
  - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` -> `ALL 1339 checks PASSED`
  - `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` -> `ok   config_flow`, `ALL 1 GOLDEN SCENARIOS UNCHANGED`
  - `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` -> `ALL 381 FEATURE CHECKS (inputs) PASSED`
  - `python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))`
  - `python3 tests/structure.py` -> `class_excess_loc=15286` (main `15400`), `module_excess_loc=19610` (main `19720`), `inherited_excess_loc=761` (main `768`), `in_function_copies=0` (main `2`), `max_class_loc=6625` (main `6626`), zero raises vs both `origin/main` and `70802c113d`
  - Translation validation across `da`, `de`, `en`, `fi`, `nb`, `sv` -> each `miss=0 extra=0 bad_ph=0 empty=0`, `strings.json == translations/en.json`, neither `return_sensor_shared` nor `floor_return_implausible` present

## Red checks

- `tests / closures` (`UNDER-SCOPED`): `setup_check.py`, `setup_history.py`, and `setup_page.py` are newly imported from `config_flow.py` and `debugger.py`. `PREPR_SKIP_CLOSURES=1` applies; closures-autofix / orchestrator on Linux records these.
- `tests / mutation`: `mutation-autofix` pins killed added sites on the pull request; the eight stale pins replaced by part 1a and the one pin for removed `setpoint_check._return_shared` are deleted, and the four falsely-renamed pins are retained.

## Forward-carry

- `custom_components/heatpump_optimizer/setup_history.py`: `combi_store` does not exist in `d8f38327b872`; whichever of part 1a and `R12-OWNER-COMBI-LAYERED-P0` lands second switches `one_tank` to read `combi_store` with its migration test. Carry: R12-OWNER-COMBI-LAYERED-P0
- `tests/setup_check.py`: count how often `too_few_hours_since_change` fires on recorded installs before release (design section 5 item 5). Carry: R12-OWNER-ASSISTANT-GUIDE
- `custom_components/heatpump_optimizer/setup_check.py`: confirm whether `heat_pump_max_outlet_temp` set to 57 removes the in-window hot-water shortage; otherwise return `outlet_limit` to the coordinator. Carry: R12-OWNER-ASSISTANT-GUIDE
- Rendered previews for the card without its assistant section belong to part 1c. Carry: R12-OWNER-ASSISTANT-GUIDE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
