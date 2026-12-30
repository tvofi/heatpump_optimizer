# Test checks: OLD 820242c65b vs NEW d3371c25c8

Line numbers are OLD -> NEW. Method: Python ast over `R.check`/`rec.check`/`results.check`/`check(...)` wrappers/`pin_result`, table helpers (`_br_table`, `_r12_table`, generality `arm`), and guard_pins dict keys; non-check code (tolerances, case lists, helpers) was read from the diff. No test was run.

## Commits (reason as stated; NONE where subject only and no adjacent comment)
- 560463ff4e features_model ("apply Opus judge-fm tests.diff")
- 6ac71a9cc6 features_dhw ("apply Opus judge-dhw tests.diff")
- 6dad5167cf setup_outcomes ("migrated combi configs")
- 3086278e98 features.py ("apply Opus judge-features tests.diff")
- 22d9d1c3a1 features_surface, optimality ("apply Opus judge-surf tests.diff")
- fd3847b083 ("apply Opus dead-tests patch ... + F3 pin")
- 27927f7558 config_flow_steps, doc_claims, generality ("settings-text patch")
- 6f853f4c5d ("tighten Finding 7 bounds with measured errors and update F5 combi vs separate check")
- baf3ef8733 ("settle R3 F5 rows with verified reasons"; body gives per-row reasons)
- d6f76350ab (REFERENCE_BASIS=7), 17b1e66cce (params over ten), 67594bfde1 (optimality bars), 42fc1106bf (lower-probe leak), 2e8f0a2cff / d49e6ad3a5 (R3 F3), e6a1902151, 2508095016 (restored check)

## GONE names with no successor (or only an opposite one)
| file:line OLD | name | nearest in NEW | commit | reason |
|---|---|---|---|---|
| config_flow_steps.py:2898 | an inactive combi store (dhw_enabled=False) is not refused when buffer max is below dhw_setpoint | opposite: `combi_store_rule` (NEW 2567) refuses "hot water off" with combi_needs_store | 27927f7558 | NONE for removal (nearby comment "Inactive combi config ... must NOT refuse" deleted) |
| features_plan.py:11055 | the flux exchange takes the round that misses least ... | none | fd3847b083 | comment: "the flux exchange and its check are gone with the one-node combi store" |
| features_plan.py:11150 | the combi shortfall recenter keeps stepping past two rounds ... | none | fd3847b083 | comment: "combi_shortfall_steps is gone with the price" |
| features_plan.py:11279 | a combi store's descent prices what its hot water misses ... | none | fd3847b083 | comment: "no descent prices a store's shortfall, so the price ladder, its null and the priced twin are gone" |
| features_plan.py:11288 | null: nothing prices a store's shortfall for a separate hot-water tank ... | none | fd3847b083 | same comment |
| features_plan.py:11306 | the store's shortfall is priced alike, scalar and batch ... | none | fd3847b083 | same comment |
| guard_pins.py:10138 (dead in OLD) | valve_store shared_heat routes excess_kw | loosely "valve_store unvalved flows refuse ..." (NEW 11069) | fd3847b083 | NONE |

Also removed cases (not whole checks): features_plan `_ap_cases["combi turned on"]` (OLD 6427), `_ap_opens["combi store"]` (6450), `_ap_par["combi"]` (6515); commit fd3847b083; comments "a combi store is two ordinary tanks, so it no longer voids an episode" / "no longer switches the approach off". Also `_cbs_exchange`, `_cbs_steps`, `at_exo`, `build` helpers removed; `_bp_solve(serve=)` removed.

## GONE names with a successor
- features.py 12592 -> 12592 combi setup edges (3086278e98; NONE). Expected edges changed (different in kind).
- features.py 30107 -> 30150 "#779 ... admits 1" -> "2" (3086278e98; comment "The explicit 15 min plant gave 1; at 60 s steps it gives these 2 as well").
- features.py 48224 -> 48278 month stamped 6 -> 7, plus new "stamped 6 states no saving" at 48273 (3086278e98; comment on explicit vs exact step).
- features.py 96562 -> 96665 valve target on combi (3086278e98; name: R12-OWNER-COMBI-LAYERED). Assertion reversed: DHW schedule was `!=`, now `==`, space schedule `!=`.
- features.py 97346 -> 97461 "at no higher cost" (3086278e98; see LOOSER).
- features_model.py 7658 -> 7665 ceiling limits `[1,1]` -> `[1,1,2,3]` (560463ff4e; comment).
- features_model.py 13195 -> 13224 120 random houses: name "to the bit" -> "within half a kelvin"; condition `not _fl_moved` and the 0.5 K tolerance in the loop are unchanged (560463ff4e; NONE).
- features_model.py 14637 -> 14744 #4929/#4930: reads floor_return_temperature instead of slab_temperature; `> floor + 10.0` -> `== 38.0` and `is None` (560463ff4e; NONE). Different in kind.
- features_model.py 15856 -> 15981 `_replay_step` -> `replay_step` (560463ff4e; NONE).
- features_plan.py 2832 -> 2832 days "2 and -1" -> "1 and -1" (baf3ef8733; "both commit calls have unpriced beating relaxed cleanly").
- features_plan.py 6429/6456/6525 -> 6425/6450/6519 combi case dropped (fd3847b083).
- features_plan.py 7202 -> 7194 `len(_bp_c1) >= 2` -> `== 1` (baf3ef8733; "solves in one _lowest_arm pass"). Different in kind.
- features_plan.py 7993 -> 7985 objective signature, argument `None` dropped (fd3847b083; NONE).
- features_plan.py 11049 -> 11031 `_store_short` priced 7.0*1.02 -> `owed_gaps` 1.02 (fd3847b083; NONE).
- features_plan.py 11105/11115/11135/11209/11282 -> 11084/11107/11127/11194/11253 (see LOOSER).
- features_dhw.py 676 -> 676 #4437: adds `_aw_leg < _aw_home_leg` (6ac71a9cc6; NONE). Tighter.
- features_dhw.py 3135 -> 3215 R12-SEAM credit 0 (6ac71a9cc6; comment on tap/gap). See LOOSER.
- features_surface.py 10305/10318 -> 10307/10321 exchanger answer on combi: accepted -> refused; `== "jacket"` -> `is None` (22d9d1c3a1; name: upper zone heated directly). Reversed.
- guard_pins.py 10524/10539/11202/11517/11781/16024 -> 11465/11487/12129/12449/12709/16952 (fd3847b083, REFERENCE_BASIS d6f76350ab; NONE).

## LOOSER (or weaker) checks
| file:line OLD -> NEW | OLD | NEW | commit | reason |
|---|---|---|---|---|
| features.py 19173 -> 19216 flat-fee null | `<= _day_none + 0.5` (one plan) | `<= _day_null + 0.5`, max over 5 price-perturbed plans (same for night) | 3086278e98 | comment: "many plans score alike ... held to those same-price plans" |
| features.py 83618 -> 83718 two-zone replay | lower floor `repr ==` | `0.0 < diff < 0.1 * upper diff` (now requires a difference) | 3086278e98 | comment: "exact step lets the two floors pass heat within the step" |
| features.py 48472 -> 48526 valve curve | exact dict equality | direct slab within 1e-9 (new values); carnot exact | 3086278e98 | comment: "eigenvalue solve, whose last bits follow the BLAS build" |
| features.py 97346 -> 97461 priced plan score | per install `new <= old + 1e-9` | `sum(new) <= sum(old)` over 2 installs x 3 weathers, no per-case bound | 3086278e98 | comment: "solve is a local search: at one weather either plan may come out ahead" |
| features_model.py 15228 -> 15335 census | `_oe_reached < 40` fails | `< 39` fails (extra `_oe_coil` condition added) | 560463ff4e | comment: coil effectiveness is "the 40th, looked at where it acts" |
| features_model.py 13542 -> 13648 slab-naming allowlist `_SH_NAMES_A_SLAB` | zone_physics: {house_tracks} | + _state_tuples, _step_unvalved_1z | 560463ff4e | NONE |
| features_plan.py 11105 -> 11084 combi cycle hold | `need[True][0] > 0` and equal to owed; separate 0 | both `(True, 0, 0)`: no hold | baf3ef8733 | comment: "store.limited is False ... hold_steps is 0" |
| features_plan.py 11115 -> 11107 hot water in every cell | `dhw_breach_cost == 0.0` all 8 | miss <= separate-tank miss / eff; tap >= dhw_min | 6f853f4c5d | comment "R12-F5: measured": combi miss 0.852 K vs 0.831 K |
| features_plan.py 11135 -> 11127 not heated on | `... and dhw_breach_cost == 0.0` | tap >= dhw_min | 6f853f4c5d | comment "(R12-F5)" |
| features_plan.py 11140 -> 11132 1000 L | `dhw_breach_cost == 0.0` | tap >= dhw_min | 6f853f4c5d | NONE adjacent to this row beyond R12-F5 |
| features_plan.py 11209 -> 11194 work bound | `6 < builds < 12`, `steps < 10_000` | `builds == 1`, `steps < 16_000` | baf3ef8733 | comment: "builds once; 14 104 steps vs 30 576" |
| features_plan.py 11215 -> 11200 reuse | `len(purchases) > 5` | `>= 1` (adds `steps <` null) | baf3ef8733 | commit body: "len(bought) >= 1" |
| features_plan.py 11282 -> 11253 zero/negative price | also max asked price == 1000*(1-min px), min asked 0 iff prices 0 | status optimal and breach 0 only | fd3847b083 | comment: no descent prices a shortfall |
| features_dhw.py 3135 -> 3215 | `dhw_breach_cost == 0.0 and kwh > 1.0` | tap >= 45 - 1e-6 and window gap <= one least run; breach and kWh not asserted (different in kind) | 6ac71a9cc6 | comment on tap and gap |
| config_flow_steps.py 10113 -> 10235 placeholders kept | `placeholders == want` | store_needed, store_max, combi_note ignored on hot_water | 27927f7558 | NONE |
| config_flow_steps.py 11902 -> 12025 | `got["hot_water"] == want` | same three keys ignored | 27927f7558 | NONE |
| generality_matrix.py 658 -> 684 (exemption added) | every row's refusals == expected | rows with `upgraded` expect none; separately a fresh choice must be refused | 27927f7558 | comment: "the rule refuses what a save makes worse" |
| guard_pins.py 11067 -> 11989 "valve_store Part A tighten" (aggregate; dead in OLD) | flow_ok: f_ds differs from held by >0.1, dir > floor max+5, val < dir, bent>25; svr_ok: single_valve_rates bounds | flow_ok: dir == radiator max, val == floor max, bent > gain > 25; svr_ok: delivery values within 1e-9 (mixed, different in kind; f_ds comparison dropped) | fd3847b083 | NONE |
| guard_pins.py 11665 -> 12592 "valve_store v6 tighten" (dead in OLD) | includes two-circuit h2_eq > 0, h2_sh == 0 and 1.00157 | single-circuit exact values; two-circuit cases dropped | fd3847b083 | NONE |

## Inputs or measurement changed, condition text same (different in kind)
- features.py 16628-16898 energy balances: start-of-step figure -> 3-point Gauss mean; `_w2t_cap_balance` n 24 dt 0.25 -> n 48 dt 0.125 (same 6 h). 3086278e98, comment.
- features.py 34037 drift: one 1 min step -> Richardson over 1/240, 1/480 h; bound 1e-6 same. 3086278e98, comment.
- features.py 72566 `_f23_step_matrix` patches `n_substeps` to 1. 3086278e98, comment.
- features.py 92286 `_ds_censor` hook writes dhw_tank_setpoint instead of dhw_everyday_max_c. 3086278e98, NONE.
- features_surface.py 14394 -> 14422 why_now start room 18.6 -> 18.5. baf3ef8733: "away from the 18.6/18.65 basin tip".
- features_surface.py two floors vs groups: `_nz_unit` parameters added so equality is one float. 22d9d1c3a1, comment.
- features_model.py `_ct_cop`/plants.py `_hp_sim_cops` spy `_batch_cop` -> `compute_cop`; flow = charging outlet of tank. 560463ff4e / fd3847b083.
- physics_metamorphic.py:185 residual: floored combi exo -> q_buf_exo as given. fd3847b083, NONE.
- setup_outcomes.py 2046/2092/2130: configs wrapped in `store_as_two_tanks` (the `if not p.one_store: continue` is pre-existing). 6dad5167cf.
- generality_matrix.py combi rows: buffer 500 -> 300 + dhw 200; combi_base drops tank_volume; same case count. fd3847b083 / 27927f7558.

## Tighter / re-recorded (for completeness)
- features_model fl bounds 0.05->1e-3, 0.01->2e-4, 0.01->2e-3, 0.01->5e-6, 1e-4->1e-5 (6f853f4c5d, comments "Measured worst").
- features.py digests and REFERENCE_BASIS 6->7 re-recorded (3086278e98; check name says a change re-records). _lg_combi_none adds one_store. `_dsp` objective signature.
- optimality: two `_CERT_CLAIMS` exemptions replaced by `_CERT_BARS` 0.011/0.026 (67594bfde1); `dhw|one|winter_narrow|shoulder` exemption removed (22d9d1c3a1).
- arch_score_head exemption row removed (17b1e66cce); harness_headers r10_combi_tank drops `thread_factor` exemption (fd3847b083).
- generality: check_combi_plan limit for non-limited stores without a due cycle: rating -> charge max; switches count 30 -> 29 (different value).
- doc_claims: `dhw_split` searched in README + all DOCS (27927f7558).
- guard_pins: f_r2_hi `>= 21` -> `== 21`, f_dir `>= 21` -> `> 21` (fd3847b083).

