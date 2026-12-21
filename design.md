# Design: `R12-SEAM-actuation-release` (Round 2)

- **Size / lane / seam**: L, `CORE`, `actuation` (9 member issues + 3 roll-ups; 4 prework branches). **Predecessors (`after`)**: `[]`. **Plan ADR**: `ADR-R12-008` (with `ADR-R12-020` prework adoption and `ADR-R12-029` class closure).
- **Round 2 revision**: supersedes Round 1 draft `bf5b0ae44a6adf36bf74221dbfd349b3701cd2b2` following verdict `Design review: revise bf5b0ae44a harness` at `design-verdict/R12-SEAM-actuation-release` (`74b8f7bf6256d64fbf0dc913242949b5865b2ba7`). Fixes both revise points (`tests/entities.py` `R10 N-log-flood barrier` in §1/§5/§7; open sibling `design/*` overlap check in §7) and carries fixer notes `dr-1` through `dr-10` explicitly.
- **Orchestrator ruling (Decisions routed)**: authorizes `custom_components/heatpump_optimizer/sensor.py` (`#4589`, 3,093 LOC), `custom_components/heatpump_optimizer/pump_mode.py` (`#4499`, 383 LOC), and `tests/entities.py` (`#4499` `R10 N-log-flood barrier` update, shared across 9 R12 groups per `dev/audit/rounds/round12/plan/PLAN.md:844`) in `R12-SEAM-actuation-release` `files`/`hot_files`.
- **Refs read**: `origin/main` `89df4c1b29d87e25e92ff3b0a435cff51c461535`; prework merge-base `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34`; `handoff/audit-r12-roster` `c54792d325ed641362efade0bb95f118219bce5a`; `plan/r12` `dd41518ab807d4b350b464bc223a22786fb45738`; `handoff/r12-finder-cut` `1653a5e63b17c58cac1b52703b826087567c9d8b` (`REVERIFY.tsv`).
- **Prework refs read**: `prework/r12/4400` `1e6536d3e109a0fa3b5b3bd25b78a25383209e5f` (`READY`, code `c729011b61`), `prework/r12/4406` `00257fc68e3e2f81f9b79aad6e39724591ee5757` (`READY`, code `2862703aa8`), `prework/r12/4407` `da8778350f5136c4f5f6aaaed91ba9a2d518e070` (`READY`, code `d554c2fd68`), `prework/r12/4398` `eae38600a7bd2ea724969ce3b564241c4ea28ec6` (no `STATUS` line; unreviewed delta).
- **Issues (9 member + 3 roll-up)**: `#4400` (`D16-k3-2`), `#4406` (`D16-k2-4`), `#4407` (`D16-k3-3`), `#4399` (`D16-k1-3`, `D16-k3-4`), `#4398` (`D16-k1-1`, `D16-k3-1`), `#4409` (`D16-k2-5`, `D16-k2-6`), `#4412` (`D16-k3-5`), `#4499` (`D1-k3-5`), `#4589` (`D12-k2-2`, `D12-k3-3`); roll-ups `#4744` (`R12-N12-unverified-write`: `#4400`, `#4406`, `#4407`, `#4409`, `#4589`), `#4765` (`R12-N-unreleased-hold`: `#4398`, `#4399`), `#3749` (`R11-N-unreleased-hold`). `#4746` (`R12-N-log-flood`) is **not** closed here (also holds `#4485`, `#4467`, `#4468`).
- **Precondition**: each member finding is conditional on `REVERIFY.tsv` at `89df4c1b29`; a `NOT-REPRODUCED` reading closes that item with its measured figure instead of editing code. No production code is edited on this ref.

## 1. Owning seam and roster scope

| Concern (issue) | Owner (edit here) | Callers / mirrors / notes |
|---|---|---|
| Unavailable restore / release (`#4400`) | `custom_components/heatpump_optimizer/off_restore.py` (`Restorer`, `_land`, `_restore_baseline`, `_restore_key`); `custom_components/heatpump_optimizer/pump_arbiter.py` (`_write`) | `heat_curve.py` (`_mqtt_restorer` marks non-entity target); `tests/features.py` (3 in-place stand-in states, zero added lines) |
| Failed displace send (`#4406`) | `custom_components/heatpump_optimizer/heat_curve.py` (`HeatCurveState`, `publish`, `_send`, `already_sent`) | `coordinator.py` (`async_publish_ecl110_command` comment sync only; see `dr-2`, `dr-3`) |
| W3 latch release (`#4407`) | `custom_components/heatpump_optimizer/heat_curve.py` (`_decide`, `write_displace`, `_write_persistent_target`) | `docs/heat-curve.md` (states 6 h retry for both kinds and raised-call rule; see `dr-8`) |
| Stale displace hand-back (`#4399`) | `custom_components/heatpump_optimizer/heat_curve.py` (`register_consumer` for `CONSUMER` and `MQTT_CONSUMER`) | `off_restore.async_cycle` already filters on stale keys; `docs/heat-curve.md:212-214,227-228` (`dr-8`) |
| Read-failed cycle hand-back (`#4398`) | `custom_components/heatpump_optimizer/coordinator.py` (`_async_update_data`, `_apply_action`, plus new module helper mapped in `tests/seam_map.json`) | Calls `off_restore.async_cycle` via `_plan_let_go` and `fault_hold.held` |
| Step-tail mid-step retry (`#4409`) | `custom_components/heatpump_optimizer/coordinator.py` (`_actuate_plan`, `_async_step_tail`, `_command_frequency`, `_command_valve_target`) | `pump_arbiter._step_writes` already consumes `tail()` boolean into `step_pending`; `circulation.py` carried (§7, `dr-9`) |
| Disinfection double-OFF (`#4412`) | `custom_components/heatpump_optimizer/disinfection.py` (`DisinfectionSwitch._write`, `release`) | `legionella.FollowerCycle` reads `release` without edits |
| Per-attempt write log flood (`#4499`) | `heat_curve.publish_ecl110_topics`, `pump_arbiter.switch_supply`, `pump_arbiter._write`, `disinfection.DisinfectionSwitch._write`, `coordinator._command_frequency`, and `pump_mode.write_mode` | `log_latch.log_held` / `forget_held` (`coordinator.py:6524`); `tests/entities.py` (`_R10_LOG_ALLOWED_BY_REASON` `80 -> 72`, §5); `pump_mode.py` and `tests/entities.py` authorized by orchestrator ruling; `circulation.py` carried (§7, `dr-9`) |
| Ungated displace surface (`#4589`) | `custom_components/heatpump_optimizer/heat_curve.py` (`publish`); `custom_components/heatpump_optimizer/climate.py` (`extra_state_attributes`); `custom_components/heatpump_optimizer/sensor.py` (`HeatPumpActionSensor`, `ECL110DisplaceSensor`) | `coordinator.py:6742` (`update_ecl110_displace_state` guard); `sensor.py` authorized by orchestrator ruling; `tests/entities.py:14984-15012` key sets preserved |

