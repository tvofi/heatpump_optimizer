# D6-s9, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`, box B12. Cells: da.json, docs/index.html, docs/heat-curve.md, docs/automations.md; steps M1, M2, M3.

## Method

Every unit the enumerator prints is a row of `LEDGER.tsv`. Helper agents located the deciding line of each sentence and proposed a verdict. The seat judged every proposed contradiction against the code, and `probes.py` drives production for them. `true` means the quoted line says what the sentence says; it does not mean a run was observed.

| file | no claim | true | false | unverifiable |
|---|---|---|---|---|
| custom_components/heatpump_optimizer/translations/da.json | 1476 | 2171 | 58 | 50 |
| docs/heat-curve.md | 13 | 130 | 4 | 26 |
| docs/automations.md | 8 | 41 | 8 | 0 |
| docs/index.html | 99 | 94 | 9 | 6 |

## Findings

### D6-s9-01 (low): da.json: 46 distinct statements contradict the code or name a label that is not shown

Danish UI text states facts production contradicts: for example, a combi tank's hot-water probe earns a fire credit without a buffer probe, the disinfection switch write is retried at every update, and a power switch needs a set-point to count as on/off.

Most sentences translate an English source that is wrong in the same way; others are Danish only: 'fjerne posten' for unload, 'målt gennemstrømning' for a power meter, and five captions no Danish field carries. Two call 0.6 typical of modern triple glazing, where the same file gives 0.3 for triple low-emission glass. Part 2: probes2.py drives four more (da_contradicted=4, 0 under --perturb). The mould-floor help says a hot-water-only mode lets the plan still promise the floor; the plan solved with space heating blocked runs 4.9 K under it in its own room curve (decide.py mold_plan_below_floor_K=4.932, 0 when not blocked). Two texts say transfer fees run a few tenths of a euro and tens of yen per kWh; published averages are 0.09 EUR and under 10 yen (sources, not a run). The set-up text says the defaults fit a typical well-insulated house on a concrete slab; on the package's own presets at 140 m2 the default heat loss is nearest 1960-1980 and 1.95 times post-2005 (decide2.py default_loss_over_post_2005=1.95, 1.00 when started from that preset).

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/probes.py`: 29 contradicted facts (da_contradicted); 58 ledger rows false; with `--perturb` 0. Fix: Correct the sentences in en.json/strings.json and every translation; for the Danish-only ones, da.json. Resembles D6-s9-01 of the earlier record; its fact list was not available to this seat, so a fixer should merge the two.

| unit | probe or line | what differs |
|---|---|---|
|  config.step.zones.data_description.solar_heat_gain_coefficient (K0180, 2 units) | services.yaml:1 | says 0.6 is typical of modern triple glazing; the same file (K2614) gives 0.3 for triple low-emission glass, and Penn State lists 0.37 whole window, 0.49 centre |
|  config.step.user_sensors.data_description.floor_return_temp_entity (K0283, 3 units) | ignored_reading_raises_notice | says >12 K reading is ignored AND raises repair; ignoring raises nothing. Repair comes only from weekly setup check on the MEDIAN over enough hours, and never for unblended tank water or no_floor_loop (sc:266-269). Radiator exemption part matches ss:80-96. English same |
|  config.step.user_sensors.data_description.buffer_tank_temp_entity (K0293, 3 units) | combi_probe_credits_fire | says combi tank with readable hot-water probe still earns fire credit; with only the DHW probe tank_levels returns buffer=None (run: TankLevels(dhw=50.0, buffer=None)) so hp_tank_temp None and eh:520 returns, no free heat. English same |
|  config.error.silent_mode_under_floor (K0459, 2 units) | named | DA says "stille tilstand" (schema "stille tilstand-skemaet", "effekten i stille tilstand"); da.json field caption is "Effekt bevaret i lydsvag tilstand" |
|  config.error.silent_mode_under_floor (K0460, 2 units) | named | "effekten i stille tilstand" vs field caption "Effekt bevaret i lydsvag tilstand" |
|  exceptions.factory_reset_not_applied.message (K0558, 1 unit) | refusal_is_of_removal | DA: "Home Assistant afviste at fjerne posten" (remove entry); code only unloads (EN "unload") |
|  exceptions.system_identification_not_armed_sweep_no_flow.message (K0569, 1 unit) | probe_needs_measured_flow | DA: "fremløbssætpunkt med målt gennemstrømning" (needs a flow-rate measurement); code needs flow set-point plus a power meter (EN "metered") |
|  exceptions.system_identification_not_armed_converged_no_flow.message (K0573, 1 unit) | probe_needs_measured_flow | DA: "fremløbssætpunkt med målt gennemstrømning" (needs a flow-rate measurement); code needs flow set-point plus a power meter (EN "metered") |
|  exceptions.system_identification_not_armed_fit_recent_no_flow.message (K0574, 1 unit) | probe_needs_measured_flow | DA: "fremløbssætpunkt med målt gennemstrømning" (needs a flow-rate measurement); code needs flow set-point plus a power meter (EN "metered") |
|  exceptions.restore_learned_snapshot_undo_refused.message (K0579, 1 unit) | refusal_is_of_removal | DA: "afviste at fjerne posten" (remove entry); code only unloads (EN "unload") |
|  options.step.entities.sections.indoor.data_description.space_setpoint_entity (K0681, 1 unit) | off_writes_the_first_reading | says Off writes back value read before first write; code restores a later hand-set value (and on own-last-write captures plan target, :1620) |
|  options.step.entities.sections.indoor.data_description.flow_min_lift_k (K0690, 1 unit) | floor_is_inlet_plus_lift | says setpoint at lowest power = measured inlet + this value; code uses 25/20 C gate when inlet is below it, and raises lift to pump start hysteresis |
|  options.step.entities.sections.indoor.data_description.space_setpoint_power_feedback (K0708, 1 unit) | floor_is_inlet_plus_lift | says setpoint at lowest power = inlet + lift; code uses gate+lift when inlet below gate, lift raised to start hysteresis |
|  options.step.building.sections.wood.data_description.valve_outlet_temp_entity (K0903, 1 unit) | combi_probe_credits_fire | Says no buffer sensor: a fire still earns credit if a combi tank's hot water probe reads. Code takes only the buffer level [1]; with no buffer probe it is None, the hot water probe seeds [0] only (verified by call, one_store=True) |
|  options.step.building.sections.room_source.data_description.room_source_b_firing_kwh (K0996, 1 unit) | room_source.py:394 | EN 'Delivered heat energy per firing batch'; DA 'indfyringsenergi' = fired input energy, drops 'delivered' |
|  options.step.tuning.sections.risk.data_description.confidence_margins_enabled (K1022, 2 units) | margin_is_the_error | Says floor rises by exactly the expected error (cap 0.8); code raises by expected error times (1 - trust), smaller whenever trust > 0 |
|  options.step.tuning.sections.risk.data_description.price_tiles_enabled (K1026, 2 units) | one_tile_per_solve | Says after each scheduled optimization one tile is priced; on cap turns within 6 h (and on slow machines) none is |
|  options.step.building_preset.sections.emitters.data_description.upper_radiators_size (K1090, 2 units) | plan_counts_on_hot_radiators | says plan counts on radiators giving more from hotter water; without a throttling mixing valve bend is 0 and size 5 vs 30 kW gives identical circuits (checked); also bend 0 until learned (emitters.py:508) |
|  options.step.building_preset.sections.climate.data_description.solar_heat_gain_coefficient (K1106, 1 unit) | services.yaml:1 | says 0.6 is typical of modern triple glazing; the same file (K2614) gives 0.3 for triple low-emission glass, and Penn State lists 0.37 whole window, 0.49 centre |
|  options.step.thermal_model.data_description.compressor_modulation (K1136, 1 unit) | on_off_needs_setpoint | says switch PLUS setpoint and no frequency entity counts as on/off; a power switch ALONE also does (no setpoint needed); a frequency sensor also counts as modulating |
|  options.step.learning.data_description.system_identification_enabled (K1239, 2 units) | sweep_pauses_hot_water | says probe and sweep pause hot water meanwhile; the sweep stands down and lets a hot-water charge run when tank is below pump's start temperature (2.5 h = 5x0.5 h ok) |
|  options.step.learning.data_description.debug_collect_enabled (K1245, 1 unit) | only_switch_text_kept | says on/off or selector states are the only text kept; 'unavailable'/'unknown' are also kept for any entity (minor) |
|  options.step.entities_metering.sections.flow.data_description.house_flow_meter_entity (K1323, 1 unit) | metered_house_heat_replaces_model | says house learners read metered house heat in place of modelled delivery; on a layout with no mixing valve (e.g. buffer only) the meter is ignored |
|  options.step.entities_pump.data_description.pump_duty_mode (K1361, 1 unit) | both_step_is_hot_water_first | says both step is hot water then heating (order reverses when a stop is learned: heating first); says 35 C/curve when plan not in charge and 35 C no-inlet floor, but Return set-point writes 5 K less (30 C; pump_arbiter.py:404-415,857) |
|  options.step.entities_pump.data_description.heat_pump_dhw_booster_entity (K1405, 1 unit) | named | DA names 'indstillingen for tilbagemelding fra elpatronen'; caption is 'Planlæg omkring brug af elpatron'. Code adds 2.0 C ready margin after 3 events/14 days |
|  options.step.entities_pump.data_description.heat_pump_supply_temp_entity (K1414, 1 unit) | bias_only_recorded | says learned offset is only recorded; under Control with a flow/return set-point it shifts the written fallback set-point |
|  options.step.grid_connection.data_description.main_fuse_amperes (K1492, 1 unit) | named | behaviour ok, but says 'frihøjde-sensoren'; that sensor's da.json caption is 'Omkostning, effektmargin' (EN 'headroom' matches EN name 'Cost Power Headroom') |
|  options.step.modbus_prefill.data_description.prefill_offer (K1619, 1 unit) | wizard_unchanged_while_off | Says setup wizard unchanged while switch off (off by default); the recommended Quick setup path shows the device pre-fill page first whatever CONF_PREFILL_OFFER says. Default False and stored parts hold (const.py:640) |
|  options.error.freq_control_needs_modulating (K1654, 1 unit) | named | EN names field "Compressor runs below min power"; DA drops the field name (DA caption "Kompressoren kører under min. effekt"); "husets og varmesystemets indstillinger" matches no page title (page is "Termisk model (ekspert)") |
|  selector.setup_check_reason.options.duty_not_known (K1843, 1 unit) | named | DA says "sensoren for den igangværende opgave"; field caption in da.json is "Igangværende drift" (heat_pump_duty_entity); EN matches its caption "Duty under way" |
|  issues.solve_failures.description (K1942, 1 unit) | probe:lost_prices_raise_the_failure_notice | names a lost price or weather connection as a usual cause; missing prices end the run as no_prices, which is not counted as a failed run, and lost weather has a fallback |
|  issues.dhw_disinfection_write_failed.description (K2002, 1 unit) | notice_means_ha_refused | says HA refused the call; notice also raised when the call succeeds but the switch does not read back the commanded state (and for failed turn_off) |
|  issues.dhw_disinfection_write_failed.description (K2003, 1 unit) | retried_every_update | says write retried on every update; ON is written at most twice per boost (only OFF retried every cycle) |
|  issues.dhw_legionella_overdue.description (K2017, 1 unit) | every_short_try_waits | says retried ~a day after each short try (or a whole interval where tank stopped warming) and a separate notice says what ended it; cut-off tries get no retry wait, outlet/store limit also waits a whole interval (running_cycle.py:207 stalled=True), and many closes raise no notice (peak None, reached-but-unconfirmed, by hand) |
|  issues.dhw_legionella_overdue.description (K2018, 1 unit) | no_cycle_without_a_long_stretch | says no cycle planned until an unbroken stretch long enough to hold opens; code places the cycle step on any free step, no stretch-length test (dhw_planner.py:525-531) |
|  issues.dhw_legionella_off_step.description (K2072, 1 unit) | short_written_cycle_retried_next_day | says retry ~1 day unless no sensor; a shown cycle that stalls at the off-step write (cause stopped, running_cycle.py:116) waits a whole interval even with sensor |
|  issues.dhw_legionella_above_setpoint.description (K2082, 1 unit) | never_above_setpoint | says never charged above {setpoint} otherwise; combi store everyday limit can be higher, notice passes params.dhw_setpoint |
|  issues.pump_mode_cooling_cool.description (K2184, 1 unit) | cooling_switches_nothing | says optimizer neither switches pump on nor off while mode reads cooling; a full block (both channels) writes the supply switch OFF in cooling, and ON when it ends (boost.py:1249). Edge case: user block. Also off_restore cooling=True hands back armed set-points (supply_hold.py:258) |
|  issues.pump_mode_cooling_cooldhw.description (K2188, 1 unit) | cooling_switches_nothing | says optimizer neither switches pump on nor off while mode reads cooling; a full block (both channels) writes the supply switch OFF in cooling, and ON when it ends (boost.py:1249). Edge case: user block. Also off_restore cooling=True hands back armed set-points (supply_hold.py:258) |
|  issues.setup_check_outlet_limit.description (K2312, 1 unit) | every_run_ends_there | says the pump ends hot water runs early with hottest water = {value} 'hver gang'; code asks only a median shortfall and 4 of up to 12 runs near the maximum |
|  entity.sensor.plan_narrative.state.room_floor (K2435, 1 unit) | custom_components/heatpump_optimizer/comfort_floor.py:66 | DA "Hæver gulvet" reads as the physical floor; this sensor's sibling state uses "bunden" for floor (K2424). Mistranslation risk |
|  entity.sensor.hybrid_source.state_attributes.freeze_reason.state.refused_unmodelled (K2513, 1 unit) | frozen_while_available | Says source is available; code returns refused_unmodelled for any frozen cause when layout refused, incl. avail_reason manual/unknown/stale (frozen via line 377 _UNMODELLED), where availability is not known. EN same |
|  services.suggest_settings.fields.ai_task_entity.description (K2862, 1 unit) | services.py:1540 | says HA sends the text shown here; code sends the generated tuning prompt+brief (assistant.render_tuning_prompt), not any text shown in this field (EN same) |
|  options.step.comfort.sections.mold.data_description.mold_floor_breach_margin (K0762, 1 unit) | decide.py | says the plan still promises the floor in a hot-water-only mode; production plans the block and its own room curve runs 4.9 K under the floor |
|  options.error.grid_fee_rules_implausible, issues.grid_fee_magnitude.description (K1680, K2098, 2 units) | web sources | says transfer fees run a few tenths of a euro and tens of yen per kWh; published averages are 0.09 EUR (BDEW, August 2026) and under 10 yen (TEPCO PG, September 2026), read as web search excerpts |
|  config.step.thermal.description (K0116, 1 unit) | decide2.py | says the defaults fit a typical well-insulated Scandinavian house on a concrete slab; on the package's own presets at their default 140 m2 the shipped 150 W/K is nearest the 1960-1980 era and 1.95 times post-2005, and the slab mass 5 kWh/K is a third of the concrete-slab preset's 15.4 |

### D6-s9-02 (low): heat-curve.md: 4 statements the code contradicts (peak guard over off, curve bias, dwell, removal)

The page says the peak guard can override off, the learned bias stays well inside the configured range, every write waits the dwell, and removing the integration writes nothing; production does none of these.

async_publish_current_action returns in off; BIAS_MIN is a fixed -4 K whatever the configured range; the off write-back bypasses the dwell; removal unloads first, which restores the baseline, and async_remove_entry itself runs the let-go restore. probes2.py runs the dwell fact: the off write-back goes out one minute after a plan write, while a plan write at the same moment is held (curve_contradicted=1, 0 under --perturb).

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/probes.py`: 3 contradicted facts (curve_contradicted); 4 ledger rows false; with `--perturb` 0. Fix: Correct the four sentences. The removal sentence has the mechanism of known open D6-s1-85 (README) at another site.

