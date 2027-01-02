# R13-NZONE-ACTUATION (pre-work, 3-part commit sequence)

## Base and unjoined dependencies

- Base merge commit: `76aa64d25a884e64b6903db01aa4c22a9f93fd27`
  - `refs/heads/handoff-wip/r13-hold-ledger-joined2` (`2f84075bd919e20df1bef111db879414b2e34b6d`)
  - `refs/heads/handoff-wip/r13-nzone-room-law-typed` (`d54587cec616b24a1ecda25ff771b26b8f748616`)
  - Only one product merge conflict occurred (`zone_physics.py`: removed unused `assign_dropping_stamp`/`_stamp` in favor of `d54587cec616`); `tests/features_model.py`, `tests/features_surface.py`, and `tests/golden/claimed_drift.txt` kept both sides; `tests/structure_budgets.json` kept `2f84075bd919` (lower caps); `tests/closures.json` took a sorted JSON union (full Linux re-record still owed).
- Unjoined upstream branches inspected on origin (not merged because all three hold `request-changes` reviews):
  - `origin/handoff-wip/r13-step-pass` (`d8cb414b84bd`, review `af815537e990`: request-changes)
  - `origin/handoff-wip/r13-power-loop` (`a8eb6e05bacb`, review `27eec1e31764`: request-changes)
  - `origin/handoff-wip/r13-timed-wish` (`398e8a007299`, review `e0c5349466ba`: request-changes)
- Built against `origin/handoff/audit-r13-roster`, `origin/design/r13-per-room-r5` (`50a19362678f`, `design.md` + `part-2-actuation.md`), `origin/design/r13-nzone-room-law` (`357080e8c33c`), `origin/probe/pre-t-poc-r13-room-control` (`5791c4f5d8b2`, `POC.md`), `origin/probe/pre-t-review-r13-nzone-room-law-2` (`f41275383771`), and `R13-NZONE-BARE-VALVES` carry notes.
- Clean decoupling seams kept for later joins:
  - `ThermostatWishSeam` protocol + `NoWishSeam` default (no edits to `climate.py`, `button.py`, `strings.json`, `comfort_learning.py`, or `zone_solver.py`).
  - `power_loop_active: bool = False` on `pump_arbiter.ArbiterInputs` and `room_actuation.shift_for_pump`: when `True`, `_flow_target` adds `0.0` shift (the power loop tracks measured water directly via `LoopPass.water_c`), while `_map_inputs`, `_hold_sweep`, `sweep_band_k`, `flow_anchor.note`, and `FlowCurveBias.observe` still subtract `shift_in_force`.

## Commit-per-part breakdown

### Part 1 — `ca061cca92144682089f04bc925f4ebbec1f45e5`
Core thermostat dispatch, limits, POC 1-9 corrections, hold-ledger family, Point 2 carry, and seams.
- `custom_components/heatpump_optimizer/room_actuation.py` (new):
  - C1 filter (`controlled` imported from `room_alloc`).
  - `validate_slot_entities` (duplicate climate, own climate, pump/DHW/valve entity, >1 climate in `"climate"` mode).
  - C3 bounds (`bounds_for_room`: max scheduled home target excluding away/holiday + `0.5 * BAND_K`; `external_heat_kw > 0` pins lower = upper).
  - Step limit (POC item 3): `DEFAULT_CLIMATE_STEP_K = 0.5`, never finer, rounded up. Left `inputs.DEFAULT_SETPOINT_STEP = 1.0` untouched so `#4720` stays green.
  - C4: rises at once, drops once per 6 h block, drops strictly wait behind rises and owed rises.
  - C5/C6/POC item 1: `write_record.Standing(by_hand=True)` + R1 (0.5 K rounding tolerance; strict-interior 120 s echo window only while `not standing.kept`) + R2 (post-outage value neither ours nor before => person).
  - POC item 7: raw person wish not clipped to band; `next_boundary` holds until next day/night boundary >= 2 h.
  - C9: live lift via `room_law.openings` on measured temperatures and reported setpoints; `SCENE_SETTLE_S = 10.0` debounce (POC item 4); unrecoverable closure pushes remaining controlled rooms to thermostat max with reason `"minimum_flow"` (POC item 5); skipped when `buffer_is_store=True`.
  - E1-E8 + carries: `emitter_unread` (`[0.8, 1.25]` with measured supply), `turning_weather`, `wrong_model`, E7 `7 of 10` entry / `none of 10` stay (`no_run` distinct from `no_gain`), owner override (`start_override`) bypassing only E7/emitter/turning_weather with explicit `OverrideWarning` and never bypassing E5/E6/E8/`wrong_model`/`shortened_plan`.
  - C14 + Point 2 carry: `shift_for_pump`, `reduced_water_c` (checks `physical_max_c` before subtracting `shift_c`).
  - Async dispatch via `write_door.send_command` (zero direct `hass.services.async_call`); save-ahead before every write; refused `off_restore.async_arm` refuses write.
