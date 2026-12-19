STATUS: FINAL
# D17 slice 2 of 3 (seat s2: config-field, config-step) at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Slice rule: `dev/audit/config/scopes.json` gives D17 a `seats` map (s1, s2, s3); 0-based index 1 = s2 leaves remainder k-1=1, so this seat owns axis kinds `config-field` and `config-step`.

## Coverage
| enumerator (from the baseline root) | universe | examined | not_reached |
|---|---|---|---|
| `python3 tools/audit/enumerate.py d17-features --kind config-step` | 18 | 18 | 0 |
| `python3 tools/audit/enumerate.py d17-features --kind config-field` | 116 | 116 | 0 |

Covered by four parallel sub-finders over a full partition (A 38, B 36, C 34, D 26 = 134 items). Every finding harness was re-run by this seat at both readings (baseline and perturbation); the values in `findings.jsonl` are those re-runs.

Harnesses are committed in this ref at `dev/audit/rounds/round12/D17/k2/`; overlay them on the baseline and run from its root with `PYTHONPATH=tests/hastub`. Shared rigs: `b_common.py`, `c_rig.py`, `d_rig.py`.

## Findings: 7
| id | severity | seam | one line |
|---|---|---|---|
| D17-k2-1 | medium | coordinator._weather_series | no-forecast horizon copies the live solar sensor reading into night steps (28/28) |
| D17-k2-2 | medium | config_flow wizard steps | Continue setup overwrites kept Quick-setup/pre-fill values with shipped defaults (2-3 keys) |
| D17-k2-3 | low | config_flow device_prefill | five documented register-only fields never shown on the setup pre-fill page |
| D17-k2-4 | low | topology._SLOTS | setup review omits three kept sensor slots |
| D17-k2-5 | medium | optimizer._comfort_terms_batch | max_temperature not priced like the minimum; plan overshoots up to 0.62 K at negative prices |
| D17-k2-6 | medium | optimizer._comfort_terms_batch | symmetric pull sags the day comfort ahead of day_end_hour even at flat prices, cw20 |
| D17-k2-7 | low | away.solve_bands / get_temp_bounds | Economy floor reaches 14.5 C at night despite "never below 15 C" |

DX0 (security/privacy) findings: 0.

## Coverage gaps
None by item. Within items: fault-hold timing for device_prefill.heat_pump_fault_entity not re-measured (slot read verified only); D17-k2-1 measures the solver's irradiance input, not the solved-plan comfort/cost delta; untouched-boolean behaviour (two_zone, dhw_enabled) relies on the frontend posting suggested values, which no harness can run.

Exposure: README.md, docs/configuration.md, docs/setup.md, docs/how-it-works.md and strings.json read as the oracle, per the D17 brief.

## Non-findings (by group)
### Group A (user, user_sensors, reauth_confirm, scenario_savings, assistant_setup, assistant_setup_ai_task) — 38 items, all examined
| item | check | number |
|---|---|---|
| config-step user (+ user.name) | a_flow_persist.py full walk to create_entry | lost_fields=0 of 27; title_is_name=1 |
| user.price_source / price_entity / tibber_token / weather_entity | a_price_reauth.py | entity_first_price=1.23; tibber_token_sent=Bearer tok-A; 401 reauth_starts=1; weather_entity_called=weather.mine |
| user.scenario_savings_enabled | a_flow_persist.py | on: hop=scenario_savings; off: next=user_sensors, scenario keys=0 |
| config-step user_sensors | a_flow_persist.py sectioned submit, restart, reconfigure | lost=0 / lost_after_restart=0 / lost_after_reconfigure=0 |
| user_sensors.indoor/outdoor/solar_radiation/floor_return/lower_floor/dhw/buffer_tank temp entities, heat_pump_mode/defrost/online/fault entities | a_sensor_effects.py: coordinator state follows set value, falls back when unset; perturbed arm | failing_fields=0 (perturbed failing_fields=1) |
| user_sensors.heat_pump_switch_entity, heat_pump_fault_entity hold | a_switch_effect.py | off=1 turn_off, on=1 turn_on, unset=0; fault15_turn_off=0, fault5_turn_off=1; mode_entity_writes=0 |
| user_sensors.solar_forecast_source / solar_location | a_solar_source.py | open_meteo 1 call, weather 0; location (61.5,17.25), home fallback (59.0,18.0); mismatches=0 (perturbed 1) |
| user_sensors.solar_radiation_entity (horizon) | a_solar_sensor_horizon.py | finding |
| config-step reauth_confirm + tibber_token | a_price_reauth.py | reauth_successful; token_after_reauth=Bearer tok-new (perturbed tok-old) |
| config-step scenario_savings + 8 fields | a_scenario_effect.py (incl. restart) | flat 0.77 (restart 0.77), scaled 2.71, entity 1.5; mismatches=0 (perturbed 1) |
| config-step assistant_setup + assistant_answer | a_assistant_setup.py | failing_checks=0 (form, prefill, nothing saved pre-review, empty/over-12/temperature-only refusals) |
| config-step assistant_setup_ai_task + ai_task_entity, assistant_notes | a_assistant_setup.py | failing_checks=0 (perturbed notes_reach_entity=0) |
Harness trap: hastub Store is shared in-memory; reuse of entry_id "test_entry" across arms restores slab_keep. Lead (D6/D5): docs/configuration.md:69 says scenario toggle default off; on the setup path it opens checked (scenario_offer.after_user_step).

