# Independent Adversarial Review (Seat 2, `pro`) — `R13-NZONE-ACTUATION`

- **Target**: `bcdf00ff4bf32df0207ebc083808d4ea7e0bff53` (Parts 1–3: `ca061cca9214`, `5a97863396e9`, `bcdf00ff4bf32`)
- **Base**: `76aa64d25a884e64b6903db01aa4c22a9f93fd27`
- **Design reference**: `origin/design/r13-per-room-r5` (`50a19362678f`)
- **Execution host**: `hpo-burst2` (Python 3.14.11, `numpy 2.5.5`, `scipy 1.18.1`, `nice -n 18`); no local Mac test execution after `r13-mac-load-0102b`.
- **Verdict**: **`REVISE` (Block — do not promote)**

The branch adds a 1,372-line `room_actuation.py` whose 53 bundled checks pass (`logs/nzone_actuation_checks.log`), yet adversarial testing reproduces **14 blocking defects** (plus 5 non-blocking notes) across limits, restart/restore, clock/wish expiry, silent sensors, E3 `ours` exclusion, coordinator wiring, and repository budgets/closures.

## Blocking Defects (Reproduced)

### 1. Coordinator wiring missing — production loop and state listeners never invoke `room_actuation` (`[N3]`)
- `repro_null_and_wiring.py` -> `logs/repro_null_and_wiring.log`
- Outside `room_actuation.py`, `custom_components/heatpump_optimizer/` only references `controlled_entities` (`coordinator.py:3844`), `wanted_map` (`coordinator.py:4214`), and `shift_in_force` (`coordinator.py:3235, 5153, 7045`).
- Zero production callers exist for `read_actuation_readings`, `decide`, `async_apply_commands`, `set_shift_in_force`, `note_thermostat_change`, `diagnostics_view`, `validate_slot_entities`, `room_entry_reason`, or `house_entry_reason`. No state-change listener watches controlled thermostats or their separate `sensor_entity` (`part-2-actuation.md` §§ 5, 12).

### 2. `coordinator.py:3236` inverts default `space_setpoint_power_feedback` and ignores `_feedback_on` (`[L1a–c]`)
- `repro_limits.py` -> `logs/repro_limits.log`
- `coordinator.py:3236` reads `bool(ctx._config.get("space_setpoint_power_feedback", False))`. Because `EntryConfig.__getitem__` reads `self.raw` (`entry_config.py:508-509`) and `DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK` is `True` (`const.py:945`), every default install with a power meter gets `power_loop_active=False` while `_feedback_on` is `True` (double-shift path).
- Conversely, explicit `space_setpoint_power_feedback=True` **without** `heat_pump_power_entity` sets `power_loop_active=True` while `_feedback_on` is `False`: `pump_arbiter._flow_target` (`pump_arbiter.py:770`) drops `+ shift_c` while `_map_inputs` (`pump_arbiter.py:822`) still subtracts `room_shift_c`, **lowering** the target from `42.0 °C` to `40.0 °C` when rooms close.
- `_hold_sweep` (`pump_arbiter.py:1229`), `sweep_band_k` (`1241`), `_note_served` (`1250`), and `async_publish_current_action` (`coordinator.py:5153`) also do not gate on `power_loop_active`, and `part-2-actuation.md` Note 1 (`rec.w_c += delta_shift` in `_feedback`) is unimplemented.

### 3. `zone_learning.group_identifiability_report` completely bypasses `room_history.ours` (`[N1]`)
- `repro_null_and_wiring.py` -> `logs/repro_null_and_wiring.log`
- `room_history.ours` is keyed by entity id (`"climate.r1"`), but `zone_learning._group_row` (`zone_learning.py:307`) passes `group.group_id` (`"r1"`) to `room_history.separability(history, name, ...)`.
- Repro: with all 180 rows marked `ours` for `climate.r1`, `room_history.identifiability_report` returns `short_history, pairs=0`, while `zone_learning.group_identifiability_report` returns **`separable`, `pairs=179`**.

