Fix review: blocked 70802c113d32726e3641e9a1dd43fa542d0e7a16 conflict: origin/main 0bba75592750 has 22 merge conflicts, refused claimed_drift.txt, and duplicate return_sensor_shared check
pending-ci: gate

Round 1 fix review of `R12-OWNER-ASSISTANT-GUIDE` part 1a at `70802c113d32726e3641e9a1dd43fa542d0e7a16` (base `d802c2075ef75e6b29db94c840bf29dded2b6eac`, diff 56 files, +2975/-393; body `8a760711ca15bd3594f8a468ec8a02ecaf67cc9a`; previews `eb9be197a11646a8b4374822c81513bd967a428e`).

On its assigned base `d802c2075ef75e6b29db94c840bf29dded2b6eac`, the branch code, tests, mutation proofs, translations, rendered previews, structure ratchet, and architecture score are all sound and passing. Merging is blocked solely on unaddressed conflicts with `refs/remotes/origin/main` (`0bba75592750`), including a semantic duplicate/contradiction with `setpoint_check._return_shared` (`return_sensor_shared`) that landed on `origin/main` (`5270639e62`).

## Blocking findings

- **Merge conflicts with `refs/remotes/origin/main` (`0bba75592750`) and refused claim file** (`fix-review.md` step 13): `git merge-tree --write-tree refs/remotes/origin/main 70802c113d32726e3641e9a1dd43fa542d0e7a16` exits 1 with `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (`config_flow`, `valve_storage_flat_prices`, `valve_storage_low_target`; base is `claims-for: 11.0.7`, `origin/main` is `claims-for: 11.3.0`) and 22 content/rename conflicts. Fourteen already conflicted between base `d802c2075ef75e6b29db94c840bf29dded2b6eac` and `0bba75592750` (`comfort_floor.py`, `optimizer.py`, `slot_drivers.py`, `zone_groups.py`, `docs/architecture.md`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/golden/claimed_drift.txt`, and four renamed `tests/mutation_ledger/` files). Nine newly conflict where this branch edits lines `0bba75592750` also changed: `README.md`, `custom_components/heatpump_optimizer/strings.json`, `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json`, and `tests/config_flow_steps.py`. Because `origin/main` removed `_P("zone_groups", "Zone groups", _THERMAL)` (30 -> 29 pages), `README.md` (`31` vs `29`) and auto-merged `docs/setup.md` (`31` vs `29`) must both resolve to `30` options pages (`27` editable plus `3` read-only), and `tests/config_flow_steps.py` `pages_without_rows` must drop `zone_groups` while keeping `setup_check`.
  Carry: R12-OWNER-ASSISTANT-GUIDE