## Removed functions, skips, exemptions, try/except
- No test function removed except features_plan helpers `_cbs_exchange`, `_cbs_steps`, `at_exo`, `build`.
- Added: features.py `try/except ValueError` in the changed-params loop (the except sets unequal sentinels, so the check fails); guard_pins new pins catch AssertionError to assert it was raised (new block near 10344). No added skip or early return found by grep of added lines. Exemption-like additions: generality `upgraded` rows; config_flow ignored keys; `_SH_NAMES_A_SLAB`.

## guard_pins: whole-file notes
- In OLD, these pin functions were defined but never called, so their checks never ran: `_r12_batch_e_tighten_a/c/d_pins`, `_r12_batch_e_tail_pins`, `_r12_batch_e_valve_pins`, `_r12_batch_e_v5_part_a_pins`, `_r12_batch_e_v5_b_pins`, `_r12_batch_e_v6_pins`. NEW registers them in main() (NEW ~8975-9000; fd3847b083, "dead-tests patch").
- New functions: `_r12_batch_e_pins`, `_emitters_pins`, `_el_core_pins`, `_tighten_b_pins`, `_r12_batch_i2_r10_pins`, `_r12_i2_over_batche_pins`, `_r12_brc_engine_fix_pins` (17e973575b, a7e961f40a, 9e555824dc: "failing-before pins"), helpers `_engine_*`.
- Stand-ins/inputs: line 451 adds combi_heat_stop_c/one_store/combi_read_lower_probe (f24cf262ab/42fc1106bf); 10970 param adds topology_layout_override; v5_a c_cop hass -> weakref-able class; v5_b p_ck adds slab_fed_direct (fd3847b083, NONE).
- All key-level differences are in Appendix B.

## Table-helper and `arm` checks
- features_surface.py 1469 `_br_table` sixth-reference rows (6 False, 5 True, 7 True) -> (7 False, 6 True, 8 True); name unchanged (d6f76350ab).
- features_surface.py 1896 `_br_table` "a house's plant weighs its zones: its groups where stored..." -> "...its groups where it has several..."; third expected value `_br_slab.thermal_mass_kwh_per_k` -> 7.0 (22d9d1c3a1, NONE). Renamed successor, different value.
- generality_matrix.py 1445 -> 1480 `arm` switches 30 -> 29; 1489 -> 1524 `.get(CONF_DHW_COMBI_TANK_ENABLED) is True` -> `from_config(...).one_store` (fd3847b083).
- features_dhw.py new `_r12_table` at 1938 (42fc1106bf).


## Appendix A: per-file mechanical listing (ast)

`Indirect` = condition text unchanged but an assignment it reads changed.


### tests/arch_score_head.py
checks OLD 17 / NEW 17; names gone 0, new 0, changed 0, indirect 2; functions removed: none
- Indirect 200 -> 197 `every function over ten parameters is a dispositioned row (#1776)` (changed: PARAMS_OVER_10_LEFT)
- Indirect 205 -> 202 `every dispositioned row is still over the line, so the table holds no stale row` (changed: PARAMS_OVER_10_LEFT)

### tests/block_duty.py
checks OLD 280 / NEW 280; names gone 0, new 0, changed 0, indirect 3; functions removed: none
- Indirect 1835 -> 1835 `precondition: the floor write is the return plus the configured lift` (changed: floor_write)
- Indirect 1837 -> 1837 `a heating hysteresis above the lift moves the floor write to return + hysteresis` (changed: floor_write)
- Indirect 1840 -> 1840 `null control: a hysteresis below the lift, or none, writes what a state without the attribute writes` (changed: floor_write)

### tests/boost_duration.py
checks OLD 72 / NEW 75; names gone 0, new 3, changed 1, indirect 0; functions removed: none
- NEW 557 `R3 F3: _cycle_limits_c ignores outlet only when switch controls and is ON`
  - cond: `lambda: leg_mod._cycle_limits_c(p55, sw_on) == (None, 55.0) and leg_mod._cycle_limits_c(p55, sw_off) == (52.0, 55.0) and (leg_mod._cycle_limits_c(p55, sw_obs) == (52.0, 55.0))`
- NEW 566 `R3 F3: judge picks store_max or max_outlet by lower limit, respects strict threshold and programme_off`
  - cond: `lambda: j(None, 55.0).notice == 'store_max' and j(50.0, 55.0).notice == 'max_outlet' and (j(55.0, 50.0).notice == 'store_max') and (j(None, 58.0).notice == 'unshown') and (j(58.0, None).notice == 'unshown') and (j(None, 55.0, 'programme_off').notice == 'programme_off')`
- NEW 576 `R3 F3: mark_unreachable sets store_max placeholder only when cause is store_max and value is present`
  - cond: `lambda: i1['translation_key'] == 'dhw_legionella_unreachable_store_max' and i1['translation_placeholders'].get('store_max') == '55' and ('store_max' not in i2['translation_placeholders'])`
- CHANGED 552 -> 589 `f'{section.__name__} runs'`
  - OLD: `False`
  - NEW: `False`
  - OLD context: `['try', 'for section in (_length_and_extension, _clock_step, _interval_boosted, _persistence, _attributes, _set_boost_service, _one_helper, _tail, _block_panel_service, _block_persistence)']`
  - NEW context: `['try', 'for section in (_length_and_extension, _clock_step, _interval_boosted, _persistence, _attributes, _set_boost_service, _one_helper, _tail, _block_panel_service, _block_persistence, _disinfection_store_max)']`

### tests/config_flow_steps.py
checks OLD 610 / NEW 623; names gone 1, new 14, changed 3, indirect 0; functions removed: none
- GONE 2898 `an inactive combi store (dhw_enabled=False) is not refused when buffer max is below dhw_setpoint`
  - cond: `not shows(_inact_res, 'building') and (not _inact_res.get('errors'))`
- NEW 2567 `f'a combi store that cannot work is refused, with the reason: {name}'`
  - cond: `errors.get(const.CONF_COMBI_STORE) == 'combi_needs_store'`
- NEW 2571 `the valve can go when the store is made two separate tanks in the same save`
  - cond: `not errors and const.CONF_COMBI_STORE not in options`
- NEW 2575 `a store that already stands so does not lock the page`
  - cond: `not errors and options.get(const.CONF_TANK_ROOM_TEMP) == 19.0`
- NEW 2582 `an upgraded store too cool for the tap still saves the rest of the page`
  - cond: `not errors and options.get(const.CONF_TANK_ROOM_TEMP) == 19.0`
- NEW 2585 `raising its maximum part of the way is saved`
  - cond: `not errors`
- NEW 2595 `f'a store maximum is refused and the needed temperature named: {name}'`
  - cond: `errors.get(const.CONF_BUFFER_MAX_TEMP) == 'combi_store_max_below_dhw' and (said.get('store_needed'), said.get('store_max')) == (needed, top)`
- NEW 2611 `f'the combi store rule holds on this page too: {name}'`
  - cond: `errors.get(key) == code and 'store_needed' in (res.get('description_placeholders') or {})`
- NEW 2614 `f'and asks nothing of two separate tanks: {name}'`
  - cond: `not errors`
- NEW 2616 `f'nor of an upgraded house saving the page unchanged: {name}'`
  - cond: `not errors`
- NEW 2627 `a pre-filled limit above the combi store's maximum is refused, and the needed temperature named`
  - cond: `(pre.get('errors') or {}).get('base') == 'combi_store_max_below_dhw' and (pre.get('description_placeholders') or {}).get('store_needed') == '65' and (not null.get('errors'))`
- NEW 2640 `a store the outlet limit holds too cool for the tap is noted, others are not`
  - cond: `all((n in notes[0] for n in ('55 °C', '37 °C', '69 °C'))) and notes[1:] == ['', '']`
- NEW 2643 `a true outlet limit is saved`
  - cond: `not errors`
- NEW 2648 `the assistant's review carries the figures of a refusal it repeats`
  - cond: `(said.get('store_needed'), said.get('store_max')) == ('69', '50')`
- NEW 2655 `f'{path.name}: the reasons are there, name the needed temperature, and leak no share'`
  - cond: `options['error'].get('combi_needs_store') and '69' in words.format(store_needed='69', store_max='55') and (len(noted) == len(config_flow.comfort_band.COMBI_STORE_PAGES)) and (path.stem == 'strings' or path.stem in config_flow.comfort_band.COMBI_STORE_NOTE) and (not re.search('\\(\\w+ 0([.,]7)?\\)', path.read_text(encoding='utf-8')))`
- CHANGED 10113 -> 10235 `f'a rejected {step} form keeps its description placeholders'`
  - OLD: `shows(result, step) and bool(result.get('errors')) and (dict(result.get('description_placeholders') or {}) == dict(want))`
  - NEW: `shows(result, step) and bool(result.get('errors')) and ({k: v for k, v in (result.get('description_placeholders') or {}).items() if k not in combi} == dict(want))`
- CHANGED 11902 -> 12025 `the hot water page's text gets the shortest window from the function the page registers`
  - OLD: `got['hot_water'] == dict(config_flow._WINDOW_PLACEHOLDERS)`
  - NEW: `{k: v for k, v in got['hot_water'].items() if k not in combi} == dict(config_flow._WINDOW_PLACEHOLDERS)`
- CHANGED 11904 -> 12027 `null control: a page registered without values opens, and its text gets none`
  - OLD: `not got['building']`
  - NEW: `not got['comfort']`

### tests/doc_claims.py
checks OLD 307 / NEW 309; names gone 0, new 2, changed 1, indirect 5; functions removed: none
- NEW 5469 `the docs' combi store figures are the model's (45 °C at the tap, and the heating part's own limit)`
  - cond: `params.one_store and params.buffer_charge_max_c == params.buffer_max_temp > params.dhw_setpoint and (f'about {takes:.0f} °C in the tank' in limits['Highest tank temperature to charge to']) and (f'up to {holds:.0f} °C' in limits['Highest tank temperature to charge to']) and ('The heating part may be charged to those two' in limits['Highest tank temperature to charge to']) and ('holds for both parts' in limits['Maximum buffer tank temperature']) and (f'{const.COMBI_CHARGE_BELOW_UNIFORM:.0%} of a hot-water charge'.replace('%', ' %') in combi)`
- NEW 5480 `null control: two separate tanks hold the set-point itself`
  - cond: `null.dhw_tank_setpoint == 50.0 and (not null.one_store)`
- CHANGED 5450 -> 5450 `entity and docs no longer expose the deleted one-node dhw_split attribute`
  - OLD: `not hasattr(entity, 'COMBI_DHW_SPLIT') and '`dhw_split`' not in README and ('layered' in combi) and ('unasked' in combi)`
  - NEW: `not hasattr(entity, 'COMBI_DHW_SPLIT') and '`dhw_split`' not in README + ''.join(DOCS.values()) and ('layered' in combi) and ('unasked' in combi)`
- Indirect 4983 -> 4983 `every surface has its home, or a reasoned exemption that still names one` (changed: SURFACE_EXEMPT)
- Indirect 4992 -> 4992 `red fixture: a service planted in services.yaml with no home is the one finding` (changed: SURFACE_EXEMPT)
- Indirect 5006 -> 5006 `f"red fixture: a Default cell that disagrees with the shipped default ({opt['id']}) is a finding"` (changed: SURFACE_EXEMPT)
- Indirect 5009 -> 5009 `red fixture: an exemption naming a surface no longer enumerated is a finding` (changed: SURFACE_EXEMPT)
- Indirect 5011 -> 5011 `red fixture: a one-word exemption reason is a finding` (changed: SURFACE_EXEMPT)

### tests/features.py
checks OLD 5854 / NEW 5857; names gone 5, new 8, changed 9, indirect 46; functions removed: none
- GONE 12592 `combi setup: dhw_source is combi while both tanks keep the standard pump edges`
  - cond: `_cb_setup['dhw_source'] == 'combi' and ['heat_pump', 'dhw_tank'] in [list(e) for e in _cb_setup['edges']] and (_cb_setup_off['dhw_source'] == 'tank') and (['heat_pump', 'dhw_tank'] in [list(e) for e in _cb_setup_off['edges']])`
- GONE 30107 `#779: first-order identify still admits 1 of the 64 two-state cells`
  - cond: `_g5_done == 1`
- GONE 48224 `a month stamped 6, the reference in force, keeps stating its saving as it books on`
  - cond: `_sb_v6_row['old_basis'] is False and _sb_v6_row['savings_sek'] is not None and (_sb_v6_row['savings_pct'] is not None) and (_sb_v6_meta == {'sum': 6.0, 'count': 1})`
- GONE 96562 `valve target: on a combi entry a flow temperature typed as the target (30) moves the planned hot-water energy against 0, the trap the notice names; null control: the same target replans identically (the notice reads the plan, never changes it)`
  - cond: `_vt_30_sched != _vt_0_sched and _vt_30_sched == _vt_dhw_kwh(30.0)[1]`
- GONE 97346 `at no higher cost under the plan's own objective: the new plan scores no higher than the old plan does under the priced objective`
  - cond: `all((new_s <= old_s + 1e-09 for _, _, old_s, new_s in _dsp_accept.values()))`
- NEW 12592 `combi setup: dhw_source is combi and the hot water leaves the store; off, the pump feeds a tank of its own`
  - cond: `_cb_setup['dhw_source'] == 'combi' and ['buffer_tank', 'dhw_tank'] in [list(e) for e in _cb_setup['edges']] and (['heat_pump', 'dhw_tank'] not in [list(e) for e in _cb_setup['edges']]) and (_cb_setup_off['dhw_source'] == 'tank') and (['heat_pump', 'dhw_tank'] in [list(e) for e in _cb_setup_off['edges']])`
