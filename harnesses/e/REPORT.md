# P1 sweep, seat e. HEAD 9fdad610 (brief says 5f85c2f1; not reconciled)

Run all reproducers from the repo root with the brief's env. Exit 1 = fault, 0 = null control; all pairs confirmed.
Ranked by harm.

| id | status | file:line symbol | evidence | one line |
|---|---|---|---|---|
| E1 | LIVE | coordinator.py:~3320 async_set_target_temperature (climate.py:287) | ran (HA-core gate: read) | NaN target poisons comfort learner; failed solve; learned weight and old target lost |
| E2 | LIVE | coordinator.py:4299-4301 + tariff.py:251 PeakTracker.observe | ran | one 65535 W house-meter reading is the month's recorded peak |
| E3 | LIVE | coordinator.py:7275 _accumulate_energy (inputs.py read_power_kw) | ran | unbounded pump power booked into persisted lifetime kWh and cost |
| E4 | LIVE | const.py:2094 INPUT_PLAUSIBLE_RANGE_C (no solar slot), coordinator.py:4310 | ran | 65535 W/m2 or a lux sensor trips the open-window detector |
| E5 | LIVE | coordinator.py:6823 _pv_export_price (inputs.py reading_price) | ran | export-price entity bounded only by finiteness; 1e300 plans 0 kWh |
| E6 | UNCLEAR | coordinator.py:2044 _grid_fee_entity_value | ran | 1e300 fee planned; a comment at coordinator.py:~5083 says warn-only is deliberate |
| E7 | UNCLEAR | inputs.py _own_range / on_entity_grid | read | entity min/max attributes (e.g. min 6553.5) clamp a write up to them; no realistic source found |

## E1 target temperature NaN  (r_target.py nan | 21.5)
Numbers: live_target=nan, stored=nan, comfort evidence=nan, learned_weight=nan, solver comfort_weight=nan, next plan None.
Null 21.5: weight 5.0, plan optimal. Reload: ComfortLearner.from_dict after store._sanitize gives weight=configured, evidence 0,
overrides 0 (ran). Path: climate.set_temperature temperature "nan" (templated automation). Upstream: comfort_band.effective
reads nan as default, so no violation; record_override: nan != 0.0. HA core's min/max test passes NaN and refuses inf
(from knowledge of core, NOT run; hastub has no such gate). Set-ups: any; learner part needs comfort_learning_enabled.
Repair: refuse non-finite in async_set_target_temperature (ServiceValidationError). One module.

## E2 house peak  (r_peak.py [65535] | 4500)
peaks=[65.53], billed 65.53 kW, threshold 65.53, capacity cost 5243 at 80/kW; null 4.5/4.5/360. 0xFFFFFFFF W gives 4294967 kW.
Path: house_power_entity sensor glitch (register sentinel) or W declared as kW. No upstream bound (state_power_kw leaves it to caller;
no caller bounds). Set-ups: capacity tariff + house meter. Effect: planner treats everything below the threshold as free until
peaks_averaged days are recorded; the billed figure stays inflated all month, persisted. Frequency: per glitch.
Repair: a household power ceiling (fuse-based, or a fixed one) at the read of both power slots. Stays in inputs/coordinator.

## E3 lifetime totals  (r_power.py 65535 W | 2000 W)
65535 W: +32.77 kWh and cost in one interval (nameplate 5 kW); null 2000 W: +1.0 kWh. 4294967295 W: +2.147e6 kWh; 2000 kW
(W declared kW): +1000 kWh. Persisted, energy dashboard total_increasing: not undoable. Below store.ABSURD (1e15), so reload keeps it.
Path: heat_pump_power_entity. Set-ups: any with a pump meter. Repair: same ceiling as E2 (nameplate-relative).
Not tried: draw_range window and COP learner under this input.

## E4 solar sensor  (r_solar.py 65535 | 500 ; r_solar.py 50000 lx)
state.solar_radiation=65535, gain 321 kW; open-window detector trips after 4 half-hour samples; null 0 and 500: no trip.
Forecast irradiance is windowed (0..2000) and Open-Meteo too (1400); the entity is not, and no unit is checked, so lux passes.
Path: solar_radiation_entity is any sensor in the flow. Effect: "ventilation active"; comfort floor lowered 1 degC ONLY with
open_window_relax_enabled (default off); solar heat gain sensor shows hundreds of kW. Plan kWh unchanged in a single solve.
Frequency: continuous on a mis-picked lux sensor in daylight. Repair: add the slot to INPUT_PLAUSIBLE_RANGE_C and accept only
W/m2 (const + inputs).

## E5 export price entity  (r_fee.py pv_export_price_entity 1e300 | 0.3)
1e300: status optimal, heating 0.0 kWh over the horizon at -5 degC, baseline_cost 8.6e300; null: 16.39 kWh.
Sibling of #4502 (price rows got price_bound; this reader did not). Path: template/faulty sensor; low frequency.
Set-ups: PV enabled with export-price entity. Repair: apply price_model.price_bound in _pv_export_price (fall back to static).
Magnitudes between a real price and the bound (ore without unit) are not caught by that repair.

## Coverage
| boundary | covered how |
|---|---|
| InputReader temps, nan/inf, parse_bool, DHW hysteresis | read: windowed/guarded |
| pump_signals flags/mode/duty | read: guarded vocabulary |
| pump power, house power, solar, export price, grid fee | ran |
| weather forecast rows, Open-Meteo irradiance, price rows | read: windowed |
| PV forecast attributes | read: capped at pv_peak_kw when >0; peak 0 NOT driven |
| climate set_temperature (finite set) | ran |
| services: set_thermal_params ranges, boost length | read: guarded |
| finite_boundary.py | read header; run timed out at 120 s (not verified) |
| p1_nonfinite_input.py | ran: 66 of 132 seams flagged (heuristic, not triaged one by one) |
| NOT reached | thermal power / flow meter / energy and heat counters under absurd values; compressor freq; heat curve number; hybrid cost; valve target; room_source power/surface; wood_fuel config; manual_plan; whatif; away; assistant; config options; store restores (left to finite_boundary) |
| live set-point min/max attrs | read (E7) |
