# D6-s11, audit round 12

Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Twelve files of the round-12 delta, steps M1, M2, M3.

## Method

M1: `text_ledger.py units --dim D6` lists 4288 units; each has a row in `LEDGER.tsv`. M2: each claim is decided by a probe that drives or reads the production symbol behind it (`probes_*.py`, `labels.py`); the ledger verdict is the probe's outcome in the same run. M3: `text_ledger.py check --plant`.

Units | claims | true | false | no deciding check | no claim
---|---|---|---|---|---
4288 | 3872 | 3622 | 144 | 106 | 416

## Findings

### D6-s11-01 Five repair notices that say they clear by themselves stay up after the entry reloads

medium, bug, N-uncleared-issue. nb.json tells the user the price-feed, pump-mode, cooling-mode, legionella-blocked and legionella-step notices are removed as soon as the condition ends, but none is removed once the config entry has reloaded.

Mechanism: Each clear is gated on an in-memory latch (outage cycles, expired flag, cooling_asked, mode_block_notice, signature) that a reload resets, and unload deletes none of the issues.

Number: 5 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py notices`; under "f_false_rows.py notices --perturb: `if self._tibber_outage_cycles:` in _tibber_fetch_recovered becomes `if True:`" it reads 4.

### D6-s11-02 A one-zone plant's weather curve is computed from the 'only for two-zone systems' floor losses

medium, bug, N-dead-input. On a one-zone plant without a throttling valve, changing only the two floor heat losses moves flow_target_for_indoor by 22.6 K while changing the house heat loss coefficient moves it 0.0 K.

Mechanism: The branch after the valve case sums upper_floor_heat_loss and lower_floor_heat_loss_learned without asking two_zone_enabled.

Number: 22.59 K from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_curve_zone_losses.py`; under "f_curve_zone_losses.py --fix: the one-zone branch reads heat_loss_coefficient" it reads 0.0.

### D6-s11-03 Two transfer-fee rules on two lines are refused when the second starts with its hours

medium, bug, N-partial-payload-parse. The fee-rule field says one rule per line, but every one of 16 valid line pairs whose second line opens with a digit is refused as invalid_grid_fee_rules.

Mechanism: parse_rules turns a newline into a comma and then does not split a comma standing between two digits, so a rate and the next line's hour range become one rule.

Number: 16 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_fee_rules_newline.py`; under "f_fee_rules_newline.py --fix: split on newlines before the comma rule" it reads 0.

### D6-s11-04 The layout refusals put English label and requirement text into the Norwegian message

low, bug, N-untranslated-splice. All 19 placeholders delivered by handle_apply_topology's refusals differ from the Norwegian label or requirement the setup page shows for the same layout.

Mechanism: The handler fills translation_placeholders from topology.LAYOUTS, the English catalogue, instead of the text in the install language.

Number: 19 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_topology_splice.py`; under "f_topology_splice.py --fix: LAYOUTS carries the install language's label and requirement" it reads 0.

### D6-s11-05 Pump duty control Off and Observe 'never write' the operating mode, but it is rewritten

medium, bug, I5. With pump duty control off or observe and 'No cooling circuit' on, a mode select reading Cooling is written to its heating counterpart, one write per setting, though the texts say neither writes the mode.

Mechanism: supply_hold.return_heating runs in every duty mode and never reads pump_duty_mode.

Number: 2 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_off_writes_mode.py`; under "no_cooling_circuit off" it reads 0.

### D6-s11-06 Hot-water windows can be saved over a stored off window that the text says cannot overlap

medium, bug, P2. set_thermal_parameters and apply_schedule both accept a dhw_windows value that overlaps a stored quiet off window, which the field text says cannot happen.

Mechanism: _refuse_quiet_conflicts and the gate in handle_set_thermal_params run only when the call itself carries a quiet-window field.

Number: 2 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_off_overlap.py`; under "f_off_overlap.py --fix: _refuse_quiet_conflicts checks every call" it reads 1.

### D6-s11-07 The silent-mode texts state a ceiling the plan does not use

medium, bug, I5. The refusal text says the silent ceiling is fraction x maximum power, and the action text says a measured silent-mode ceiling replaces it, while the code floors the fraction at 0.6 and takes any live power reading as that ceiling.

Mechanism: silent_mode.ceiling_kw applies CAPACITY_FLOOR_FRACTION, and quiet_windows.measured_ceiling_kw reads the pump power at solve time whether or not silent mode is on.