### 4. `room_history.separability` leaks `ours`-marked rows into collinearity (`[N2]`)
- `repro_null_and_wiring.py` -> `logs/repro_null_and_wiring.log`
- `room_history.identifiability_report` computes `r = correlations(calls)` over all rows including `ours == 1`, before `separability` (`room_history.py:383`) checks `_collinear`.
- Repro: 160 unmarked rows (`r < 0.9`, `separable`) + 450 lockstep `ours`-marked rows flip `climate.r1` to `{'code': 'collinear', 'with': 'climate.r2', 'r': 0.902}`.

### 5. C6 `PersonWish` never expires at the boundary and ignores turns back to `written` (`[C1, C2]`)
- `repro_clock.py` -> `logs/repro_clock.log`
- When `st.wish` expires in `decide()` (`room_actuation.py:822-864`), `st.standing.written` still holds the pre-override setpoint (`22.0`). `classify_reading` compares the thermostat's still-sitting manual setpoint (`12.0`) against `22.0`, returns `"person"`, and immediately creates a new `PersonWish` until the next boundary — **forever** (`22:01` -> `06:00`, `06:01` -> next boundary).
- Turning the thermostat from `12.0` back to `22.0` (matching old `written`) returns `"ours"` and leaves `planned_setpoints["r1"]` stuck at `12.0`.

### 6. Restart hydration drops `Standing` fields (`kept`, `written_at`, `gone`, `theirs`, `asked`) (`[R1–R3]`)
- `repro_restart.py` -> `logs/repro_restart.log`
- `RoomState.as_dict()` / `from_dict()` / `hydrate_standing()` (`room_actuation.py:640-715`) omit `standing.kept`, `written_at`, `gone`, `theirs`, and `asked`.
- `[R1]` After `kept=True` on `22.0` (from `before=20.0`), a restart followed by a person turning back to `20.0` flips `classify_reading` from `"person"` to **`"owed"`** (violates C6).
- `[R2]` A restart 10 s after writing `22.3` to a thermostat that clamps to `21.0` flips `classify_reading` from `"ours"` to **`"person"`** (`written_at` resets to `0.0`, breaking R1).
- `[R3]` `standing.gone` resets from `True` to `False` across restart (breaks R2).

### 7. C5 / C11 restore defects: premature `owed=False`, room-scale arming, unretried failures, restore echo read as person, missing `found_c` check, refused arm marked controlled (`[R4–R7, R10]`)
- `repro_restart.py` -> `logs/repro_restart.log`
- `[R4]` `async_apply_commands` (`room_actuation.py:1317`) clears `st.owed = False` immediately on `Sent.LANDED` before read-back (C5).
- `[R5]` `async_apply_commands` (`1296`) arms `off_restore.async_arm(..., before=st.found_c)` in **room scale** instead of device scale (`st.found_c + offset_k`). With `offset_k=2.0`, device found `23.0` is restored to `21.0`.
- `[R6a]` `decide()` (`870-883`) sets `st.status = "watching"` even when emitting a restore command; if the restore fails or is held by `fault_hold`, cycle 2 emits `[]` and **never retries**.
- `[R6b]` `st.standing.written` is not updated on restore; when control resumes and the thermostat reads `20.0` (restored), `classify_reading` compares against old `22.0` and misreads our restore as **`"person"`** (violates C11).
- `[R7]` `async_apply_commands` (`1329`) adds `st.entity_id` to `wanted_map` and `controlled_entities` even when `off_restore.async_arm` returned `False` and zero writes were sent.
- `[R10]` `async_apply_commands` does not refuse writes when `st.found_c is None`, falling back to `baseline_of` inside `off_restore.async_arm`.

### 8. Fahrenheit step rounding writes off-grid setpoints (`[L2]`)
- `repro_limits.py` -> `logs/repro_limits.log`
- `read_actuation_readings` treats `target_temp_step` (`1.0 °F = 0.5556 K`) as kelvin; `_write_room_thermostat_c` rounds in °C rather than the device's own unit (unlike `inputs.write_setpoint_c`) and compares `write_door.shows` with `ROUND_TOLERANCE_K=0.5` in °F (`0.28 K`).
- Repro: `20.1 °C` on a `1.0 °F` thermostat writes **`69.80 °F`** (`on_1F_grid=False`).

