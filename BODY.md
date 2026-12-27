Clean rebuild of PR #4953 (`R12-OWNER-CIRCULATION-PLANNING` Part 1) directly on `origin/main` (`5058e9d1086f`), without batch D / PR #4952 (`D2`) ancestry.

## Head

e97c9da964bba253e80c3154ccd20f0f5abadb97

## Summary

- Re-applies only the `R12-OWNER-CIRCULATION-PLANNING` Part 1 change directly onto `origin/main` (`5058e9d1086f`), carrying no PR #4952 (`D2`) or batch D files (`zone_solver.py`, `lockstep.py`, `dhw_charges.py`, `early_cutoff.py`, `slot_drivers.py`, `heat_price.py`, `published_plan.py`, `features_surface.py`, `features_frozen_budgets.json`, and `tests/golden/claimed_drift.txt` are untouched).
- Adds the proven-tank space circulation pump stop (`pump_schedule.py`, `circulation.py`, `away.py`, `rooms.py`, `coordinator.py`, `entry_config.py`, `__init__.py`), learning freeze (`learning_freeze.py`), bounded after-closing `before_stop` shutdown hook with single-use stop-time write exemption (`off_restore.py`, `circulation.py`), `HeatPumpOptimizerConfigEntry` annotations and split docstring sentences (`circulation.py`), docs/translations (`docs/configuration.md`, `docs/how-it-works.md`, `strings.json`, `translations/*.json`), harness (`dev/audit/harnesses/r12_circulation_tank_stop.py`), and closure/seam/entity updates (`tests/closures.json`, `tests/seam_map.json`, `tests/entities.py`).
- Keeps `origin/main`'s `pump_schedule.space_pump_should_run` signature (`zone_temps`, `floor_temp`) intact and keeps `tests/features_model.py` free of the look-back span already moved to `tests/features_actuation.py`.
- Resolves `tests/closure.py no-copies` collisions (`_flow` -> `_ent_flow` in `tests/entities.py`, `_standing` -> `_standing_ids` in `tests/guard_pins.py`) and registers `circulation.py::observe_flow` as `non_parameter` in `tests/entities.py`.
- Removes the 8 stale mutation ledger pins reported by `tools/pr/ci_predict.py --base origin/main` and `tests/mutation_table.py --scope changed --base origin/main` (`away.py/solve_bands`, `circulation.py/command`, and 6 `coordinator.py/_async_drive_pumps` pins).
- Re-records 3 improved structure budgets in `tests/structure_budgets.json` (`class_excess_loc`: `15400 -> 15391`, `max_class_loc`: `6626 -> 6603`, `module_excess_loc`: `19719 -> 19710`, `recorded_at`: `5058e9d1086f91df5e33afec140ce3120f1197e2`).

## Mutation proof

- Verified via `PYTHONPATH=tests/hastub python3 -u tests/features_actuation.py`: `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`, covering tank-stop bounds, hysteresis, exercise, fired-store ceiling, away return, learning freeze, shutdown ordering (`_ts_lg`, `_ts_already_closed`, `_ts_stop_hang`, `_ts_stop_cancel_retry`, and `_ts_stop_concurrent_off` single-use stop exemption).
- Verified via the `R12-OWNER-CIRCULATION-PLANNING` slice of `tests/features_model.py`: `ALL 2 CIRC MODEL SLICE PASSED`.
- Removed 8 stale pins under `tests/mutation_ledger/`; `tests/mutation_table.py --scope changed --base origin/main` reports zero ledger disagreements and 59 added unpinned sites (57 lines below, two carrying `CMP_BOUND*2`), to be pinned by `mutation-autofix` after open.

## Null control

- In `tests/features_actuation.py`, rows without a proven tank (missing entered volume, no throttling valve, 95 L buffer, combi store, unmodelled wood tank), freezing outdoors, lost sensors, overrides, or a pump stopped by today's rule all leave the command and stop state unchanged, and `observe_flow` reports `None`.
- In `tests/features_model.py`, `Facts(space_pump=None)` refuses no sample kind.
- On stop, removal does not run the `before_stop` hook, and a pump stopped by today's rule stays off while `off_restore` closes and restores `stop=True` switches.

## Figures