- NEW 30150 `#779: first-order identify still admits 2 of the 64 two-state cells`
  - cond: `_g5_done == 2`
- NEW 48273 `a month stamped 6, booked before the reference's step was exact, states no saving after the change`
  - cond: `_sb_by_stamp[6.0][0]['old_basis'] is True and _sb_by_stamp[6.0][0]['savings_sek'] is None is _sb_by_stamp[6.0][0]['savings_pct'] and (_sb_by_stamp[6.0][1] == {'sum': 6.0, 'count': 1})`
- NEW 48278 `a month stamped 7, the reference in force, keeps stating its saving as it books on`
  - cond: `_sb_v7_row['old_basis'] is False and _sb_v7_row['savings_sek'] is not None and (_sb_v7_row['savings_pct'] is not None) and (_sb_v7_meta == {'sum': 7.0, 'count': 1})`
- NEW 72689 `R12-ONE-ENGINE: an idle buffer tank beside an unvalved house of one zone or two cools by its own standing loss, the step and the trajectory alike`
  - cond: `all((_step == _walk and abs(_step - _law) < 1e-09 and (_step < 39.0) for _step, _walk, _law in _f23_idle.values()))`
- NEW 72711 `f'R12-ONE-ENGINE: a model whose params changed in place walks the changed house ({_f23_label})'`
  - cond: `_f23_got == _f23_want and (_f23_got[0].room_temperature != _f23_before) == ('null' not in _f23_label)`
- NEW 96665 `valve target: on a layered combi entry a flow temperature typed as the target (30) moves the heating plan and leaves the hot water's alone: the valve draws from the zone below (R12-OWNER-COMBI-LAYERED); null control: the same target replans identically`
  - cond: `_ct_params(mixing_valve_target=30.0).one_store and _vt_30_sched == _vt_0_sched and (_vt_30_space != _vt_0_space) and ((_vt_30, _vt_30_sched, _vt_30_space) == _vt_dhw_kwh(30.0))`
- NEW 97461 `at no higher cost under the plan's own objective: over both installs and three weathers the new plans score no higher than the old plans do under the priced objective`
  - cond: `sum((new_s for _, new_s in _dsp_scored.values())) <= sum((old_s for old_s, _ in _dsp_scored.values()))`
- CHANGED 19173 -> 19216 `a flat fee moves no energy INTO either half of the day — the null control`
  - OLD: `_day_flat <= _day_none + 0.5 and _night_flat <= _night_none + 0.5`
  - NEW: `_day_flat <= _day_null + 0.5 and _night_flat <= _night_null + 0.5`
- CHANGED 41976 -> 42026 `…but a combi store with no potable water runs no cycle and gets no card`
  - OLD: `_lg_combi_none._thermal_params.dhw_legionella_enabled and _lg_combi_none._thermal_params.dhw_enabled and (not _lg_combi_none._thermal_params.legionella_cycle_active) and (not any((i[1] == 'dhw_legionella_above_setpoint' for i in getattr(_lg_combi_none.hass, 'issues', []))))`
  - NEW: `_lg_combi_none._thermal_params.one_store and _lg_combi_none._thermal_params.dhw_legionella_enabled and _lg_combi_none._thermal_params.dhw_enabled and (not _lg_combi_none._thermal_params.legionella_cycle_active) and (not any((i[1] == 'dhw_legionella_above_setpoint' for i in getattr(_lg_combi_none.hass, 'issues', []))))`
- CHANGED 48160 -> 48209 `a month's first savings booking stamps the reference in force, once`
  - OLD: `_sb_meta == {'sum': 6.0, 'count': 1} and _SB_NOW == 6 and (_sb_row['old_basis'] is False) and (_sb_row['savings_sek'] is not None) and (_sb_row['savings_pct'] is not None)`
  - NEW: `_sb_meta == {'sum': 7.0, 'count': 1} and _SB_NOW == 7 and (_sb_row['old_basis'] is False) and (_sb_row['savings_sek'] is not None) and (_sb_row['savings_pct'] is not None)`
- CHANGED 48348 -> 48402 `the booked reference reproduces its recorded digest on every pinned install (a change re-records it and bumps REFERENCE_BASIS)`
  - OLD: `_vr_digests == {'install +5': 'b7300f2dfadef8eb', 'install -15': 'c94024cf8a5fa259', 'one-tank +5': 'ba516c4bb8328b78', 'one-tank -15': 'cb3e0ea30949c952', 'no valve +5': '514d1532f1b30760', 'no valve -15': '0e396b7d1cc59e1a'}`
  - NEW: `_vr_digests == {'install +5': '0b3c7e4d34af5355', 'install -15': 'ae2508bff5f73496', 'one-tank +5': 'b73ee8c5a75aa3db', 'one-tank -15': '4e22a52922810c95', 'no valve +5': 'f061a25e40006c95', 'no valve -15': 'a90b8a79d9e22118'}`
- CHANGED 48472 -> 48526 `two-zone valve curve: unvalved keeps its bits; direct slab uses the zone curve`
  - OLD: `_tz_same == {'direct_flow_carnot': (30.142857142857146, 35.85714285714286, 41.57142857142857), 'install direct slab': (23.394311333018198, 25.119494504845193, 26.844677676672184, 25.401626889141312, 30.39508774300592, 35.3909176024767, 44.044291216184156, 56.0)}`
  - NEW: `_tz_same['direct_flow_carnot'] == (30.142857142857146, 35.85714285714286, 41.57142857142857) and max((abs(_a - _b) for _a, _b in zip(_tz_same['install direct slab'], (23.394311333018198, 25.119494504845193, 26.844677676672184, 25.401626889141312, 30.365263424771122, 35.368985167347304, 44.03564168352706, 56.0), strict=True))) < 1e-09`
- CHANGED 83618 -> 83718 `the two-zone house replay predicts a different upper floor on the measurement than on the commanded draw it replaces`
  - OLD: `_fm_2z._t2_escaped is None and _fm_2z_seen['state'] is not None and (_fm_2z_unset_seen['state'] is not None) and (repr(_fm_2z_seen['state'].upper_floor_temperature) != repr(_fm_2z_unset_seen['state'].upper_floor_temperature)) and (repr(_fm_2z_seen['state'].lower_floor_temperature) == repr(_fm_2z_unset_seen['state'].lower_floor_temperature))`
  - NEW: `_fm_2z._t2_escaped is None and _fm_2z_seen['state'] is not None and (_fm_2z_unset_seen['state'] is not None) and (repr(_fm_2z_seen['state'].upper_floor_temperature) != repr(_fm_2z_unset_seen['state'].upper_floor_temperature)) and (0.0 < _fm_2z_seen['state'].lower_floor_temperature - _fm_2z_unset_seen['state'].lower_floor_temperature < 0.1 * (_fm_2z_seen['state'].upper_floor_temperature - _fm_2z_unset_seen['state'].upper_floor_temperature))`
- CHANGED 97352 -> 97467 `the published objective of a priced plan is its closure's value on the arrays that ship, with the vector the solve scored with`
  - OLD: `all((float(s.objectives[-1][1](s.space, s.dhw, None, s.opt._space_avail)) == float(s.result.objective_value) for s in _dsp_priced.values()))`
  - NEW: `all((float(s.objectives[-1][1](s.space, s.dhw, s.opt._space_avail)) == float(s.result.objective_value) for s in _dsp_priced.values()))`
- CHANGED 97885 -> 98000 `modulating clamped (item r15): the achieved objective is the closure on the shipped arrays with that vector, not on the delivered draw, which would charge the lost time twice`
  - OLD: `bool(_dsp_mc_live) and float(_dsp_mc_obj(_dsp_mc.space, _dsp_mc.dhw, None, _dsp_mc_avail)) == float(_dsp_mc.result.objective_value) != float(_dsp_mc_obj(_dsp_mc_fed, _dsp_mc.dhw, None, _dsp_mc_avail)) and (float(_dsp_mc_obj(_dsp_mc.space, _dsp_mc.dhw)) != float(_dsp_mc.result.objective_value))`
  - NEW: `bool(_dsp_mc_live) and float(_dsp_mc_obj(_dsp_mc.space, _dsp_mc.dhw, _dsp_mc_avail)) == float(_dsp_mc.result.objective_value) != float(_dsp_mc_obj(_dsp_mc_fed, _dsp_mc.dhw, _dsp_mc_avail)) and (float(_dsp_mc_obj(_dsp_mc.space, _dsp_mc.dhw)) != float(_dsp_mc.result.objective_value))`
- CHANGED 97941 -> 98056 `fixed-speed: the batch objective is the scalar one bit for bit with a priced pair and a vector`
  - OLD: `float(_dsp_fx_batch(np.stack([_dsp_fx.space, _dsp_fx.space]), _dsp_fx.dhw, None, _dsp_fx_avail)[1]) == _dsp_fx_score`
  - NEW: `float(_dsp_fx_batch(np.stack([_dsp_fx.space, _dsp_fx.space]), _dsp_fx.dhw, _dsp_fx_avail)[1]) == _dsp_fx_score`
- Indirect 16628 -> 16650 `the emitters got what the valve outlet says they got` (changed: _w2t_over_step, _w2t_q_floor_seen, h)
- Indirect 16724 -> 16752 `a ceiling-saturating burn leaves the whole-system identity closed` (changed: _w2t_cap_balance, _w2t_over_step, h)
- Indirect 16731 -> 16759 `the 95 C ceiling's refusal is booked, not deleted` (changed: _w2t_cap_balance, _w2t_over_step, h)
- Indirect 16738 -> 16766 `a tank the burn cannot saturate books nothing and still balances` (changed: _w2t_cap_balance, _w2t_over_step, h)
- Indirect 16844 -> 16881 `the tank's rate divides by the capacity the tank has, not by the guard` (changed: _r7cap_balance, _w2t_over_step, h)
- Indirect 16853 -> 16890 `and is unchanged above the guard (10 L floor, 200 L null arm)` (changed: _r7cap_balance, _w2t_over_step, h)
- Indirect 16861 -> 16898 `the wood tank's rate divides by its own capacity too` (changed: _r7cap_balance, _w2t_over_step, h)
- Indirect 19180 -> 19223 `…and the hot-water schedule it produces is untouched by one` (changed: _fee_plan, scale)
- Indirect 19185 -> 19228 `a höglast fee moves energy out of the hours it prices up and into the ones it does not` (changed: _fee_plan, scale)
- Indirect 72566 -> 72625 `f'R9-F2.3 D2-s1-01 ({_f23_label}): the sub-step matrix is monotone -- no negative entry -- with spectral radius at or under 1'` (changed: _f23_step_matrix)
- Indirect 77207 -> 77307 `the baseline flow ceiling is the configured heating flow, not the literal 55` (changed: _pp_fb)
- Indirect 77227 -> 77327 `a curve under the rated hold still holds 35 when the ceiling is configured` (changed: _pp_low)
- Indirect 77504 -> 77604 `a tank at 29 degC writes 34 at the floor, not the 35 the return-or-hold anchor wrote` (changed: _sp_write)
- Indirect 77510 -> 77610 `null control: no inlet sensor keeps today's rated hold, and the pump's outgoing temperature alone is not a rung` (changed: _sp_write)
- Indirect 77518 -> 77618 `a stale rung falls to the next fresh one` (changed: _sp_write)
- Indirect 77552 -> 77652 `null control: an absent lift is the rated FLOW_MIN_LIFT_K, the const default is the same number, and the floor write is unchanged` (changed: _sp_write)
- Indirect 77562 -> 77662 `a configured lift and ceiling move the floor to return + lift and full power to the ceiling, with a partial level between them` (changed: _sp_write)
- Indirect 77570 -> 77670 `a ceiling under return + lift writes the ceiling, never above it` (changed: _sp_write)
- Indirect 77657 -> 77757 `a return target is written from the measured return like a flow one: return + lift at the floor, the ceiling at full power, the same partial level between` (changed: _sp_write)
- Indirect 77666 -> 77766 `with no inlet reading a return target's floor is the rated hold in return terms, the hold less the rated spread; a flow target keeps the hold` (changed: _sp_write)
- Indirect 77691 -> 77791 `the baseline hold of a return target is the curve or rated hold less the rated spread, still capped at the ceiling; a flow target's is unchanged` (changed: _rt_baseline)
- Indirect 82060 -> 82160 `a step that heats at the floor writes strictly above the gate a step that does not heat writes, on every inlet 10-40 degC and every entity minimum` (changed: _bst_write)
- Indirect 82066 -> 82166 `an 18 degC tank writes the gate plus the lift at the floor, not the gate` (changed: _bst_write)
- Indirect 82073 -> 82173 `null control: a tank above the gate keeps its own lift, full power keeps the ceiling, and no inlet keeps the rated hold` (changed: _bst_write)
- Indirect 82082 -> 82182 `a fractional inlet's floor rounds up through _flow_target: a 25.3 degC tank writes 31, not 30 (the floor 30.3 is a minimum); null: a whole 26 degC tank writes 31 unchanged` (changed: _bst_write)
- Indirect 82090 -> 82190 `the heating floor is capped by the ceiling before the entity's minimum decides: a 30 degC ceiling under a 35 degC entity minimum, with a 40 degC tank putting the floor at 45, writes the minimum 35 at every level, not the floor (pump_arbiter._flow_target's lo=min(floor, heat), whose ceiling the entity's range drops); null: a 20 degC minimum writes the ceiling 30 and a 50 degC ceiling writes 50, with or without the cap` (changed: _bst_write)
- Indirect 82373 -> 82473 `after rounding, a 20 degC tank's floor stays above the gate, both whole` (changed: _bst_write)
- Indirect 82601 -> 82701 `a return target's non-heating duties write the gate in return terms, 20 degC, whatever the lift and ceiling; a flow target's write the 25 degC gate (null control)` (changed: _wrr_write)
- Indirect 82614 -> 82714 `a 1.5 K lift over a 22 degC return takes the lift from the return, above the 20 degC return gate, and rounds up on a whole-degree entity to 24; a flow target's floor is still taken from its 25 degC gate, 27 -- so a heating step never writes either gate` (changed: _wrr_write)
- Indirect 82623 -> 82723 `a return below the return gate takes the lift from that gate: 20 + 1.5, rounded up to 22 on a whole-degree entity` (changed: _wrr_write)
- Indirect 82629 -> 82729 `a return above the ceiling writes the ceiling, never above it, on a return target` (changed: _wrr_write)
- Indirect 82634 -> 82734 `the hold moves by the rated spread, not by the configured lift: a 1.5 K lift leaves the return baseline at curve - 5 K and the no-curve hold at 30` (changed: _wrr_write)
- Indirect 82667 -> 82767 `D3: a stored ceiling at or below the gate reads as the default heating flow, so a heating step never writes the gate; one above the gate is kept` (changed: _sp_write)
- Indirect 82677 -> 82777 `D5: a return target's bare hold (no curve) is capped at its ceiling; a flow target's stays the uncapped rated hold, as on the base` (changed: _rt_baseline)
- Indirect 82686 -> 82786 `D6: a return target's floor never anchors on the valve outlet: alone it leaves the no-inlet floor, behind a tank the tank wins; a flow target still takes it` (changed: _sp_write)
- Indirect 84501 -> 84604 `a climate set-point slot is clamped to its own min_temp/max_temp, read in the instance's unit (L2)` (changed: _df_dhw_command)
- Indirect 84537 -> 84640 `a water_heater DHW set-point is read from its temperature attribute, clamped to min_temp/max_temp and written on its target_temp_step` (changed: _df_dhw_command)
- Indirect 84559 -> 84662 `a water_heater DHW set-point on a degF instance reads its range in degC and is clamped to it` (changed: _df_dhw_command)
- Indirect 91105 -> 91208 `a warm room under the hold does not cut the pump` (changed: _fz_cut)
- Indirect 91106 -> 91209 `null control: the alarm on for 7 minutes, the same reading cuts` (changed: _fz_cut)
- Indirect 91108 -> 91211 `with a frost hold too, the fault is consulted first; null control: a 7-minute alarm leaves it to frost_hold` (changed: _fz_cut)
- Indirect 92286 -> 92389 `through the arbiter, a set-point written between the stop and the restart censors the off time; null control, the same install with no such write keeps it` (changed: _ds_censor)
- Indirect 97322 -> 97427 `acceptance: priced on the contributor's table the duty-cycle plan carries no higher a switch weight in starts and a lower one at the combined draw, and the unpriced plan of both installs carries a switch to price` (changed: _dsp_old_under_new)
- Indirect 97331 -> 97436 `acceptance: on both installs every candidate stage of the priced solve returns a plan that scores no higher under the priced objective of the scope it ships in than the projection of the relaxed plan it was handed, and strictly lower in at least one call; the plan that publishes is one a stage returned, at that score` (changed: _dsp_old_under_new)
- Indirect 97908 -> 98023 `the scalar and the batch objective both price the energy of the delivered draw plus hot water, and agree bit for bit with a vector` (changed: _dsp_mc_rows, _dsp_mc_scalar)
- Indirect 97934 -> 98049 `fixed-speed: what pricing a start adds to a plan's score is cycling_cost x (the start count plus the switch weight at p_max x the running share)` (changed: _dsp_fx_score, _dsp_fx_unpriced)