Number: 2 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py silent`; under "f_false_rows.py silent --perturb: CAPACITY_FLOOR_FRACTION 0.6 becomes 0.3" it reads 1.

### D6-s11-08 Six setup-wizard field texts describe a Modbus register route the wizard does not have

low, hygiene, I5. The device pre-fill page says six suggestions come from the pump's registers or the package's sensors, but the wizard fills them from a device's name-matched or published entities at scale 1.

Mechanism: config.step.device_prefill carries copies of the options page texts written for the Modbus package route.

Number: 6 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py wizard`; under "f_false_rows.py wizard --perturb: name_match drops the compressor-frequency role" it reads 5.

### D6-s11-09 Five service refusals name a cause that did not occur

medium, bug, I5. run_optimization, simulate_plan and restore_learned_snapshot report a failed solve, a missing plan, too few prices or no qualifying snapshot in five driven cases whose cause was another.

Mechanism: A refused price token is mapped to solve_failed, an unload refusal to the no-snapshot text, and with several entries every entry not run is listed under the first cause found.

Number: 5 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py services`; under "f_false_rows.py services --perturb: the restore refusal no longer says that no snapshot qualifies" it reads 4.

### D6-s11-10 System-identification texts misstate hold cause, level length, levels held and probe hours

low, bug, P2. At an optimization interval above 30 minutes the sweep and probe texts state level minutes, level count and hours that differ from the commands sent, and two reason texts name a cause that is absent.

Mechanism: The texts use a fixed 30-minute unit while each command lasts one optimization interval, and the warm-water and drift reasons are given for any narrow band and any settle mismatch.

Number: 5 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py sysid`; under "f_false_rows.py sysid --perturb: SWEEP_WARM_REASON names the narrow band instead of the water" it reads 4.

### D6-s11-11 An unreadable hot-water window warns of 'always-available hot water' while limited windows are planned

low, hygiene, I5. For four of four unreadable window texts the log says hot water falls back to always available, but the planner then plans learned or default windows.

Mechanism: The parser empties the window list and the planner, with the schedule enabled, substitutes its learned or fallback windows.

Number: 4 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_dhw_fallback.py`; under "dhw_schedule_enabled off, where the warning is true" it reads 0.

### D6-s11-12 Six stored-field reasons in store.py describe a repair the loader does not make

low, hygiene, I5. For six stored-field statements in store.py, one unreadable cell driven through the real loader restarts or reports something other than what the sentence says.

Mechanism: The declarations describe a whole-record repair where the loader repairs a sub-group, restates a total, or restarts without a warning.

Number: 6 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py store`; under "f_false_rows.py store --perturb: the off-domain message counts distinct paths" it reads 5.

### D6-s11-13 The setup overview heads a combi install's hot water 'Hot water tank'

low, hygiene, I5. Where hot water is made in the buffer store and no separate tank exists, the setup overview still lists a hot water tank, in all six languages.

Mechanism: render_text_summary reads setup['dhw'] and never dhw_source, which describe_setup publishes as combi.

