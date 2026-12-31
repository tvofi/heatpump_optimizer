# D17-s3: services, entities and blueprints (round 13)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Scope: 18 services, 18 entities, 5 blueprints; steps D17.M1, M2, M3.

## Method

Each item's effect was taken from `strings.json`, `README.md` and `docs/` and written as a check. After the first runs, rig inputs were corrected, and a few checks were restated where a fuller reading of the documents qualified the promise. `rig.py` sets one entry up through the integration's own `async_setup_entry`, calls services through their schema and entities through their own methods, runs full cycles with a real solve, records pump writes, and restarts by building a new instance over the same store. `bp.py` renders the shipped blueprint YAML with Jinja2 against the running entry's sensors and events. Prices, forecast and the clock are the rig's.

424 checks ran; 3 fail, and those are findings 02, 05 and 06. Findings 01, 03, 04 and 07 are measured in `h_findings.py`.

## Findings

### D17-s3-01 (medium): Forcing space heating off is dropped whole when the house would cool later, so the pump runs at once

apply_manual_plan with space_slots [] plans a mean 8.26 kWh of space heat in the first 4 hours of a 21 °C house with a 19 °C floor, as much as the automatic plan, although 4 hours off leaves the room at 19.7 °C or warmer.

optimizer._safety_release_steps attributes a breach hours ahead to its forced-off step, and _expand_off_blocks releases the whole contiguous off block back to the current step instead of the run-up the breach needs. strings.json services.apply_manual_plan promises release when "the house drops below its comfort floor". The release is reported in manual_override; a short expires_at is the workaround.

- Measured: 8.264 kWh (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F1`), tolerance ±1.0.
- Perturbed: 0.417 (--perturb: _expand_off_blocks grows a breach back over the 12 steps before it only).
- Control: 0.0. Same houses forced off for 4 h only: 0 kWh in every cell, coldest room 19.72 °C, so the hours were feasible off.
- Symbol: `optimizer:HeatPumpOptimizer._expand_off_blocks`. Class guess: new.
- Fix scope: The release rule for both channels (space and hot water share _expand_off_blocks): release the run-up, re-solve, extend only if the breach stands.

### D17-s3-02 (medium): Block Space Heating lets the room fall to 15.25 °C, not to the documented economy floor

With Block Space Heating on, heat is let through only at 15.25 °C whatever the comfort floor, on average 2.25 K below the economy floor (comfort floor less 1.5 °C) at which README.md:714-715 says the block is held off.

boost._space_floor compares the room with the absolute 15 °C constant plus a margin; the economy floor the plan uses is the configured minimum less 1.5 °C, never below 15 °C.

- Measured: 2.25 K (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F2`), tolerance ±0.25.
- Perturbed: 0.3 (--perturb: boost.ECONOMY_ABSOLUTE_FLOOR 15 -> 17).
- Control: 15.25. The release temperature is the same at five comfort floors: it does not follow the setting.
- Symbol: `boost:_space_floor`. Class guess: P2.
- Fix scope: boost._space_floor reads the entry's economy floor, or the documents state 15 °C.

### D17-s3-03 (high): A boost pressed while the optimizer is off heats nothing but is shown running and booked as energy and cost

In Off, a two-hour space boost reads on, publishes 5.0 kW and action boost, and books 10.0 kWh and 10.0 SEK on an install without a power meter, while the pump receives no write.

boost.apply lays the overlay on the action in every mode, and _apply_action returns before any write in Off; the energy totals book the overlaid action. The hot-water boost does the same (8.0 kWh). set_boost does not refuse the call.

- Measured: 10.0 kWh (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F3`), tolerance ±0.5.
- Perturbed: 0.0 (--perturb: boost.overlay leaves the action alone while the mode is off).
- Control: 0.0. Off without a boost books 0 kWh; the same boost in Auto books 10 kWh with 5 pump writes.
- Symbol: `boost:apply`. Class guess: new.
- Fix scope: The overlay and its switches in Off: refuse the press, or show it inert; booking follows what is actuated.

### D17-s3-04 (medium): Away has no effect in Comfort or Boost mode, and nothing says so

In both Comfort and Boost mode the Away switch turns on and stays on, while the Away Mode sensor reads off and the set-point and power are unchanged (21.0 °C and 3.5 kW in Comfort).

coordinator._resolve_away runs only in the prepare step of a solve, and the fixed-mode action does not read the away state. set_away and the switch accept the call; no document limits Away to Auto and Economy.

- Measured: 2 count (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F4`), tolerance exact.
- Perturbed: 0 (--perturb: the same press in Auto mode, where the setback applies (set-point 16.0 °C, 0 kW)).
- Control: 0. Auto: Away Mode on, set-point 21.8 -> 16.0 °C, power 3.8 -> 0 kW.
- Symbol: `coordinator:HeatPumpOptimizerCoordinator.async_set_away`. Class guess: N-dead-input.
- Fix scope: The fixed-mode action reads the away state, or the switch and service say that the mode ignores it.

### D17-s3-05 (medium): With its defaults the notifications blueprint never delivers the monthly receipt

At three month ends out of three the receipt event fired between 00:07 and 00:15 and the blueprint, with every input at its default, sent no message.

The event fires at the first cycle after the month closes, always inside the default quiet hours 22:00-07:00, and the blueprint drops an event in quiet hours. notify_receipt defaults to true.