### Group B (device_prefill, quick_setup, setup_overview, finish_setup) — 36 items, all examined
| item | check | number |
|---|---|---|
| config-step device_prefill (offer gating) | b_offer.py | offer_states_correct=4 of 4 |
| device_prefill.prefill_device | b_offer.py empty pick / preview | empty_pick_writes=0, empty_pick_next_is_menu=1, preview_writes=0; cleared_suggestion_stored=0, edited_suggestion_stored=1 |
| device_prefill.outdoor_temp_entity, dhw_temp_entity, heat_pump_supply_temp_entity, heat_pump_return_temp_entity, heat_pump_capacity_limited_entity, heat_pump_fault_entity, heat_pump_fault_text_entities, dhw_setpoint | b_prefill_effects.py: coordinator value follows device entity, also after restart; --drop arm | slots_followed=8 of 8, restart 8 of 8; --drop 0 of 8 |
| device_prefill.compressor_freq_sensor, dhw_min_temperature, dhw_legionella_temperature, heat_pump_max_power | b_prefill_named.py | named_reached=4 of 4; max_power 8.0 kW (5.6 under --cop5) |
| device_prefill.silent_mode_power_fraction | b_prefill_named.py (prefix arm) | silent_refused_at_1=1, silent_saved_at_0_6=1 (unreachable at baseline: finding) |
| device_prefill.dhw_windows, dhw_legionella_interval_days, silent_mode_windows, space_setpoint_unit, mixing_valve_write_target_kind | b_prefill_reach.py | finding (never_presented=5) |
| config-step quick_setup + its 13 fields | b_quick_setup.py: per-field oracle on created entry, restart identical; --break-derive arm | oracles_held=13 of 13, restart_identical=1; --break-derive 0 of 13 |
| config-step finish_setup | b_steps.py | menu options 4/5/2 as documented; routes_to_overview=3 of 3; --skip-overview 1 |
| config-step setup_overview | b_steps.py | overview_matches_entry=1 (slot coverage: finding) |
Limits: fault-hold timing not re-measured (slot read only). Leads (no harness): D6 docs/configuration.md:318 says pre-fill save moves to the review screen, code returns to finish menu (config_flow.py:2912); D6 README.md:521 "reads the heat pump's entities automatically" while a device pick is required; D5 configuration.md pre-fill table omits Fault alarm/Fault text rows.