Number: 6 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_combi_heading.py`; under "dhw_combi_tank_enabled off" it reads 0.

### D6-s11-14 Fifty-four further statements in nb.json do not hold when the code is driven

medium, bug, I5. 54 probes, each driving or reading the production symbol that decides an nb.json sentence outside the findings above, report that the sentence does not hold.

Mechanism: The texts drifted from the code or generalise a conditional behaviour; the English source says the same in every case.

Number: 54 count from `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py text`; under "f_false_rows.py text --perturb: SOLAR_APERTURE_MIN 0.3 becomes 1/3" it reads 53.

### The rows of D6-s11-14

unit | nb.json sentence is false because
---|---
c40327b224 `economy_never_below_15` | widening floors the day minimum at 15 (away.py solve_bands) and get_temp_bounds then subtracts 0.5 at night (optimizer.py:3083): min 16 gives 14.5 at night; min 14 is raised to 15
7be5dd0092 `max_priced_like_min` | above max only 5*over^2, below min 10*under^2 + 2*under linear (optimizer.py _comfort_terms_batch ~3855-3885): 0.1 K costs 1.5 vs 0.25
d215dff04e `buffer_learns_when_set` | With a throttling mixing valve (smart_read/smart_write/manual) the buffer cooling learner returns before folding, so a set buffer probe teaches no loss rate (coordinator.py:5624-5625)
a99cf8ab3e `wood_yes_records_settings` | 'yes' records only wood_furnace_enabled; no wood type/packing/efficiency (the wood settings) is written: custom_components/heatpump_optimizer/quick_setup.py:205
c09b5058ef `fire_planning_needs_valve` | the free-heat forecast and hot-water hold-back apply with mixing_valve_mode none; neither detector nor solve input is gated on a throttling valve (the pump-stand-down/detection half holds): custom_components/heatpump_optimizer/coordinator.py:5271, thermal_model.py:3782, dhw_planner.py:1241
afb528590f `quick_path_prefill_without_device` | on the quick-setup path the page is shown unconditionally, also with no heat pump device in the install: custom_components/heatpump_optimizer/config_flow.py:3015
709586d971 `storing_window_turns_on_dhw` | an explicit dhw_enabled=False wins over a stored window, so saving it does not turn hot water planning on (the register half holds for the package route): custom_components/heatpump_optimizer/thermal_model.py:1219
4cc2c8eee1 `prefill_empty_device_in_options` | The same text is options.error: there an empty device does not skip the pre-fill or continue setup, it runs the Modbus-prefix route on that very page (config_flow.py async_step_modbus_prefill, else-branch of 'if device_id'); true only in the setup wizard
7ff5873714 `ai_unavailable_while_others_exist` | Also raised when the chosen entity or HA schema refuses the call (ServiceValidationError/vol.Invalid) while other capable AI Task entities exist (assistant_flow.py:153-155)
2f83f7df25 `feedback_off_inlet_plus_lift` | With the option off a heating step writes a set-point interpolated by planned power from inlet+lift up to the ceiling (55 °C at full power), not inlet+lift (pump_arbiter.py _flow_target; thermal_model.py:1842)
8af768c3e7 `low_limit_only_feedback` | The lower-limit sensor also raises the frost-hold set-point, with the feedback option off (pump_arbiter.py:1232-1238 _hold_floor_c)
e017cfb565 `holiday_grammar_same` | holiday field accepts day selectors but parse_windows ignores them (thermal_model.py:166 _holiday_dhw_windows): 'Mo 06:00-07:00' applies on a holiday Saturday
6e7c5a0609 `circulation_any_room` | the pause rails read only the indoor sensor (and upper/lower floor on two zones); a cold room from the room-thermometer list does not keep the pump running; custom_components/heatpump_optimizer/pump_schedule.py:81-87, coordinator.py:4613-4620
c7e6c3d7f9 `room_source_rated_bound` | rated kW is no upper bound on stored release: the forecast cap is max(current release, rated) (rated 0.5 kW still forecasts 2.96 kW); custom_components/heatpump_optimizer/room_source.py:649
24973ce530 `margins_exact_error` | floor rises by sigma(lead) x (1 - trust), not by the expected error itself: 0.6 K error at trust 0.5 gives 0.30 K (cap 0.8 holds); custom_components/heatpump_optimizer/coordinator.py:8889-8899
4378566873 `price_tiles_every_solve` | not one tile after every scheduled solve: the power-cap turn is skipped while its 6 h clock runs (and when the background gate is busy), so some solves price none; custom_components/heatpump_optimizer/price_tiles.py:133-151
f3fba34dbc `thermal_only_setup` | compressor modulation, part-load derate, max outlet, COP map, map-defrost flag and COP learning are never asked at setup; custom_components/heatpump_optimizer/config_flow.py:3120-3149
640d84edde `zone_value_arms_two_zone` | in Automatic only upper/lower floor mass, inter-zone transfer and radiator fraction turn two-zone on; saving a floor heat loss (or area ratio) alone leaves one zone; custom_components/heatpump_optimizer/thermal_model.py:1180-1207
24ef868c46 `recovery_bought_cheapest` | the solve never sees the return time; from estimate+1 h before return the full comfort floor applies from step 0 (away.py _apply_return/_setback_target), so heat is bought at once even at 10x price
df4cc94339 `toggle_until_turned_off` | the override also switches itself off when the set return time is reached (away.py expire_override; coordinator.py:9579)
184731bda3 `heat_split_by_mode` | Without a mode entity and tank probe, a pump-own hot-water charge the plan did not book is read as space heating (heat_energy.py space_heat_kw / unplanned_charge)
84a825c5b8 `house_heat_replaces_delivery` | Only with a throttling mixing valve (and not two-zone direct slab) does the house reading replace modelled delivery; with no valve it is ignored (valve_store.py:696-697)
d608f09cfa `fault_text_any_other_recorded` | Status words such as heating, running, active, heat, stopped, none are also treated as healthy and not recorded (fault_log.py HEALTHY; inputs.py:1039-1042)
87ad073d57 `observe_state_on_sensor_attributes` | dhw_disinfection_switch is only a payload key (disinfection.py view, coordinator.py:7738); no sensor publishes it as an attribute (sensor.py DHWTemperatureSensor 1276-1302)
e9a1dfa53d `elastic_day_or_two` | early run allowed any time after min_interval_days (dhw_planner.py ~614-619): interval 14 gives up to 9 days early, 30 gives 25; 'a day or two' holds only at default 7/5
812745c76c `cap_breach_on_sensors` | The comfort shortfall under a cap (power_cap_breach_c) is computed but no entity or card publishes it (optimizer.py:5207); only idle steps can carry an idle_fuse code
79bb985ff7 `dso_edit_survives` | the product is re-applied on every save of the page while it stays selected, so an edited transfer-fee rule is overwritten by the catalog value (custom_components/heatpump_optimizer/config_flow.py:2036-2040, 4038)
9aa8282db1 `outage_first_kw` | the capacity term is priced from 0 kW only when the month has no recorded peak yet (threshold infinite); otherwise the normal threshold stays during the two-hour window (custom_components/heatpump_optimizer/coordinator.py:6138-6139)
fa3d7340f3 `aperture` | the solar scale is clipped to 0.3..2.0 of configured, so the lower bound is three tenths, not a third (custom_components/heatpump_optimizer/const.py:1276-1277)
189ff19d94 `zone_value_arms_two_zone` | in Automatic only upper/lower floor mass, inter-zone transfer and radiator fraction turn two-zone on; saving a floor heat loss (or area ratio) alone leaves one zone; custom_components/heatpump_optimizer/thermal_model.py:1180-1207
d2f81b5090 `reset_fresh_state` | even a reset of both keeps the savings ledger, energy totals, billed monthly peaks and operation mode, so it is not the state of a new installation (custom_components/heatpump_optimizer/coordinator.py:1544-1556)
61dc6331a6 `fee_tenths_per_currency` | The bound is scaled per currency (HUF 500/kWh; a 20 HUF/kWh fee is normal), yet the shown text says fees are a few tenths per kWh (grid_fee.py:79-84, currency.py:34-39)
bba6e7598a `reset_not_loaded_nothing_to_reset` | A not-running entry still has its stored settings and learned stores; the flow aborts only because runtime_data is None (config_flow.py async_step_factory_reset)
b2009b899f `reset_menu_not_applied_nothing_changed` | async_factory_reset takes and saves an undo snapshot (ring of 8, oldest dropped) before the unload is attempted, so something was changed (coordinator.py:1594-1598; snapshots.py del self.snapshots[:-RING_SIZE])
4282cf3278 `solve_count` | At the third failure the integration can still be acting on the plan: it is let go only past max(3 x interval, 90 min) (coordinator.py:804-818, 682); with a 15-min interval the plan is 45 min old when the notice appears, so 'until recently acted on' is wrong then
24950421a3 `solve_suspects` | A lost price or weather connection does not count as a failed optimization: a price loss fails the update or returns 'no_prices' before counting (coordinator.py:6282-6285), and weather failure is swallowed (coordinator.py:6829ff); only an exception in the solve counts (coordinator.py:6404)
939d7e5d12 `worker_each_time` | Only the first 3 consecutive cycles solve in process (WORKER_FALLBACK_CAP=3, coordinator.py:828); after that no solve runs and the last plan is kept (coordinator.py:2407-2412)
bf74db0de7 `switch_refused_call` | The notice is also raised when Home Assistant accepts the call but the switch does not read back the commanded state or times out (disinfection.py:_write), not only when HA refuses it
573a57bbce `switch_retried_every_update` | An ON write is attempted at most twice per boost (ON_ATTEMPTS_PER_BOOST=2, disinfection.py turn_on), not on every update; also after an entry reload the notice is not cleared by a successful write (legionella.py:556-565 gated on write_failed_notice=False)
a4cc16a443 `blocked_days` | overdue_days is int(-due//24)+1 (legionella.py check_mode_block): a cycle due 1 h ago reads '1 day(s) ago' and 25 h ago reads '2 days ago'
973e283bd6 `currency_labels` | The options money fields are labelled with the FEED currency, not Home Assistant's: config_flow.py:525-532 and currency.py:77-86 (figure_currency)
164399521f `lower_assign_page` | The lower-floor thermometer is assigned on 'Sensorer og entiteter' (section plant), not under the zone options ('Tosonemodell' has no such field): config_flow.py:1598 vs 1793-1802
2b2c746cc3 `dhw_setpoint_writes_at_least` | Fix can write LESS than the stated target: the value is bounded by the entity maximum and the tank hard maximum (setpoint_check.py:185-198); entity max 55 with 60 configured writes 55
945841988c `fault_manual_off_within_minute` | Nothing re-switches a manual off within a minute: the minute tick writes the supply only for a held or cooling-refused write (pump_arbiter.py:2158-2172) and the arbiter pass returns when the pump reads off (:1900); it is rewritten at the next cycle (default 30 min)
8a1b66fb65 `cooling_rewrite_every_5_min` | The write is at MOST once per 5 min (supply_hold.py:318-319), and is attempted only from the cycle or a gate write: with no power switch configured it is re-written only once per optimization cycle (default 30 min)
a4a39c30ae `state_preheat_weather` | The code is emitted for a heating step whose OWN forecast wind/rain heat-loss factor exceeds 1.1x the horizon mean; it is not placed before anything and temperature (colder) is not read (optimizer.py:2527, optimizer.py:806-822)
429a8daf51 `state_solar_surplus` | Emitted for any running step with forecast PV surplus above 1e-6 kW, however small against the draw; the step need not be covered by it (optimizer.py:2520-2521)
b1752936fc `state_not_below_configured` | Emitted for any learned top >= 0.85x configured, including far ABOVE it (8 kW against 5 kW); then the measured maximum does not agree (draw_range.py:1393-1394)
2462f9ab4f `state_freeze_refused_unmodelled` | Returned for any refused layout while space learning is frozen, including under manual control or unknown/stale season entity, where the source is not available (hybrid_source.py _freeze_reason: 'if refuse is not None')
698020886d `run_opt_pipeline` | In comfort/boost/off modes the computed schedule is not actuated: the refresh adopts the fixed-mode action (off writes nothing to the pump); only auto/economy actuate it. solve_gate.py:223-225, coordinator.py:5982-5987
78e9c9b034 `block_all_with_length` | channel all with extend only extends live blocks and blocks nothing when none is live (boost.py _block_targets ~991-999)
4dfa0bf497 `house_mass_guidance` | For a radiator house the heavy floor belongs in house_thermal_mass, not slab_thermal_mass (which is the radiator loop); presets.py:243-249
71732bac25 `setpoint_is_heating_target` | dhw_setpoint is the charge ceiling; the tank is brought to the needed temperature between min and setpoint (dhw_planner.py _dhw_window_floors clip): setpoint 65 at 50 L/day plans 61
36f32c442d `target_is_held` | the plan follows comfort_temp_day/night, not target_temperature (optimizer.py get_comfort_temp 3068): target 19 vs 23 moves mean room only 20.44 to 20.72
99cdeb25c9 `restore_all_learners` | Not every learner is rolled back: the duty-switch learner (which feeds the plan) is in no snapshot and is left as is; coordinator.py:9286-9298 _learner_snapshot_payloads

Weakest of these, where a looser reading of the sentence would hold: `solve_count`, `thermal_only_setup`, `reset_not_loaded_nothing_to_reset`, `setpoint_is_heating_target`, `circulation_any_room`, `quick_path_prefill_without_device`, `aperture`, `blocked_days`, `reset_fresh_state`, `heat_split_by_mode`.

## Non-findings

- Every flow-field label of nb.json names a field its form renders, with the selector's unit and optionality: unrendered=0 unit=0 required=0 of 523 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/labels.py`)
- The five layout requirements match topology_layout_valid: 0 disagreements in 40 cells (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_t.py requirement_matches_validity`)
- The six topology tables have equal keys and leave no published text English: 97 keys, 0 leaks (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_t.py tables_cover_the_published_set no_english_leaks_in_any_language`)
- The slot labels name the reading of their key and device class: 48 slots, 0 mismatches (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_t.py slot_labels_name_their_reading`)
- The four selectable layout descriptions match the thermal model: 4 of 4 hold (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_t.py no_valve_tank_is_pass_through single_tank_one_shared_flow_and_wood_folded two_tank_draws_wood_first direct_slab_bypasses_the_valve`)
- A one-zone plant reads none of the other two-zone fields: 0 of 5 fields move a one-zone output (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_z.py other_zone_fields_inert_on_one_zone`)
- The two-tank model never runs without a wood-tank sensor and a throttling valve, as the text says: 0 of 8 cells (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_z.py two_tank_only_with_probe_and_valve`)