### 9. C9 bisection ignores `therm_max_c` (`[L3]`)
- `repro_limits.py` -> `logs/repro_limits.log`
- `decide()` lines `927-938` bisect `reported_arr + mid` without capping by each room's `therm_max_c - offset_k`.
- Repro: with `r1` (`share=0.5`, `air=22.0`) capped at `therm_max_c=21.0`, `decide()` returns `reason=None`, `lift_k=1.500`, `r1_cmd=21.0`, `r2_cmd=23.0` (`actual_flow=0.500 < 1.0`), missing `reason="minimum_flow"` and failing to push `r2` to `30.0`.

### 10. `decide()` produces off-step `therm_max_c` commands and mixes scale in `last_reported_c` (`[L4, L5]`)
- `repro_limits.py` -> `logs/repro_limits.log`
- `[L4]` With `therm_max_c=21.2`, `step_k=0.5`, Pass 3 sends `target_c=21.2` (off-step) while `planned_setpoints["r1"]` stays `22.0`.
- `[L5]` `RoomState.last_reported_c` (`room_actuation.py:819`) stores thermostat-scale `reported_c` (`23.0`) without subtracting `offset_k` (`2.0`); when silent (`840`), `planned_setpoints["r1"]` becomes `23.0` instead of `21.0`.

### 11. `ShadowLedger` retains future-dated days that evict today, lacks ISO/calendar-window checks, and drops override on 1 `no_run` day (`[C3, C4a–b, C7]`)
- `repro_clock.py` -> `logs/repro_clock.log`
- `[C3]` `ShadowLedger.from_dict()` has no future-day pruning (unlike `room_history.drop_ahead`); loading 10 future days (`2027-01-12..21`) and calling `record_day("2027-01-02", today="2027-01-02")` slices `[-10:]` and **discards today's valid entry**.
- `[C4a]` `entry.day > today` is raw lexicographic compare (`"2027-2-01" > "2027-10-01"` returns `False` -> rejected erroneously), and `today=None` default disables the guard.
- `[C4b]` `counted_days()` slices the last 10 *recorded* entries rather than the last 10 *calendar* days (7 entries from October 2026 still return `7` in January 2027).
- `[C7]` `override_active=True` stays active with an empty ledger, but after a single `no_run` day `house_entry_reason` (`380-381`) exits with `"no_gain"`.

### 12. `SensorFreshness` marks healthy steady sensors stale after 2 h, drops cycle-1 stamps, and accepts bogus old `last_changed` (`[S1, S2, S4]`)
- `repro_silent_sensors.py` -> `logs/repro_silent_sensors.log`
- `[S1]` `read_actuation_readings` uses `air_state.last_changed` (not `last_reported`) and `SensorFreshness.observe` only resets on `value != self.last_value`. A live sensor re-reporting a steady `21.0 °C` 1 min ago (`inputs.read_room.problem=None`, `last_changed` 3 h ago) is falsely marked **`air_fresh=False, answers=False`** after `DEFAULT_SENSOR_MAX_AGE_S = 2 h` (vs `QUIET_STORE_MAX_AGE_MINUTES = 6 h` in `const.py:333`).
- `[S2]` With empty `states`, `read_actuation_readings` builds a local `SensorFreshness()` and discards it; `decide()` returns `sensor=SensorFreshness(None, None)` on cycle 1.
- `[S4]` `ha_last_changed_ts < self.unchanged_since_ts` (`522-523`) unconditionally moves `unchanged_since_ts` backwards (e.g. `0.0` forces `fresh=False`).

### 13. `validate_slot_entities` skips `min_flow_share` bounds and empty `climate_entities` (`[L6]`)
- `repro_limits.py` -> `logs/repro_limits.log`
- `part-2-actuation.md` §12 requires `min_flow_share` bounded `[0, 1]` in the validator; direct `ZoneGroupSpec` with `min_flow_share=2.5` or empty `climate_entities=()` passes `validate_slot_entities` without raising.

