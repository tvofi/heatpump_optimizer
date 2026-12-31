# Re-verify lane c (tree HEAD 9fdad610; brief names 5f85c2f1; measured on 9fdad610; no fetch/checkout done)

| id | status | symbol | evidence | line |
|---|---|---|---|---|
| 4480 named seams (tile day keys, report lines) | REPAIRED | price_tiles.restore, ledger.billed_total/stored_reports | ran sweep.py | no missing-key/retype/NaN/inf mutant raised or installed non-finite/naive/wrong-type, all 25 stores |
| 4480 sweep, huge number | LIVE (low) | store_schema.DOMAINS real/count fields, store.py:97 ABSURD | ran live4480_huge.py | 1e12 admitted |
| 4497 | REPAIRED | drift.py stored_instant; pump_slots.observed | ran t4497.py | 0 raises |
| 4502 price rows | REPAIRED | price_model._keep_plausible_rows | ran t4502.py price | row dropped |
| 4502 fee/export entity | LIVE (sibling) | coordinator._grid_fee_entity_value, _pv_export_price | ran t4502.py fee/export | unbounded |
| 4501 | REPAIRED | inputs._value_in_model_units isfinite, _converted, state_power_kw | ran t4501.py | 2466 probes, 0 |
| 4503 | REPAIRED | wood_fuel._slot_liters_and_hours, simulate_wood_slots isfinite; schema _float_range | ran t4503.py | non-finite refused; finite 1e12 L still answered (shadow only) |
| 4498 | REPAIRED | assistant._validate_number/_parse_json_envelope, debugger._parsed | ran t4498.py | 0 raises |
| 4484 named (EntryConfig choices) | REPAIRED | entry_config._OneOf, stored_repairs | ran t4484.py, t4484_full.py | 12 choice fields clean |
| 4484 raw-read choices | LIVE (sibling) | presets.validate, wood_fuel._sane_fuel/build_wood_fuel_view | ran live4484.py | TypeError |
| 4461 | REPAIRED | blueprints/automation/notifications.yaml:165-172 | read (no jinja2 here) | None-age branch + default |
| 4466 | REPAIRED | debugger._finite/_dumps | ran t4466.py | peak_threshold_kw inf not in download; in-memory cycle_rows are not scrubbed, only injected values reach it |
| 4494 | REPAIRED | coordinator._update_current_state passes reader; inputs.record_secondary | ran census4494.py (PERTURB=1 shows 5 missing) | 45 slots read, all watched |
| 4671 | REPAIRED | thermal_model InstallCapability.metered_heat_basis / heat_loss_basis | ran t4671.py | estimate -> metered; meter -> measured_heat |
| 4703 | REPAIRED | manual_plan._parse_dt, wood_fuel._as_dt -> comparable_ts | ran t4703.py | aware refs agree for typed stamps; aware-to-naive still three local_fn rules, only with a naive reference (not produced in production) |
| 4712 | REPAIRED | coordinator._stored_isoformat, accuracy._stored_promise -> stored_instant | ran t4712.py | only disagreement: promise refuses naive/date-only, pinned in tests/guard_pins.py:9131; replay_doc._pv_time copy remains, agrees |

## LIVE

### 4480 huge value
Repro live4480_huge.py (null arg: clean). 1e12 reaches state.slab_temperature, buffer_tank_temperature, energy total_cost, receipt sek, accuracy actual_temp (temperature_bias/mae); sweep*.log lists all seams.
Path: corrupt or hand-edited .storage only; no writer found producing it (not exhaustively checked). User: wrong figures/temperatures on card, possibly wrong plan from slab/tank seed (plan effect not measured). Repair: per-field lo/hi in store_schema.DOMAINS (one module).

### 4502 sibling: live fee / export price entity
Repro `t4502.py fee 1e12` (exit 1; fee_null 0.3 exit 0), `export 1e12`. fee: 197 published cost/price fields >= 1e8 (current_price 1e12, baseline_cost 2.7e13), status optimal; export: pv.export_price 1e12. Same at 1e300.
Path: any set-up with grid_fee_mode=entity (or an export price entity with PV) whose sensor misreports. Counter-evidence: _audit_grid_fee raises a repair issue and deliberately does not suppress the value. Repair: apply price_model.price_bound in _grid_fee_entity_value and _pv_export_price (coordinator.py only).