### tests/features_actuation.py
checks OLD 430 / NEW 431; names gone 0, new 1, changed 0, indirect 23; functions removed: none
- NEW 8643 `a combi tank with combi_read_lower_probe=False does not fall back to the lower probe in note_charge; null control: True still does`
  - cond: `_al_combi_rl == [(2.0, True), (0.0, False)]`
- Indirect 1538 -> 1538 `through the production _arbitrate, the inlet rising 0.05 K a minute: a sweep writes one set-point per level, each the map of its level on the floor its first pass read (the inlet then plus the lift), five distinct; the same levels under the fit's kind (null) re-map on the inlet of each pass and write several` (changed: _SwCoord)
- Indirect 1569 -> 1569 `r16: a probe's pass forgets a sweep's floor too (any kind but the sweep's)` (changed: _SwCoord)
- Indirect 1576 -> 1576 `the band a sweep is gated on is the heating ceiling less the floor a level maps on now (55 - (30 + lift)); a warmer inlet narrows it; an install driving no flow set-point reads none` (changed: _SwCoord)
- Indirect 1595 -> 1595 `the sweep's hot-water bound: with the tank below the pump's own start temperature (48 - 5 = 43 degC) the pass serves hot water; at it, above it, with no tank reading or no hysteresis read it stays space; a probe and a fit keep today's suspension on the same cold tank` (changed: _SwCoord)
- Indirect 2245 -> 2245 `where the night's draws went: the band-top level is the one ceiling row, marked sweep, and the probe's clock is unmoved; no sweep interval reached the window (4 plan intervals folded, against 9 on the same night with no sweep) or an idle reading` (changed: _SwCoord)
- Indirect 2256 -> 2256 `null: the same night without its band-top level leaves the ceiling store empty` (changed: _SwCoord)
- Indirect 2261 -> 2261 `r17: the store takes the meter's reading at the close of the band-top interval, the probe's pairing; on this run it equals that segment's steady drawn mean` (changed: _SwCoord)
- Indirect 2268 -> 2268 `r2: the sweep night starts the compressor no more often than the same night under the plan at one level; and the floor it held is forgotten by the night's end` (changed: _SwCoord)
- Indirect 2280 -> 2280 `null: the window after the sweep night holds only its plan intervals -- samples, commands, the latch and the ask evidence are those of a window fed those four intervals and nothing else` (changed: _SwCoord)
- Indirect 2331 -> 2331 `a sweep pass on a tank below its start temperature serves hot water at once, past a 10-minute minimum hot-water leg the plan keeps for 0 minutes and a heating leg one minute old; the plan step's own share still keeps that leg (null: a plan pass on the same tank, leg and plan, asked for hot water, is served the heating leg)` (changed: _SwCoord)
- Indirect 10015 -> 10025 `point1_ceiling_outer_clamp: _feedback_bounds keeps hi outer and _feedback never exceeds hi (offset + fractional step)` (changed: _af_coord)
- Indirect 10047 -> 10057 `point2_default_10min_collapse: default 10-min leg minimums collapse heating level to 2.0 across every caller (DEFAULT_RULE=3.5)` (changed: _af_coord)
- Indirect 10092 -> 10102 `point2_collapsed_latch and point2_split_latch: latched rec.order governs two-leg level and lo=rec.w_c rounds up (35.4 -> 35.5)` (changed: _af_coord)
- Indirect 10137 -> 10147 `latched_split_dhw_below_floor: dhw below duty_floor_kw and unloaded rec.order return single-leg level` (changed: _af_coord)
- Indirect 10171 -> 10181 `served_split_kw_invariants: open split two-leg sums to 3.5; idle, closed tank, observe mode, and space-only do not` (changed: _af_coord)
- Indirect 10200 -> 10210 `pass_origin_and_gap_reset: start->feedback at 5 min, exact 3-min gap keeps run, 4-min gap resets while offset_k=0.06 persists` (changed: _af_coord)
- Indirect 10226 -> 10236 `learn_offset_hold_expiry: offset stops at 0.3 K after minute 5, output falls back to base 42.0, restart resets start` (changed: _af_coord)
- Indirect 10244 -> 10254 `clock_step_back: backward jump clamps elapsed time to 0.0 (offset_k stays 0.06, never negative)` (changed: _af_coord)
- Indirect 10270 -> 10280 `dr-p2-r3-4: neutral rec.ask_k=0.0 on clamped/below-floor running pass; subsequent stop winds offset to 0.3 K by min 5 then clears ask_k` (changed: _af_coord)
- Indirect 10327 -> 10337 `proportional feedback law: unit selection, unread supply, 1.1*low aim, top exit, lo clamp, offset sign and +-1.5 K bounds` (changed: _af_coord)
- Indirect 10383 -> 10393 `boundary killers: FeedbackRun.draw_kw=0.0, OOB index, out=None ask_k=0.0, missing band/step, low limit, served_kw, and kw>s` (changed: _af_coord)
- Indirect 10423 -> 10433 `rec threading (_arbitrate -> _note_pass -> _pass_record -> _map_inputs), unclamped offset_k, and stopped low-limit clamp (I3 preserved)` (changed: _af_coord)
- Indirect 10444 -> 10454 `boundary killers: ask_k kept at exact heating floor (level == floor) and negative ask clamped to -FEEDBACK_DOWN_K` (changed: _af_coord)

### tests/features_dhw.py
checks OLD 103 / NEW 106; names gone 2, new 5, changed 0, indirect 0; functions removed: none
- GONE 676 `f'#4437 ({_aw_name}): away (no return and return in 60 h), a due legionella cycle reaches disinfection temperature without switching off limits'`
  - cond: `_aw_leg > 0.0 and _aw_top >= _aw_hp.dhw_legionella_temp - 0.1 and (_aw_leg60 > 0.0) and (_aw_top60 >= _aw_hp.dhw_legionella_temp - 0.1) and (_aw_top >= _aw_home_top - 0.1)`
- GONE 3135 `R12-SEAM-solver-tank-credit 0: 23 C ceiling combi cell avoids hot-water breach at both 0.5/1.5 and 0.1/6.0 prices (plus separate-tank & no-ceiling nulls)`
  - cond: `all((bc == 0.0 and kwh > 1.0 for bc, kwh in _r12c_breach.values()))`
- NEW 676 `f'#4437 ({_aw_name}): away (no return and return in 60 h), a due legionella cycle reaches disinfection temperature without switching off limits, on less energy than at home'`
  - cond: `_aw_leg > 0.0 and _aw_top >= _aw_hp.dhw_legionella_temp - 0.1 and (_aw_leg60 > 0.0) and (_aw_top60 >= _aw_hp.dhw_legionella_temp - 0.1) and (_aw_top >= _aw_home_top - 0.1) and (_aw_leg < _aw_home_leg)`
- NEW 710 `small radiators that need 47.8 C water keep the rooms as warm on a layered combi store under a hot-water limit of 40, 45 or 50 C as on separate tanks, to 0.1 kelvin-hours a day under 0.66, 0.66 and 0.68, with the space layer charging above 45 C and no higher than they need or the limit while the hot-water layer stays within its setpoint`
  - cond: `all((short < bound + 0.1 and short < _lim_free_full[limit][0] + 0.1 and (45.0 < buf_top <= max(limit, need) + 0.05) and (dhw_top <= dhw_sp + 0.05) and (need > 45.0) for (limit, (short, buf_top, dhw_top, dhw_sp, need)), bound in zip(_lim_small_full.items(), (0.66, 0.66, 0.68))))`
- NEW 3215 `R12-SEAM-solver-tank-credit 0: under a 23 C room ceiling a combi store gives 45 C at the tap through both windows and opens each on a tank full to within one least run, at 0.5/1.5 and at 0.1/6.0 prices; null: a separate tank, and no ceiling, do the same`
  - cond: `all((tap >= 45.0 - 1e-06 and gap <= run for tap, gap, run in _r12c_served.values()))`
- NEW 3302 `a pump mode without hot water plans no disinfection cycle and names none, on a combi store and on a tank of its own; null: with hot water the same due cycle is named, and reaches 60 C`
  - cond: `all((_nohw[t, True][:3] == (False, None, 0.0) and _nohw[t, False][0] is True and (_nohw[t, False][1] is not None) and (_nohw[t, False][3] >= 59.9) for t in ('combi', 'separate')))`
- NEW 3330 `R3 F3: combi store max below disinfection temp raises store_max (not max_outlet); lower of the two wins; null control 65 C raises neither`
  - cond: `_r3f3_store_only == (True, _R12_KEY + 'store_max', '55', None) and _r3f3_outlet_lower == (True, _R12_KEY + 'max_outlet', None, '50') and (_r3f3_store_lower == (True, _R12_KEY + 'store_max', '50', None)) and (_r3f3_null[1] not in (_R12_KEY + 'store_max', _R12_KEY + 'max_outlet')) and (_r3f3_null[2] is None) and (_r3f3_null[3] is None)`

### tests/features_inputs.py
checks OLD 352 / NEW 352; names gone 0, new 0, changed 0, indirect 1; functions removed: none
- Indirect 2405 -> 2405 `the modulation floor's set-point is modulation_floor_flow_c's where it names one (inlets 25 and 40 C, neither the hold) and the rated hold on no inlet read` (changed: _ep_fp)

### tests/features_model.py
checks OLD 954 / NEW 960; names gone 4, new 10, changed 6, indirect 7; functions removed: none
- GONE 7658 `f"a lone step takes the ceiling's limits once however it subdivides (two_zone={_tz_on})"`
  - cond: `_rl_n == [1, 1]`
- GONE 13195 `radiators above floor heating, or an answer missing: 120 random houses step as they did, to the bit, scalar and batch`
  - cond: `not _fl_moved`