## Limits

3872 claims: 3622 true, 144 false, 106 with no deciding check (external facts, judgements). Each examined row names its probe. 274 true rows rest on reading the deciding expression of a named symbol, not on driving it.
The notice finding drives the repository's issue-registry stub: the pinned Home Assistant release deletes only its own and reauth issues at unload, so these stay until a restart.
No wall, CPU or memory number is claimed.

## Unfinished

- D6.M2: 106 claims of nb.json have no deciding check: external facts (typical values, register meanings of the pump), judgements of comfort or effort. Each is named in not_reached with its reason in LEDGER.tsv.
- D6.M2: Redispatched items outside the twelve files (docs, governance texts, en/sv/de translations, the card, other modules) were not measured: they are outside this seat's cells.

## Exposure

Read: the seat prompt with its redispatched list, COMMON.md, D6.md, dev/audit/README.md. No docs/ page, GitHub item, register or earlier report was opened. The claim lists were read by parallel readers under the same rules; the probes behind the findings and the rows of every finding were re-run by this seat.

## Leads

- unknown `custom_components/heatpump_optimizer/translations/en.json` issues, options, services: The false nb.json sentences read the same in en.json, and so in strings.json and the other four languages.
- unknown `custom_components/heatpump_optimizer/flow_lift.py` charge_offset_priors: Configuring only the supply temperature sensor adds a 10 K hot-water charge offset and moves the hot-water COP at 50 C, with the curve COP option off.
- unknown `custom_components/heatpump_optimizer/config_flow.py` grid connection page: Silent power fraction 1.0 with a schedule is refused on the pre-fill pages but accepted on the grid connection page.
- unknown `custom_components/heatpump_optimizer/optimizer.py` power_cap_breach_c: Computed by the solve; no entity, payload field or card reads it.
- unknown `custom_components/heatpump_optimizer/config_flow.py` dso_product: A transfer-fee rule edited while a DSO product stays selected is replaced by the catalogue rule on every save.
- unknown `custom_components/heatpump_optimizer/coordinator.py` outage recovery threshold: The capacity charge is priced from 0 kW after an outage only while the month has no recorded peak.
- unknown `custom_components/heatpump_optimizer/optimizer.py` OptimizationConfig.get_temp_bounds: The 15 C economy floor is applied before the 0.5 K night step, so the night floor is 14.5 C.