### 4484 sibling: choice options read raw
Repro live4484.py (arg garbage: clean). building_era, building_foundation stored as a list raise in _update_current_state; wood_type, wood_packing raise in _build_data_dict; survives async_migrate_entry from v6. Setup fails on every start (read: first refresh runs these). Path: hand-edited/corrupt entry storage only. Repair: add the four keys to stored_repairs and guard non-str in the two readers (entry_config, presets, wood_fuel).

## Follow-up 1: realistic unit mistakes on rows 2/3 (realistic.py fee|export|price; ran)
Run: `python3 <dir>/realistic.py fee`. Space/DHW kWh and cost are against the same house fed the intended value. price_bound (1000 SEK) refuses only the 12000 cases.

| entity, publishes | used (SEK/kWh) | notice | plan vs intended |
|---|---|---|---|
| fee 45, no unit / "SEK/kWh" | 45 | grid_fee_magnitude | space 1.2 vs 14.1, DHW 3.7 vs 4.2; room min 18.5 vs 19.3; cost 226 vs 17 |
| fee 4.5, same | 4.5 | none (under fee_bound 10) | 8.9 kWh moved, total 5.5 vs 18.5; cost 30 vs 10 |
| fee öre/kWh | correct | none | unchanged |
| fee SEK/MWh, EUR/MWh | 10x low of the öre reading | none | 1.1-1.8 kWh moved |
| fee -0.45 (or -45 öre) | -0.45 | grid_fee_sign | total 25.6 vs 18.3 |
| fee 12000 W/kWh | 12000 | magnitude + price_unit_grid_fee | total 5.1 vs 18.3; cost 61476 |
| export 45 / 4.5 no unit | 45 / 4.5 | none | 2.5 / 5.4 kWh moved, total about equal, comfort equal; cost 44 vs 8.8, savings 119 vs 12 (45) |
| export -0.45 | -0.45 | none | 6.7 kWh moved |
| export 12000 | 12000 | price_unit_export | 2.6 kWh moved; cost 9290 |
| import (control) 45 / 4.5 no unit | 100x | none | 1.3 / 5.6 kWh moved; cost and savings 100x |
| import öre/kWh | correct | none | unchanged |
| import -0.45 x shape | negative | none | 11.4 kWh moved (negative import prices are legitimate) |
| import 12000 | refused | UpdateFailed "no today/tomorrow series" | no plan |
(DHW minimum temperature is not in the published horizon; not measured.)

_audit_grid_fee, coordinator.py: "The plan keeps running on exactly what was configured — mutating or suppressing the value here would make the planning prices silently diverge from what the user typed and from the settlement paths reading the same schedule — so the only output is a repair issue".

Verdicts. Row 2 fee: harms in practice (unit-less öre sensor: space heating nearly stops; silent below 10). Row 3 export: harms in practice, PV set-ups only, money figures and timing, not comfort, no notice. The import control has the same unit-less hole. Applying price_bound (my earlier repair) would NOT catch 45 or 4.5; it only catches absurd values.

## Follow-up 2: not-reached boundaries
Harness sim.py: 10 cycles x 30 min, hostile from cycle 4; healthy arms learn (cop_n 4 and 9). sim.log, drive2.py. All ran.