**Authorized scope notes (per orchestrator ruling):**
1. `custom_components/heatpump_optimizer/sensor.py` (3,093 LOC > `MODULE_LOC_LIMIT = 2000`) is authorized for `#4589` (`:70-75`, `:962`, `:1447-1481`). Shared with `R12-SEAM-entity-metadata` and downstream `R12-NZONE-CYCLE-SURFACE` (§7).
2. `custom_components/heatpump_optimizer/pump_mode.py` (383 LOC) is authorized for `#4499` (`pump_mode.write_mode`, `:381`).
3. `tests/entities.py` is authorized for `#4499`'s `R10 N-log-flood barrier` update (`_R10_LOG_ALLOWED_BY_REASON` at `:48268,48301-48304`, exact-equality `_r10_log_verdict` at `:48314-48317`, floor `>= 60` at `:48495`, shared across 9 R12 groups per `PLAN.md:844`).
4. `custom_components/heatpump_optimizer/circulation.py` (95 LOC) remains owned by `R12-SEAM-actuation-lifecycle` (`after: ["R12-SEAM-actuation-release"]`), so its write-error log (`circulation.py:68`), bool return (`#4409`), `_async_drive_pumps` / `_async_step_tail` propagation, and `tests/entities.py:48301` removal are **carried** there (`dr-9`).

**`tests/seam_map.json`**: `origin/main` already maps `_async_step_tail`, `_async_drive_pumps`, `_command_frequency`, `_command_valve_target`, `coordinator._plan_let_go`, and `coordinator._space_let_go` to `core`, and `async_publish_ecl110_command` / `_ecl110_view` to `views`. Only the new `#4398` module-level hand-back helper (from `prework/r12/4398`, `eae38600a7`) adds one `core` line.

## 2. Shape, data flow, and invariants

```mermaid
sequenceDiagram
    participant C as coordinator._async_update_data
    participant HB as coordinator hand-back helper (#4398)
    participant PA as pump_arbiter (_step_writes / _write / switch_supply)
    participant OR as off_restore (async_cycle / _land)
    participant HC as heat_curve (publish / write_displace / _write_persistent_target)
    participant DS as disinfection.DisinfectionSwitch
    participant LL as log_latch (log_held / forget_held)
    participant UI as climate.py / sensor.py
    C->>C: _async_read_inputs() raises UpdateFailed / RuntimeError
    C->>HB: finally if not (actuated or _entry_released)
    HB->>OR: async_cycle(off, stale and not fault_hold.held)
    OR->>OR: stale keys include heat_curve + heat_curve_mqtt (#4399)
    OR->>OR: _land checks delivers_to before invoking writer (#4400)
    OR->>PA: _release_row -> _write(release=True): non-delivering returns False (#4400)
    OR->>HC: write_neutral (entity flag False, skips delivers_to)
    OR->>LL: log_held on failure; cleared on land (#4499)
    C->>HC: _actuate_plan -> _async_step_tail -> publish()
    HC-->>C: False if not commanded (#4589), fault-held, or arm raised (#4406)
    HC->>HC: W3 retries unchanged target after 6 h; raised send is no miss (#4407)
    C->>PA: _actuate_plan stores tail() bool into held.step_pending (#4409)
    C->>DS: release() -> _write(); landed read-back updates _readings and clears latch (#4412, #4499)
    UI->>HC: commanded(config) gates ecl110_* values to None / availability (#4589)
```

### Exact edits planned (at `origin/main` `89df4c1b29`)

1. **`#4400` (`D16-k3-2`, adopt `prework/r12/4400` + resolve `origin/main` conflict)**:
   - `off_restore.py`: keep `origin/main`'s `unread_value: float | None = None` (`off_restore.py:119`) AND add the entity-target flag (default `True`) from `1e6536d3e1`; in `_land` (`off_restore.py:340-361`), accept `hass` and the writer callable instead of an eagerly created awaitable. When `(restorer is None or entity-flag)` and `not delivers_to(hass.states.get(entity_id))`, do not call the writer; record failure through `log_held(entry, f"off_restore_{key}", True, ...)` and leave `held.armed` populated. Update both callers: `_restore_baseline` (`off_restore.py:337`) and `_restore_key` (`off_restore.py:408-409`, keeping `origin/main`'s `unread_value` fallback at `:405-406`). Note `dr-6` for `ROW` and `_restore_key` non-warning paths.
   - `heat_curve.py:189`: pass entity flag `False` in `_mqtt_restorer`.
   - `pump_arbiter.py:1635-1638`: split `not delivers_to(state)` out of the early `return True` guard to `return not release`, keeping step writes skipped (`True`) and releases owed (`False`).
   - `tests/features.py`: 3 in-place fixture edits planting `FakeState("0")` for stand-in entities (from `1e6536d3e1`, net 0 lines).

2. **`#4406` (`D16-k2-4`, adopt `prework/r12/4406`, clean merge)**:
   - `heat_curve.py`: add per-entry send-failure boolean (default `False`) on `HeatCurveState` (`heat_curve.py:92-102`). `_send` (`heat_curve.py:424-432`) sets it on exception. `publish` (`heat_curve.py:291-326`) captures `sent = await publish_ecl110_topics(...)`, and after the entity arm reads and clears the flag, returning `sent and not failed`. Non-exception declines (W1, grace, dwell, daily cap, W3 wait, unreadable entity) leave the flag `False` so MQTT is not churned.
   - `coordinator.py:7523`: update comment only (existing `if await heat_curve.publish(...)` leaves `_ecl110_last_payload` unchanged on `False`). Note `dr-2` on `coordinator.py:7517` mutating `_ecl110_current_displace` before `publish(...)`.