| unit | probe or line | what differs |
|---|---|---|
|  docs/heat-curve.md#9f5571637e (docs/heat-curve.md#9f5571637e, 1 unit) | bias_well_inside_range | cool-only TRUE; but bias clamp is a fixed -4..0 K, not "well inside your configured range" (min may be set to -1 or 0; only the sum is clipped, coordinator.py:5170) |
|  docs/heat-curve.md#708dc4d1db (docs/heat-curve.md#708dc4d1db, 1 unit) | guard_overrides_off | nudge 2 C (const.py:647) and release correct, but guard cannot override off mode ("any of them" includes off) |
|  docs/heat-curve.md#ac95fe41b9 (docs/heat-curve.md#ac95fe41b9, 1 unit) | off_restore.py:602 | plan writes wait (heat_curve.py:648; 60, 15..360) but the off/unload write-back is not delayed after a write |
|  docs/heat-curve.md#85c4fbf4e3 (docs/heat-curve.md#85c4fbf4e3, 1 unit) | removal_writes_nothing | removing the integration unloads it first, which writes the baseline back; only async_forget (off_restore.py:911) writes nothing |

### D6-s9-03 (low): automations.md: 8 statements about the headroom sensor, price, events and example the code contradicts

With a capacity tariff that bills winter months only, the headroom sensor is unavailable in summer, not reporting 0.0 kW; the manual-plan example fires again for the same override after an unavailable state; quiet inputs send no stale event.

