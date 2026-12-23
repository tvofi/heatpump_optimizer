# D6-s9, round 12: da.json and docs/index.html

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. 3456 units rowed, 2572 claims: 2393 true, 68 false, 19 stale, 92 unverifiable.

## Method

1. `text_ledger.py units --dim D6` lists the units; `chunks.py` pairs each Danish unit with its key path and English string.
2. Each claim was compared with the code deciding it and with the English. Its row names the deciding line, which `assemble.py` searches for again.
3. `rulings.tsv` holds the rows the seat ruled differently after reading the code again.
4. `probes.py` drives production functions for 27 contradicted facts; `--perturb` makes the code honour two sentences and both counts fall.
5. `text_ledger.py check --plant` accepts the ledger and refuses the planted sentence.

## Findings

### D6-s9-01 (medium): da.json: 57 stated facts contradict the code, 21 of them shown by driving production

At the baseline 57 facts stated in da.json (77 units) are false or stale, and 21 probed ones each return another value from the production function that decides them.

Most errors are inherited from the English source; Danish-only ones include: identification messages saying measured water flow where a power meter is needed, a chart series name the card does not use, the physical floor for a temperature floor, removing the entry for unloading it, and a dropped layout limit on tank_coupling. Most consequential: the factory-reset page says assigned entities are kept while entry_config.settings_of drops heat_pump_fault_text_entities; the DSO product text says fields stay editable while each save rewrites them; the disinfection notice says every update retries while ON stops after two writes.

Probed: 21; under the perturbation: 19.

### D6-s9-02 (low): docs/index.html: 9 stated facts contradict the code, 6 of them shown by driving production

At the baseline 9 facts stated in docs/index.html (10 units) are false or stale, and 6 probed ones each return another value from the production code that decides them.

The page quotes README.md and docs/, so the source sentence is wrong too: money follows the price feed currency first, the heavy-day sensor is available after one occurrence, the duty-switch store is outside the weekly snapshot, the MQTT offset topic carries only the integer, away recovery starts at a fixed lead with no price input, and the automation examples use entities and services the integration does not create.

Probed: 6; under the perturbation: 5.

All false and stale facts, grouped:

| file | verdict | units | first place | truth |
|---|---|---|---|---|
| da.json | stale | 1 | config/step/user/description | Optional sensors are next only if scenario savings is unticked; otherwise the scenario savings screen comes first |
| da.json | stale | 2 | config/step/user/data_description/tibber_token | Reads quarter-hourly prices, falling back to hourly |
| da.json | false | 2 | config/step/temperature/data_description/min_temperature | Night floor can reach 14.5 °C; also a 14 minimum is raised to 15 by Economy |
| da.json | false | 2 | config/step/temperature/data_description/max_temperature | Maximum is penalised less than minimum: half the quadratic weight and no linear term |
| da.json | false | 3 | config/step/user_sensors/data_description/buffer_tank_temp_entity | With a throttling mixing valve nothing is learned; the configured or volume-derived rate stands |
| da.json | false | 2 | config/step/quick_setup/data_description/wood_furnace | Records only that there is a furnace; wood settings stay at defaults until set in Options |
| da.json | false | 2 | config/step/quick_setup/data_description/wood_buffer_tank | Two-tank model needs two zones as well as a probe and throttling valve; single-zone never gets it |
| da.json | false | 2 | config/step/device_prefill/data_description/dhw_setpoint | On this device-only page the value is a Tuya DHW number or a name-matched entity, scale 1.0; no 0194H register, no x0.1. |
| da.json | false | 2 | config/step/device_prefill/data_description/dhw_min_temperature | On this page the value is a name-matched number entity used as-is (scale 1.0), not register 0196H x 0.1. |
| da.json | false | 2 | config/step/device_prefill/data_description/dhw_windows | With dhw_enabled explicitly off (quick setup, no tank), saving a time frame does not turn hot water planning on. |
| da.json | false | 2 | config/step/device_prefill/data_description/dhw_legionella_temperature | On this page the value is a name-matched number entity used as-is (scale 1.0), not register 0195H x 0.1. |
| da.json | false | 2 | config/step/device_prefill/data_description/compressor_freq_sensor | On this page it is whatever frequency sensor of the picked device matches by name; no package is read. |
| da.json | false | 1 | config/step/device_prefill/data_description/heat_pump_capacity_limited_entity | On this page the suggestion is the Tuya night_mode switch (the night-mode toggle), not a frequency-reduction-active sensor. |
| da.json | stale | 2 | config/error/prefill_device_unreadable | The same error appears for a readable, mapped device whose suggestions all equal current values or whose slots are already set. |
| da.json | false | 1 | exceptions/factory_reset_not_applied/message | Home Assistant refused to unload the entry; "fjerne" says it refused to remove (delete) it. |
| da.json | false | 3 | exceptions/system_identification_not_armed_sweep_no_flow/message | Needs a flow set-point install with a power meter (measured draw); "gennemstrømning" means water flow rate. |
| da.json | stale | 1 | options/step/entities/sections/indoor/data_description/flow_min_lift_k | Set-point at lowest power is inlet plus the larger of this lift and the configured start hysteresis (and never below gate plus lift). |
| da.json | false | 1 | options/step/entities/sections/indoor/data_description/space_setpoint_power_feedback | Off writes inlet plus minimum lift only at the modulation floor; higher planned power writes higher, up to the ceiling (English too) |
| da.json | false | 1 | options/step/entities/sections/indoor/data_description/space_setpoint_low_limit_entity | Also used by the frost hold (raises its set-point), and a low >= high pair discards the high sensor too (English too) |
| da.json | false | 1 | options/step/building/sections/room_source/data_description/room_source_a_rated_kw | Rated kW is used for flag-only instant sources; it never bounds stored peaks (cap is max(release, rated)) (English too) |
| da.json | false | 2 | options/step/tuning/sections/risk/data_description/confidence_margins_enabled | Floor rises by the expected error scaled by distrust (zero when error is small, half with no record), not exactly the error (English too) |
| da.json | stale | 2 | options/step/tuning/sections/risk/data_description/price_tiles_enabled | Power-cap tile is refreshed at most every 6 hours; its other turns refresh no tile (English too) |
| da.json | false | 1 | options/step/thermal_model/data_description/heat_pump_cop_map | Empty only means nominal if no map was saved; clearing a stored map keeps the old map (same page says empty fields keep values) |
| da.json | false | 1 | options/step/grid/data_description/peak_tariff_months | Empty spec means all months, but clearing a saved mask on this page keeps the old mask |
| da.json | false | 1 | options/step/grid/data_description/peak_tariff_hours | Empty spec means every hour counts, but clearing saved hours on this page keeps the old hours |
| da.json | stale | 2 | options/step/learning/data_description/system_identification_enabled | Sweep does not always pause hot water: with tank below the pump start temperature it lets a hot-water charge run |
| da.json | stale | 1 | options/step/entities_metering/sections/meters/data_description/heat_pump_heat_energy_entity | Split also uses the Duty under way entity; without a mode entity it still splits tank hours when that is set |
| da.json | stale | 1 | options/step/entities_metering/sections/compressor/data_description/compressor_freq_entity | Learning the kW/Hz map also requires the heat pump power meter; without it nothing is learned or recommended |
| da.json | stale | 1 | options/step/entities_pump/data_description/pump_duty_mode | Hot-water gate is min(30, tank temperature + hysteresis), so a tank below 30 °C gets a lower set-point than 30 |
| da.json | false | 1 | options/step/entities_pump/data_description/pump_duty_mode | A manual mode change on an idle step (or in cooling mode) is not written back; hold() only drops the record |
| da.json | false | 1 | options/step/entities_pump/data_description/heat_pump_backup_heater_entity | With a power entity, house heat-loss learners skip intervals while the backup heater or booster is on (no interval; only a heat-meter span still learns) |
| da.json | stale | 1 | options/step/entities_pump/data_description/heat_pump_supply_temp_entity | With the option off, the supply sensor still changes plans: charging offsets (5/10 K prior, then learned) price tank/buffer COP |
| da.json | false | 1 | options/step/hot_water_tank/sections/disinfection/data_description/dhw_disinfection_switch_entity | No sensor attribute exposes the switch state: the dhw_disinfection_switch block is in coordinator data only (diagnostics), not in hot water sensor attributes |
| da.json | false | 1 | options/step/grid_connection/data_description/fuse_guard_enabled | No sensor shows the comfort shortfall from a fuse cap; only fully capped idle steps get reason idle_fuse |
| da.json | false | 1 | options/step/grid_connection/data_description/peak_guard_enabled | Only the heat-curve nudge acts at once; electric hot water is held only at the next scheduled solve (30 min default), possibly after the window |
| da.json | false | 1 | options/step/grid_fees/data_description/dso_product | Writes and enables as described, but edits are not kept: every later save of this page with the product still selected overwrites the fee rules and tariff fields |
| da.json | false | 2 | options/step/learning_features/sections/weather/data_description/outage_recovery_enabled | Capacity charge is priced from the first kW only when no billed peak exists yet; with recorded peaks the threshold is unchanged |
| da.json | false | 1 | options/step/factory_reset/description | Not all assigned entities are kept: the Fault text entities (heat_pump_fault_text_entities) are dropped by a settings reset |
| da.json | false | 1 | options/step/assistant/description | English says redacted configuration brief; "redigerede" means edited. Sibling setup text uses "anonymiserede" |
| da.json | false | 1 | issues/freq_watchdog/description | With compressor_freq_sensor set, the diverging frequency comes from that sensor; {entity} names the number entity (coordinator.py fills compressor_freq_entity) |
| da.json | false | 1 | issues/solve_failures/description | A lost price feed raises UpdateFailed before the solve or returns no_prices; weather errors are caught. Neither increments the failure count |
| da.json | false | 1 | issues/dhw_disinfection_write_failed/description | Failure also covers an accepted call whose state does not read back (and failed turn_off); HA need not have refused |
| da.json | false | 1 | issues/dhw_disinfection_write_failed/description | A failed turn_on is tried at most twice per boost, not on every update; only turn_off is re-sent each cycle |
| da.json | false | 1 | issues/dhw_legionella_off_step/description | Notice is raised regardless of probe; without a tank sensor the retry waits the full disinfection interval, not about a day. |
| da.json | false | 1 | issues/price_currency_mismatch/description | Options-dialog money fields are labelled in the feed currency ({feed}), not Home Assistant's {configured}. English wrong too. |
| da.json | false | 1 | issues/grid_fee_magnitude/description | For HUF, JPY, KRW etc. fees are many whole units per kWh, not a few tenths; the code itself scales the bound. English too. |
| da.json | false | 1 | issues/lower_floor_modelled/description | The Danish card calls the trace "Underetage (modelleret)", not "Nederste etage (modelleret)". |
| da.json | false | 1 | issues/lower_floor_modelled/description | It is assigned under "Sensorer og entiteter"; the two-zone model page (Model med to zoner) has no such field. English too. |
| da.json | false | 1 | issues/comfort_band_contradiction_night_above_day/description | Night above day is only an ordering contradiction; both may lie inside the band, so there is no permanent band violation. English too. |
| da.json | false | 1 | issues/comfort_band_contradiction_day_window_empty/description | Empty day window leaves the house on night temperature all day; it is not a violation of any band. English too. |
| da.json | false | 1 | issues/pump_fault_hold/description | Turning it on again waits at least MIN_PAUSE (10 min) and otherwise the next step or cycle (default 30 min), not within a minute. English too. |
| da.json | false | 2 | issues/pump_mode_cooling_kept_cool/description | Rewrite every 5 min needs a power switch and a pending heat request; otherwise only once per optimization interval (default 30 min). English too. |
| da.json | false | 1 | entity/sensor/plan_narrative/state/room_floor | It raises the lower temperature limit (minimumsgrænsen), not the physical floor (gulvet). |
| da.json | stale | 1 | services/set_thermal_parameters/fields/house_thermal_mass/description | 0.02 per m² is the timber fast mass; with radiators (one zone) the heavy floor is counted in house_thermal_mass, not slab_thermal_mass |
| da.json | stale | 1 | services/apply_topology/fields/tank_coupling/description | The field applies only to the two_tank_4way layout, which the English says and the Danish drops; any other layout is refused |
| da.json | stale | 1 | services/apply_manual_plan/fields/expires_at/description | an expires_at more than 20 h ahead is silently cut to now+20 h; the description omits the cap |
| da.json | false | 1 | services/suggest_settings/fields/ai_task_entity/description | what is sent is the generated tuning prompt with the redacted configuration brief; no such text is shown at this service field |
| index.html | false | 2 | docs/index.html#2a8ec833a4 | Weekly snapshots (8 kept) cover thermal, DHW, price, accuracy, comfort and defrost learners, not the duty-switch restart learner |
| index.html | false | 1 | docs/index.html#b4d4e8bdda | Away sets back until return minus ramp estimate minus 1 h, then restores normal comfort targets at once; the plan never sees the return time |
| index.html | stale | 1 | docs/index.html#f238fdc2d0 | Money units follow the price feed's declared currency; instance currency only when the feed declares none |
| index.html | false | 1 | docs/index.html#7b35ea7da3 | The offset command topic gets only the integer displace; a heat_pump_on field is sent only on the optional legacy JSON topic |
| index.html | stale | 1 | docs/index.html#00ee133984 | There is a further control path (Pump duty control: operating mode, DHW and space set-points), plus valve-target and circulation-pump writes |
| index.html | false | 1 | docs/index.html#7bcf264267 | Heavy-day sensor (disabled by default) becomes available after a single draw occurrence; quantiles answer from one sample |
| index.html | false | 1 | docs/index.html#f046ac74f5 | Plan and savings are model estimates, but energy/cost accumulators and contract comparison use measured draw at actual prices where metered |
| index.html | false | 1 | docs/index.html#f324b2e0e0 | data-copy sentences (chart note, Documentation intro, this one) are not quoted from docs and not checked |
| index.html | false | 1 | docs/index.html#8df7fda310 | automations.md uses switch.ev_charger and notify.* which the integration does not create; how-it-works also omits bounds for some learners |

