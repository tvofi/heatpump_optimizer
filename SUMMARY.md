STATUS: FINAL

# R12 pre-intake, D8 slice 1 of 3 (seat D8-s1, steps M1+M2), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Slice: `scopes.json` D8 seats s1,s2,s3; slice 1 = index 0 = s1, cells `M1+M2` over sensor, binary_sensor, climate, switch, button, entity.py (`python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D8-s1`).

## Findings: 4 (findings.jsonl)
- D8-k1-1 low bug: RoomSeparabilitySensor raises ValueError (room_history._correlations on an empty ring) on the first full cycle of a fresh install with room thermometers.
- D8-k1-2 medium bug: sensor.schedule rows publish space-only `power`, missing the DHW share (0.0 kW with heat_pump_on on DHW-only steps).
- D8-k1-3 medium bug: a constant breeze >3.33 m/s under a flat forecast labels steps/slots/narrative `preheat_weather` ("before colder weather").
- D8-k1-4 low hygiene: ENUM sensors publish HA's reserved word `unknown` as an option (Heat Pump Action on every setup refresh).
DX0 items: 0.

## Harnesses (harness/, run from the baseline export root with PYTHONPATH=tests/hastub; place under dev/audit/rounds/round12pre/D8/)
- matrix.py: 25 cells (6 golden coordinator scenarios + 19 feature overlays incl. DHW, two-zone, valve storage, two-tank, coil, wood, ECL110, PV, capacity tariff, grid fee, Tuya DHW-only, away, min modulation, rooms, duty control/observe, hybrid, hybrid bare, everything), two real `_async_update_data` cycles (light setup refresh, then a full solve with changed sensors/prices/forecast), store disk reset per cell. `RESULT cells=25 entity_readings=2090`; stale_instance=0, stale_instance_attrs=0, entity_set_changes=0, measurement_non_numeric=2 (=D8-k1-1), timestamp_naive=0, enum_not_listed=0, unit_device_class=0, not_json=0, state_raises=2/attrs_raise=2 (=D8-k1-1), unknown_every_cell=10 (all triaged non-findings, below).
- opstate.py: operating-state oracle (current_action power + dhw_power, heat_pump_on), 5 cells, 480 plan steps walked. 
- reason_flat_weather.py, slot_avg_power.py: the two named step-2 checks.
- follow.py: source tracing / value-follows-payload / attributes / availability, 27 cells.
- coverage.py: joins the matrix dump to the d8-cells universe.

## Coverage
- Universe `python3 tools/audit/enumerate.py d8-cells`: universe=1110 examined=714 not_reached=396 (d8cells_coverage.txt lists every not-reached item with its reason, en lines): 276 state values never published in any cell/cycle (mostly plan_narrative/optimization_mode/duty_step/hybrid_source/learning_model_status states needing non-auto modes, closed duty rows, learned pump limits or specific plans), 114 attribute states likewise, 6 datetime.away_return (datetime.py is outside the seat's files).
- Entity x cell (follow.py): universe=2256 examined=2256.
- Operating-state entity classes (`opstate.py --enumerate`): universe=25 examined=25; fields universe=19 examined=19.
- Step-2 named checks: (a) 16/16 cells, (b) 36/36 cells.

## Non-findings (examined, held)
- No stale entity instance: an entity built after cycle 1 and read after cycle 2 equals a fresh one (0 over 25 cells).
- Types: MEASUREMENT numeric, TIMESTAMP tz-aware, ENUM in options, unit matches device_class, strict JSON/no numpy/no NaN: all 0. Every built entity has a translation key in strings.json and an icon or device class; no published enum state lacks a translation (0).
- Permanently unknown in every cell (10): contract_comparison, monthly_savings, dhw_heavy_day, prediction_accuracy, optimization_score (by design, waiting_for in attrs), observed_cop (heat_meter), frequency_advisor, floor_return_temp (no probe; publishes 27.5->29.0 when probed), wood_burn_advisor (wood_fuel.ready gate), duty_step (no closed row): each waits for history or is unconfigured; none where data exists (follow.py none_where_source=0).
- Commanded-power fields, climate hvac_action/heat_pump_on, plan active-now sensors, dhw heating active: 0 against the oracle, each shown sensitive by a perturbation (opstate.py).
- Learned heat-loss scale 1.3 under flat calm weather: no false weather reason (scale_flat_preheat=0; harness moves to 45 if the calm_loss fix is reverted).
- Merged slot avg power on on/off pump: avg = step mean, real draw within [p_min,p_max] (0 over 75 slots).
- Attributes: attr_numeric_string=0, attr_impossible=0, avail_false_data=0; attr_none_where_key=106 and avail_true_none=303 are all the pre-solve light refresh or by-design gates.

## Leads (not findings, no harness)
- FrequencyAdvisor recommended_hz from _commanded_power() not gated on heat_pump_on (coordinator.py:10611).
- pump_arbiter.step_duty applies modulation_floor per channel; both channels below floor with heat_pump_on True reads 'idle' (pump_arbiter.py:441), D16.
- classify_space_steps never reads outdoor temperature: an 8 K drop 12 h ahead under calm air earns no preheat_weather (optimizer.py:2526).
- schedule row on an off step carries an unrounded sub-0.1 kW trickle (0.012 kW) where commanded_power_kw gates to 0.
- plan_slots avg_power_kw below p_min on modulating pumps unlabelled (no reader).

## Gaps
- 396 d8-cells items not observed (above); the matrix does not drive non-auto modes, learned pump limits, closed duty rows or hybrid freeze states.
- feature toggles crossed one at a time plus one all-compatible cell, not pairwise.
- Real-HA behaviour cited from /opt/hpo/venv-ha (2026.12) source, not executed.