_power_headroom needs sample_factor(now) > 0 where no peak exists; the example's condition passes when from_state lacks the attribute; a pushed-on-change input is left out of InputHealth.details; the release occurrence is keyed on expires_at alone; an entity price includes VAT and surcharge; the sensor is kW where a charger's current entity takes amperes.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/probes.py`: 8 contradicted facts (automations_contradicted); 8 ledger rows false; with `--perturb` 0. Fix: Correct the sentences; make the example's condition require the attribute on from_state, in the page and in its blueprint.

| unit | probe or line | what differs |
|---|---|---|
|  docs/automations.md#e353400f07 (docs/automations.md#e353400f07, 1 unit) | unavailable_only_unbounded | Says unavailable only while nothing bounds the house; an enabled tariff with no peak yet in an unbilled month/zero off-peak hour is also unavailable |
|  docs/automations.md#1683e34076 (docs/automations.md#1683e34076, 1 unit) | tariff_makes_it_report | Says enabling a capacity tariff makes it report; not in a non-billed window before any peak exists |
|  docs/automations.md#9a4e41150a (docs/automations.md#9a4e41150a, 1 unit) | tariff_only_reads_zero | Says tariff-only install reads 0.0 kW until first window closes; outside billed months/factor 0 it is unavailable |
|  docs/automations.md#6272681fe7 (docs/automations.md#6272681fe7, 1 unit) | number_fits_a_current_entity | Says write the number straight to the charger current entity; the sensor is kW, not amperes |
|  docs/automations.md#1e02d4340f (docs/automations.md#1e02d4340f, 1 unit) | price_is_spot_plus_fee | Says spot plus DSO fee; the value also includes the configured VAT factor and surcharge |
|  docs/automations.md#87344eb218 (docs/automations.md#87344eb218, 1 unit) | same_override_never_refires | Says fires again only on a replacing override; the same override re-fires after restart, unavailability or off->auto (attribute absent then returns) |
|  docs/automations.md#832e3118c3 (docs/automations.md#832e3118c3, 1 unit) | every_late_input_fires | Says a tracked input past its limit fires; inputs that report only on change (quiet) are excluded |
|  docs/automations.md#6283eef291 (docs/automations.md#6283eef291, 1 unit) | once_per_release | Says once per channel for each release; key is the expiry, so a further release in the same override while earlier ones stand does not fire |

### D6-s9-04 (low): index.html: 9 ledger sentences that hold only after an opt-in, or not at all

The landing page says solar aperture, internal gains, comfort preference, curve correction and the heavy-day hot-water target are learned, and the month is settled three ways; each is off or absent at the shipped defaults.

The five learners default to False and the fixed contract column needs a fixed price, default 0. Also, realised savings settle at published prices, not forecast ones, and data-copy text is exempt from the test the page says covers every sentence. A document page also changes when README's table does (nav.sh: 8 pages changed, 0 in the control). In six one-day plans of one test house, hot-water windows make at most 12 % of the saving against the baseline (plans.py windows_share_max=0.123, 0.083 without the largest cell), where the page says most of the saving; read as the hot-water saving alone, that sentence was not tested. probes2.py runs the published-price and data-copy facts (index_contradicted=2, 0 under --perturb).

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/probes.py`: 6 contradicted facts (index_contradicted); 9 ledger rows false; with `--perturb` 0. Fix: Say which learners are opt-in, and qualify the contract, savings and test sentences. Resembles D6-s9-02 of the earlier record, whose fact list was not available to this seat.