- GONE 14637 `#4929, #4930 through the coordinator: a radiator answer seeds the slab from 38 C with no notice, a floor answer refuses it and raises one, a hot-water run at 48 C raises none, and radiators answered with the derive switch off refuse and raise as a floor does`
  - cond: `_fr_runs[38.0, 'radiators'][0] > _fr_runs[38.0, 'floor'][0] + 10.0 and [_fr_runs[k][1] for k in _fr_runs] == [False, True, False, True] and (_fr_runs[38.0, 'radiators', None, False][0] == _fr_runs[38.0, 'floor'][0])`
- GONE 15856 `_replay_step and _valve_drive ignore combi dhw_charge_below=0.7 (F10)`
  - cond: `_cl_rep0 == _cl_rep7 and _cl_vd0 == _cl_vd7`
- NEW 7665 `f"a lone step takes the ceiling's limits once for its length and house, and anew for another (two_zone={_tz_on})"`
  - cond: `_rl_n == [1, 1, 2, 3]`
- NEW 13156 `a direct slab's curve holds the house at its target with the tank at the curve, whatever the radiators' share`
  - cond: `all((abs(mean - 21.0) < 1e-09 for mean in _fl_means))`
- NEW 13224 `radiators above floor heating, or an answer missing: 120 random houses stay within half a kelvin of the former step, and the walk is the batch's row to the bit`
  - cond: `not _fl_moved`
- NEW 13282 `the former step and the engine are one law: walked in steps 8 times shorter, 60 random houses come at least 4 times closer`
  - cond: `not _fl_far`
- NEW 13287 `floor heating above radiators: the house's slab is the upper one from the first figure on`
  - cond: `_fl_only['slab'][0][0] == 26.0 and np.array_equal(_fl_only['slab'][0], _fl_only['upper_slab'][0])`
- NEW 13449 `a lone step is the batch's first step in 720 random houses: every circuit's heat, every zone's weather, the groups' slab by mass, the idle tank`
  - cond: `_ls_seen == 720 and (not _ls_off)`
- NEW 13451 `without a valve the idle tank cools towards its room by its own loss, in every kind of house`
  - cond: `len(_ls_tank) == 480 and max(map(abs, _ls_tank.values())) < 1e-11`
- NEW 13457 `a model whose parameters are edited after a step answers for the edited house`
  - cond: `_ls_edit.simulate_step(_oe_State(), 1.0, -5.0) == _oe_Model(_oe_P(two_zone_enabled=True, upper_floor_heat_loss=0.3)).simulate_step(_oe_State(), 1.0, -5.0)`
- NEW 14744 `#4929, #4930 through the coordinator: a radiator answer accepts a 38 C return with no notice, a floor answer refuses it and raises one, a hot-water run at 48 C raises none, and radiators answered with the derive switch off refuse and raise as a floor does`
  - cond: `_fr_runs[38.0, 'radiators'][0] == 38.0 and _fr_runs[38.0, 'floor'][0] is None and ([_fr_runs[k][1] for k in _fr_runs] == [False, True, False, True]) and (_fr_runs[38.0, 'radiators', None, False][0] is None)`
- NEW 15981 `replay_step and _valve_drive ignore combi dhw_charge_below=0.7 (F10)`
  - cond: `_cl_rep0 == _cl_rep7 and _cl_vd0 == _cl_vd7`
- CHANGED 13031 -> 13039 `f"{_fl_plant}, {_fl_up} above and {_fl_low} below, {_fl_way}: each floor gets its own emitters' heat"`
  - OLD: `_fl_err < 0.05 and min((float(w.max()) for w in _fl_want)) > 0.1`
  - NEW: `_fl_err < 0.001 and min((float(w.max()) for w in _fl_want)) > 0.1`
- CHANGED 13037 -> 13046 `f"{_fl_plant}, {_fl_up} above and {_fl_low} below, {_fl_way}: the day's energy closes"`
  - OLD: `float(np.abs(_fl_in).max()) < 0.01`
  - NEW: `float(np.abs(_fl_in).max()) < 0.0002`
- CHANGED 13076 -> 13086 `f'a stored house with {_fl_c[0]} above and {_fl_c[1]} below: the upper floor takes half of the heat, all day'`
  - OLD: `float(np.abs(_fl_got[0] - 0.5 * _FL_KW).max()) < 0.01 and float(np.abs(_fl_got[1] - 0.5 * _FL_KW).max()) < 0.01`
  - NEW: `float(np.abs(_fl_got[0] - 0.5 * _FL_KW).max()) < 0.002 and float(np.abs(_fl_got[1] - 0.5 * _FL_KW).max()) < 0.002`
- CHANGED 13105 -> 13116 `f"one zone of radiators, {_fl_plant}: the room's air takes the heat in the step that makes it, scalar and batch"`
  - OLD: `float(np.abs(_fl_got - _fl_drawn).max()) < 0.01 and set(_fl_t['slab']) == {21.0} and all((np.array_equal(_fl_t[k], _fl_both['batch'][k]) for k in ('room', 'slab', 'buffer')))`
  - NEW: `float(np.abs(_fl_got - _fl_drawn).max()) < 5e-06 and set(_fl_t['slab']) == {21.0} and all((np.array_equal(_fl_t[k], _fl_both['batch'][k]) for k in ('room', 'slab', 'buffer')))`
- CHANGED 13648 -> 13755 `f"radiators beside floor heating in one zone, {_kl_way}: half of the zone's heat into its air, half into its slab"`
  - OLD: `abs(_kl_air - _kl_kw[0]) < 0.0001 and abs(_kl_slab - _kl_kw[1]) < 0.0001 and (abs(_kl_a.upper_floor_temperature - _kl_b.upper_floor_temperature) < 0.0001)`
  - NEW: `abs(_kl_air - _kl_kw[0]) < 1e-05 and abs(_kl_slab - _kl_kw[1]) < 1e-05 and (abs(_kl_a.upper_floor_temperature - _kl_b.upper_floor_temperature) < 1e-05)`
- CHANGED 15837 -> 15960 `tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)`
  - OLD: `_cl_tl_ok`
  - NEW: `not _cl_tl_bad`
- Indirect 2192 -> 2195 `the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)` (changed: _TR_DRIVERS)
- Indirect 2255 -> 2259 `a live buffer-room probe moves exactly the buffer's readers the number's way; a 20 °C probe is no probe, bit for bit` (changed: _TR_DRIVERS, _TR_FOLLOWS)
- Indirect 2279 -> 2283 `the probe-following readers are the AST's readers of buffer_room_temp` (changed: _TR_FOLLOWS)
- Indirect 8211 -> 8218 `a summer solve with starts over the ceiling takes the evaluations, plan and objective it takes with no ceiling law, and more under the law throughout` (changed: _real)
- Indirect 8216 -> 8223 `f"a winter plant the ceiling binds on plans under the ceiling's law (two_zone={_tz_on})"` (changed: _real)
- Indirect 13565 -> 13671 `no function outside the named few reads the one slab a house may not have, or not alone: a reader loops over emitters.slabs` (changed: _SH_NAMES_A_SLAB)
- Indirect 14949 -> 15056 `two-zone simulate_trajectory_batch matches scalar on space_flow=0, SecondSource, _emitter_factor=0.5, and null control` (changed: _r3_2z_parity)

### tests/features_plan.py
checks OLD 620 / NEW 615; names gone 17, new 12, changed 3, indirect 8; functions removed: ['_cbs_exchange', '_cbs_steps', 'at_exo', 'build']
- GONE 2832 `a solve that prices a stop commits both descents and ships the lower: on the duty-cycle days at 2 and -1 degC every commit call scores one committed plan per descent and ships the one that scores lowest`
  - cond: `bool(_hdr_st_stage_calls) and all((len(cands) == 2 and shipped is not None and np.array_equal(shipped, min(cands, key=lambda c: c[0])[1]) for cands, shipped in _hdr_st_stage_calls))`
- GONE 6429 `the episode void set: the power-feedback loop keeps the episode, which closes passed; electric heat, defrost, a non-plan mode, supply off or a combi store drop it unbooked; void_cause still names feedback_loop`
  - cond: `_ap_case_shape == {'reference': (True, 1, True), 'feedback loop moved': (True, 1, True), 'electric heat lit': (True, 0, True), 'electric heat lit as supply passes': (True, 0, True), 'defrost': (True, 0, True), 'not plan control': (True, 0, True), 'supply off': (True, 0, True), 'combi turned on': (True, 0, True)} and _ds_mod.SwitchContext(loop_moved=True).void_cause() == 'feedback_loop'`
- GONE 6456 `no episode opens with supply at or above the tank, a reading absent, a combi store, a void cause, the hot-water minimum off (0 served), a store not loaded, or a re-send of hot water`
  - cond: `_ap_opens == dict.fromkeys(_ap_opens, False) and _ap_off.approach_ep is None and (_ap_unloaded.approach_ep is None) and (_ap_resend.approach_ep is None)`
- GONE 6525 `planner and arbiter read one latched approach: equal LegRules, the hot-water minimum raised to 10.75 and served as such; null controls, an empty record, a combi store and a minimum of 0 serve what they serve today`
  - cond: `all((s == a for s, a, _ in _ap_par.values())) and [(v[0].dhw_min, v[2]) for v in _ap_par.values()] == [(10.75, 10.75), (10.0, 10.0), (10.0, 10.0), (0.0, 0.0)] and all((v[0].heat_min == 10.0 for v in _ap_par.values()))`
- GONE 7202 `combi store at 0 C: R12 two-tank arms hold hot water and stay byte-identical priced and unpriced`
  - cond: `len(_bp_c1) >= 2 and all((s <= 0.05 for _, s in _bp_c1)) and bool(_bp_s1) and bool(_bp_s0) and (np.asarray(_bp_cr1.power_schedule).tobytes() == np.asarray(_bp_cr0.power_schedule).tobytes()) and (np.asarray(_bp_cr1.dhw_power_schedule).tobytes() == np.asarray(_bp_cr0.dhw_power_schedule).tobytes()) and (_bp_cr1.objective_value == _bp_cr0.objective_value)`
- GONE 7993 `when _self_priced_rounds breaks on round 0 (score is None), _self_priced_descent evaluates objective(*plan[:2], None, avail) using each round's saved avail`
  - cond: `_cr_fb_avail0 is not None and len(_cr_fb_solves) == 0 and (len(_cr_fb_scores) == 1) and (len(_cr_fb_obj_calls) == 2) and (abs(_cr_fb_scores[0][0] - _cr_fb_sc0) < 1e-12) and (abs(_cr_fb_scores[0][0] - _cr_fb_wrong_sc) > 0.001) and (abs(_cr_fb_scores[0][0] - _cr_fb_none_sc) > 0.001) and (abs(_cr_fb_scores[0][1] - float(_cr_fb_obj(_cr_fb_sp0 * 0.5, _cr_fb_dhw1, None, _cr_fb_avail1))) < 1e-12) and (_cr_fb_out[1] is not None) and (_cr_fb_opt._space_avail is _cr_fb_avail0) and (_cr_fb_opt._dhw_requirement is _cr_fb_req0)`
- GONE 11049 `the space solve's shortfall is every kelvin under the requirement at the price it is given, no dead band; the initial tank and a warmer step pay nothing`
  - cond: `abs(_dsp_om._store_short(np.full(3, 50.0), 7.0, _cbs_tk) - 7.0 * 1.02) < 1e-09 and _dsp_om._store_short(np.full(3, 50.0), 7.0, np.array([_cbs_tk, _cbs_tk + 2.0])).tolist() == [_dsp_om._store_short(np.full(3, 50.0), 7.0, _cbs_tk), 0.0]`
- GONE 11055 `the flux exchange takes the round that misses least, the entry plan among them and the latest on a tie, with its state; the committed plan ships only where it misses no more and holds the slack`
  - cond: `_cbs_ex == [(2, 'req 2'), (0, 'req 0'), (3, 'req 3')] and _cbs_cm == [4, 2, 2]`
- GONE 11105 `a plan pays for the hold a combi store's cycle is credited on as for the cycle; null: a tank of its own is asked for no hold`
  - cond: `_cbs_need[True][0] > 0 and _cbs_need[True][0] - _cbs_need[True][1] in (0,) and (_cbs_need[False] in ((0, 0),))`
- GONE 11115 `a combi store's plan serves the hot water in every cell where a plan can, the pump's outlet limit entered or not`
  - cond: `[r.dhw_breach_cost for r, *_ in _cbs_got] == [0.0] * len(_cbs_cells)`
- GONE 11135 `a combi store is not heated on to the day's end: no late heat, the lower objective and no miss in four cells, whichever way the processor orders equal prices`
  - cond: `all((_cbs_late(r) < 0.05 and r.objective_value < 40.0 and (r.predicted_cost < 31.0) and (r.dhw_breach_cost == 0.0) for r in _cbs_tail.values()))`
- GONE 11150 `the combi shortfall recenter keeps stepping past two rounds until the store clears, and stops once the plan stops moving`
  - cond: `_cbs_rc == [(8, 0.8), (3, 0.0)]`
- GONE 11209 `the work is bounded in counts, no clock: 250 L filled to its limit over two price dips is solved once, in under 12 hot-water builds and 10 000 tank steps; null: with every walk to the horizon's end it takes more steps`
  - cond: `_cbs_slow[1]['solves'] == 1 and 6 < _cbs_slow[1]['builds'] < 12 and (_cbs_slow[1]['steps'] < 10000) and (_cbs_slow[1]['steps'] < _cbs_paid[1]['steps'])`
