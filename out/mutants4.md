# Mutants on d3371c25c8

Abbreviations: gp = guard_pins, dhw = features_dhw, act = features_actuation, boost = boost_duration, cfs = config_flow_steps.
Lines are in tests/.

| # | mutant | result | killing check (file:line) | tried |
|---|---|---|---|---|
| 1 | _effective drops read_lower_probe | killed (act) | combi tank with combi_read_lower_probe=False does not fall back to the lower probe in note_charge (features_actuation.py:8643) | gp*, dhw (survived), act |
| 2 | stand_in dhw branch drops read_lower_probe | killed (dhw) | R12 tank_in_tank never records or leaks the lower probe (features_dhw.py:1939) | dhw |
| 3 | stand_in buffer early return removed | killed (dhw) | same, features_dhw.py:1939 | dhw |
| 4 | async_fallback buf_id always set | killed (dhw) | same, features_dhw.py:1939 | dhw |
| 5 | _limit_cause max(caps) | killed (boost) | R3 F3 judge picks store_max or max_outlet by lower limit (boost_duration.py:566) | gp*, boost |
| 6 | _limit_cause <= | killed (boost) | same, boost_duration.py:566 | gp*, boost |
| 7 | _cycle_limits_c store max None | killed (boost) | R3 F3 _cycle_limits_c ignores outlet only when switch controls and is ON (boost_duration.py:557) | gp*, boost |
| 8 | drop memo is True | killed (boost) | same, boost_duration.py:557 | gp*, boost |
| 9 | mark_unreachable store_max_c=None | killed (dhw) | R3 F3 combi store max below disinfection temp raises store_max (features_dhw.py:3331) | gp*, boost (survived), dhw |
| 10 | _worst_substep_rate drops + own | survived what ran | none | gp; surface and model not run; features not tried |
| 11 | drops *rows from max | survived what ran | none | gp; surface and model not run; features not tried |
| 12 | _step_unvalved_1z body from 22fe976d3a (fits) | survived what ran | none | gp; surface and model not run; features not tried |
| 13 | REFERENCE_BASIS 6 | killed (gp) | R12-4952 ledger.REFERENCE_BASIS == 7 (guard_pins.py:12709) | gp |
| 14 | published target = dhw_setpoint | survived what ran | none | gp; entities cut at deadline; surface, model not run; features not tried |
| 15 | short[1] > 0 | killed (cfs) | an upgraded store too cool for the tap still saves the rest of the page (config_flow_steps.py:2582); also "after its building error the same flow finishes" | gp (survived), cfs |
| 16 | combi_needs_store never returned | killed (cfs) | a combi store that cannot work is refused, with the reason (config_flow_steps.py:2567) | gp (survived), cfs |
| 17 | volume = buffer_tank_volume | not decided | none so far | gp (survived); cfs cut at deadline; surface, model, plan_view, zone_rows, plant_cells, entities, features not run |

## Baselines (unmutated)

- dhw: green, 209. act: green, 738. boost: green.
- cfs: 2 FAIL ("no untouched page reloads"; "one changed value on one page reloads exactly that page").
- gp with guard_pins_step_over4.diff applied: exit 1, 1091 ok; no new failures counted against this. Used for mutants 10-17.
- gp* without the diff (mutants 1-9): aborts with IndexError after 976 ok, so later pins were not reached.
- features_surface: 1 FAIL ("without a valve one step serves any house, however stiff; behind one a light room's own circuit counts").
- features_model: 4 FAIL (census of enumerated readers; probe-following readers; active combi migrates to unasked; dhw_setpoint tap-number allowlist, comfort_band.py:163).
- features: aborts near features.py:65771, AttributeError in pump_arbiter._effective (SimpleNamespace has no one_store).
- The features_surface baseline FAIL covers the behaviour mutants 10 and 11 touch, so that check cannot kill them.