| unit | probe or line | what differs |
|---|---|---|
|  docs/index.html#9f7d84395c (docs/index.html#9f7d84395c, 1 unit) | plans.py | says most of the saving comes from hot-water windows; in six one-day plans of one house the windows are at most 12 % of the saving against the baseline |
|  docs/index.html#0c9c1ba6e6 (docs/index.html#0c9c1ba6e6, 1 unit) | learner_runs | Says solar aperture and internal gains are estimated from your house; both learners are off by default |
|  docs/index.html#4c15fe28c4 (docs/index.html#4c15fe28c4, 1 unit) | learner_runs | Says comfort preference and heat-curve correction are estimated; both off by default |
|  docs/index.html#b58f9e4d44 (docs/index.html#b58f9e4d44, 1 unit) | settled_three_ways | Says month is settled three ways; by default only hourly spot and monthly average (two); peak guard also opt-in |
|  docs/index.html#9f7d84395c.1 (docs/index.html#9f7d84395c.1, 1 unit) | plans.py | says most of the saving comes from hot-water windows; in six one-day plans of one house the windows are at most 12 % of the saving against the baseline |
|  docs/index.html#7b34f8171a (docs/index.html#7b34f8171a, 1 unit) | learner_runs | Says a heavy-day 90th percentile target; targets are off by default (stats only) |
|  docs/index.html#0e3cd01030 (docs/index.html#0e3cd01030, 1 unit) | savings_follow_the_published_price | Says every saving is computed against forecast prices; monthly savings settle at published prices after the fact |
|  docs/index.html#f324b2e0e0 (docs/index.html#f324b2e0e0, 1 unit) | false_page_copy_is_not_refused | Says every sentence of fact is quoted and tested; data-copy text (e.g. docs/index.html:591,596) is never checked and data-q only for a key phrase and numbers |
|  docs/index.html#0e59cbad06 (docs/index.html#0e59cbad06, 1 unit) | nav.sh | says a page changes only when its document does; one new README table row changes 8 other pages |