- GONE 11279 `a combi store's descent prices what its hot water misses from the cost of a kelvin of the store up to the ranking's price, in even ratios; the all-off arm prices none`
  - cond: `all((_cbs_steps(cell, priced) and None in priced for cell, (_, priced) in zip(_cbs_cells, _cbs_got)))`
- GONE 11282 `a day whose every price is 0, or below it, is solved as any other: a plan, no hot water missed, the store's shortfall priced in full at last; the heat costs nothing, and is first priced at nothing, only where every price is 0`
  - cond: `all((r.status == 'optimal' and r.dhw_breach_cost == 0.0 and (max(asked) == 1000.0 * (1.0 - min(px))) and ((min(asked) == 0.0) == (px == (0.0, 0.0))) for px, (r, priced) in _cbs_free.items() for asked in ([p for p in priced if p is not None],)))`
- GONE 11288 `null: nothing prices a store's shortfall for a separate hot-water tank, nor where a floor takes the store's water around the valve`
  - cond: `all((got[1] and set(got[1]) == {None} for got in (_cbs_sep, _cbs_slab)))`
- GONE 11306 `the store's shortfall is priced alike, scalar and batch, bit for bit, and adds to the space objective`
  - cond: `all((np.array_equal(v, g(_cbs_xs, _cbs_d)) for v, (_, g) in zip(_cbs_v, _cbs_s))) and all((b >= a for a, b in zip(*_cbs_v))) and any((b > a for a, b in zip(*_cbs_v)))`
- NEW 2832 `a solve that prices a stop commits both descents and ships the lower: on the duty-cycle days at 1 and -1 degC every commit call scores one committed plan per descent and ships the one that scores lowest`
  - cond: `bool(_hdr_st_stage_calls) and all((len(cands) == 2 and shipped is not None and np.array_equal(shipped, min(cands, key=lambda c: c[0])[1]) for cands, shipped in _hdr_st_stage_calls))`
- NEW 6425 `the episode void set: the power-feedback loop keeps the episode, which closes passed; electric heat, defrost, a non-plan mode or supply off drop it unbooked; void_cause still names feedback_loop`
  - cond: `_ap_case_shape == {'reference': (True, 1, True), 'feedback loop moved': (True, 1, True), 'electric heat lit': (True, 0, True), 'electric heat lit as supply passes': (True, 0, True), 'defrost': (True, 0, True), 'not plan control': (True, 0, True), 'supply off': (True, 0, True)} and _ds_mod.SwitchContext(loop_moved=True).void_cause() == 'feedback_loop'`
- NEW 6450 `no episode opens with supply at or above the tank, a reading absent, a void cause, the hot-water minimum off (0 served), a store not loaded, or a re-send of hot water`
  - cond: `_ap_opens == dict.fromkeys(_ap_opens, False) and _ap_off.approach_ep is None and (_ap_unloaded.approach_ep is None) and (_ap_resend.approach_ep is None)`
- NEW 6519 `planner and arbiter read one latched approach: equal LegRules, the hot-water minimum raised to 10.75 and served as such; null controls, an empty record and a minimum of 0 serve what they serve today`
  - cond: `all((s == a for s, a, _ in _ap_par.values())) and [(v[0].dhw_min, v[2]) for v in _ap_par.values()] == [(10.75, 10.75), (10.0, 10.0), (0.0, 0.0)] and all((v[0].heat_min == 10.0 for v in _ap_par.values()))`
- NEW 7194 `combi store at 0 C: R12 two-tank single pass holds hot water and stays byte-identical priced and unpriced`
  - cond: `len(_bp_c1) == 1 and all((s <= 0.05 for _, s in _bp_c1)) and bool(_bp_s1) and bool(_bp_s0) and (np.asarray(_bp_cr1.power_schedule).tobytes() == np.asarray(_bp_cr0.power_schedule).tobytes()) and (np.asarray(_bp_cr1.dhw_power_schedule).tobytes() == np.asarray(_bp_cr0.dhw_power_schedule).tobytes()) and (_bp_cr1.objective_value == _bp_cr0.objective_value)`
- NEW 7985 `when _self_priced_rounds breaks on round 0 (score is None), _self_priced_descent evaluates objective(*plan[:2], avail) using each round's saved avail`
  - cond: `_cr_fb_avail0 is not None and len(_cr_fb_solves) == 0 and (len(_cr_fb_scores) == 1) and (len(_cr_fb_obj_calls) == 2) and (abs(_cr_fb_scores[0][0] - _cr_fb_sc0) < 1e-12) and (abs(_cr_fb_scores[0][0] - _cr_fb_wrong_sc) > 0.001) and (abs(_cr_fb_scores[0][0] - _cr_fb_none_sc) > 0.001) and (abs(_cr_fb_scores[0][1] - float(_cr_fb_obj(_cr_fb_sp0 * 0.5, _cr_fb_dhw1, _cr_fb_avail1))) < 1e-12) and (_cr_fb_out[1] is not None) and (_cr_fb_opt._space_avail is _cr_fb_avail0) and (_cr_fb_opt._dhw_requirement is _cr_fb_req0)`
- NEW 11031 `a store's shortfall is every kelvin under the requirement, no dead band; the initial tank and a warmer step count nothing`
  - cond: `abs(_cbs_short(_cbs_tk) - 1.02) < 1e-09 and [_cbs_short(row) for row in (_cbs_tk, _cbs_tk + 2.0)] == [_cbs_short(_cbs_tk), 0.0]`
- NEW 11084 `a due cycle on a two-tank combi store asks for no post-peak hold steps, same as a separate tank, while placing the cycle`
  - cond: `_cbs_need[True] == (True, 0, 0) and _cbs_need[False] == (True, 0, 0)`
- NEW 11107 `a combi store misses no more than a separate tank of the same size (within 1/eff) and keeps tap >= dhw_min at the need`
  - cond: `all((cb[0] <= sp[0] / cb[3] + 1e-06 and cb[1] >= cb[2] for cb, sp in _cbs_cmp))`
- NEW 11127 `a combi store is not heated on to the day's end: no late heat, the lower objective and tap >= dhw_min in four cells, whichever way the processor orders equal prices`
  - cond: `all((_cbs_late(r) < 0.05 and r.objective_value < 40.0 and (r.predicted_cost < 31.0) and (_cbs_miss_and_tap(r, o)[1] >= _cbs_miss_and_tap(r, o)[2]) for r, o in _cbs_tail.values()))`
- NEW 11194 `the work is bounded in counts, no clock: 250 L filled to its limit over two price dips is solved once, in 1 hot-water build and under 16 000 tank steps; null: with every walk to the horizon's end it takes more steps`
  - cond: `_cbs_slow[1]['solves'] == 1 and _cbs_slow[1]['builds'] == 1 and (_cbs_slow[1]['steps'] < 16000) and (_cbs_slow[1]['steps'] < _cbs_paid[1]['steps'])`
- NEW 11253 `a day whose every price is 0, or below it, is solved as any other: a plan, no hot water missed`
  - cond: `all((r.status == 'optimal' and r.dhw_breach_cost == 0.0 for r in _cbs_free.values()))`
- CHANGED 11046 -> 11018 `on a combi store heating keeps what hot water leaves the pump, and a capped step what it leaves the cap, never less for a heating ceiling the cap repair lowered; null: a pair within them stands`
  - OLD: `_cbs_rec.beside(np.array([6.0, 6.0, 1.0]), np.array([0.0, 4.5, 4.5])).tolist() == [5.0, 0.0, 1.0]`
  - NEW: `_cbs_held == ([5.0, 0.0, 1.0], [6.0, 1.5, 1.0], [2.0])`
- CHANGED 11140 -> 11132 `nor is a 1000 L store, for which no round lowers a ceiling: 43.4 at 29.8 SEK`
  - OLD: `all((_cbs_late(r) < 0.05 and r.objective_value < 44.0 and (r.predicted_cost < 30.5) and (r.dhw_breach_cost == 0.0) for r in _cbs_big))`
  - NEW: `all((_cbs_late(r) < 0.05 and r.objective_value < 44.0 and (r.predicted_cost < 30.5) and (_cbs_miss_and_tap(r, o)[1] >= _cbs_miss_and_tap(r, o)[2]) for r, o in _cbs_big))`
- CHANGED 11215 -> 11200 `reuse and the tank walk that ends at the first shortfall change the work alone: the same purchases for each greedy pass, the same plan and value to the last bit`
  - OLD: `{k: v for k, v in _cbs_both[1][2].items()} == _cbs_both[0][2] and all((len(v) == 1 for v in _cbs_both[0][2].values())) and (len(_cbs_both[0][2]) > 5) and all((np.array_equal(getattr(_cbs_both[0][0], n), getattr(_cbs_both[1][0], n)) for n in ('power_schedule', 'dhw_power_schedule', 'objective_value', 'dhw_breach_cost'))) and (_cbs_both[0][1]['evals'] <= _cbs_both[1][1]['evals'])`
  - NEW: `{k: v for k, v in _cbs_both[1][2].items()} == _cbs_both[0][2] and all((len(v) == 1 for v in _cbs_both[0][2].values())) and (len(_cbs_both[0][2]) >= 1) and all((np.array_equal(getattr(_cbs_both[0][0], n), getattr(_cbs_both[1][0], n)) for n in ('power_schedule', 'dhw_power_schedule', 'objective_value', 'dhw_breach_cost'))) and (_cbs_both[0][1]['evals'] <= _cbs_both[1][1]['evals']) and (_cbs_both[0][1]['steps'] < _cbs_both[1][1]['steps'])`
- Indirect 2844 -> 2844 `and the choice is live: on some commit call the unpriced descent's committed plan scores below the operand's, so shipping the first descent's plan would ship the higher` (changed: _hdr_st_stage)
- Indirect 7226 -> 7218 `f'no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced ({_bp_name})'` (changed: _bp_solve)
- Indirect 7307 -> 7299 `the result carries its walk's priced hot-water shortfall: positive on a breaching hot-water plan, 0.0 where every step holds and off a hot-water solve` (changed: _bp_solve)
- Indirect 11074 -> 11051 `a descent that prices a store's shortfall opens with a stride of one kW however steep the price, and stands at the same plans in every currency, its value in its own; null: one that prices none opens at the bounds` (changed: _cbs_descent)
- Indirect 11212 -> 11197 `and that house's hot water stays served` (changed: _cbs_worked)
- Indirect 11248 -> 11232 `the cap repair is one loop for every house: it solves again while a ceiling was lowered, three times at most, and a re-solve that ranks no lower ends it, the plan before it shipping with its own hot-water requirement` (changed: _cbs_loop)
- Indirect 11253 -> 11237 `a re-solve that fails never replaces a solved plan, however low its score; null: a failed plan is replaced by what follows` (changed: _cbs_loop)
- Indirect 11263 -> 11247 `a plan that sends less heat into a full store beats one whose lower score credits refused draw; equal refusal ranks by objective and a failed solve never wins` (changed: _cbs_loop)

### tests/features_surface.py
checks OLD 697 / NEW 698; names gone 2, new 3, changed 2, indirect 3; functions removed: none
- GONE 10305 `(g) the exchanger answer is refused with no hot-water tank, and accepted on a combi store modelled as two tanks`
  - cond: `all((err is not None and getattr(err, 'translation_key', None) == 'apply_topology_exchanger_tank' and (not w) for w, err in _hx_refusals.values())) and _hx_errc is None and _hx_wc and (_hx_wc[-1].get(_HX_KEY) == 'jacket')`
- GONE 10318 `an unrecognised stored exchanger reads as the typical coil; a combi store draws its exchanger`
  - cond: `{k: _hx_part({**_TC_CFG, **_HX_SEP, _HX_KEY: 'bogus'})[k] for k in ('exchanger', 'typical')} == {'exchanger': 'coil', 'typical': True} and _hx_part({**_TC_CFG, **_HX_COMBI, _HX_KEY: 'jacket'})['exchanger'] == 'jacket'`
- NEW 10307 `(g) the exchanger answer is refused with no hot-water tank and on a combi store, whose upper zone the pump heats directly, and accepted once the same house answers that its tanks are two`
  - cond: `all((err is not None and getattr(err, 'translation_key', None) == 'apply_topology_exchanger_tank' and (not w) for w, err in _hx_refusals.values())) and _hx_errc is None and _hx_wc and (_hx_wc[-1].get(_HX_KEY) == 'jacket')`
- NEW 10321 `an unrecognised stored exchanger reads as the typical coil; a combi store draws none`
  - cond: `{k: _hx_part({**_TC_CFG, **_HX_SEP, _HX_KEY: 'bogus'})[k] for k in ('exchanger', 'typical')} == {'exchanger': 'coil', 'typical': True} and _hx_part({**_TC_CFG, **_HX_COMBI, _HX_KEY: 'jacket'})['exchanger'] is None`
- NEW 11082 `a house stepped is the same house run whole to the last bit, its slab temperature too, which weighs the slabs by mass`
  - cond: `set(_nz_apart_k.values()) == {0.0}`