| id | status | symbol | one line |
|---|---|---|---|
| C1 thermal power | LIVE high | flow_meter.read_heat_output_kw -> thermal_learning slab/COP/capacity | no magnitude bound; "kW" on a watt figure or one 0xFFFFFFFF: slab est 411 / 279098 degC, planned 4.9 vs 56 kWh, COP 3000, capacity 5760 kW persisted; one 65535 W: COP 32.8, capacity 62.7 kW persisted, plan 48.6 |
| C2 flow meter | LIVE high | flow_meter.thermal_output_kw (flow unbounded) | one 65535 L/min: 22806 kW, slab 1503 degC, plan 5.6 vs 56.9 kWh |
| C3 room-source power | LIVE high | room_source._read_slot_b/_read_slot_a (read_power_kw), interval_kw | stuck 65535 W (98 kW release) or W labelled kW: plan 5.2 vs 60.6 kWh; one-cycle spike: no effect seen |
| C4 frequency number with max 65535 | UNCLEAR | freq_control.resolve_reading, FrequencyMap.recommend | range trusted: a 50 Hz reading gives a 3276.8 Hz recommendation; 6553.5 Hz learned. No integration declaring such a max established; command write not driven |
| heat counter / electric counter | guarded | heat_energy.CounterDelta, _close rollover, resolution_refusal | reset, backwards, 1e6 jump, u32, negative, nan, GJ: span refused. A jump inside the rollover bound (+6 kWh extra) doubles capacity envelope and mcop 6 (bounded, by design) |
| DHW draw on 1e6 kWh step | guarded | dhw_learning.UnflaggedCharge._share clamps to 1 | ran dhwjump.py |
| thermal nan/inf/neg/bool/unknown unit | guarded | InputReader.read_power_kw | |
| heat curve | guarded | heat_curve.offset_target range/band | |
| hybrid cost | guarded/low | hybrid_source.cost_per_kwh | nan/inf/neg refused; 65535 accepted (source unused) |
| room temps, room surface temps | guarded | read_room, SURFACE_RANGE_C | |
| boost args | guarded | services._boost_minutes (schema admits nan/inf) | |
| thermal params, schedule, what-if args | guarded | option ranges | |
| COP map text, fee rules text | guarded | cop_law._row_values, grid_fee._parse_rule | |
| away return_time, manual plan | guarded | stored_instant, build_override (t4497.py) | |

Reproducer: `python3 <dir>/live_measured_heat.py thermal|flow|room [control]` (exit 1 fault, 0 control; all six confirmed).
Repair (C1-C3): a nameplate-relative ceiling at read_heat_output_kw and at the room-source power read (flow_meter.py, room_source.py).
Set-ups: C1 thermal-power entity; C2 flow meter + both water probes; C3 room-source power slot. All: no measured slab sensor (tested without one).

## p1_nonfinite_input.py triage (66 flagged of 132)
Heuristic flags, triaged by reading unless "ran".
- Store loaders (bool-number/bool-int/dyn-timedelta/overflow-ts over stored values: comfort_learning, dhw_draws, tariff, boost restore, energy/ledger load, duty_switch, draw_range, fault_log, sysid probe clock, standby rate, emitter seed): guarded by the QuarantiningStore boundary (bools by flags_apart, instants/epochs bounded); 4480 sweep ran every store.
- Guarded at the site: _boost_minutes (ran), cop_law._row_values (ran), grid_fee rules (ran), price_model and replay_doc instants and manual-plan expires_at (ran), ecl110 state (caller catches, windowed), InputReader.read (isfinite).
- Internal values only (not a boundary): notifier, diagnostics, debugger, replay export, topology/sensor advisor, diagnosis, duty_legs, thermal_model, dhw_planner, scenario_offer/savings recorder timestamps, solar location (HA config), config-flow widen, grid_fee bound, services translations file, assistant widget spec, assistant_flow features.
- Reachable with a real input: inputs._own_range/number_reading/setpoint_* (entity min/max: heat curve guarded, set-point clamp is worker e's E7, frequency is C4); freq_control.resolve_reading (C4); InputReader.read magnitude (finite but unbounded: C1-C3 and e's E2/E3).

## Adversary pass on two patches (attack_A.py, attack_A_card.js, attack_B.py; ran)
A, 99dfd93331: HOLDS. 20000 random specs: never fewer hours, changes only with a dayless range ahead of the first selector, render round-trips. Card already reads such a range as daily; all six languages say a range without a selector applies every day; no shipped default or example has one ahead of a selector. Cost: a stored off row (accepted by main) now applies: pump off 4 h on Monday in the script, across a stored hot-water window; off wins; re-saving the rows is refused; an unrelated save is not; no notice at upgrade. Possible addition: a repair issue for stored off rows that now overlap (10-20 lines + strings), or a PR-body line.
B, config_flow suggestion: HOLDS. Tank sensor untouched: main stores False, patch True. No sensor, set-point only, cleared sensor, quick-setup no, untick + refused page, revisit: unchanged. Only worsening found: a sensor picked for display, submitted untouched, plans hot water (3.5 kWh, switch.turn_on) where main kept the switch off; the box is visibly ticked. The field text still says "Leave off unless the heat pump really heats a tank"; rewording is 1 line per strings file.
Note: an early version of attack_B imported tests/config_flow_steps.py, which ran that suite once on main and once on wt-b: 8 checks failed on each (1445 / 1451 checks); not investigated.