## Non-findings

- Plan claims hold when solved: a wider band is cheaper, a higher comfort weight holds closer, the floor stays at 100 times the prices, rain raises the heat used. `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/plans.py`: claims_shown=9 of 10; --perturb 4. Not shown: a cooler night target saves nothing at the default comfort weight 5 in the test house (23.28 both)
- Live Pages site equals its tag v12.0.0: landing page and the 10 generated pages. `REPO=<clone> bash dev/audit/rounds/round13/D6/s9/live.sh`: pages=11 differing=0; --perturb differing=1
- No dead link or anchor in the three documents; GitHub-hosted links answer 200 except one this session may not read. `python3 dev/audit/rounds/round13/D6/s9/links.py`: links=60 dead_internal=0 dead_external=0 unread_external=1; --offline --perturb raises dead_internal by 2
- Danish numbers and placeholders equal the English ones. `python3 dev/audit/rounds/round13/D6/s9/parity.py`: leaves=2378 number_mismatch=2 placeholder_mismatch=0; both mismatches read: '0.25' against '0,25' in a rule example, and a '4' written as a word; --perturb gives 3
- No text unit is unrowed. `python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round13/D6/s9/LEDGER.tsv --plant --seat D6-s9 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`: units=4193 rows=4193 unrowed=0 orphan=0 malformed=0 plant_refused=1
- Known open D6-s1-82 did not reproduce at function level: heat_curve.lag_hours with update_ecl110_displace_state, called every 30 min for a 10 K command, advances as documented; the whole coordinator cycle was not run. `four calls at 30 min, default response time 1.5 h`: 3.333, 5.556, 7.037, 8.025 against the documented 3.333, 5.556, 7.037, 8.025
- A cooler night target saves money as a rule (da.json comfort_temp_night): three simulated days in closed loop. `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide.py`: night_cells_cheaper=8 of 10 cells, change -48.4 % to +1.8 %; equal where the pump runs at capacity; --perturb 0. At the flat price the saving stays (-5.1 and -6.5 %): it is less heat, not timing. The rooms also end cooler, so part of it is heat not yet bought back
- Treating a curve command as instant would credit heat not yet delivered (docs/heat-curve.md). `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide.py`: lag_gap=2.500 K of a 3 K command after 15 min at the default time constant; --perturb 0
- The worked Luxtronik example of docs/heat-curve.md follows from its printed formula. `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide.py`: formula_instant=27.12, formula_averaged=27.59 degC, as printed; the reading itself is field data
- A plan held under the floor by pump capacity recovers with another heat source (issue text). `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide2.py`: breach_without_K=0.831, breach_with_2kW_K=0.000 in four cells; 1 kW still leaves 0.23 to 0.31 K; --perturb (no cap) 0
- 45 degC in the tank is enough for an ordinary shower. `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide2.py`: 242 to 250 L at 38 degC from the default 200 L tank, about 30 min; an arithmetic model, no perturbation
- An east or west window catches only part of the day. `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide.py`: sun_hours_east_west=0.49, sun_beam_east_west=0.32 of a south facade, October to March; solar geometry, no production code; --perturb 1.00