3. **`#4407` (`D16-k3-3`, adopt `prework/r12/4407` + resolve `tests/features_model.py` tail conflict)**:
   - `heat_curve.py`: add 6-hour retry constant (`6 * 3600.0`) beside `HELD_GRACE_S` (`heat_curve.py:87`).
     - Offset (`_decide`, `heat_curve.py:362-373`; `write_displace`, `heat_curve.py:406-409`): once `held.misses >= 2`, return `None` when `now - held.written_at >= retry_s`, else `"gave up"`. Key `log_held(entry, "heat_curve_not_held", held.misses >= 2, ...)` on latched state so retries do not re-warn; message says resent every 6 h until it holds.
     - Persistent (`_write_persistent_target`, `heat_curve.py:567-599`): clear `log_held(..., "heat_curve_not_held", False)` on W1 (`:575`); hold latched target only while `_age_s(state, now) < retry_s` (wall-clock stamp, surviving restart); capture `misses` before `_record_write`, and if `_send` returns `False`, restore `misses` and call `off_restore.async_save_state(hass, entry)` (keeping dwell and daily count intact).
   - `docs/heat-curve.md`: update both kind paragraphs to state the 6 h retry and raised-call rule; also reconcile `:212-214,227-228` (`dr-8`) or carry to `R12-TEXT-docs-mechanics`.

4. **`#4399` (`D16-k1-3`, `D16-k3-4`)**:
   - `heat_curve.py:165` and `heat_curve.py:192`: add `stale=True` to both `off_restore.register_consumer` calls (`CONSUMER` and `MQTT_CONSUMER`), matching `circulation.py:94`, `number_restore.py:37`, and `pump_arbiter.py:2396`. Combined with `#4400`, an unavailable curve entity stays armed on let-go while the MQTT topic restorer skips `delivers_to`.

5. **`#4398` (`D16-k1-1`, `D16-k3-1`, re-verified `prework/r12/4398`)**:
   - `coordinator.py`: extract module-level helper right after `_plan_let_go` (`coordinator.py:3545-3552`), matching `eae38600a7`, running `off_restore.async_cycle(coord.hass, coord.entry, _ctx_of(coord)._config, coord._mode == MODE_OFF, stale and not fault_hold.held(coord.entry))` and returning `stale`. Call it from `_apply_action` (`coordinator.py:7634-7635`) and from `_async_update_data`'s `finally` (`coordinator.py:6054`, right before `async_follow_missed`) when not already actuated and not `self._entry_released`. Set the actuated flag after `await self._actuate_plan()` returns (hardening `eae38600a7` so a raise inside `_overlay_boost` still triggers hand-back; `async_cycle` is idempotent once disarmed).
   - `tests/seam_map.json`: map the new module helper to `core`.

6. **`#4409` (`D16-k2-5`, `D16-k2-6`)**:
   - `coordinator.py:6065-6066` (`_actuate_plan`): assign `held.step_pending = await self._async_step_tail()` under `held.tail_lock` instead of discarding the return value.
   - `coordinator.py:10606-10608` (`_command_frequency`): return `True` on service-call exception (and keep `return False` on dedup / `arm()` refusal / success, while clearing `log_held(self.entry, "freq_write", False)` on success for `#4499`).
   - `coordinator.py:7561-7608` (`_command_valve_target -> bool`): return `False` on early exits (unconfigured, off, let-go, `!delivers_to`, dedup, `arm()` refusal) and return `valve.problem is not None` after `valve.command(...)` runs (`mixing_valve.py:241-244` leaves `commanded_c` unset when `problem` is not `None`).
   - `coordinator.py:7556-7559` (`_async_step_tail`): capture `valve_pending = await _best_effort_cycle_step(self._command_valve_target, ...)` and return `bool(freq_pending or valve_pending)`. `pump_arbiter._step_writes` (`pump_arbiter.py:2184`) needs no edit: `held.step_cut` is already stamped for the current step, so the next minute tick re-runs `wiring.tail` without `wiring.recut()`. Note `dr-7` for unavailable-for-one-tick clearing `step_pending`.

7. **`#4412` (`D16-k3-5`)**:
   - `disinfection.py:264` (`DisinfectionSwitch._write`): once `self._flag_now(entity_id) is want` passes, set `self._readings[entity_id] = (want, None)` before returning `True`.
   - `disinfection.py:203-205` (`release`): when `await self._write(owned, "turn_off")` returns `True`, remove `owned` from `self.owned` immediately (also clears the `#4499` latch); `LegionellaGuard._drive_switch` already persists whenever `owned` changes.