- Measured: 3 count (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F5`), tolerance exact.
- Perturbed: 0 (--perturb: quiet_start and quiet_end set equal, which turns quiet hours off).
- Control: 0. Quiet hours off: one message per month end.
- Symbol: `notifier:Notifier.handle`. Class guess: new.
- Fix scope: Hold the receipt until quiet hours end, or fire or send it in the morning.

### D17-s3-06 (low): The manual-plan blueprint notifies again for the same override after every reload

Three reloads of the entry under one unchanged override give three further notifications; the blueprint promises one per override.

The entity is unavailable during a reload and then carries no manual_override attribute, so the condition compares an absent expires_at with the same expiry and passes. The wood blueprint guards from_state against unavailable; this one does not.

- Measured: 3 count (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F6`), tolerance exact.
- Perturbed: 0 (--perturb: a condition that from_state is not unavailable or unknown).
- Control: 0. Two solves without a reload: no further notification.
- Symbol: `sensor:manual_override attribute of the space heating plan sensor, read by notify_on_manual_plan.yaml`. Class guess: new.
- Fix scope: One condition in the blueprint, as notify_wood_cheaper_window.yaml has.

### D17-s3-07 (medium): apply_schedule's comfort target does not change the temperature the plan holds

Raising target_temperature from 19.5 to 22.5 °C with apply_schedule moves the planned daytime room by 0.003 K; the field is described as "Indoor temperature the plan holds".

The plan aims at comfort_temp_day and comfort_temp_night. strings.json says so for the options field, while services.apply_schedule.fields.target_temperature, named Comfort target, promises the opposite. The thermostat entity sets the same value and has the same effect; it holds only in Comfort mode.

- Measured: 0.003 K (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F7`), tolerance ±0.05.
- Perturbed: 1.58 (--perturb: comfort_temp_day is sent with the target).
- Control: 1.58. Control: comfort_temp_day 19.5 -> 22.5 on the same house moves the planned room 1.58 K.
- Symbol: `services:handle_apply_schedule`. Class guess: N-dead-input.
- Fix scope: The field's text and name, or the service writing the day comfort with it; the thermostat follows the same decision.

## Coverage

| step | universe | examined | evidence |
|---|---|---|---|
| D17.M1 | 41 | 41 | All 41 lines (18 services, 18 entities, 5 blueprints) have a documented effect in strings.json, README.md or docs/; none is without one. |
| D17.M2 | 41 | 41 | The oracles are the check texts of h_services_a.py, h_services_b.py, h_entities.py and h_blueprints.py, written from the documents; after first runs, rig inputs were corrected and a few checks restated where a fuller reading of the documents qualified the promise. |
| D17.M3 | 41 | 41 | 424 checks over the four harnesses, 3 failing; the failing ones are findings 02, 05 and 06. C1 to C5 are option and config-field rows, in the cells of D17-s1 and D17-s2. |

Redispatched: C6, C7 and C8 examined. C1 to C5 not reached here: they are option and config-field rows, held by D17-s1 and D17-s2.

## Non-findings

- run_optimization, set_mode, set_away, set_boost, apply_manual_plan and clear_manual_plan keep their documented promises outside findings 01 to 04, restarts included: 114 of 115 checks pass (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_services_a.py`).
- set_thermal_parameters (31 fields), simulate_plan (19), apply_schedule (10), assign_entity (every slot), apply_topology, learner, debug and assistant services keep theirs, the administrator gate and refusals included: 204 of 204 checks pass (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_services_b.py`).
- climate, optimizer, hybrid, external-heat, experiment, comfort-weight and away entities keep theirs, restarts, weekend, holiday and presence included: 78 of 78 checks pass (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_entities.py`).
- the five blueprints do what they describe outside findings 05 and 06: 25 of 27 checks pass (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_blueprints.py`).
- A per-floor field on an entry whose two-zone switch is auto or unset is accepted and turns two zones on; the document refuses it only where the entry would still run one zone, so this holds: refused with two_zone_mode off, for both fields tried (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_services_b.py thermal_refuse`).
- A silent window caps the plan only where a switch can hold it, as documented: 3.5 kW at most inside the window at fraction 0.7 of 5 kW (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_services_b.py schedule`).

## Unfinished

- D17.M3: restore_learned_snapshot with source refit was driven only to its refusal; accepting a real refit needs the drift alarm raised and three settled days of evidence.
- D17.M3: suggest_settings through an AI Task entity was driven only to its refusal (no entity); the 60-second path with an answering entity was not run.
- D17.M3: A call without entry_id over two loaded entries (all entries acted on, or the whole call refused) was not run; one entry per instance was.

## Leads

- blueprints/automation/notifications.yaml `Monthly receipt message`: A month that cost more than the thermostat reads "-2 SEK (-169 %) less than a plain thermostat would have".
- custom_components/heatpump_optimizer/services.py `handle_simulate_plan`: Inside the rate limit a call with other fields gets the previous call's answer with nothing in the response saying so; documented, but a caller cannot tell.

## Harnesses

- `dev/audit/rounds/round13/D17/s3/h_findings.py`
- `dev/audit/rounds/round13/D17/s3/h_services_a.py`
- `dev/audit/rounds/round13/D17/s3/h_services_b.py`
- `dev/audit/rounds/round13/D17/s3/h_entities.py`
- `dev/audit/rounds/round13/D17/s3/h_blueprints.py`
- `dev/audit/rounds/round13/D17/s3/rig.py`
- `dev/audit/rounds/round13/D17/s3/bp.py`

The `.out` files beside them are the runs these counts come from. No number here is a timing.

## Exposure

README.md, docs/ and strings.json read as the oracle; code comments citing earlier ids seen in passing.