Set aside: Flags read and set aside as holding on a fair reading (rows true): K0009 K0011 K0409 K0687 K0700 K0713 K0985-K0987 K1112 K1402 K2628 K2803, heat-curve.md#a9e85125aa, index.html#707669ed90.

## Not finished

- D6.M1: Redispatched items naming files outside the four of this seat were not measured: other seats hold them.
- D6.M2: 82 claim units stay undecided: advice, building physics, third-party devices, field readings. Each is named in not_reached with its obstacle.
- D6.M2: True rows were decided by reading the deciding line, located by helper agents, not by running it; the seat compared a random 45 of 1900 distinct ones with their quoted code, and judged every flagged one.
- D6.M2: False rows without a production run: the wording row K2435 (anchored line), and the glazing (K0180) and transfer-fee (K1680, K2098) figures, which rest on sources; the transfer-fee sources were read as web search excerpts, because their hosts are blocked here.
- D6.M2: host blocked (my.home-assistant.io, buymeacoffee.com): the HEAD check of each external link to these hosts. The orchestrator note reports my.home-assistant.io 200. It names buymeacoffee.com/rpgshcwb2tpn; the page links /rpgshcwb2tp, which stays unread. Part 2 sent one HEAD request to buymeacoffee.com although the brief says not to try; the proxy refused it.
- D6.M2: https://github.com/strutsfarm/ecl110 (heat-curve.md) answered 403 from this session, whose GitHub access excludes that repository: unread, not dead.
- D6.M2: Install-dependent true rows were read on the levels their condition names, not on every level check_scopes.py --population prints.
- D6.M2: enpal.de and developer.tibber.com are blocked here: the radiator response time heat-curve.md cites stays undecided, and the Tibber price definition rests on a web search excerpt.