### 14. Complexity, dead imports, and unclassified new files (`[L7, N6]`)
- `repro_limits.py` (`logs/repro_limits.log`), `repro_null_and_wiring.py` (`logs/repro_null_and_wiring.log`)
- `room_actuation.py` is **1,372 lines**; `decide()` is **267 lines** with **McCabe CC = 99** (vs `tests/structure_budgets.json` `max_cc = 44`). Unused imports: `mixing_valve`, `Thermostat`. `coordinator.py` grew from `8,161` to `8,175` lines (+14).
- Neither `custom_components/heatpump_optimizer/room_actuation.py` nor `tests/nzone_actuation_checks.py` is listed in `tests/closures.json` or `tests/closure.py` (`entities.py` refusal).

## Non-Blocking Notes

- **`[L8]`** `flow_lift.FlowCurveBias.observe(40.0, 38.0, shift_c=None)` raises `TypeError` in `np.isfinite(None)`.
- **`[R8]`** `off_restore.async_restore` `family_batch` (`off_restore.py:739-744`) dispatches all family restores via `asyncio.gather` ahead of non-family `selected` items (ignoring `key in held.writing` ordering) and checks `still()` only once before `gather`. Also `_thermostat_restorer._write` (`room_actuation.py:1244`) passes `owner=hass` instead of `entry` to `_write_room_thermostat_c`.
- **`[R9]`** Crash between pre-send save (`written_device_c=None`) and post-send save drops `standing.asked`, so a wheel turn after crash classifies as `"none"`.
- **`[S3]`** `read_actuation_readings` mutates `states[gid].sensor` in place.
- **`[N4]`** `async_apply_commands` (`room_actuation.py:1332`) sets `wanted[eid] = (wish, wish)` when `status == "person"`, causing `rooms.published` to emit `"command"` even though no write was sent.
- **`[C5]`** `_clamp_wish_clock` leaves moderate backward jumps (`< elapsed`) unclamped (extending real wait past original hold) and re-anchors repeatedly on consecutive jumps `> 60 s`.
- **`[C6]`** Spring-gap `next_boundary` at `02:30` Europe/Stockholm returns `2027-03-28 02:30:00+01:00` (the right UTC instant `+2.00 h`, formatted with the pre-gap offset instead of `03:30:00+02:00`).

## Verified Clean (Controls That Passed)

- `tests/nzone_actuation_checks.py`: `53/53` passed on `hpo-burst2` (`logs/nzone_actuation_checks.log`).
- `[N5]` Zero-zone null control is clean on `rooms.published` (omits `command`), `room_history.stored` (omits `ours`), `diagnostics_view` (`None`), `_pending_prediction` (omits `shift_in_force` when `0.0`), and `pump_arbiter._flow_target` (bit-identical with default `room_shift_c=0.0`, `power_loop_active=False`).
- `flow_lift.FlowCurveBias.observe` checks `measured_supply > FLOW_SUPPLY_MAX_C` before subtracting `shift_c`; `flow_anchor.note` subtracts `shift_c`; `coordinator.py:6959,7045` passes closing-interval `pending["shift_in_force"]`.
- `async_publish_current_action` leaves default, `climate.py:258`, and `_async_peak_guard_transition` (`coordinator.py:6200`) unshifted (`apply_room_shift=False`).
- `[S5]` Unavailable separate `sensor_entity` pauses the room even when the thermostat reports a fresh temperature; `[S6]` silent room with a prior owed rise clears `owed` and lets C9 lift its peer.

## Artifacts in This Branch

- `VERDICT.md`
- `repro_limits.py`, `repro_restart.py`, `repro_clock.py`, `repro_silent_sensors.py`, `repro_null_and_wiring.py`
- `logs/repro_limits.log`, `logs/repro_restart.log`, `logs/repro_clock.log`, `logs/repro_silent_sensors.log`, `logs/repro_null_and_wiring.log`, `logs/nzone_actuation_checks.log`, `logs/06-git-checks.log`