- CHANGED 11078 -> 11104 `four groups on two joined tanks: the wood tank gives wood_share of the draw above the coldest circuit, the pump's flow carries the coupling flux across, and each tank's change is its flows`
  - OLD: `_nz_flux > 0.0 and _nz_draw > 0.0 and (abs(_nz_wood_kw - float(_nz_vs._wood_share_vec(np.array([31.0]), np.array([34.0]), _nz_curve, np.array([20.0]))[0]) * _nz_draw) < 1e-09) and (_nz_wood_kw > 0.0) and (abs(_nz_dbuf - (6.0 - (_nz_draw - _nz_wood_kw) - _nz_vs.buffer_loss_kw(_nz_p2, 34.0) - _nz_flux)) < 1e-08) and (abs(_nz_dwood - (2.0 + _nz_flux - _nz_wood_kw - float(_nz_r2.wood_loss[0, 0]))) < 1e-08)`
  - NEW: `_nz_flux > 0.0 and _nz_draw > 0.0 and (abs(_nz_wood_kw - float(_nz_vs.wood_share(np.array([31.0]), np.array([34.0]), _nz_curve, np.array([20.0]))[0]) * _nz_draw) < 1e-09) and (_nz_wood_kw > 0.0) and (abs(_nz_dbuf - (6.0 - (_nz_draw - _nz_wood_kw) - _nz_vs.buffer_loss_kw(_nz_p2, 34.0) - _nz_flux)) < 1e-08) and (abs(_nz_dwood - (2.0 + _nz_flux - _nz_wood_kw - float(_nz_r2.wood_loss[0, 0]))) < 1e-08)`
- CHANGED 15028 -> 15057 `cached nzone_flow_set is immutable and responds to loss, room heat and valve ua changes`
  - OLD: `not _oc_fb[0].flags.writeable and isinstance(_oc_fb[1], tuple) and isinstance(_oc_fb[2], tuple) and (_oc_fs1 == _oc_fs2) and (_oc_fs3[0] > _oc_fs1[0] > _oc_fs4[0]) and (_nz_vs.valve_ua(_oc_p_v) != _nz_vs.valve_ua(_oc_p_v2)) and (_oc_fs1 != _oc_fs_ua2) and (_oc_fb[1] == _oc_fs_ua1_ref[1]) and (_nz_vs._flow_balance(_oc_arrays, _oc_loss_a.tobytes(), _nz_vs.valve_ua(_oc_p_v2))[1] == _oc_fs_ua2_ref[1])`
  - NEW: `not _oc_fb[0].flags.writeable and isinstance(_oc_fb[1], tuple) and isinstance(_oc_fb[2], tuple) and (_oc_fs1 == _oc_fs2) and (_oc_fs3[0] > _oc_fs1[0] > _oc_fs4[0]) and (_nz_vs.valve_ua(_oc_p_v) != _nz_vs.valve_ua(_oc_p_v2)) and (_oc_fs1 != _oc_fs_ua2) and (_oc_fb[1] == _oc_fs_ua1_ref[1]) and (_nz_vs._flow_balance(_oc_arrays, _oc_loss_a.tobytes(), _oc_ua2)[1] == _oc_fs_ua2_ref[1])`
- Indirect 282 -> 282 `a group whose emitter takes no share gets no heat and stops no other group's` (changed: _br_direct)
- Indirect 11191 -> 11219 `two floors run as two groups match the single engine identically` (changed: _nz_conv, _nz_unit)
- Indirect 14398 -> 14426 `the reported house heats at the dearest price for a floor it is above now: the reason is the later floor, and it names the upper zone, its minimum, and where and when it would be under it` (changed: _why_far, _why_opt)

### tests/generality_matrix.py
checks OLD 2 / NEW 2; names gone 0, new 0, changed 1, indirect 0; functions removed: none
- CHANGED 838 -> 869 `f'combi store, {name}'`
  - OLD: `ok and (not refused)`
  - NEW: `ok and (not refused)`
  - OLD context: `['for (name, plant, since) in combi_rows()']`
  - NEW context: `['for (name, plant, since, upgraded) in combi_rows()']`

### tests/guard_pins.py
checks OLD 75 / NEW 88; names gone 0, new 13, changed 0, indirect 1; functions removed: none
- NEW 8976 `f'R12-BATCH-E-VALVE {name}'`
  - cond: `ok`
- NEW 8978 `f'R12-BATCH-E-V5-A {name}'`
  - cond: `ok`
- NEW 8980 `f'R12-BATCH-E-V5B {name}'`
  - cond: `ok`
- NEW 8982 `f'R12-BATCH-E-V6 {name}'`
  - cond: `ok`
- NEW 8984 `f'R12-BATCH-E {name}'`
  - cond: `ok`
- NEW 8986 `f'R12-BATCH-E-TB {name}'`
  - cond: `ok`
- NEW 8988 `f'R12-BATCH-E-A {name}'`
  - cond: `ok`
- NEW 8990 `f'R12-BATCH-E-TC {name}'`
  - cond: `ok`
- NEW 8992 `f'R12-BATCH-E-D {name}'`
  - cond: `ok`
- NEW 8994 `f'R12-BATCH-E-TAIL {name}'`
  - cond: `ok`
- NEW 8996 `f'R12-BATCH-I2 {name}'`
  - cond: `ok`
- NEW 8998 `f'R12-I2-OVER-E {name}'`
  - cond: `ok`
- NEW 9061 `name`
  - cond: `ok`
- Indirect 8899 -> 8899 `f'#1913 GCHV {name}'` (changed: _gchv_night_mode_pins)

### tests/harness_headers.py
checks OLD 30 / NEW 30; names gone 0, new 0, changed 0, indirect 3; functions removed: none
- Indirect 1398 -> 1398 `harness contract refuses stale exemptions and new defect keys on grandfathered files` (changed: LEGACY_CONTRACT_EXEMPT)
- Indirect 1413 -> 1413 `harness contract passes a partial copy with no git that lacks an exempted file` (changed: LEGACY_CONTRACT_EXEMPT)
- Indirect 1415 -> 1415 `harness contract refuses a missing exempted file, and an empty corpus, in a checkout` (changed: LEGACY_CONTRACT_EXEMPT)

### tests/optimality.py
checks OLD 39 / NEW 39; names gone 0, new 0, changed 0, indirect 2; functions removed: none
- Indirect 927 -> 928 `f'{_name}: no unclaimed gap above the bar (re-polish + ladder)'` (changed: _CERT_BARS, _CERT_CLAIMS)
- Indirect 931 -> 932 `f'{_name}: a recorded claim still has a gap (not stale)'` (changed: _CERT_BARS, _CERT_CLAIMS)

### tests/physics_metamorphic.py
checks OLD 33 / NEW 33; names gone 0, new 0, changed 0, indirect 0; functions removed: none

### tests/plants.py
checks OLD 1 / NEW 1; names gone 0, new 0, changed 0, indirect 0; functions removed: none

### tests/setup_outcomes.py
checks OLD 0 / NEW 0; names gone 0, new 0, changed 0, indirect 0; functions removed: none

## Appendix B: tests/guard_pins.py dict-keyed checks

- GONE 10138 [_r12_batch_e_tighten_c_pins] `valve_store shared_heat routes excess_kw`
  - cond: `len(sh_n[0]) == len(c_r2) and sh_n[1] == 0.0 and (len(sh_e[0]) == len(c_r2)) and (abs(sh_e[1] - 0.7) < 1e-12)`
- GONE 10524 [_r12_batch_e_valve_pins] `valve_flow_set & _bent_curve`
  - cond: `f_ds > 21.0 and f_ds_b > 21.0 and (f_ds_b > f_ds) and (f_cap_fl > f_cap_rad > 21.0) and (f_1z_rh < f_1z_no) and (bc_warm == 21.0) and (bc_cold > 25.0) and (bc_zero == 21.0)`
- GONE 10539 [_r12_batch_e_valve_pins] `single_valve_rates shift/source/shortfall & _coldest`
  - cond: `h1_sh[0] > h1_no[0] and s_kw > 0.0 and (dT_src > 0.0) and (len(h2_short) == 2) and (sum(h2_short) < sum(h2_ok)) and (float(vs._coldest([22.0, 19.0])) == 19.0)`
- GONE 11202 [_r12_batch_e_v5_b_pins] `zone_physics.step_legacy_two_zone lifted=0 leaves _step_source_kw==0`
  - cond: `mdl_l0._step_source_kw == 0.0`
- GONE 11517 [_r12_batch_e_v6_pins] `optimizer settlement_tracks, thermostat_demand_single, emitter_need, deduct_room_heat`
  - cond: `len(st_eq) > len(st_no) and len(st_gt) > len(st_eq) and (abs(td_neg - -19.5) < 1e-06) and (td_full > 0.0) and isinstance(td_half, float) and (abs(td_half - td_full) > 0.0001) and (en_rad > 0.0) and (abs(en_multi - 112.24) < 0.05) and (drh_none == 5.0) and (drh_neg == 5.0) and (abs(drh_pos - 3.0) < 1e-09)`
- GONE 11781 [_r12_4952_small_b_pins] `ledger.REFERENCE_BASIS == 6`
  - cond: `ledger.REFERENCE_BASIS == 6`
- GONE 16024 [_brc_over_main_pins] `brc-over-main sysid _rollout_unvalved exact & fallback`
  - cond: `sysid_fast_ok`
- CHANGED 10118 -> 11050 [_r12_batch_e_tighten_c_pins] `valve_store flow_set bent, linear, room_heat, direct, floor clamp`
  - OLD: `f_r2 > 21.0 and f_r2_g < f_r2 and (f_r2_hi >= 21.0) and (f_l2 > 21.0) and (f_l2_g < f_l2) and (f_r1 > 21.0) and (f_dir >= 21.0)`
  - NEW: `f_r2 > 21.0 and f_r2_g < f_r2 and (f_r2_hi == 21.0) and (f_l2 > 21.0) and (f_l2_g < f_l2) and (f_r1 > 21.0) and (f_dir > 21.0)`
- CHANGED 10131 -> 11059 [_r12_batch_e_tighten_c_pins] `valve_store delivery starves on cold tank and serves on warm tank`
  - OLD: `sum(d_cold[:2]) < sum(d_hot[:2]) and sum(d_hot[:2]) > 0.0 and (sum(d_dir[:2]) >= 0.0)`
  - NEW: `abs(float(d_cold.stores.sum()) - (c_r2.c_buf * 1.5 / 0.25 - 1.0)) < 1e-09 < float((c_r2.ua[:, 0] * [1.5, 0.5]).sum()) - float(d_cold.stores.sum()) and np.allclose(d_hot.stores[:, 0], c_r2.ua[:, 0] * [24.0, 23.0], atol=1e-09) and np.allclose(d_dir.stores[:, 0], c_dir.ua[:, 0] * np.where(c_dir.bypasses_valve[:, 0], 50.0, 40.0) - c_dir.ua[:, 0] * [21.0, 22.0], atol=1e-09) and (int(c_dir.bypasses_valve.sum()) == 1)`
- CHANGED 10594 -> 11533 [_r12_batch_e_valve_pins] `lift, two_zone delivery/batch, step/batch_excess & nzone_equilibrium`
  - OLD: `len(ld_res) == 4 and sum(ld_res[2:]) > 0.0 and (v2d_zero[0] == 0.0) and (v2d_zero[1] == 0.0) and (float(v2b_short[0][0][0]) < float(v2b_short[0][0][1])) and (float(v2b_ok[0][0][0]) > 0.0) and (se_none is None) and (se_over is not None) and (se_over[0] > 0.0) and (be_none is None) and (be_over is not None) and (float(be_over[0][0]) > 0.0) and (nz_top is not None) and (nz_top.room_temperature > 10.0)`
  - NEW: `float(ld_res.source.sum()) > 0.0 and v2d_zero.stores.tolist() == [[0.0], [0.0]] and (0.0 < v2b.stores[0, 0] < v2b.stores[0, 1]) and np.array_equal(v2b.stores.T, np.array(v2b_rows)) and (uv.refused[0] == 0.0) and (uv.refused[1] == 0.0) and (uv.refused[2] > 0.0) and (abs(uv.emitter_kw[0, 2] - lim_unv.ua * (lim_unv.ceiling_c - 21.0)) < 1e-06) and (nz_top is not None) and (nz_top.room_temperature > 10.0)`
- CHANGED 11557 -> 12489 [_r12_batch_e_v6_pins] `thermal_model nameplate, dual-slab trajectories/batch/dhw, stiffness, update_slab`
  - OLD: `abs(ft_np - ft_lr) > 0.5 and st_step.upper_slab_temperature is not None and (tr_2sl is not None) and (tr_2sl.upper_slab is not None) and (len(tr_2sl.upper_slab) == 3) and (abs(float(tr_2sl.upper_slab[-1]) - 23.0) > 0.0001) and (m_2sl.simulate_trajectory(st_2sl, np.array([]), tm.WeatherSeries(outdoor_temps=np.array([])), dt_hours=0.25) is not None) and ('upper_slab' in tr_batch) and (abs(float(tr_batch['upper_slab'][0, -1]) - 23.0) > 0.0001) and np.allclose(tr_batch['room'], tr_batch_0['room'], atol=1e-09) and (float(tm.ThermalModel(p_1z).simulate_trajectory_batch(st_1z, np.array([[4.0, 4.0]]), w_2, dt_hours=0.25)['slab'][0, -1]) > 21.1) and (tr_dhw.upper_slab is not None) and (abs(float(tr_dhw.upper_slab[-1]) - 23.0) > 0.0001) and (len(end_out) == 1) and (end_out[0].upper_slab_temperature is not None) and (n_sub_stiff > n_sub_norm) and (upd_lo.slab_temperature > 22.0) and (upd_lo.upper_slab_temperature == 23.0) and (upd_up.slab_temperature > 22.0)`
  - NEW: `abs(ft_np - ft_lr) > 0.5 and st_step.upper_slab_temperature is not None and (tr_2sl is not None) and (tr_2sl.upper_slab is not None) and (len(tr_2sl.upper_slab) == 3) and (abs(float(tr_2sl.upper_slab[-1]) - 23.0) > 0.0001) and (m_2sl.simulate_trajectory(st_2sl, np.array([]), tm.WeatherSeries(outdoor_temps=np.array([])), dt_hours=0.25) is not None) and ('upper_slab' in tr_batch) and (abs(float(tr_batch['upper_slab'][0, -1]) - 23.0) > 0.0001) and np.allclose(tr_batch['room'], tr_batch_0['room'], atol=1e-09) and (float(tm.ThermalModel(p_1z).simulate_trajectory_batch(st_1z, np.array([[4.0, 4.0]]), w_2, dt_hours=0.25)['slab'][0, -1]) > 21.1) and (tr_dhw.upper_slab is not None) and (abs(float(tr_dhw.upper_slab[-1]) - 23.0) > 0.0001) and (walked.states[-1].upper_slab_temperature == float(tr_dhw.upper_slab[-1])) and (n_sub_stiff > n_sub_norm) and (upd_lo.slab_temperature > 22.0) and (upd_lo.upper_slab_temperature == 23.0) and (upd_up.slab_temperature > 22.0)`