## Leads

- D6-s3: custom_components/heatpump_optimizer/translations/en.json, the English sources of the false da.json rows: Most false Danish sentences render an English sentence with the same content (tank_levels fire credit, disinfection retry, on/off detection, outlet-limit "each time", charge limit on a combi store).
- D6-s2: custom_components/heatpump_optimizer/strings.json, the same sentences: Same content as en.json.
- D6-s2: blueprints/automation/notify_on_manual_plan.yaml, condition: If it carries the condition of the example in docs/automations.md, it notifies again for the same override after the sensor was unavailable.
- D6-s3: custom_components/heatpump_optimizer/translations/en.json, mold_floor_breach_margin, grid_fee_magnitude, grid_fee_rules_implausible: English sources of three more false Danish statements: the plan promising the mould floor in a hot-water-only mode, and the transfer-fee magnitudes in euro and yen, and the defaults fitting a well-insulated house (config.step.thermal).
- unknown: custom_components/heatpump_optimizer/optimizer.py, HeatPumpOptimizer.optimize: In one closed-loop cell (two zones, winter_moderate/winter_mild, 3 days) a night target of 19 uses 6 kWh less than 21 and costs 1.8 % more.

## Exposure

docs/index.html, docs/heat-curve.md, docs/automations.md and the live Pages site (the brief requires them); dev/audit/README.md; the known-open list in the brief. Web pages named in LEDGER.tsv, pypi.org and old release tags of this repository were read for claims about the outside. No register, GitHub record or earlier report was read.

## Harnesses

- `dev/audit/rounds/round13/D6/s9/probes.py`
- `dev/audit/rounds/round13/D6/s9/parity.py`
- `dev/audit/rounds/round13/D6/s9/links.py`
- `dev/audit/rounds/round13/D6/s9/live.sh`
- `dev/audit/rounds/round13/D6/s9/nav.sh`
- `dev/audit/rounds/round13/D6/s9/plans.py`
- `dev/audit/rounds/round13/D6/s9/night.py`
- `dev/audit/rounds/round13/D6/s9/make_ledger.py`
- `dev/audit/rounds/round13/D6/s9/probes2.py`
- `dev/audit/rounds/round13/D6/s9/decide.py`
- `dev/audit/rounds/round13/D6/s9/decide2.py`