- **Semantic conflict with `return_sensor_shared` on `origin/main`** (`5270639e62`): `refs/remotes/origin/main:custom_components/heatpump_optimizer/setpoint_check.py` defines `_return_shared` raising `ISSUE_RETURN_SHARED = "return_sensor_shared"` whenever `mixing_valve.is_throttling(params.mixing_valve_mode) or params.buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME` and `floor_return_temp_entity == heat_pump_return_temp_entity`. Keeping both creates two owners for the same check (against the design note's single-owner rule) and raises a false notice on a right shared return behind a mixing valve without a probed tank or with a volume-only tank (the exact predicate `process_plant.waters_apart` replaced). Reconcile on merge so `setup_check.same_sensor` with `process_plant.waters_apart` is the sole owner and update the `strings.json` / 6-language conflict hunk accordingly.
  Carry: R12-OWNER-ASSISTANT-GUIDE

## Notes and verified items

- **Finding 3 (`combi_store` vs `params.combi_tank_active`)**: Verified that `combi_store` does not exist in `custom_components/` at `d802c2075ef75e6b29db94c840bf29dded2b6eac` or `70802c113d32726e3641e9a1dd43fa542d0e7a16` (only `combi_store_of` / `combi_tank_active` in `thermal_model.py`). `setup_history.py` reads `params.combi_tank_active` and `shared_tank()` verifies both `True` (`unchecked`) and `False` (`question`). Whichever of part 1a and `R12-OWNER-COMBI-LAYERED-P0` lands second switches `one_tank` to read `combi_store` with its migration test.
  Carry: R12-OWNER-COMBI-LAYERED-P0

- **Finding 4 (`too_few_hours_since_change`)**: Verified `tank_level` yields `replace(verdict, why="too_few_hours_since_change")` when `e.tank_new and verdict.state == UNCHECKED`, translated in all six languages (`da`, `de`, `en`, `fi`, `nb`, `sv`), and tested in `limits()`. Recorded installs are absent from this environment, so measuring how often `too_few_hours_since_change` fires on recorded installs remains owed locally before release per design section 5 item 5.
  Carry: R12-OWNER-ASSISTANT-GUIDE

- **Inbox note 2 (`outlet_limit` and `_stops` NaN duty-dropout guard)**: Verified `outlet_limit` checks `np.median(short) > SENSORS_DIFFER_K and sum(t >= reached - SENSORS_DIFFER_K for t in top) >= MIN_RUNS` unless `max_outlet_c <= reached + SENSORS_DIFFER_K`, offering `max(top)`. Verified `_stops` rejects runs ending in `NaN` (`end >= len(hot_water) or hot_water[end] != 0`): HEAD yields `Verdict(rule='outlet_limit', roles=('pump_supply', 'hot_water'), state='unchecked', why='too_few_runs', value=None, key='outlet_limit_pump_supply_hot_water_23203bde')`, while reverting `or hot_water[end] != 0` counts `8` fake stops (`short[0]: 10.0`, `top[0]: 48.0`). Whether `heat_pump_max_outlet_temp = 57` removes the in-window shortage remains owed externally.
  Carry: R12-OWNER-ASSISTANT-GUIDE

- **Inbox note 1 (`same_water`)**: Verified `same_water` compares `loop_return` and `pump_return` while heating (`_heating(e, on)`) when `e.one_circuit` and `e.apart_return` hold, tested in `added_checks()` and across 36 `buffer + no hot water` cells (48 valid houses, 0 false questions). Line 210 indexes `e.entity["loop_return"]` / `e.entity["pump_return"]` directly; safe because `setup_history._evidence` populates `entity` for every role in `c`.
  Carry: dismissed: always populated by _evidence

- **Non-persistent repair vs design note**: `setup_history.async_repairs` passes `persistent=False` (default of `issues.set_issue`), deviating from `design.md` section 1 ("persistent") with an inline comment explaining that each start re-checks and HA keeps ignored IDs ignored. `_repairs()` validates against the stub; real HA Core ignored-ID persistence for non-persistent issues remains to be proven against HA itself per design section 1.
  Carry: R12-OWNER-ASSISTANT-GUIDE

- **`BODY.md` conflict list incomplete**: `BODY.md` under `## Red checks` lists only base-vs-main conflicts (`features_*`, `claimed_drift.txt`, four ledger pins) and omits the nine newly conflicting files (`README.md`, `strings.json`, `translations/*.json`, `tests/config_flow_steps.py`).
  Carry: R12-OWNER-ASSISTANT-GUIDE

- **Deleted mutation-ledger pins and claim file**: Verified all 8 deleted `tests/mutation_ledger/killed_by/` files matched old line text replaced or removed by this branch (`config_flow.py` 2, `flow_meter.py` 5, `slab_seed.py` 1). Verified `tests/golden/claimed_drift.txt` adds only the `R12-OWNER-ASSISTANT-GUIDE part 1a` note to `config_flow`. `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `CODEOWNERS` are untouched.
  Carry: dismissed: verified clean on base

- **Rendered previews and translations**: Verified `strings.json` matches `translations/en.json` (`0` diffs), and all 6 languages (`da`, `de`, `en`, `fi`, `nb`, `sv`) have `miss=0 extra=0 bad_ph=0 empty=0`. Re-ran `pages.py` across 24 entries (`0` unreplaced placeholders, `0` raw keys, `0` raw menu keys). Checked all 96 PNGs on `eb9be197a11646a8b4374822c81513bd967a428e` (4 pages x 6 languages x 2 views x 2 themes; desktop width 1000, mobile width 780 @2x; 0 broken/tiny images) and visually inspected 6 renders spanning all 6 languages, all 4 pages, light/dark, and desktop/mobile (`setup-check-de-mobile-dark.png`, `setup-check-pages-fi-desktop-light.png`, `quick-setup-da-mobile-light.png`, `repair-sv-desktop-dark.png`, `quick-setup-nb-desktop-dark.png`, `setup-check-pages-en-mobile-light.png`): clean wrapping, zero horizontal overflow or clipping.
  Carry: dismissed: verified clean across languages

- **Generality, D12 matrix, and architecture**: All 9 rules are pure, mechanical, and general (no test-row branches, no AI, no `homeassistant` imports in `setup_check.py`, `process_plant.py`, `flow_meter.py`, `quick_setup.py`, `slab_seed.py`), using existing constants (`on_threshold_kw`, `AGREE_TOLERANCE`, `HOUSE_LOSS_MAX_STEP`, `SLAB_SEED_MAX_ABOVE_ROOM_K`, `HOUSE_HEAT_LOSS_SCALE_MIN`/`_MAX`) plus `SAMPLE_H`, `MIN_HOURS`, `MIN_RUNS`, `ANSWER_K`, `SENSORS_DIFFER_K`, `HOT_TANK_K`, `TANK_BELOW_MIN_K`. All 4 selectable `topology_layout` values (`no_valve`, `single_tank_valve`, `two_tank_4way`, `valve_upper_direct_slab`) are crossed in `AXES`; `slab_shunt` is unselectable (`const.py:487`). No solver, plan input, or learner file changes, so plan cost/comfort per D12 row is byte-identical.
  Carry: dismissed: pure read-only mechanical checks

- **`tests/setup_check.py --full` timeout under shared host load**: `tests/setup_check.py --full` (5,472 raw cells; single-core estimate ~3,054 s from 20 cells in 11.16 s) hit the 600 s launcher timeout during `crossed_axes(True)` on this shared 4-core host. Default `tests/setup_check.py` (which verifies every level of every axis via `crossed_axes(False)`) passed (`ALL 216 SETUP CHECK CHECKS PASSED`), and a targeted run of all 36 `no_valve, tank with probe` + `no hot water` cells (48 valid houses) passed with 0 false questions.
  Carry: dismissed: host timeout not product defect

- **`tests/structure.py` local `recorded_at` check**: All 24 budget keys in `tests/structure_budgets.json` matched `tests/structure.py` with zero mismatches (`class_excess_loc` 15449->15447, `max_class_loc` 6823->6822, zero raises). The local `FAIL recorded_at 2d960d090165 is not an ancestor of origin/main` came solely from a stale local branch `refs/heads/origin/main` (`80bd02f88e8a`) shadowing `refs/remotes/origin/main` (`0bba75592750`); `git merge-base --is-ancestor 2d960d090165 refs/remotes/origin/main` returned 0.
  Carry: dismissed: stale local ref in clone

## Checks run

- `PYTHONPATH=tests/hastub python3 tests/setup_check.py`: `ALL 216 SETUP CHECK CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1339 checks PASSED`
- `GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow`: `ok config_flow`, `ALL 1 GOLDEN SCENARIOS UNCHANGED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff d802c2075ef75e6b29db94c840bf29dded2b6eac HEAD`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py`: all 24 budget keys exact match (`mismatches: {}`); local `recorded_at` ambiguity noted above
- `config_flow.py:2919 LINE_REVERT` (`return await self._after_device_page()` -> `return await self.async_step_finish_setup()`): `HEAD` returns `('device_prefill', 'quick_setup')`; reverted returns `('device_prefill', 'finish_setup')` (verified directly in Python after `mutant_run.py` hit the 600 s host timeout on baseline under shared CPU load)
- `_stops` NaN duty-dropout guard manual revert: `HEAD` returns `unchecked/too_few_runs`; reverted counts `8` fake stops (`short[0]: 10.0`, `top[0]: 48.0`)
- `buffer + no hot water` targeted subset of `AXES`: 36 cells, 48 valid houses, 0 questioned
- `tests/setup_check.py --full`: timed out at 600 s during `crossed_axes(True)` under shared host load