### Group C (temperature, thermal, building, building_describe, building_extras, weather_sensitivity) — 34 items, all examined
Sweep: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_config_steps.py` → items_ok=34/34, extra_checks_ok=2/2 (restart, reconfigure); instrument perturbation --drop-weather → items_ok=32/34. (Finding harnesses use c_rig.py; c_evening_sag.py and c_economy_floor.py are in the ref.)
| item | check | number |
|---|---|---|
| config-step temperature | submit leads to building menu | menu = {building_describe, thermal} |
| temperature.target_temperature | climate native_target_temperature follows | 21.0 → 22.0 |
| temperature.min_temperature | solve bounds and plan day minimum | bounds (19,18.5)→(20,19.5); plan min 19.97→20.47 |
| temperature.max_temperature | default weights, negative prices | plan max 21.415 under cap 21.5 (lower weights: finding) |
| temperature.comfort_temp_day / comfort_temp_night / day_start_hour / day_end_hour | plan means in window | 20.717→21.03; 19.505→20.446; 19.487→20.365; 19.783→20.091 (evening hold: finding) |
| config-step building | menu routes | describe→building_extras; thermal→zones→dhw |
| config-step thermal + 10 fields | persisted, in force, plan moves | mass 32.3→26.08 kWh; UA →64.72; slab mass →36.47; slab transfer →46.1; COP →22.95; max power peak 5.0→3.0 kW; min power 9→12 steps; interval 1800→3600 s; price_weight avg price 0.6618→0.6499; comfort_weight RMS 0.946/0.588/0.453 |
| config-step building_describe + 6 fields | derived physics | structure 16.8→23.8 kWh/K; era UA 0.217/0.112/0.077; foundation UA 0.112/0.1254/0.1322; area ratios 2.0 x4; upper emitter two-zone 1.4→4.55; lower emitter 14.0 vs 0.28 |
| config-step building_extras + 3 fields | plan moves | COP kWh 20.22→14.36; max power 5.0→3.0 kW; min power with DHW 13.576→15.375 |
| config-step weather_sensitivity + 2 fields | wind/rain inert at neutral, monotone above | wind factor 0: 16.9=16.9; 0.03: 22.68; rain 1.0: 20.22=20.22; 1.15: 26.54 |
Noted, not claimed: price_weight "swing more" not monotone on questionnaire house (1.943/1.834/1.719/1.788 for pw 0.5/1/3/10). Leads (D6): configuration.md:249-251, 230-233 give step sizes for `step: any` selectors; configuration.md:236 says below-minimum steps by "modulating", they are duty-cycle averages.

### Group D (zones, dhw) — 26 items, all examined, 0 findings
Harnesses: d_zones.py (zones_fields_ok=13/13, null_delta=0.0; --perturb 5/13), d_dhw.py (dhw_fields_ok=13/13; --perturb 12/13), d_paths.py (expert_persisted=24/24, questionnaire_dhw_persisted=12/12, reconfigure_kept=24/24, window_grammar_ok=5/5; --perturb 12/24, 12/24).
| item | check | number |
|---|---|---|
| config-step zones | d_paths: expert path persisted, questionnaire path skips (docs/configuration.md:236), reconfigure kept | 12/12; zones_shown=0 on questionnaire; reconfigure 24/24 |
| zones.two_zone | d_zones two_zone_enabled on/off | ok_two_zone=1 (perturbed 0) |
| zones.upper/lower_floor_thermal_mass, upper/lower_floor_heat_loss, inter_zone_heat_transfer, radiator_power_fraction, upper_floor_area_ratio | plan delta with field changed, tick on / off | on 2.632/2.524/2.657/2.860/2.320/3.475/1.214; off 0.0 each |
| zones.window_area, solar_orientation_factor, solar_heat_gain_coefficient | plan solar gain both zone states | 47.04→117.6, →67.2, →20.16 kWh |
| zones.buffer_tank_volume | buffer_is_store over valve {none,manual} × {95,300 L} | only manual/300 is a store; none delta 0.0 |
| zones restart | new coordinator same entry | restart_delta=0.0 |
| config-step dhw | d_paths both paths + reconfigure | 12/12; 24/24 |
| dhw.dhw_enabled | planned DHW kWh on/off | 5.196 vs 0.0 |
| dhw.dhw_schedule_enabled | out-of-window min | 45.03 off vs 39.94 on |
| dhw.dhw_windows | in-window min; weekday/weekend on Saturday; grammar | 45.43; 45.02 at 18-19; too-short refused |
| dhw.dhw_min_temperature | 45→50 in-window min | 45.68→49.98 (perturbed ok=0) |
| dhw.dhw_idle_min_temperature | 20→44 | 39.94→44.33 |
| dhw.dhw_setpoint | 55→50, legionella off | max 50.0 |
| dhw.dhw_tank_volume / dhw_daily_consumption / dhw_cooling_rate | planned kWh | 5.196→6.232 / 8.770 / 6.599 |
| dhw.dhw_legionella_enabled / temperature / interval_days | tank max with last cycle 6.5 d ago | 60.0 vs 54.98; 65.0; 54.98 at 14 d |
| dhw restart | new coordinator | restart_E=5.196 |
Disproved leads: omitted two_zone/dhw_enabled keys enable via presence rule, but the frontend posts suggested_value False (harness gap: no real frontend); empty dhw_windows resolves to all-day demand, not contradicted by docs. Lead (D1/D5, log only): config_flow.py _warn_legionella_ceiling (~2010) warns on stock 60/55 and with dhw off where legionella.py:check_ceiling (605-630) stays silent.