8. **`#4499` (`D1-k3-5`, transition-latched actuator write errors)**:
   Route each per-attempt `WARNING`/`ERROR` through `log_latch.log_held` and call `active=False` on the first landed write (and on `disinfection.release`'s read-back removal and `self.lost` drop). Note `dr-4`: `log_held` (`log_latch.py:62-65`) logs at `WARNING` unless `exc_info=err` is passed.
   - `heat_curve.py:269` / `:287` (`publish_ecl110_topics`): owner `hass` (preserves 7-arg signature; `forget_held(self.hass)` clears on reload at `coordinator.py:6524`), topic-scoped keys for set and legacy topics (safe across multi-entry HA); clear each key after its `async_call` succeeds.
   - `pump_mode.py:381` (`write_mode`, authorized): owner `hass`, key scoped by `entity_id`; clear on success right before `return True`.
   - `pump_arbiter.py:2019` (`switch_supply`, currently `ERROR`, see `dr-4`): owner `entry`, key scoped by `entity_id`; clear after `_send_supply` succeeds.
   - `pump_arbiter.py:1651` (`_write`): owner `coord.entry`, key scoped by `slot`; clear after `services.async_call` / `write_setpoint_c` succeeds.
   - `disinfection.py:250` / `:257` (`DisinfectionSwitch._write`): owner `self` (weak-referenceable, one per `LegionellaGuard`), one key scoped by `entity_id` covering both raise and read-back failure (logs on transition between the two); clear at `:264` on landed read-back, at `release` `:205` when read back off, and at `:214-215` when moved into `self.lost` (`dr-5`).
   - `coordinator.py:10607` (`_command_frequency`, currently `ERROR`, see `dr-4`): owner `self.entry`, key for frequency write; clear before `:10610` on success.
   - `tests/entities.py:48268,48301-48304`: drop those 6 entries (8 sites) from `_R10_LOG_ALLOWED_BY_REASON` (`80 -> 72`, §5).

9. **`#4589` (`D12-k2-2`, `D12-k3-3`)**:
   - `heat_curve.py:311` (`publish`): return `False` immediately when `not commanded(config)` (before `fault_hold.holding`, so an unconfigured install neither arms `MQTT_CONSUMER` nor consults `fault_hold`), leaving `_ecl110_last_payload` as `{}`. Also return `False` when `mode_off` is `True` and neither MQTT topic is configured (the entity arm is skipped at `:323`).
   - `climate.py:233-236` (`extra_state_attributes`): compute `has_curve = heat_curve.commanded(self.coordinator.effective_config)` (`EntryConfig.from_mapping` is idempotent at `entry_config.py:411-412`, `dr-10`; no import cycle: `heat_curve.py` imports neither `coordinator`, `climate`, nor `sensor`); set `ecl110_displace` and `ecl110_effective_displace` to `None` when `not has_curve`. **Keep the keys** so `tests/entities.py:15003-15004` stays intact.
   - `sensor.py:962` (`HeatPumpActionSensor.extra_state_attributes`, authorized): set `"ecl110_displace"` to `action.get("displace_value") if heat_curve.commanded(...) else None` (preserves `tests/entities.py:14996` and `tests/golden/coord_*.json` `"ecl110_displace": null`).
   - `sensor.py:70-75`, `:1457`, `:1476` (authorized): keep `ECL110_TOPIC_SLOTS` including `CONF_ECL110_STATE_TOPIC` (read-back sensor + `tests/entities.py:6920`), and gate `ECL110DisplaceSensor._input_slots` on the 3 command slots only (`CONF_ECL110_DISPLACE_SET_TOPIC`, `CONF_ECL110_COMMAND_TOPIC`, `CONF_HEAT_CURVE_DISPLACE_ENTITY`). Keep `ECL110EffectiveDisplaceSensor` on `ECL110_TOPIC_SLOTS` for state-topic read-back, and guard `coordinator.py:6742` (`update_ecl110_displace_state`) with `heat_curve.commanded(ctx._config)` so a state-topic-only install never fabricates effective displace from the plan.

### Invariants kept
- **Read-back / delivery before disarm**: no entity restore or release disarms on an unavailable/missing target (`delivers_to`); MQTT topics bypass `delivers_to` and settle on publish return.
- **Total let-go coverage**: every `register_consumer` whose writer stops on `_plan_let_go` passes `stale=True`; every failing cycle path (outside `_entry_released` and `fault_hold.held`) runs `off_restore.async_cycle`.
- **Single-episode logging**: every actuator write-error retry path emits at most one `WARNING`/`ERROR` per error-text transition and clears on recovery.
- **Public attribute-key stability**: `extra_state_attributes` keys stay identical (`None`, never deleted).
- **W3 wear bound**: at most 4 resends/day of a refused target; persistent dwell and daily budget (with 1 write reserved for restore) and offset W4 cap remain enforced.

## 3. Alternatives considered and why they lost

- **Closing the eagerly built coroutine inside `off_restore._land` (`#4400`)**: constructs a write only to discard it and guesses entity-vs-topic from `"." in entity_id`, which MQTT topics can contain. Passing the writer callable and an explicit entity flag avoids both (`prework/r12/4400`).
- **Tri-state return from `write_displace`/`write_persistent`, or reading `heat_curve_write` latch (`#4406`)**: tri-state breaks existing `tests/features.py` bool assertions; reading the log latch causes infinite MQTT re-publish if W1 clears the condition without a send (`prework/r12/4406`).
- **Re-running `async_publish_current_action` from `step_pending` (`#4409`)**: returning `pending=True` on a `fault_hold` refusal would spin the tail every minute during fault holds, and on an entity-only raise would re-publish healthy MQTT topics every minute. Boundary retry (`#4406`) + tail retry for freq/valve (`#4409`) avoids both.
- **W3 release on next entity state change (`#4407`)**: a latched offset entity holds its old reading until written, so no state change ever arrives (`prework/r12/4407`).
- **Forcing `step_pending = run is not None` in `pump_arbiter._step_writes` (`#4409` perturb)**: runs the tail every minute on healthy steps. Returning actual failed/rate-limited flags stops retrying once landed.
- **Adding `entry` parameter to `publish_ecl110_topics` / `pump_mode.write_mode` (`#4499`)**: breaks direct callers and tests (`tests/features_actuation.py:385`); `owner=hass` with entity/topic-scoped keys matches `log_latch.py:41` and `coordinator.py:6524` (`forget_held(self.hass)`).
- **Deleting `ecl110_*` keys from `extra_state_attributes` (`#4589`)**: violates `tests/entities.py:14435-14455` public-API pin and breaks user Jinja templates and `tests/golden/coord_*.json`. Returning `None` satisfies both.
- **Adding `DisinfectionSwitch` `observed = want` on `_write` (`#4412`)**: unnecessary for `release()` (which reads `_readings`) and risks masking an external flip before the next `observe()`. Wait for `observe()` to update `observed`.

## 4. Sibling enumeration and D12 matrix

Enumerators run at `origin/main` `89df4c1b29`:
- **`register_consumer` / `register_release`** (`git grep -n 'register_consumer\|register_release' origin/main -- 'custom_components/heatpump_optimizer/*.py'`): 7 consumers + 1 release.
  - `stale=True`: `circulation.SPACE` (94), `number_restore` frequency/valve (37), `pump_arbiter.SUPPLY` (2396).
  - `stale=False` by design: `circulation.DHW` (95, follows windows not plan), `pump_arbiter.CONSUMER` (2398, space setpoint follows mode/off).
  - Missing `stale=True`: `heat_curve.CONSUMER` (165) and `heat_curve.MQTT_CONSUMER` (192) — **closed by `#4399`**.
  - All 8 pass through `_land` (or `_write(release=True)` for `pump_arbiter.ROW`) — **closed by `#4400`**.
- **W3 latches** (`git grep -n 'until the target changes' origin/main -- 'custom_components/heatpump_optimizer/*.py'`): `heat_curve.py:22`, `:407`, `:582` — **all closed by `#4407`**.
- **Broad excepts on actuator writes** (`python3 tools/audit/enumerate.py d1-excepts` + `git grep -n 'services\.async_call' origin/main -- 'custom_components/heatpump_optimizer/*.py'`):
  - `heat_curve.py:267, 285` (`publish_ecl110_topics`), `pump_arbiter.py:1650` (`_write`), `:2018` (`switch_supply`), `disinfection.py:247` (`_write`), `coordinator.py:10606` (`_command_frequency`), `pump_mode.py:380` (`write_mode`) — **closed by `#4499`**.
  - `heat_curve.py:428` (`_send`), `off_restore.py:352` (`_land`), `:415` (`_restore_key`) — already use `log_held`.
  - `circulation.py:67` (`command`) — **out of scope; carried to `R12-SEAM-actuation-lifecycle`** (`dr-9`).
  - `coordinator.py:6878`, `assistant_flow.py:141` — non-actuator read/service calls; out of scope.
- **`log_held` tail trace**: `log_latch.log_held` uses `WeakKeyDictionary` keyed by `owner`; `forget_held(self.hass)` runs in `coordinator.async_shutdown` (`coordinator.py:6524`), so `hass`-owned latches (`publish_ecl110_topics`, `pump_mode.write_mode`) clear on reload. `DisinfectionSwitch` instances are replaced per entry reload.
- **`bugclasses.json`**: `N-unreleased-hold` (open, `rca: R11-N-unreleased-hold`, no `detector` yet) closes via `#3749`/`#4765`; `N12-unverified-write` (proposed, not yet in `bugclasses.json`) closes via `#4744`; `N-log-flood` (`status: barriered`, enforced by `tests/entities.py:48488-48507`) stays open pending `#4485`/`#4467`/`#4468` (`#4746`).
- **D12 matrix (`tools/audit/enumerate.py d12-cells` axes touched)**:

| Axis | Present / active | Absent / inactive (null control) |
|---|---|---|
| `CONF_HEAT_CURVE_DISPLACE_ENTITY` + kind (`offset`/`persistent`) | W3 6 h release + no-miss on raise (`#4407`); `stale=True` (`#4399`); send-failure retry (`#4406`); attrs published (`#4589`) | No arm -> `publish` returns `False`, `ecl110_*` attrs `None`, `ECL110DisplaceSensor` unavailable (`#4589`) |
| `ecl110_displace_set_topic` / `command_topic` / `state_topic` | Topic restorer `is_entity=False`, `stale=True`, `log_held` on error | State-topic-only: `ECL110DisplaceSensor` unavailable, `update_ecl110_displace_state` skipped, read-back sensor retained |
| Entity availability (`delivers_to`) | Available: lands on first restore/release (null) | Unavailable / missing state: stays armed, retries, warns once on `_land` (`#4400`, `#4499`; see `dr-6` for `ROW`/`_restore_key`) |
| Plan / cycle state | Read-failed + stale plan: hands back (`#4398`); step-tail raise / rate-limit: `step_pending=True` (`#4409`) | Fresh plan or `_entry_released`: zero writes (`#4398`); healthy step: `step_pending=False` (`#4409`) |
| `CONF_DHW_DISINFECTION_SWITCH_ENTITY` | Owned switch reads back off: 1 `turn_off`, dropped (`#4412`); stuck on: 1 `WARNING` (`#4499`) | Unowned switch: 0 writes (null) |
| `CONF_COMPRESSOR_FREQ_ENTITY` / `mixing_valve_write_entity` | Raise or 5-min limit sets `step_pending`, warns once | Outside rate limit / accepting service: 0 stale min, 0 warnings |

## 5. Evidence plan, by file

**`tests/features.py` is frozen at 106,226 lines** — add zero lines there (only `pw-4400`'s 3 in-place edits).

- **`tests/entities.py`** (authorized, shared across 9 R12 groups per `PLAN.md:844`):
  - **`#4499` `R10 N-log-flood barrier` update**: remove the 6 entries (8 unlatched `WARNING`/`ERROR` sites) routed through `log_held` from `_R10_LOG_ALLOWED_BY_REASON` (`tests/entities.py:48268,48301-48304`):
    - `("pump_mode.py", "write_mode"): 1` (`:48268`)
    - `("heat_curve.py", "publish_ecl110_topics"): 2` (`:48301`)
    - `("coordinator.py", "_command_frequency"): 1` (`:48302`)
    - `("disinfection.py", "_write"): 2` (`:48302`)
    - `("pump_arbiter.py", "_write"): 1` (`:48303`)
    - `("pump_arbiter.py", "switch_supply"): 1` (`:48304`)
  - Exact-equality check `_r10_log_verdict` (`tests/entities.py:48314-48317`) and `R10 N-log-flood barrier` (`tests/entities.py:48488-48507`, `bugclasses.json` `status: barriered`): total moves `80 -> 72`, remaining above the `>= 60` non-vacuity floor at `tests/entities.py:48495`. Keep `("circulation.py", "command"): 1` (`:48301`, carried to `R12-SEAM-actuation-lifecycle`, `dr-9`) and `("disinfection.py", "release"): 1` (`:48303`).
  - Existing compatibility preserved: `ECL110_TOPIC_SLOTS` kept for `:6920` and `ECL110EffectiveDisplaceSensor`; `_input_slots` narrowing passes `:14258-14259,14298,14315`; attribute-key sets preserved (`:14984-15012`).
- **`tests/features_actuation.py`** (3,424 lines): adopt `#4400` checks (unavailable restore/release, topic control, step-write control); add `#4412` (1 `turn_off` across cycle + tick + cycle; owned dropped; null unowned=0); add `#4499` (6 failing attempts on `switch_supply`, `_write`, `write_mode`, `DisinfectionSwitch._write` raise + read-back -> 1 loud record each, cleared on recovery and `self.lost` drop; null accepting=0).
- **`tests/features_plan.py`** (7,908 lines): adopt `#4406` boundary retry check (plus optionally add a `persistent` row); add `#4409` checks (`_command_frequency` raise + rate-limit re-solve sets `step_pending=True` and lands on next tick; `_command_valve_target` failure sets `step_pending=True`; null healthy step leaves `step_pending=False`); add `#4399` stale let-go check on `heat_curve` and `heat_curve_mqtt` (null fresh plan keeps displace); add `#4589` `heat_curve.publish` returning `False` with no arm and `climate.py`/`sensor.py` returning `None` / unavailable on state-topic-only (null configured arm returns value).
- **`tests/features_model.py`** (5,937 lines): adopt `#4407` 10-check W3 span (re-anchored past `origin/main`'s new lines 5290-5937).
- **`tests/features_cycle.py`** (104 lines): adopt `#4398` 4 checks (update-failure hold, price `UpdateFailed`, null fresh plan, null released entry).
- **Finder harnesses (`REVERIFY.tsv`, run at base and head, kept out of tree)**:
  - `#4398`: `dev/audit/rounds/round12/D16/c_values.py` and `k3/m5a/failed_cycle_no_handback.py`.
  - `#4399`: `b_stale_displace.py` and `k3/m6/restore_matrix.py --arm heatcurve_letgo`.
  - `#4400`: `k3/m6/restore_matrix.py --arm unavailable_letgo` and `--arm unavailable_unload`.
  - `#4406`: `dev/audit/rounds/round12pre/D16/k2/m3_retry.py`.
  - `#4407`: `k3/m5b/w3_latch.py`.
  - `#4409`: `k2/m3_retry.py` and `k2/m3_resolve.py`.
  - `#4412`: `k3/m6/restore_matrix.py --arm disinfection_off`.
  - `#4499`: `round12pre/D1/k3/ex3/actuator_write_log_flood.py` and `ex2/disinfection_warn_flood.py`.
  - `#4589`: `round12/D12/m2_setup.py --arm minimal|ref` and `k3_B_ecl_attrs.py`.
- **Golden fixtures**: `tests/golden/coord_*.json` stay byte-identical because `None` preserves `heat_pump_action.extra_state_attributes.ecl110_displace: null` and `coord_minimal.json` starts at `ecl110_effective_displace: 0.0` (see `dr-2` for `coordinator.py:7517` / `7936-7941`). If `env_drift.py --all` reports movement from guarding `coordinator.py:6742`, claim via `tests/golden/claimed_drift.txt` — never re-record.
- **Mutation proof targets (`mutant_run.py --probe`)**:
  - `off_restore.py`: `_land` `delivers_to` guard & entity-flag check (`#4400`).
  - `pump_arbiter.py`: `_write` `not delivers_to` + `return not release` (`#4400`), `_write`/`switch_supply` `log_held` (`#4499`).
  - `heat_curve.py`: `publish` `sent =`, `send_failed` clear, `not commanded(config)` return (`#4406`, `#4589`); `register_consumer` `stale=True` (`#4399`); `_decide` / `_write_persistent_target` `>= retry_s` / `< retry_s` / misses restore (`#4407`); `publish_ecl110_topics` `log_held` (`#4499`).
  - `coordinator.py`: `_async_update_data` `finally` guard (`#4398`), `_actuate_plan` `step_pending =`, `_async_step_tail` `or valve_pending`, `_command_frequency` `return True` on raise, `_command_valve_target` `return valve.problem is not None` (`#4409`), `update_ecl110_displace_state` guard (`#4589`).
  - `disinfection.py`: `_write` `_readings` update & `log_held` (`#4412`, `#4499`), `release` immediate `owned.remove` (`#4412`).
  - `climate.py`, `sensor.py`, `pump_mode.py`: `commanded` ternary gates (`#4589`), `write_mode` `log_held` (`#4499`).
  - **Existing `tests/mutation_ledger/killed_by/` pins to reconcile at PR head (`dr-1`)**: `off_restore.py` (`_land`: 3, `_restore_key`: 6), `pump_arbiter.py` (`_write`: 5, `switch_supply`: 2), `pump_mode.py` (`write_mode`: 3), `heat_curve.py` (`publish`: 4, `publish_ecl110_topics`: 3, `_decide`: 11, `_write_persistent_target`: 13), `coordinator.py` (`_async_update_data`: 11, `_command_frequency`: 4, `_command_valve_target`: 6, `_update_current_state`: 26), `disinfection.py` (`_write`: 5, `release`: 6), and `climate.py` (`extra_state_attributes`: 3).

## 6. Regression risks, edge cases, and carried fixer notes

1. **Permanent refusal retry (`#4409`)**: retrying a permanently-invalid valve/freq entity every 1-min tick is log-bounded by `log_held` (`valve_write`, frequency latch); `delivers_to` already gates unavailable entities so HA receives no calls while offline (note `dr-7`: turning unavailable for one tick clears `held.step_pending` until the next boundary).
2. **Removed entity stays armed (`#4400`)**: for `_land` consumers, an entity deleted while armed warns once via `log_held` until it returns or the consumer is unconfigured (documented behaviour change from silent disarm); for `ROW` (`_write(release=True)`) and `_restore_key` `done == False`, see `dr-6`.
3. **Partial displace send (`#4406` residue)**: if one arm takes Y and the other fails, then the plan returns to X (still in `_ecl110_last_payload`), `already_sent` (`heat_curve.py:233`) checks `float(displace_int) == reported == command.get("displace")`; because `coordinator.py:7517` already wrote Y to `reported`, returning to X skips the healthy arm only if an MQTT state echo resets `_ecl110_current_displace` back to X (`dr-3`). Out of scope here.
4. **Disinfection persistent dwell (`#4406` note)**: `heat_curve._record_write` runs before `_send`, so a failed persistent send still starts the dwell and consumes daily count (preserved from `prework/r12/4406`).
5. **Mid-`_overlay_boost` raise (`#4398`)**: setting `actuated = True` after `await self._actuate_plan()` (hardening `pw-4398`) ensures a raise inside `_overlay_boost` still hands back stale writes.
6. **`coord_all_features.json` / `entities.py` (`#4589`)**: keep `ECL110_TOPIC_SLOTS` intact for `tests/entities.py:6920`; check `tests/entities.py` availability sweep when `ECL110DisplaceSensor._input_slots` drops `CONF_ECL110_STATE_TOPIC`.
7. **Concurrent unload vs armed write**: belongs to `R12-SEAM-actuation-lifecycle` (`#4478`); do not mix here.

### Carried fixer notes (from Round 1 design verdict `74b8f7bf6256`)

- `Carry: R12-SEAM-actuation-release (item dr-1)` `tests/mutation_ledger/killed_by/`: reconcile stale pins at the PR head across `off_restore.py` (`_land`, `_restore_key`), `pump_arbiter.py` (`_write`, `switch_supply`), `pump_mode.py` (`write_mode`), `heat_curve.py` (`publish`, `publish_ecl110_topics`, `_decide`, `_write_persistent_target`), `coordinator.py` (`_async_update_data`, `_command_frequency`, `_command_valve_target`, `_update_current_state`), `disinfection.py` (`_write`, `release`), and `climate.py` (`extra_state_attributes`).
- `Carry: R12-SEAM-actuation-release (item dr-2)` `coordinator.py:7517` (`#4589`, `#4406`): `self._ecl110_current_displace = float(displace_int)` runs before `await heat_curve.publish(...)`, so it still mutates when `not commanded(config)`; `coordinator.py:7936-7941` (`_ecl110_view`) keeps `ecl110_displace` / `ecl110_effective_displace` in `coordinator.data` matching `tests/golden/coord_*.json` (`0.0`).
- `Carry: R12-SEAM-actuation-release (item dr-3)` `heat_curve.py:233` (`#4406` residue): `already_sent` requires `float(displace_int) == reported == command.get("displace")`; because `coordinator.py:7517` already wrote `Y` to `reported`, returning to `X` skips the healthy arm only if an MQTT state echo resets `_ecl110_current_displace` back to `X`.
- `Carry: R12-SEAM-actuation-release (item dr-4)` `pump_arbiter.py:2019` and `coordinator.py:10607` (`#4499`): both currently log at `ERROR`; `log_held` (`log_latch.py:62-65`) logs at `WARNING` unless `exc_info=err` is passed.
- `Carry: R12-SEAM-actuation-release (item dr-5)` `disinfection.py:214-215` (`#4499`): clear `log_held` when dropping an owned switch into `self.lost`, not only at `:205` and `:264`, so a returning switch warns again on a later failure.
- `Carry: R12-SEAM-actuation-release (item dr-6)` `pump_arbiter.py:1635` and `off_restore.py:414-420` (`#4400`): warning once via `log_held` on a deleted armed entity holds for `_land` consumers, while `ROW` (`_write(release=True)`) returns `False` without calling `log_held` (and `_restore_key` does not call `log_held` on `done == False`).
- `Carry: R12-SEAM-actuation-release (item dr-7)` `coordinator.py:7597,10582` (`#4409`): if a valve or frequency write fails and the entity subsequently turns unavailable for one tick, `!delivers_to` returns `False` and clears `held.step_pending` until the next boundary.
- `Carry: R12-SEAM-actuation-release (item dr-8)` `docs/heat-curve.md:212-214,227-228` (`#4399`): `:212-214` states "A stale plan is not a reason for silence" and `:227-228` states "The MQTT topics are not written on off" (contradicting `:220-222`); update alongside `#4407` or carry to `R12-TEXT-docs-mechanics`.
- `Carry: R12-SEAM-actuation-lifecycle (item dr-9)` `coordinator.py:4578,7558` and `tests/entities.py:48301`: when `circulation.command` gains its bool return (`#4409`) and `log_held` (`#4499`), `_async_drive_pumps` and `_async_step_tail` must propagate that bool into `step_pending`, and `("circulation.py", "command"): 1` must be removed from `_R10_LOG_ALLOWED_BY_REASON`.
- `Carry: R12-SEAM-actuation-release (item dr-10)` `climate.py:233` (`#4589`): `EntryConfig.from_mapping` is idempotent (`entry_config.py:411-412`), so `heat_curve.commanded(self.coordinator.effective_config)` avoids a redundant wrap.

## 7. Prework integration order, hot files, sibling overlap, carries, and `archscore`

### Prework integration order (drop all `PREWORK.md` commits — unclassified files force `FULL` in `tests/entities.py`)
1. **`origin/main` `89df4c1b29` + `prework/r12/4400` (`c729011b61`)**: resolves `off_restore.py` conflict (keep `origin/main`'s `unread_value` alongside `pw-4400`'s entity flag and updated `_land` signature). Re-verify `tests/features.py` stays at 106,226 lines.
2. **`+ prework/r12/4406` (`2862703aa8`)**: merges cleanly in `heat_curve.py` (`HeatCurveState`, `publish`, `_send`).
3. **`+ prework/r12/4407` (`d554c2fd68`)**: resolves tail-append conflict in `tests/features_model.py` (keep `origin/main`'s `:5290-5937`, append W3 span).
4. **`+ prework/r12/4398` (`eae38600a7`)**: merges cleanly in `coordinator.py`, `tests/features_cycle.py`, `tests/seam_map.json`; re-verify as unreviewed delta (no `STATUS` line).
5. **Remaining edits on top**: `#4399` (`heat_curve.py`), `#4409` (`coordinator.py`), `#4412` (`disinfection.py`), `#4499` (6 seams + `tests/entities.py` `_R10_LOG_ALLOWED_BY_REASON`), `#4589` (`heat_curve.py`, `climate.py`, `sensor.py`, `coordinator.py`). Re-take all `PROOF` lines and `## Figures` at the single PR head.

### Serial position, hot files, and carries
- **Serial position**: `after: []`. Unblocks `R12-SEAM-actuation-lifecycle`, `R12-SEAM-actuation-step`, `R12-TEXT-docs-mechanics`, and `R12-CLASS-CLOSE-PRODUCT`.
- **Hot files** (including orchestrator-authorized `sensor.py`, `pump_mode.py`, and `tests/entities.py`): `off_restore.py`, `heat_curve.py`, `pump_arbiter.py`, `coordinator.py`, `climate.py`, `disinfection.py`, `sensor.py`, `pump_mode.py`, `docs/heat-curve.md`, `tests/entities.py` (shared across 9 R12 groups per `PLAN.md:844`), `tests/features.py`, `tests/features_actuation.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/features_cycle.py`, `tests/seam_map.json`.
- **Open sibling `design/*` overlap check (at `origin/main` `89df4c1b29`)**:
  - `design/design-r12-seam-entity-metadata` (`cdc0068ede`, `after: []`): shares `sensor.py` (adjacent in `HeatPumpActionSensor`: class comment and `native_value` at `:937-949` vs `extra_state_attributes` `"ecl110_displace"` at `:962`), `coordinator.py` (disjoint: `device_info.name` at `:4305`), and `tests/entities.py` (disjoint: `:583`, `:15258`, `:30609-31068` vs `_R10_LOG_ALLOWED_BY_REASON` at `:48268,48301-48304`). No owning-seam conflict; rebase carefully around `HeatPumpActionSensor`.
  - `design/design-r12-seam-inputs-freshness` (`0930470b11`, `after: []`): shares `coordinator.py._update_current_state` (disjoint: `_input_health` / `_input_returns.arm` / `_update_external_heat_detection(reader)` at `:6703-6715` vs `update_ecl110_displace_state` guard at `:6742`). No owning-seam conflict.
  - `design/R12-NZONE-PHYSICS` (`bec77df6cb`): downstream `R12-NZONE-CYCLE-SURFACE` (sequenced `after` `R12-NZONE-SOLVER`, `R12-NZONE-LEARNER`, `R12-SEAM-solver-publish`, `R12-SEAM-inputs-freshness`, `R12-SEAM-cycle`, `R12-SEAM-entity-metadata`, `R12-SEAM-services-repairs`) shares `sensor.py`, `pump_arbiter.py`, `off_restore.py`, and `coordinator.py`. No owning-seam conflict with Stage 0.
  - Other open `design/*` refs checked: `design/r12-eval-regret-installs` (`5559d8414a`) shares `coordinator.py` (`ForecastArrays` / `_forecast_arrays` / `:6374`) and `tests/entities.py` (`:5228,30983-30989`), both disjoint; `design/r12-seam-test-gates` (`fc1903ca90`, `after: []`) touches `tests/entities.py`, `sensor.py`, `pump_arbiter.py`, and `coordinator.py` without touching `_R10_LOG_ALLOWED_BY_REASON` or actuation-release seams; `design/r12-seam-solver-objective` (`a89032dab0`) claims no actuation-release owning seam.
- **Carries owed**:
  - `R12-SEAM-actuation-lifecycle`: `circulation.py:67-68` (`command` returning `bool` on raise for `#4409` + routing warning through `log_held` for `#4499`), plus `dr-9` (`coordinator.py:4578,7558` propagating bool into `step_pending` and removing `("circulation.py", "command"): 1` from `tests/entities.py:48301`).
  - Roster sync: orchestrator ruling already authorized `sensor.py` (`#4589`), `pump_mode.py` (`#4499`), and `tests/entities.py` (`#4499`) in `R12-SEAM-actuation-release`.
  - Root-cause seat (`defect-root-cause.md`): `tests/hastub`'s `FakeServices.async_call` delivers to unavailable entities, masking `#4400`.
  - Doc follow-up (`dr-8`): `docs/heat-curve.md:212-214,227-228` updated alongside `#4407` or carried to `R12-TEXT-docs-mechanics`.

### `archscore` and `tests/structure_budgets.json` impact (zero budget raises)
Baseline at `origin/main` `89df4c1b29` (`recorded_at: 346ae68de9`): `module_excess_loc: 21584`, `class_excess_loc: 16437`, `max_class_loc: 7443`, `max_method_loc: 361`, `const_modules_over_50: 4`, `coordinator_attrs: 132`. Modules over `MODULE_LOC_LIMIT = 2000`: `coordinator.py` (11,118), `sensor.py` (3,093), `pump_arbiter.py` (2,414). All other edited modules sit well below 2,000 (`off_restore.py` 585, `heat_curve.py` 624, `climate.py` 349, `disinfection.py` 311, `pump_mode.py` 383).

- **Zero `*_budgets.json` raises requested.**
- **`pump_arbiter.py` (`#4400`, `#4499`)**: `pw-4400` already paid its `module_excess_loc` delta by compacting `_write`'s docstring; `#4499` adds clearing `log_held` lines in `_write` and `switch_supply` — pay inside `pump_arbiter.py` by tightening adjacent docstrings/comments (never by deleting working logic). `pw-4400` measured `coord_footprint 2518 -> 2520` (`dS -0.0011`, inadmissible): justified because non-delivery on release is a new outcome (`still owed`) that `_write` must branch on; folding it into the existing guard duplicates conditions (`prework/r12/4400`).
- **`coordinator.py` (`#4398`, `#4409`, `#4499`, `#4589`)**: `#4398` extracts the hand-back call into a module-level helper (neutral on `class_excess_loc` and `max_class_loc`; pay net module lines against the replaced inline block in `_apply_action`). `#4409` / `#4499` / `#4589` add ~5–8 lines inside `_actuate_plan`, `_async_step_tail`, `_command_frequency`, `_command_valve_target`, and `:6742` — pay `module_excess_loc`, `class_excess_loc`, and `max_class_loc` inside `coordinator.py` (never touch `tests/structure_budgets.json`; if a payment genuinely worsens `archscore`, stop and obtain owner approval before pushing per `CLAUDE.md` rule 2).
- **`sensor.py` (`#4589`)**: define the 3-slot tuple inline on `ECL110DisplaceSensor` or beside `ECL110_TOPIC_SLOTS` without increasing `sensor.py`'s line span past 3,093 (swap `:962` in place; compact the 3-line comment above `ECL110_TOPIC_SLOTS` if needed).
- **`const_modules_over_50: 4`**: neither `climate.py` nor `sensor.py` adds `.const` imports (`sensor.py` already imports all three `CONF_ECL110_*` names; `CONF_HEAT_CURVE_DISPLACE_ENTITY` is already in `ECL110_TOPIC_SLOTS`).
- **`heat_curve.py`, `off_restore.py`, `disinfection.py`, `climate.py`, `pump_mode.py`**: all under `MODULE_LOC_LIMIT`; `pw-4406` and `pw-4407` measured `dS +0.0000 NULL`.