## Non-findings

- Page anchors of docs/index.html resolve: ids=37 internal_hrefs=15 unresolved=0 (`python3 dev/audit/harnesses/d6_page_anchors.py docs/index.html`)
- Every sub-page docs/index.html links to is built, and every data-src anchor resolves: 9 pages built; 22 distinct data-src references, 0 unresolved; the one build failure is the backlog file the finder wall removes (`node tools/site/build_docs.mjs --root . --tree TREE.txt --out OUT --mermaid native`)
- Every figure of docs/index.html exists with the stated width and height: 9 images, 0 mismatches (`PNG header size against each img tag`)
- Placeholders agree between da.json and en.json: 0 differences (`count of {…} tokens per string, da against en`)
- Numbers agree between da.json and en.json except where a name or an example was dropped: 3 strings differ: hybrid_two_tank, room_source_a_factor, tank_coupling; only tank_coupling misleads (`count of numbers per string, da against en`)
- The six strings changed since the intake baseline besides tank_coupling hold: true (`LEDGER.tsv rows of heat_pump_max_outlet_temp, idle_capacity, idle_silent_mode, dhw_exchanger, pump_inlet, assistant_bad_format`)
- A two-zone house with a wood-tank probe and a throttling valve does plan two tanks (control): two_tank_modelled True (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s9/probes.py`)
- An omission of a hint is not a false row: 13 worker rows overruled to true, each with its reason (`rulings.tsv`)

## Harnesses

- `dev/audit/rounds/round12/D6/s9/chunks.py`
- `dev/audit/rounds/round12/D6/s9/assemble.py`
- `dev/audit/rounds/round12/D6/s9/probes.py`
- `dev/audit/rounds/round12/D6/s9/false_rows.py`

## Unfinished

- D6.M1: The live Pages site was not compared with its tag: this container cannot reach tvofi.github.io.
- D6.M2: HEAD requests for the external links of docs/index.html (github.com repository and license, my.home-assistant.io, buymeacoffee.com) were not made: the network policy refuses the last two, and GitHub is not read by this dimension.
- D6.M2: 92 claims have no deciding code in the tree (physics, external products, market or legal facts, project history); listed in not_reached.
- D6.M2: 57 contradicted facts in da.json and 9 in docs/index.html: 21 and 6 probes drive production; the remaining facts rest on the anchored line read in the code.
- D6.M2: Three rows (heat_pump_cop_map, peak_tariff_months, peak_tariff_hours) also assume that the frontend omits a cleared text box from the submission; that is not in this tree.
- D6.M1: Every redispatched item except C284 names files outside this seat's two round-12 files and stays not_reached.

## Leads

- D6-s3, `custom_components/heatpump_optimizer/translations/en.json`, options.step.factory_reset.description and most rows of FALSE_ROWS.tsv: the English source states the same false facts except the Danish-only rows (system_identification_not_armed no-flow messages, room_floor, factory_reset_not_applied, assistant description, tank_coupling, card series name)
- D6-s8, `custom_components/heatpump_optimizer/translations/sv.json`, same key paths as FALSE_ROWS.tsv: translations of the same English sentences; not read here
- D6-s6, `custom_components/heatpump_optimizer/translations/de.json`, same key paths as FALSE_ROWS.tsv: translations of the same English sentences; not read here
- D6-s10, `custom_components/heatpump_optimizer/translations/fi.json`, same key paths as FALSE_ROWS.tsv: translations of the same English sentences; not read here
- D6-s11, `custom_components/heatpump_optimizer/translations/nb.json`, same key paths as FALSE_ROWS.tsv: translations of the same English sentences; not read here
- D6-s1, `README.md`, Every learner is snapshotted weekly; Monetary units follow your instance currency; buys the recovery heat in the cheapest hours: source sentences the product page quotes; the code contradicts them
- D6-s1, `docs/automations.md`, automation examples: README says only entities and services the integration creates; the examples use switch.ev_charger and notify services
- D1-s1, `custom_components/heatpump_optimizer/entry_config.py`, FACTORY_KEPT: keeps keys ending _entity, so a settings reset drops the list-valued heat_pump_fault_text_entities assignment
- D1-s1, `custom_components/heatpump_optimizer/config_flow.py`, _apply_dso_catalog: re-applies the catalog on every save while a product is selected, overwriting edited fee and tariff fields

## Exposure

Read docs/index.html, README.md, docs/ (as this dimension requires) and the instruments under tools/audit/. No earlier finding, register, issue or pull request was read.