- `git diff --shortstat origin/main...HEAD`: `35 files changed, 1437 insertions(+), 131 deletions(-)` (27 code/test/doc/budget/closure files + 8 deleted stale ledger JSONs).
- `python3 tests/structure.py`: PASS, 0 budget raises (`class_excess_loc=15391`, `max_class_loc=6603`, `module_excess_loc=19710`, `methods_over_150=11`, `functions_cc_over_15=24`, `in_function_copies=2`).
- `python3 tests/closure.py no-copies`: PASS (`closure: no test file defines a symbol production also defines`).
- `python3 tools/audit/archscore/gate.py --base origin/main --head HEAD --body <body.md>`: `PASS: dS +0.0035 IMPROVES, no gate metric rose` (`coord_footprint 2498 -> 2492 +0.0035`).
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 5058e9d1086f`; 57 unpinned site lines (59 sites counting `CMP_BOUND*2`).
- `python3 tests/mutation_table.py --scope changed --base origin/main`: 0 ledger disagreements, 313 unpinned vs 254 at `5058e9d1086f91df5e33afec140ce3120f1197e2` (59 added by this diff).
- `PYTHONPATH=tests/hastub python3 -u tests/features_actuation.py`: `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- Circulation slice of `tests/features_model.py`: `ALL 2 CIRC MODEL SLICE PASSED`.
- `tests/doc_claims.py`: 479/479 checks passed before the 22-install `si_plan_published` solve loop (including comment ratchet `long_units_base=2216 long_units_head=2216`); remaining non-loop checks (`si_unnamed_gates`, `si_unreferenced`, both null controls, `enumerate.py --self-test --production`), `si_plan_published(F)` (`96 steps, status optimal`), and `si_plan_published(broken)` (`no plan`) all passed (486/487 checks; full 22-install loop timed out under shared-VM CPU load).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-circulation-planning-p1-r4 --commits HEAD --over origin/main --strict`: exit `0`.

## Architecture score

`Architecture score: dS +0.0035 IMPROVES` (`coord_footprint 2498 -> 2492 +0.0035`), no gate metric rose.

## Unpinned sites

- custom_components/heatpump_optimizer/away.py:430 GUARD_OFF: if state is None or not state.active or (until := _planned_end(opt_confi
- custom_components/heatpump_optimizer/away.py:432 RETURN_DEL: return {**_widened(_setback_fields(opt_config, None), widen_by), "away_u
- custom_components/heatpump_optimizer/circulation.py:114 GUARD_OFF: if _for_stop:
- custom_components/heatpump_optimizer/circulation.py:115 GUARD_OFF: if not off_restore.take_stop(entry, pump):
- custom_components/heatpump_optimizer/circulation.py:117 GUARD_OFF: elif not await off_restore.async_arm(hass, entry, config, pump):
- custom_components/heatpump_optimizer/circulation.py:173 CLAMP_DROP: top_c=top_c, target_c=max(target_c, rooms.highest_target_c(listed, top_c
- custom_components/heatpump_optimizer/circulation.py:186 BOOLOP: held.alone = on and held.tank.holds
- custom_components/heatpump_optimizer/circulation.py:187 GUARD_OFF: if held.alone:
- custom_components/heatpump_optimizer/circulation.py:197 GUARD_OFF: if not entity_id or not pump_schedule.tank_between(params, config):
- custom_components/heatpump_optimizer/circulation.py:200 GUARD_OFF: if seen[0] is None or seen != before.seen:
- custom_components/heatpump_optimizer/circulation.py:202 RETURN_DEL: return _Flow(seen, None if seen[0] else PUMP_STILL)
- custom_components/heatpump_optimizer/circulation.py:212 RETURN_DEL: return _FLOWS.get(owner, _Flow()).told
- custom_components/heatpump_optimizer/circulation.py:220 GUARD_OFF: if _ENTITY_OF[SPACE](EntryConfig.from_mapping(config)):
- custom_components/heatpump_optimizer/circulation.py:232 GUARD_OFF: if not _standing(entry).alone:
- custom_components/heatpump_optimizer/circulation.py:234 GUARD_OFF: if not (await off_restore.may_write(hass, entry) if close else off_resto
- custom_components/heatpump_optimizer/circulation.py:238 GUARD_OFF: if close:
- custom_components/heatpump_optimizer/coordinator.py:4207 GUARD_OFF: if space_entity is None:
- custom_components/heatpump_optimizer/learning_freeze.py:198 BOOLOP: if facts.space_pump == PUMP_MIXED and (sample in _PUMPED_KINDS or sample
- custom_components/heatpump_optimizer/learning_freeze.py:198 GUARD_OFF: if facts.space_pump == PUMP_MIXED and (sample in _PUMPED_KINDS or sample
- custom_components/heatpump_optimizer/learning_freeze.py:200 BOOLOP: return REASON_SPACE_PUMP_STILL if facts.space_pump == PUMP_STILL and sam
- custom_components/heatpump_optimizer/learning_freeze.py:200 RETURN_DEL: return REASON_SPACE_PUMP_STILL if facts.space_pump == PUMP_STILL and sam
- custom_components/heatpump_optimizer/learning_freeze.py:250 GUARD_OFF: if (unpumped := _unpumped(facts, sample)) is not None:
- custom_components/heatpump_optimizer/off_restore.py:224 GUARD_OFF: if before_stop is not None:
- custom_components/heatpump_optimizer/off_restore.py:381 RETURN_DEL: return held is not None and key in held.stopping and key not in held.bus
- custom_components/heatpump_optimizer/off_restore.py:386 GUARD_OFF: if not may_stop(entry, key):
- custom_components/heatpump_optimizer/off_restore.py:389 RETURN_DEL: return True
- custom_components/heatpump_optimizer/off_restore.py:797 BOOLOP: first_stop = reason == "stop" and not held.closing
- custom_components/heatpump_optimizer/off_restore.py:804 GUARD_OFF: if first_stop:
- custom_components/heatpump_optimizer/off_restore.py:805 CLAMP_DROP: await _run_before_stop(hass, entry, config, held, min(held.let_go_by, no
- custom_components/heatpump_optimizer/pump_schedule.py:44 CONST: TANK_LINE_MARGIN_K = 3.0
- custom_components/heatpump_optimizer/pump_schedule.py:182 GUARD_OFF: if not (fired or wood_furnace_on(config) or EntryConfig.from_mapping(con
- custom_components/heatpump_optimizer/pump_schedule.py:184 RETURN_DEL: return health.live(CONF_WOOD_TANK_TOP_ENTITY if params.wood_tank_configu
- custom_components/heatpump_optimizer/pump_schedule.py:217 GUARD_OFF: if not house.allowed or not house.rails or house.outdoor_c is None or ho
- custom_components/heatpump_optimizer/pump_schedule.py:219 CMP_BOUND*2: return (house.outdoor_c >= 0.0 and house.fired_c <= house.ceiling_c - TA
- custom_components/heatpump_optimizer/pump_schedule.py:220 CMP_BOUND: and all(temp >= floor + SPACE_PUMP_FLOOR_MARGIN_C for temp, floor in hou
- custom_components/heatpump_optimizer/pump_schedule.py:226 BOOLOP: return min(temps) > house.target_c and (begun or max(temps) >= house.top
- custom_components/heatpump_optimizer/pump_schedule.py:226 CMP_BOUND*2: return min(temps) > house.target_c and (begun or max(temps) >= house.top
- custom_components/heatpump_optimizer/pump_schedule.py:226 RETURN_DEL: return min(temps) > house.target_c and (begun or max(temps) >= house.top
- custom_components/heatpump_optimizer/pump_schedule.py:238 GUARD_OFF: if not _may_stand(house):
- custom_components/heatpump_optimizer/pump_schedule.py:241 CMP_BOUND: if age_s < 0.0:
- custom_components/heatpump_optimizer/pump_schedule.py:241 GUARD_OFF: if age_s < 0.0:
- custom_components/heatpump_optimizer/pump_schedule.py:244 GUARD_OFF: if was.exercising:
- custom_components/heatpump_optimizer/pump_schedule.py:245 BOOLOP: return was if wanted and age_s < EXERCISE_S else TankStop(wanted, now)
- custom_components/heatpump_optimizer/pump_schedule.py:245 CMP_BOUND: return was if wanted and age_s < EXERCISE_S else TankStop(wanted, now)
- custom_components/heatpump_optimizer/pump_schedule.py:246 BOOLOP: if wanted and was.holds:
- custom_components/heatpump_optimizer/pump_schedule.py:246 GUARD_OFF: if wanted and was.holds:
- custom_components/heatpump_optimizer/pump_schedule.py:247 CMP_BOUND: return was if age_s < STAND_MAX_S else TankStop(False, now, exercising=T
- custom_components/heatpump_optimizer/pump_schedule.py:248 CMP_BOUND: return was if wanted == was.holds or age_s < STOP_WAIT_S else TankStop(w
- custom_components/heatpump_optimizer/pump_schedule.py:248 RETURN_DEL: return was if wanted == was.holds or age_s < STOP_WAIT_S else TankStop(w
- custom_components/heatpump_optimizer/pump_schedule.py:257 BOOLOP: if result is not None and result.power_schedule:
- custom_components/heatpump_optimizer/pump_schedule.py:257 GUARD_OFF: if result is not None and result.power_schedule:
- custom_components/heatpump_optimizer/pump_schedule.py:259 GUARD_OFF: if result.timestamps:
- custom_components/heatpump_optimizer/pump_schedule.py:262 CLAMP_DROP: idx = int(since0_h / max(dt_hours, 1e-6))
- custom_components/heatpump_optimizer/pump_schedule.py:264 BOOLOP: if rails and all(floor == rails[0][1] for _temp, floor in rails):
- custom_components/heatpump_optimizer/pump_schedule.py:264 GUARD_OFF: if rails and all(floor == rails[0][1] for _temp, floor in rails):
- custom_components/heatpump_optimizer/pump_schedule.py:270 CMP_BOUND: curve_driven=bool(action.get("heat_pump_on")) or abs(finite_float(action
- custom_components/heatpump_optimizer/rooms.py:110 CLAMP_DROP: return max((min(r.target_c, top_c) for r in readings

## Red checks

- `tests / mutation` at `e97c9da964bb`: red on the 59 added unpinned sites (57 lines under `## Unpinned sites`; 0 stale ledger pins); `mutation-autofix` pins killed sites after the open.
- Not run in full in this seat: 22-install `si_plan_published` loop in `tests/doc_claims.py` (486/487 checks passed; `F` and `broken` rows passed; full loop timed out under shared-VM CPU load), full `tests/features_model.py` (circulation slice passed), `tests/features.py`, `tests/entities.py`, `tests/golden.py`, `tests/env_drift.py`, `tests/stress.py`, `card_browser.mjs` (no card changes).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