## Harnesses

- `dev/audit/rounds/round12/D6/s11/build_ledger.py`
- `dev/audit/rounds/round12/D6/s11/f_combi_heading.py`
- `dev/audit/rounds/round12/D6/s11/f_curve_zone_losses.py`
- `dev/audit/rounds/round12/D6/s11/f_dhw_fallback.py`
- `dev/audit/rounds/round12/D6/s11/f_false_rows.py`
- `dev/audit/rounds/round12/D6/s11/f_fee_rules_newline.py`
- `dev/audit/rounds/round12/D6/s11/f_off_overlap.py`
- `dev/audit/rounds/round12/D6/s11/f_off_writes_mode.py`
- `dev/audit/rounds/round12/D6/s11/f_topology_splice.py`
- `dev/audit/rounds/round12/D6/s11/labels.py`
- `dev/audit/rounds/round12/D6/s11/map_t.py`
- `dev/audit/rounds/round12/D6/s11/probe_lib.py`
- `dev/audit/rounds/round12/D6/s11/probes_a.py`
- `dev/audit/rounds/round12/D6/s11/probes_b.py`
- `dev/audit/rounds/round12/D6/s11/probes_c.py`
- `dev/audit/rounds/round12/D6/s11/probes_d.py`
- `dev/audit/rounds/round12/D6/s11/probes_e.py`
- `dev/audit/rounds/round12/D6/s11/probes_f.py`
- `dev/audit/rounds/round12/D6/s11/probes_g.py`
- `dev/audit/rounds/round12/D6/s11/probes_h.py`
- `dev/audit/rounds/round12/D6/s11/probes_j.py`
- `dev/audit/rounds/round12/D6/s11/probes_k.py`
- `dev/audit/rounds/round12/D6/s11/probes_l.py`
- `dev/audit/rounds/round12/D6/s11/probes_t.py`
- `dev/audit/rounds/round12/D6/s11/probes_z.py`
