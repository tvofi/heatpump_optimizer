Clean rebuild of PR #4953 (`R12-OWNER-CIRCULATION-PLANNING` Part 1) directly on `origin/main`, merged with `origin/main` (`9b4f4fb45d4d`, including `#4947`, `#4954`, and `#4957`).

## Head

`233ba0f8e4d0b910a35197f6e08663631ae9bcf6` merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) into `0922c56a7cee3df4e6c514850dfeecb08600fe40` (which added `dev/programme/delivery/4962.md` atop authored code head `e97c9da964bba253e80c3154ccd20f0f5abadb97`).

`577b0352e29481594298f1075187adaa18eec4dd` merged earlier `origin/main` `4d5b96bb013` into `e97c9da964bba253e80c3154ccd20f0f5abadb97` in the PR's prior CI run `52132752048`.

233ba0f8e4d0b910a35197f6e08663631ae9bcf6

## Summary

- Re-applies only the `R12-OWNER-CIRCULATION-PLANNING` Part 1 change directly onto `origin/main` (`5058e9d1086f`), now merged with `9b4f4fb45d4d` (`#4947`, `#4954`, `#4957`), carrying no PR #4952 (`D2`) or batch D files (`zone_solver.py`, `lockstep.py`, `dhw_charges.py`, `early_cutoff.py`, `slot_drivers.py`, `heat_price.py`, `published_plan.py`, `features_surface.py`, `features_frozen_budgets.json`, and `tests/golden/claimed_drift.txt` are untouched).
- Adds the proven-tank space circulation pump stop (`pump_schedule.py`, `circulation.py`, `away.py`, `rooms.py`, `coordinator.py`, `entry_config.py`, `__init__.py`), learning freeze (`learning_freeze.py`), bounded after-closing `before_stop` shutdown hook with single-use stop-time write exemption (`off_restore.py`, `circulation.py`), `HeatPumpOptimizerConfigEntry` annotations and split docstring sentences (`circulation.py`), docs/translations (`docs/configuration.md`, `docs/how-it-works.md`, `strings.json`, `translations/*.json`), harness (`dev/audit/harnesses/r12_circulation_tank_stop.py`), and closure/seam/entity updates (`tests/closures.json`, `tests/seam_map.json`, `tests/entities.py`).
- Keeps `origin/main`'s `pump_schedule.space_pump_should_run` signature (`zone_temps`, `floor_temp`) intact and keeps `tests/features_model.py` free of the look-back span already moved to `tests/features_actuation.py`.
- Resolves `tests/closure.py no-copies` collisions (`_flow` -> `_ent_flow` in `tests/entities.py`, `_standing` -> `_standing_ids` in `tests/guard_pins.py`) and registers `circulation.py::observe_flow` as `non_parameter` in `tests/entities.py`.
- Removes the 8 stale mutation ledger pins reported by `tools/pr/ci_predict.py --base origin/main` and `tests/mutation_table.py --scope changed --base origin/main` (`away.py/solve_bands`, `circulation.py/command`, and 6 `coordinator.py/_async_drive_pumps` pins).
- Resolves the `tests/structure_budgets.json` conflict against `origin/main` (`9b4f4fb45d4d`) via `LEDGER-MERGE` with zero budget raises, combining both sets of improvements (`class_excess_loc`: `15335 -> 15326`, `max_class_loc`: `6558 -> 6535`, `module_excess_loc`: `19661 -> 19652`, keeping `origin/main`'s `functions_cc_over_15=23`, `inherited_excess_loc=765`, `seam_cut_total=398`). `tests/closures.json` also merged cleanly via `LEDGER-MERGE`.

## Mutation proof

- Verified at authored code head `e97c9da964bb` via `PYTHONPATH=tests/hastub python3 -u tests/features_actuation.py`: `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`, covering tank-stop bounds, hysteresis, exercise, fired-store ceiling, away return, learning freeze, shutdown ordering (`_ts_lg`, `_ts_already_closed`, `_ts_stop_hang`, `_ts_stop_cancel_retry`, and `_ts_stop_concurrent_off` single-use stop exemption). `origin/main` between `4d5b96bb0133` and `9b4f4fb45d4d` touched none of `away.py`, `circulation.py`, `entry_config.py`, `learning_freeze.py`, `off_restore.py`, `pump_schedule.py`, `rooms.py`, `__init__.py`, or `tests/features_actuation.py`.
- Verified at `e97c9da964bb` via the `R12-OWNER-CIRCULATION-PLANNING` slice of `tests/features_model.py`: `ALL 2 CIRC MODEL SLICE PASSED`.
- Removed 8 stale pins under `tests/mutation_ledger/`; at `233ba0f8e4d0`, `tests/mutation_table.py --scope changed --base origin/main --max 0` reports zero ledger disagreements and 59 added unpinned sites against `9b4f4fb45d4d` (57 lines below, two carrying `CMP_BOUND*2`), to be pinned by `mutation-autofix`.

## Null control

- In `tests/features_actuation.py`, rows without a proven tank (missing entered volume, no throttling valve, 95 L buffer, combi store, unmodelled wood tank), freezing outdoors, lost sensors, overrides, or a pump stopped by today's rule all leave the command and stop state unchanged, and `observe_flow` reports `None`.
- In `tests/features_model.py`, `Facts(space_pump=None)` refuses no sample kind.
- On stop, removal does not run the `before_stop` hook, and a pump stopped by today's rule stays off while `off_restore` closes and restores `stop=True` switches.

## Figures

- `git diff --shortstat origin/main...HEAD` at `233ba0f8e4d0`: `36 files changed, 1438 insertions(+), 131 deletions(-)` (27 code/test/doc/budget/closure files + `dev/programme/delivery/4962.md` + 8 deleted stale ledger JSONs).
- `python3 tests/structure.py` at `233ba0f8e4d0`: `STRUCTURE RATCHET PASSED`, 0 budget raises (`class_excess_loc=15326`, `max_class_loc=6535`, `module_excess_loc=19652`, `functions_cc_over_15=23`, `inherited_excess_loc=765`, `seam_cut_total=398`, `methods_over_150=11`, `in_function_copies=2`).
- `python3 tests/closure.py no-copies` at `233ba0f8e4d0`: PASS (`closure: no test file defines a symbol production also defines`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at `233ba0f8e4d0`: `ALL 658 GUARD PIN CHECKS PASSED`.
- `python3 tests/env_drift.py --claims-only` at `233ba0f8e4d0`: `claims hygiene: origin/main ok`.
- `python3 tools/pr/ci_predict.py --base origin/main --only agreement` at `233ba0f8e4d0`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d (a data-file read is not seen)`.
- Full `python3 tools/pr/ci_predict.py --base origin/main` pre-commit on the exact merged tree: only `AGREEMENT UNMERGED` (cleared by committing `233ba0f8e4d0`) and the 57 unpinned site warning lines (59 sites counting `CMP_BOUND*2`).
- `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` at `233ba0f8e4d0`: 0 ledger disagreements, 313 unpinned vs 254 at `9b4f4fb45d4dd7417371791391c03f9001b3b253` (59 added by this diff; `coordinator.py:4207` shifted to `coordinator.py:4145` after merging `origin/main`).
- `python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json` on the merged tree: `ALL 217 replay checks PASSED` (`cpu_ratio=1.9258` <= `2.7082`, `peak_kib=1998.4` <= `2686.0`, `loop_cpu_ratio=0.1264` <= `0.1838`, `ref_ms=110.2`, `loop_ref_ms=334.7`).
- Measured at `e97c9da964bb`: `tools/audit/archscore/gate.py` `PASS: dS +0.0035 IMPROVES, no gate metric rose` (`coord_footprint 2498 -> 2492 +0.0035`); `features_actuation.py` `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`; circulation slice of `features_model.py` `ALL 2 CIRC MODEL SLICE PASSED`; `tests/doc_claims.py` 486/487 checks before shared-VM timeout in the 22-install `si_plan_published` loop.

## Architecture score

Measured at authored code head `e97c9da964bb`: `Architecture score: dS +0.0035 IMPROVES` (`coord_footprint 2498 -> 2492 +0.0035`), no gate metric rose.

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
- custom_components/heatpump_optimizer/coordinator.py:4145 GUARD_OFF: if space_entity is None:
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

- `tests / mutation` at `0922c56a7cee` (run `52132752048`, job `161203840632`): red on the 59 added unpinned sites (57 lines under `## Unpinned sites`; 0 stale ledger pins, 0 ledger disagreements). Shards 1-10 and 12 of `tests / mutation-pins` completed green (45 pinned, 0 survived, 9 not started for budget); shard 11 was still running when this merge commit was prepared. `mutation-autofix` pins killed sites on CI.
- `tests / replay` at `0922c56a7cee` (run `52132752048`, job `161204680612`): failed `cycle_cost` on `install-away.json` (`cpu_ratio 1278` over `1065`, `loop_cpu_ratio 0.3967` over `0.2503`) and `synthetic-dhw-only.json` (`cpu_ratio 2.992` over `2.708`, `loop_cpu_ratio 0.2691` over `0.1838`) because run `52132752048` ran against `4d5b96bb0133` before `#4947` merged. Neither fixture configures `space_circulation_pump_entity`, so `circulation.observe_flow`, `async_drive_space`, and `async_setup` return immediately without adding work. After merging `origin/main` (`9b4f4fb45d4d`, containing `#4947`), `tests/replay.py --fixture tests/replay/synthetic-dhw-only.json` passed `ALL 217 replay checks PASSED` (`cpu_ratio=1.9258`, `peak_kib=1998.4`, `loop_cpu_ratio=0.1264`, matching PR `#4947`'s `loop_cpu_ratio=0.1235`). `install-away.json` was not re-run locally (27 min on an unloaded CI runner; PR `#4947`'s own CI replay passed it at `cpu_ratio=907.5647`, `loop_cpu_ratio=0.1949`, and the fixture has `space_circulation_pump_entity: null`).
- `tests / coverage` and `tests / coverage-ratchet` at `0922c56a7cee` (run `52132752048`, jobs `161204680624` and `161240642781`): `tests / coverage` hit its 90-minute timeout (`15:52:27Z -> 17:22:43Z`) before uploading `coverage-json`, so `tests / coverage-ratchet` failed with `coverage did not produce its artifact`. After `#4947`, `tests / coverage` finished in 50 min on PR `#4947` (job `161214928156`) and 48.5 min on `origin/main` (`9b4f4fb45d4d`, run `52147184099`).
- `tests / nightly-status` at `0922c56a7cee` (run `52132752048`, job `161203840688`): unrequired check reporting scheduled nightly run `52033890447` (`2026-12-27`, head `aa618b5`, before `#4947`) failed `slow` on `install-away.json` (`cpu_ratio 1136` over `1065`, `loop_cpu_ratio 0.285` over `0.2503`) and `synthetic-dhw-only.json` (`loop_cpu_ratio 0.2018` over `0.1838`); `#4947` is now merged into `origin/main` (`9b4f4fb45d4d`), and this clears on the next nightly dispatch on `main`.
- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)`: both sit on `dev/audit/harnesses/mutant_guard.py:193`, untouched by this PR (pre-existing on `origin/main`).
- Not re-run locally after the merge commit: `install-away.json` replay (see above), `tests/features_actuation.py` and circulation slice of `tests/features_model.py` (no overlap in `4d5b96bb0133..9b4f4fb45d4d`), full `tests/doc_claims.py`, `tests/features.py`, `tests/entities.py`, `tests/golden.py`, `tests/env_drift.py`, `tests/stress.py`, `card_browser.mjs` (no card changes), `tools/audit/archscore/gate.py` (re-measured at `e97c9da964bb`).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