- CHANGED 11665 -> 12592 [_r12_batch_e_v6_pins] `valve_store v6 tighten`
  - OLD: `abs(f_cap40 - 40.0) < 1e-06 and abs(h1_1c[0] - 0.9238901999240826) < 0.0001 and (float(h2_eq[0][0]) > 0.0) and (float(h2_sh_v6[0][0]) == 0.0) and (abs(float(h2_sh_v6[0][1]) - 1.00157) < 0.01) and (top_35 is not None) and (top_60 is not None) and (top_35.room_temperature < top_60.room_temperature - 1.0) and (sf_35.room_temperature < sf_60.room_temperature - 1.0) and (abs(kw_80 - kw_45) < 1e-09) and (nz_top_36 is not None) and (nz_top_60 is not None) and (nz_top_36.room_temperature < nz_top_60.room_temperature - 1.0)`
  - NEW: `abs(f_cap40 - 40.0) < 1e-06 and abs(h1_1c.stores[0, 0] - min(c_1c.ua[0, 0], c_1c.c_buf / 0.25)) < 1e-09 and (abs(h1_sh.stores[0, 0] - (c_1c.c_buf / 0.25 - 0.5)) < 1e-09) and (top_35 is not None) and (top_60 is not None) and (top_35.room_temperature < top_60.room_temperature - 1.0) and (sf_35.room_temperature < sf_60.room_temperature - 1.0) and (abs(kw_80 - kw_45) < 1e-09) and (nz_top_36 is not None) and (nz_top_60 is not None) and (nz_top_36.room_temperature < nz_top_60.room_temperature - 1.0)`
- CHANGED 12115 -> 13043 [_r12_4952_thermal_pins] `thermal_model: combi-layered charge_below_kw, _top_charge_share, dhw_probe_isolated, store_as_two_tanks`
  - OLD: `p_combi.one_store and abs(cb_kw - 7.0) < 1e-09 and (cb_zero == 0.0) and (abs(tcs_hi - 1e-06) < 1e-12) and (abs(tcs_ok - 0.3) < 1e-09) and iso_true and (not iso_false) and (mig.get('combi_store') == 'unasked') and (p_combi.dhw_cycle_temp == p_combi.buffer_max_temp)`
  - NEW: `p_combi.one_store and abs(cb_kw - 7.0) < 1e-09 and (cb_zero == 0.0) and (abs(tcs_hi - 1e-06) < 1e-12) and (abs(tcs_ok - 0.3) < 1e-09) and iso_true and (not iso_false) and (mig.get('combi_store') == 'unasked') and (p_combi.dhw_cycle_temp == min(p_combi.buffer_max_temp, p_combi.pump_max_outlet_c) == 52.0)`
- NEW 9813 [_r12_batch_e_pins] `emitters steepening array clamps <=0 and equals 1 at 30K`
- NEW 9819 [_r12_batch_e_pins] `emitters steepening scalar clamps negative and respects bend`
- NEW 9825 [_r12_batch_e_pins] `emitters bent identity at zero bend and scales with steepening`
- NEW 9830 [_r12_batch_e_pins] `emitters steepest_slope zero bend and positive bend`
- NEW 9837 [_r12_batch_e_pins] `emitters read_zone_emitters skips invalid, tracks unknown, drops non-positive size`
- NEW 9844 [_r12_batch_e_pins] `emitters setup_heat_share bounded in (0, 1) and upper_heat_share fallback`
- NEW 9853 [_r12_batch_e_pins] `emitters house_emitters, circuits, nameplate_ua, configured_loss, buffer_capacity`
- NEW 9870 [_r12_batch_e_pins] `emitters slab helpers and opened_house`
- NEW 9878 [_r12_batch_e_pins] `emitters evidence_stay and heat_shares`
- NEW 9888 [_r12_batch_e_pins] `emitter_learning ZoneSpec has_slab, first_total, ua_fingerprint`
- NEW 9899 [_r12_batch_e_pins] `emitter_learning solve_bounded empty, 1D clamped, 2D SPD, singular guard`
- NEW 9909 [_r12_batch_e_pins] `emitter_learning zone_specs, exchange_matrix, prior_mats`
- NEW 9916 [_r12_batch_e_pins] `emitter_learning seed_scales_from_evidence rejects invalid payloads`
- NEW 9923 [_r12_batch_e_pins] `emitter_learning _zone_unit_draw closed valve and excess clamping`
- NEW 9930 [_r12_batch_e_pins] `emitter_learning _cycle_stop_and_refused reasons`
- NEW 9963 [_r12_batch_e_pins] `emitter_learning EmitterLearner observe, diagnostics, output_at, round-trip`
- NEW 9976 [_r12_batch_e_pins] `valve_store valve_sample_owner separates drop, shift, and None`
- NEW 9986 [_r12_batch_e_pins] `valve_store ValveCurveShift observe, freshness, and shifted_flow_set`
- NEW 9992 [_r12_batch_e_pins] `valve_store cap_deferred_cost, end_price`
- NEW 10003 [_r12_batch_e_pins] `zone_learning clipped clamps bounds`
- NEW 10012 [_r12_batch_e_pins] `zone_learning measurable dark, sunlit, low-delta, held`
- NEW 10022 [_r12_batch_e_pins] `zone_learning fold_splits moves ratio upward when room cooled faster than predicted`
- NEW 10033 [_r12_batch_e_pins] `zone_learning GroupWatch observe, close, over`
- NEW 10036 [_r12_batch_e_pins] `zone_learning house_slab_c, carried, carry, stored/saved/swapped`
- NEW 10195 [_r12_batch_e_emitters_pins] `emitters constants, read_zone_emitters, told_entries`
- NEW 10199 [_r12_batch_e_emitters_pins] `emitters form, answered_emitters, lists_*_fan`
- NEW 10207 [_r12_batch_e_emitters_pins] `emitters slabs, with_upper_slab, slab_estimates, circuit_nodes, read_fields, with_zone_temperatures, upper_heat_share`
- NEW 10216 [_r12_batch_e_emitters_pins] `emitters evidence_stay, _series_first, nzone_first_ua, _first_value`
- NEW 10221 [_r12_batch_e_emitters_pins] `emitters circuits, moved, buffer_capacity, house_emitters, stiffness, zone_heat, conductances, still_fans`
- NEW 10368 [_r12_batch_e_el_core_pins] `el core: constants, ZoneSpec.has_slab, solve_bounded`
- NEW 10373 [_r12_batch_e_el_core_pins] `el core: zone_specs, seed_scales, _zone_unit_draw, _exchange_matrix`
- NEW 10380 [_r12_batch_e_el_core_pins] `el core: vectors, outlet, stop_and_refused, build_cycle_sample`
- NEW 10388 [_r12_batch_e_el_core_pins] `el core: _fade, _sync_specs, _open_parts, _carry_slabs, _step_units, _void_learner`
- NEW 10441 [_r12_batch_e_tighten_b_pins] `valve_store valve_sample_owner mixed, drop, shift, missing`
- NEW 10464 [_r12_batch_e_tighten_b_pins] `valve_store ValveCurveShift mode, margin, clamps, freshness, expiry`
- NEW 10483 [_r12_batch_e_tighten_b_pins] `valve_store shifted_flow_set array and scalar paths`
- NEW 10494 [_r12_batch_e_tighten_b_pins] `valve_store nzone_flow_set radiators vs floors and room_heat_kw`
- NEW 10499 [_r12_batch_e_tighten_b_pins] `valve_store unvalved flows share the pump's and the free heat by circuit`
- NEW 10502 [_r12_batch_e_tighten_b_pins] `valve_store delivery is each circuit's conductance over what it heats`
- NEW 10511 [_r12_batch_e_tighten_b_pins] `zone_learning replay_params preserves or scales zone emitters`
- NEW 10516 [_r12_batch_e_tighten_b_pins] `zone_learning zone_emitter_heat_kw None vs warm water`
- NEW 10521 [_r12_batch_e_tighten_b_pins] `zone_learning quarter_zones and separable_zones`
- NEW 10529 [_r12_batch_e_tighten_b_pins] `comfort_floor floor_series returns held, comfort, mold`
- NEW 10532 [_r12_batch_e_tighten_b_pins] `dhw_learning draw table empty vs populated`
- NEW 10535 [_r12_batch_e_tighten_b_pins] `entry_config two_zone_configured handles on and off`
- NEW 10539 [_r12_batch_e_tighten_b_pins] `presets emitter_answers handles non-two-zone`
- NEW 10542 [_r12_batch_e_tighten_b_pins] `topology emitter_kind helpers`
- NEW 10546 [_r12_batch_e_tighten_b_pins] `optimizer zone_caps drops room key`
- NEW 10550 [_r12_batch_e_tighten_b_pins] `away margin helper returns None without floor`
- NEW 10554 [_r12_batch_e_tighten_b_pins] `external_heat tank margin positive above hp_tank`
- NEW 10570 [_r12_batch_i2_r10_pins] `nzone_flow_set two-zone indirect applies room_heat_kw`
- NEW 10651 [_r12_i2_over_batche_pins] `r12-i2-over-batche topology _zone_places mixed-floor len > 1`
- NEW 10652 [_r12_i2_over_batche_pins] `r12-i2-over-batche slab_seed judge raises implausible issue`
- NEW 10653 [_r12_i2_over_batche_pins] `r12-i2-over-batche valve_store _step_series_lift hot-zone clamp`
- NEW 10654 [_r12_i2_over_batche_pins] `r12-i2-over-batche away _planned_fields zones and away_band`
- NEW 10655 [_r12_i2_over_batche_pins] `r12-i2-over-batche dhw_charges _StoreProgram.plan yields GIL`
- NEW 11069 [_r12_batch_e_tighten_c_pins] `valve_store unvalved flows refuse what a circuit cannot pass`
- NEW 11448 [_r12_batch_e_valve_pins] `nzone_flow_set asks one curve of a direct slab and a valved one, straight`
- NEW 11451 [_r12_batch_e_valve_pins] `nzone_flow_set asks one curve of a direct slab and a valved one, bent`
- NEW 11454 [_r12_batch_e_valve_pins] `nzone_flow_set holds the house at the target, one circuit a zone`
- NEW 11458 [_r12_batch_e_valve_pins] `nzone_flow_set holds the house at the target, two circuits in a zone`
- NEW 11465 [_r12_batch_e_valve_pins] `nzone_flow_set room heat & _bent_curve`
- NEW 11477 [_r12_batch_e_valve_pins] `the learned curve shift opens the valve in a cold room only, radiators`
- NEW 11480 [_r12_batch_e_valve_pins] `the learned curve shift opens the valve in a cold room only, floor heating`
- NEW 11487 [_r12_batch_e_valve_pins] `one zone behind the valve: a source lifts, a shortfall is shared down to the coldest node`
- NEW 12129 [_r12_batch_e_v5_b_pins] `zone_physics step books a source only where the plant lifts one`
- NEW 12449 [_r12_batch_e_v6_pins] `optimizer settlement_tracks, thermostat_demand_kw, deduct_room_heat`
- NEW 12709 [_r12_4952_small_b_pins] `ledger.REFERENCE_BASIS == 7`
- NEW 16952 [_brc_over_main_pins] `brc-over-main step and trajectory agree, measured heat is booked, held groups, cycle cap`
- NEW 17144 [_r12_brc_engine_fix_pins] `R12-BRC F3: valve_curve_shift_k opens valve on cold floor room (step & batch)`
- NEW 17145 [_r12_brc_engine_fix_pins] `r12-brc-engine F1 multi-circuit valve curve 1z+2z settles at 21 C`
- NEW 17146 [_r12_brc_engine_fix_pins] `r12-brc-engine F2 direct-slab learned radiator curve settles at 21 C`
- NEW 17147 [_r12_brc_engine_fix_pins] `r12-brc-engine F6 store_as_two_tanks preserves combi type unless tank_in_tank`
- NEW 17148 [_r12_brc_engine_fix_pins] `r12-brc-engine c33 pump_arbiter written setpoint <= min(combi_max, pump_outlet)`
- NEW 17149 [_r12_brc_engine_fix_pins] `r12-brc-engine F3a sysid unvalved multi-circuit _held_groups exact`
- NEW 17150 [_r12_brc_engine_fix_pins] `r12-brc-engine N1 extend_dhw_temps respects dhw_charge_below`
- NEW 17151 [_r12_brc_engine_fix_pins] `r12-brc-engine N2 legionella judge knows combi store maximum`