- `custom_components/heatpump_optimizer/off_restore.py`: `HOLDS["room_thermostat/"]` row (`GRACE`, `STALE`, `COOLING`, `OFF`, `UNLOAD`, `REMOVE`), `register_family`, prefix lookup helpers, concurrent `asyncio.gather` restore for family keys on `REMOVE`/`STOP` (20 x 0.05 s finishes in < 0.5 s).
- `custom_components/heatpump_optimizer/flow_anchor.py`, `flow_lift.py`, `thermal_learning.py`, `arbiter_record.py`, `pump_arbiter.py`, `coordinator.py`: Point 2 carry subtraction (checking `FLOW_SUPPLY_MAX_C` before subtraction), `_hold_sweep` invalidation on mid-sweep `room_shift_c` change, `apply_room_shift: bool = False` default on `async_publish_current_action` so boost/manual/climate callers stay unshifted while `_async_step_tail` opts in only when `not boost.space_boost_active(self) and self._mode in SOLVING_MODES`.
- Check: `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/nzone_actuation_checks.py` -> `rc 0` (`31/31`, `logs/part1.log`), including mutant checks for C9, `FlowCurveBias`, C3 lower bound, 0.5 K step floor, and E7 7/10 vs 0/10.

### Part 2 — `5a97863396e92e9329079b59b421187cc6323639`
Zero-zone bit-identical null control and reader isolation.
- `custom_components/heatpump_optimizer/rooms.py`: trailing defaulted `wanted_c` and `command_c` on `RoomReading`; `largest_shortfall`, `highest_target_c`, and `_room` read `wanted_c` when set (POC item 9) and omit `"command"` when `None`.
- `custom_components/heatpump_optimizer/room_history.py` & `room_record.py`: optional `ours` mark excluding optimizer-commanded rows from E3 `separability` (preserved across `stored`/`loaded` round-trip) and omitted from the stored JSON when unmarked.
- `custom_components/heatpump_optimizer/coordinator.py`: wires `wanted_map` and `controlled_entities` only when populated and omits `shift_in_force` from `_pending_prediction` when `0.0`.
- Check: `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/nzone_actuation_checks.py` -> `rc 0` (`42/42`, `logs/part2.log`) across `no_groups`, `no_slot`, `monitor`, `valve`, `multi_room_climate`, E8 `throttled_valve`, omitted keys, zero service calls, zero armed holds, and bit-identical `pump_arbiter._flow_target`.

### Part 3 — `bcdf00ff4bf32df0207ebc083808d4ea7e0bff53`
Restart, clock, short-forecast, and silent-sensor guards.
- Restart: `SensorFreshness.observe` keeps `unchanged_since_ts` from moving forward when HA resets `last_changed` after a restart (bare-valves carry 2); `hydrate_standing` restores `written`/`before` so turns made while stopped register as person changes (POC trap 1); crash after save-ahead preserves `found_c` with `written_device_c=None` (bare-valves carry 1).
- Clock: `_clamp_wish_clock` re-anchors backward clock jumps without extending original hold length; `ShadowLedger.record_day` refuses future-dated days; `next_boundary` handles 23 h and 25 h DST days (`Europe/Stockholm`) in UTC elapsed seconds.
- Short-forecast: `shortened_plan=True` suppresses new drops.
- Silent-sensor: unified `sensor_entity` vs thermostat freshness in `read_actuation_readings` (room-law-2 carry 1), silent room planned at `last_reported_c` and counted `0` in C9, `note_room_law_preempt` surfacing `"preempted"` after repeated preemptions (room-law-2 carry 2), refused `off_restore.async_arm` writing nothing.
- Check: `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/nzone_actuation_checks.py` -> `rc 0` (`53/53`, `logs/part3.log`).

## Not run / open items for review and join

- Whole suites (`tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/features_surface.py`, `tests/entities.py`, `tests/structure.py`, `tests/guard_pins.py`) were not run locally.
- `tests/closures.json` needs re-recording on Linux; `tests/nzone_actuation_checks.py` needs registration in CI or folding into `tests/features_actuation.py`.
- `room_actuation.py` is 1,372 lines (1,188 non-blank); check `module_excess_loc` and split if `tests/structure.py` requires it.
- `room_actuation.py` state listeners and full cycle call into `decide`/`async_apply_commands` are not yet auto-wired into `coordinator._track_states` / `async_cycle` (awaiting `STEP-PASS` and `THERMOSTAT` joins).
- `tests/room_plant.py` closed-loop multi-weather 30 min / 2 h runs, `mypy`, golden fixture null control, and `archscore` delta were not run.
- `R13-NZONE-ACTUATION` joins after `R13-SEAM-STEP-PASS`, `R13-POWER-LOOP`, `R13-TIMED-WISH`, and `R13-THERMOSTAT` clear review.
