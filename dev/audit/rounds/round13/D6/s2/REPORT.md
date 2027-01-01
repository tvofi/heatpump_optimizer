# D6-s2, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Cells: services.yaml, strings.json, manifest.json, hacs.json, blueprints, docs/img.

## Method

1. Every one of the 4332 units has a row in LEDGER.tsv. evidence/ holds the deciding statement per text, gathered by helper agents; each quote is verified by check.py as live code. judgements.tsv holds the verdicts of this seat where it overruled them.
2. Statements that looked false were driven: probes*.py call the production symbol and print the value, then again under one change. Two first drafts that did not move were not used.
3. Figures were drawn again in a scratch copy, card pages in Chromium, screenshots read by eye.

Rows: true 3740, false 167, stale 10, unverifiable 27, no claim 388.

```
RESULT units=4332
RESULT rows=4332
RESULT claims=3944
RESULT false=167
RESULT stale=10
RESULT true=3740
RESULT unverifiable=27
RESULT unrowed=0
RESULT orphan=0
RESULT malformed=0
RESULT plant_refused=1 planted_units=1 in blueprints/automation/charge_ev_from_grid_headroom.yaml
```

## Findings

### D6-s2-01 strings.json: 91 distinct sentences state what the code does not do (medium)

91 distinct sentences (148 units) of strings.json contradict production; 75 of them by running it, among them: a refused disinfection switch-on is not "retried on every update" but written twice and then dropped for the cycle.

- Measured: 2 switch-on writes in 10 updates; with "mock.patch ON_ATTEMPTS_PER_BOOST to 100 (retry every update, as the text says)": 10
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py disinfection_retries`
- Cause: Texts kept from before a change of the code, or written for the default installation and shown on all.
- Fix: Correct each false sentence listed in LEDGER.tsv (and its copy in translations/en.json), or the code where the text is the intent: the disinfection retry, slab thermal mass and radiator rating that the plan ignores, the missing page name.

### D6-s2-02 hydronic-single-buffer.svg shows solid black boxes in the dashboard documentation (medium)

docs/img/model/hydronic-single-buffer.svg, embedded by docs/dashboard-card.md, paints 58 percent of its area black: none of the 21 classes it uses has a rule in its own style block.

- Measured: 58.1 percent; with "give it the style block of hydronic-two-tank.svg, in memory (--fix)": 0.0
- Command: `node dev/audit/rounds/round13/D6/s2/black_figure.cjs`
- Cause: The figure was written without the card styles that its two siblings carry inline.
- Fix: Render the three hydronic figures again with tests/setup_qa_render.mjs, and refuse a tracked SVG that uses a class without a rule.

### D6-s2-03 Ten tracked pictures show texts that the product or their generator no longer has (low)

docs/img/setup 02, 04, 06, 07 and 08 and docs/img/card/options-hot-water-by-day.png show older pages, and the four README how-it-works pictures name Tibber as the only price source; 04 still demands a throttling valve for the furnace and 07 says the maximum is priced like the minimum, both since reversed.

- Measured: 3 screens whose quoted sentence is gone (of 6 quoted); with "look up the sentence the page has now instead of the one pictured": 0
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py stale_setup_screens`
- Cause: Only the 18 pictures of pages.json are compared with the live pages; these are not.
- Fix: Take the six screenshots again, run make_readme_figures.py, and give them rows in a manifest as pages.json does for the card pages.

### D6-s2-04 EV blueprint says it subtracts the house draw; without a house meter it subtracts only the pump (medium)

charge_ev_from_grid_headroom.yaml promises headroom "minus the current house draw"; with no house meter the sensor subtracts the heat pump alone and offers 11.8 kW where 4.8 kW are free, and with a tariff but no fuse it stays unavailable outside the billing months.

- Measured: 11.8 kW offered, 20 A fuse, pump 2 kW, house 9 kW; with "set the whole-house meter to 9 kW": 4.8
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py headroom`
- Cause: The sensor falls back to the pump meter and names it only in an attribute the blueprint does not read.
- Fix: Say that a whole-house power meter is required, and check baseline_source in the condition.

### D6-s2-05 notifications.yaml: six statements its own payloads contradict (low)

notifications.yaml can tell the user that the house is below the minimum and above the floor in one message, and that "the saving includes heat from wood" in a month for which it states no saving.

- Measured: 1 messages naming a saving they did not state; with "a month with a stated saving (savings_sek 120, wood cost estimated)": 0
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py notification_texts`
- Cause: The branch tests saving_wood_cost, which is not_counted exactly when no saving is stated.
- Fix: Tie the wood sentence to a stated saving, drop or reword the coasting cause under an alert, add an entry filter input, and correct the two descriptions.

### D6-s2-06 notify_on_manual_plan.yaml notifies twice for one plan and not for some replacements (low)

notify_on_manual_plan.yaml promises one notification per override; after a reload the same override is announced again, and a replacement with the same expiry is never announced.

- Measured: 2 notifications for one override across a reload; with "refuse a previous state of unavailable (--fix)": 1
- Command: `PYTHONPATH=<jinja2+pyyaml> python3 dev/audit/rounds/round13/D6/s2/probe_blueprints.py`
- Cause: Only expires_at is compared, and an unavailable state carries none.
- Fix: Skip an unavailable previous state and compare the whole override, or reword the description.

### D6-s2-07 notify_wood_cheaper_window.yaml promises one follow-up and sends every one (low)

notify_wood_cheaper_window.yaml says "one more notification"; three replans with new windows send three, and a window already announced is announced again after it was gone once.

- Measured: 3 follow-ups in one day; with "stop after the first follow-up (--fix)": 1
- Command: `PYTHONPATH=<jinja2+pyyaml> python3 dev/audit/rounds/round13/D6/s2/probe_blueprints.py`
- Cause: The condition compares only with the state just before.
- Fix: Keep what was announced that day (a helper or last_triggered), or say that each replan can send one.

### D6-s2-08 services.yaml stops the what-if wood price at 10000, the action takes far more (low)

The simulate_plan form in services.yaml bounds wood_price_sek_m3 to 1 to 10000, while the action accepts 0, 20000 and 50000, prices that occur in currencies with large units. Its head comment also credits Home Assistant with a lookup of translations that the named function does not make.

- Measured: 3 of 3 prices outside the form bounds accepted; with "the action schema with the form bounds 1 to 10000, in memory": 0
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py service_wood_price`
- Cause: The options page scales its maximum by currency; the static form cannot.
- Fix: Raise the bound to the schema, or leave the maximum out.

### D6-s2-09 Two figures call a priced temperature floor guaranteed (low)

The hot water figure says the minimum is "guaranteed inside a frame" and the README figure says the plan is "subject to comfort floor"; with a pump too small the plan goes to 37.6 °C under a 45 °C minimum and the room under its floor.

- Measured: 37.6 °C, lowest tank temperature inside a frame; with "a 9 kW pump instead of 1 kW": 45.0
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py soft_floors`
- Cause: Both floors are shortfall prices in the objective.
- Fix: Write "aimed for inside a frame" and "comfort floor at a high price", then draw the figures again.

### D6-s2-10 chart-anatomy caption puts solar behind the price; the card paints it in front (low)

make_card_figures.mjs captions solar irradiance as "a relative curve behind the price"; in the drawn chart the solar path comes after the price path and covers it.

- Measured: 1 solar painted after the price (1 yes); with "chart-anatomy.svg drawn in a scratch copy by a card that paints its series in reverse (HPO_ANATOMY_SVG)": 0
- Command: `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py solar_paint_order`
- Cause: Both are step areas, painted in the order of SERIES_DEFS.
- Fix: Say "a relative curve over the price".

### The false sentences of strings.json

| where | sentence | what production does | shown by |
|---|---|---|---|
| config/step/building_describe/description | The answers set starting values only — the self-learning model refines them from how the house actually behaves. | Only the heat loss is refined; the thermal masses and the slab transfer stay as derived. | run |
| config/step/thermal/data_description/slab_thermal_mass | Heat stored per degree in whatever the heat is delivered through: the concrete slab of a floor-heated house — the buffer that lets the floor be switched off during price peaks — or, with radiators, the water and steel of | False for radiators: no slab node is built (zone_groups.py:412), so Slab floor thermal mass has no effect; verified, zone table identical for 0.2 and 20 kWh/K. | run |
| config/step/thermal/data_description/comfort_weight | The counterweight to the setting above, and the most effective knob you have. | Price weight moves the cost more over the offered ranges. | run |
| config/step/thermal/data_description/comfort_weight | Around 5 lets the house drift freely inside your allowed range for the biggest savings; 10 keeps it noticeably closer to target; 20 (the maximum) behaves almost like an ordinary thermostat. | At 20 the plan costs 36 percent of the thermostat baseline and sits 0.8 K off the target. | run |
| config/step/zones/data_description/lower_floor_thermal_mass | Heat stored per degree in the slab-heated lower floor. | The lower floor figure excludes the slab: slab heat is Slab floor thermal mass, a separate node (zone_groups.py:402; emitters.py:282). | code |
| config/step/zones/data_description/radiator_power_fraction | 0 means all heat goes to the floor slab, 1 means all of it goes to the radiators. | The value is the upper floor's share (thermal_model.py:490 field, zone_groups.py:393); radiators/slab holds only with radiators up and floor heating down (emitters.py:154), not e.g. with radiators on both floors. | run |
| config/step/zones/data_description/radiator_power_fraction | 0.4 means 40 percent to radiators. | Holds only with radiators upstairs and floor heating downstairs. | run |
| config/step/zones/data_description/solar_heat_gain_coefficient | 0.6 is typical for modern triple glazing. | Published values for modern low-e triple glazing are 0.37 (window) to 0.49 (glass); 0.6 is the high end. The action text of the same file says 0.3 for triple low-e. | code |
| config/step/dhw/data_description/dhw_setpoint | Before each hot water period the tank is brought to the temperature the expected hot water use needs, between Hot water temperature you need and this limit; it is filled higher than that only when storing extra cheap hea | Charges under the pump's minimum are raised to it (also dhw_charges.py:509), filling above the needed temperature with no cheap-heat reason. | run |
| config/step/user_sensors/data_description/floor_return_temp_entity | With a floor loop, a reading more than 12 K above the room is ignored and raises a repair notice; a loop set to radiators under Lower floor heating has no such limit once the thermal values are derived from the building  | Repair needs a 5 h median and is skipped for unblended tank water or unknown duty; radiator loops also keep the limit with zone groups or share 1.0 (slab_seed.py:62). | run |
| config/step/user_sensors/data_description/buffer_tank_temp_entity | When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. | Behind a throttling mixing valve the loss is never learned. | run |
| config/step/user_sensors/data_description/buffer_tank_temp_entity | With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads. | Combi with only the hot water probe still gets buffer level None (tank_levels run: buffer=None), so external_heat.py:520 gives no credit; the unless clause is false. | run |
| config/step/device_prefill/description | A heat pump device in this install can answer several of these settings from its own entities. | Quick setup opens this page whether or not a heat pump device exists. | run |
| config/step/assistant_setup/description | You review every value on the next step before anything is saved. | After the assistant step the next form is the device pre-fill page; the suggested values are reviewed on the quick setup form after it (af:686). | code |
| config/step/assistant_setup_ai_task/description | Home Assistant sends the text shown here and the description you type to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. | The description is cut to 200 characters without a word to the user. | run |
| config/step/assistant_setup_ai_task/data_description/assistant_notes | Free text added to the prompt above, for example floors, heated area, emitters. | The description is cut to 200 characters without a word to the user. | run |
| config/step/zone_groups/data_description/zone_pick | Nothing is saved until you choose to save the zones. | Minor: choosing Remove all zones also writes at once, without choosing Save the zones. | code |
| config/error/prefill_device_unreadable | Its integration has no mapping here yet, or none of its entities holds a value. | false part: setup wizard raises this whenever nothing is suggested (config_flow.py:2954-2961), so also for a mapped device whose values equal current or are out of range (config_flow.py:2331); edge case | run |
| config/error/prefill_device_unreadable | Leave the device empty to skip the pre-fill and continue setup; the Modbus package prefix route is on the options page, under Pre-fill from a heat pump device. | same text is options/error (strings.json:2389): there an empty device reads the Modbus prefix (config_flow.py:3963-3968), it does not skip the pre-fill or continue setup | code |
| exceptions/comfort_band_min_above_target/message | Contradictions in total: {count}. | "in total" is false on set_thermal_parameters: count covers only violations this call introduces, stored ones excluded (services.py:1214-1223, comfort_band.py:392) | code |
| exceptions/process_worker_timeout/message | The optimization worker gave no answer within {minutes} minutes and was restarted; the last plan stays in effect | always says 30 min, but ProcessWorkerTimeout is also raised after 60 s: job send stall (worker_pipe.py:120) or mid-reply stall (worker_pipe.py:143) | run |
| options/step/entities/sections/indoor/data_description/space_setpoint_entity | With Pump duty control at Control the optimizer writes it on every plan step, as Pump duty control describes, and turning Optimizer active off writes back the value it read before its first write. | a hand edit of the set-point during Control replaces the baseline, so off writes back the edit, not the value read before the first write | run |
| options/step/entities/sections/indoor/data_description/flow_min_lift_k | With Pump duty control at Control, the water set-point written at the plan's lowest power is the measured inlet water plus this: heat-pump return, buffer tank, floor return or valve outlet, and for a Return temperature e | with a power sensor (loop on by default) a running pump at lowest power gets controlled temp + offset + 1 K/kW, not inlet + lift; lift is also raised to a read start hysteresis (thermal_model.py:1900) | run |
| options/step/hot_water/sections/schedule/data_description/holiday_dhw_windows | Same grammar as the ordinary windows. | The holiday field is read only by parse_windows (thermal_model.py:164), which accepts and ignores day selectors, so the ordinary grammar's per-day times do not work there (all days get every range). | run |
| options/step/building/sections/valve/data_description/valve_outlet_temp_entity | In a house with two floors, answer both emitter questions on the building preset page too; without them nothing changes. | With two floors (not zone groups), manual/read valve and no emitter answers, the outlet-driven curve shift is still learned and planned (coordinator.py:4402, zone_physics.py:311); only the emitter learner is gated (emitters.py:439). | run |
| options/step/building/sections/wood/data_description/valve_outlet_temp_entity | Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads. | The hot-water-tank side is only tank_levels(...)[1], the buffer level (coordinator.py:3701), with no plan or fallback when not two-tank; a combi hot-water probe only seeds hot water, so no credit comes from it (and uniform/tank-in-tank ignore even a buffer sensor, tank_memory.py:137). | run |
| options/step/tuning/sections/risk/data_description/price_tiles_enabled | After each scheduled optimization, price one what-if tile — the comfort schedule one degree lower, one degree higher, and power capped at 75 %, in rotation, each averaged over 30 days. | Not every scheduled solve prices a tile: the power-cap turn returns None within 6 h of its last one (price_tiles.py:159-163), including its first turn. | run |
| options/step/building_preset/description | These are starting values only — the self-learning model refines them from how your house actually behaves, so they do not have to be exact. | Learning refines loss (and emitter, zone-ratio, COP, buffer, aperture figures) but never the preset thermal masses or slab transfer; publishes at thermal_learning.py:455-825, 1595 and sysid adopts only the loss scale (thermal_learning.py:464). | run |
| options/step/building_preset/sections/emitters/data_description/upper_radiators_size | Radiators give much more heat from hotter water, and the plan counts on it. | With no throttling valve (also combi, second source, mixed kinds, or nothing learned yet) every circuit gets bend 0.0 (emitters.py:498-509), so the plan does not count on the extra output. | run |
| options/step/thermal_model/description | The raw numbers behind the thermal model, otherwise only asked during setup. | Outlet limit, modulation, part-load loss, COP map, its defrost flag and COP learning exist only here. | run |
| options/step/thermal_model/data_description/compressor_modulation | Automatic decides from the mapped entities: a power switch plus a setpoint and no frequency entity counts as on/off, anything else as modulating. | Any power switch without a frequency entity counts as on/off, with or without a setpoint; legacy clamp_planned_levels also overrides Automatic. | code |
| options/step/learning/data_description/system_identification_enabled | The probe and the sweep drive the heat pump to the ends of its range for up to two and a half hours and pause hot water meanwhile. | A sweep does not pause hot water when the tank is below the pump hot water start temperature; it stands down and serves dhw. | code |
| options/step/entities_metering/sections/meters/data_description/heat_pump_heat_energy_entity | A meter that also counts hot water is split by the operating mode entity, by the time the pump spent heating the house and the tank; without one, or in a combined mode, an hour that heated the tank is not read as space h | without a mode reading, an unplanned tank charge with no tank thermometer (or a small rise) is read as space heating | run |
| options/step/entities_metering/sections/meters/data_description/heat_pump_power_source | Every learner trains on either; only metered heat over metered power is shown and graded as a measured COP. | a non-estimated COP sensor alone is a measured COP (cop_measured 1443-1447), not only metered heat over metered power | run |
| options/step/entities_metering/sections/flow/data_description/house_flow_meter_entity | With both house temperature sensors it gives the heat the radiators or floor actually received, which the house heat-loss learners read in place of the modelled delivery. | metered house heat replaces modelled delivery only behind a throttling mixing valve; on unvalved layouts it is ignored | run |
| options/step/entities_pump/data_description/no_cooling_circuit | Off, a cooling mode is left alone and raises a repair. | the repair is raised only once heat is asked for; an idle cooling mode raises none | run |
| options/step/entities_pump/data_description/pump_duty_mode | Control writes the operating mode above (hot water only on hot-water-only steps, heating only on space-heating-only steps, unchanged on idle steps (except when space heating alone is blocked and a hot-water tank is enabl | (1) a both step can be heating first once learned; (2) for a Return set-point the not-in-charge target is 35 or curve minus 5 K (pump_arbiter.py:809,415) | run |
| options/step/entities_pump/data_description/pump_duty_mode | A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors), unless the room is already at its planned temperature. | minor: also no cap while a Comfort/Boost manual pin holds space off, even with the room below plan | run |
| options/step/entities_pump/data_description/pump_duty_mode | Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on inside a silent window and off outside one. | a boost or Boost mode turns the switch off inside a silent window | run |
| options/step/entities_pump/data_description/pump_duty_mode | While Optimizer active is on, any change to those entities the optimizer did not make is written back at once; turn Optimizer active off to change the pump by hand. | changing the mode to cooling by hand is not written back (also nothing written during a fault hold or switch off) | run |
| options/step/entities_pump/data_description/heat_pump_fault_text_entities | Any text other than OK, normal or an idle word is recorded as a code, whatever the entity is, so pick a fault description rather than a status sensor. | also not recorded: none, no fault, off/false/no/0, and heating/running/active (inputs.py:1081), which are not idle words | run |
| options/step/entities_pump/data_description/heat_pump_supply_temp_entity | On its own the learned offset is recorded only. | Not recorded only: curve_flow_temp adds the learned bias without the toggle (thermal_model.py:2870, pushed at coordinator.py:3367), and duty control writes it as the not-in-charge flow set-point (pump_arbiter.py:810-812). | run |
| options/step/hot_water_tank/sections/disinfection/data_description/dhw_disinfection_mode | Observe reads the switch and never writes it. | Observe reaches release(), which writes turn_off to an owned switch left on from control mode (disinfection.py:228); _write has no mode check. | run |
| options/step/hot_water_tank/sections/disinfection/data_description/dhw_disinfection_switch_entity | In observe mode its state is only read; in control mode the integration turns it on when a disinfection cycle starts and off when that cycle ends. | Observe mode is not read-only: a switch still owned from control mode is turned off after the change to observe (legionella.py:645). | run |
| options/step/hot_water_tank/sections/heavy_days/data_description/dhw_quantile_targets_enabled | Needs a tank temperature sensor, configured hot water time frames, and a couple of weeks of evidence. | No couple-of-weeks gate: any count > 0 takes effect (dhw_learning.py:935), weight 1/8 per event, full at 8; tank sensor and time frames are needed. | run |
| options/step/grid_connection/data_description/peak_guard_enabled | Watches the power meter live and, when the current metering window is projected to set a new billed peak, holds back what it can for the rest of that window: electric hot water when the plan heats water, and a nudge down | Not for the rest of the window: two readings back under the line release it mid-window; the hot-water hold also only applies at the next solve (coordinator.py:4027). | run |
| options/step/learning_features/sections/model/data_description/capacity_curve_enabled | This learns how much heat the pump has actually delivered at each outdoor temperature and plans within it, so a cold-snap plan stops promising output the machine has never produced. | An outdoor bucket with fewer than 5 near-nameplate samples (typically a cold snap) is not capped, so the plan can still promise output never produced there. | run |
| options/step/learning_features/sections/model/data_description/internal_gains_learning_enabled | This learns a per-hour profile from dark-hour prediction errors, bounded between 0 and 3 times the configured value with no pull back toward it. | There is no configured value: no setting or config key sets internal_gains, so the bounds are fixed 0 to 0.9 kW (fabric_learning.py:277,310); 0 floor and no pull-back agree. | code |
| options/step/modbus_prefill/data_description/prefill_offer | When on, setting up a new entry offers this page if a heat-pump device added to this install can fill any of these settings. | Any registry device (config_flow.py:2892) with one resolved role triggers the offer; it need not be a heat pump nor fill anything (config_flow.py:2958 can then report nothing to suggest). | code |
| options/error/freq_control_needs_modulating | Keep the frequency mode on observe, or set Compressor runs below min power, under House and heating system, to modulating. | No page or section is called House and heating system. | run |
| options/error/prefill_nothing_suggested | There is nothing to suggest from that source: no entity it maps holds a value, or every value is already set here. | a held value that is out of the field's range (or a window with equal ends / schedule off, modbus_prefill.py:213,229) is dropped and shows this text though it is neither unreadable nor already set | run |
| options/error/pv_forecast_no_unit | That forecast series has no recognised power or energy unit (W, kW, MW, mW, Wh, kWh or MWh). | a kWh/Wh/MWh series with forecast_kind "sample" gets this "no recognised unit" refusal (pv_forecast.py:279-281) although the unit is recognised | run |
| selector/setup_check_reason/options/heat_loss_typed | the heat loss is typed in, not taken from the building answers | A heat loss nobody typed is reported as typed in. | run |
| issues/no_plan_after_start/description | {name} has not finished its first plan {minutes} minutes after it started, so the heat pump follows its own heating curve. | only stop=True keys (pump power switch) are restored at an HA stop, so after a restart a written setpoint/curve offset stays until the first plan instead of the pump's own curve (fresh install: true) | run |
| issues/solve_failures/description | The last {count} optimization runs failed, so the integration is still showing — and until recently acting on — a plan computed at {last_success}. | notice rises at the 3rd failure (~3 intervals) but the plan is acted on until 90 min, so below a 30-min interval it is still being acted on, not "until recently" | run |
| issues/pump_mode_unreadable_heat/description | The last mode it reported was "Heating", and until now the plan was still being held to what that mode can deliver. | Under pump duty control a last mode 'Heating' is the arbiter's own (arbiter_record.py:246) and dhw_blocked/space_blocked ignore it (pump_signals.py:360,365), so the plan was not held to it; true only without duty control. | run |
| issues/pump_mode_unreadable_dhw/description | The last mode it reported was "Hot water only", and until now the plan was still being held to what that mode can deliver. | Under pump duty control a last mode 'Hot water only' is the arbiter's own (arbiter_record.py:246) and dhw_blocked/space_blocked ignore it (pump_signals.py:360,365), so the plan was not held to it; true only without duty control. | run |
| issues/pump_mode_unreadable_heatdhw/description | The last mode it reported was "Heating and hot water", and until now the plan was still being held to what that mode can deliver. | Under pump duty control a last mode 'Heating and hot water' is the arbiter's own (arbiter_record.py:246) and dhw_blocked/space_blocked ignore it (pump_signals.py:360,365), so the plan was not held to it; true only without duty control. | run |
| issues/dhw_disinfection_write_failed/description | The write is retried on every update, and this notice clears itself as soon as one goes through. | A refused switch-on is written twice per cycle, then not again until the cycle ends. | run |
| issues/dhw_legionella_overdue/description | The cycle is tried again about a day after each try that falls short, or after a whole interval where the tank stopped warming; a separate notice says what ended the last one. | A limit shortfall waits a whole interval though the tank did not merely stall, cut-off retries at once, and silent-probe, unhonoured and hand ends raise no separate notice. | run |
| issues/dhw_legionella_overdue/description | Where off windows leave the pump no unbroken stretch long enough to hold the temperature, no cycle is planned until one opens: shorten the off windows. | Placement drops the cycle only when no step at all is free of the off window; no unbroken hold-length stretch is required (hold_steps is used only by shows_a_cycle). | run |
| issues/dhw_legionella_off_step/description | The anti-legionella cycle is set to {legionella_temp} °C, but the hot water set-point only takes steps of {step}, and the cycle never writes above the temperature you chose, so it writes {written} °C. | 'Never writes above the temperature you chose' is false: free disinfection adds sensor-step headroom (legionella.py:755) to the written cycle temperature. | run |
| issues/dhw_legionella_off_step/description | That is too far below {legionella_temp} °C for the cycle to count as a disinfection: it still runs, nothing is credited, and it is retried about a day later, or only after a whole anti-legionella interval if no tank temp | With a probe, a held cycle whose tank parks at the written value ends 'stopped' and stalled, so it waits a whole interval, not about a day. | run |
| issues/dhw_legionella_above_setpoint/description | That is allowed and nothing is wrong: every {interval_days} days the tank is taken up to {legionella_temp} °C for the cycle, and the rest of the time it is never charged above {setpoint} °C. | On a combi store the everyday cap is raised above the set-point to meet the tap minimum, so it can be charged above it. | run |
| issues/comfort_band_contradiction/description | Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. | A target outside min..max leaves the solver band (floor, max_temp) satisfiable, so no permanent violation follows (comfort_band.py:336-355). | run |
| issues/pump_fault_hold/title | The heat pump reports a fault; the plan is suspended | Only the writing stops; the plan is still made, as the Fault hold text says. | code |
| issues/pump_mode_cooling_cool/description | Cooling is left to you: while the mode reads cooling, the optimizer does not switch the pump on or off and does not change its mode or set-points, so the pump makes no heat for the house. | under a full block (set_boost block, channel all) the link writes OFF while the mode reads cooling (boost.py:1243) and ON again at its end (boost.py:1249), so "does not switch the pump on or off" is false; otherwise supply_hold.py:223 holds both | run |
| issues/scenario_external_offer/fix_flow/error/price_entity_no_series | Choose a price sensor from a price integration such as Nord Pool, with today's and tomorrow's prices. | This fix flow accepts only ha-nuclear-whatif entities (selector too), so a Nord Pool sensor is refused. | code |
| issues/setup_check_outlet_limit/description | {sensors}: the pump ends its hot water runs before the tank reaches the set-point it was given, and its hottest water is then {value} each time. | value is the maximum run top (setup_check.py:256) and only 4 of up to 12 runs need be within 1 K of it, so it is not the hottest water "each time" | run |
| entity/sensor/plan_narrative/state/preheat_weather | Pre-heating before colder weather | Wind or rain without a fall in temperature reads the same (resembles the open D6-s6-05). | code |
| entity/sensor/plan_optimization_score/name | Plan Optimization Score | It is the mean of house, machine and operation grades, not a score of the plan. | code |
| entity/sensor/learning_model_status/state_attributes/pump_max_power_reason/state/not_below_configured | Configured: the measured maximum agrees with it | Also chosen when the measured maximum is far above the configured one, which does not agree with it. | code |
| entity/sensor/hybrid_source/state/active | Active | Active means the source is planned somewhere in the horizon, not that it runs. | code |
| services/run_optimization/description | This fetches the electricity prices and weather forecast, then recomputes the optimal heat pump schedule for the next 24 hours, actuates it and publishes it, the same run as the Optimize Now button, using predictive MPC  | in off, comfort or boost mode the new plan is solved (solve_gate.py:523) but the refresh actuates the fixed-mode action, or nothing when off, so it is not actuated; 24 h horizon is optimizer.py:2671 | run |
| services/set_away/fields/return_time/description | Omit to leave the stored time. | with active: false an omitted return_time does not leave the stored time, it is cleared | run |
| services/set_boost/fields/block/description | A single channel is its switch's two-hour block; channel all with a duration (15 to 480 minutes) or extend blocks space heating, cooling and hot water together. | Channel all with extend only lengthens blocks already live and blocks nothing when none runs (set_block: extending=active and extend is not None). | run |
| services/set_mode/fields/mode/description | Available modes: - auto: Full MPC optimization with predictive weather anticipation (recommended) - comfort: Maintain comfort temperature, ignore price optimization - economy: Lets the plan take the house up to 1.5 °C be | Other modes hold, but searched the fixed row, pump_arbiter duty code and every reader of action setpoint and found nothing regulating the room to a comfort temperature in comfort mode (fixed 70 % power, setpoint is target_temp). | run |
| services/set_thermal_parameters/fields/house_thermal_mass/description | Roughly 0.02 kWh/°C per m² of heated area for a timber house; heavy floors are counted under slab_thermal_mass instead. | Timber fast mass is 0.020/m², but for a one-zone radiator house the heavy floor is counted under house_thermal_mass, not slab_thermal_mass. | run |
| services/set_thermal_parameters/fields/radiator_power_fraction/description | Fraction of heat pump output going to radiators (upper floor). | The value is the upper floor's share whatever emitter it has; with floor heating upstairs it is not the radiator share. | run |
| services/set_thermal_parameters/fields/radiator_power_fraction/description | 0.0 = all floor heating, 1.0 = all radiators. | With both floor emitters answered, a stored 0.0 or 1.0 is replaced by the upper floor's area share on load (presets.setup_floors, thermal_model.py:1200). | run |
| services/set_thermal_parameters/fields/buffer_cooling_rate/description | Learned automatically when a buffer tank temperature sensor is configured; setting it here reseeds the learned value and resets the sample count. | With a throttling mixing valve the buffer rate is never learned, even with a sensor (reset and sample count part holds). | run |
| services/set_thermal_parameters/fields/dhw_schedule_enabled/description | When off, hot water is required around the clock. | Per-weekday override (and holiday) windows still apply with the schedule off, so those days are not around the clock. | run |
| services/set_thermal_parameters/fields/dhw_windows/description | Leave empty to derive them from the learned usage profile. | Leaving the field out keeps the stored frames; only an explicit empty string clears them, and learned frames then apply only with the schedule on (dhw_planner.py:416). | run |
| services/set_thermal_parameters/fields/quiet_silent_windows/description | Where a control can hold them (a switch as the capacity-limited entity, or the heat pump's own night schedule), the plan caps electrical power inside them at the pump's measured silent-mode ceiling, or else at the silent | A measured ceiling below 60 % of nameplate is raised to 60 %, so the cap is not the measured figure. | run |
| services/set_thermal_parameters/fields/quiet_off_windows/description | "weekend 23:00-07:00". | Example parses; on the default hot water windows it would be refused for overlapping 06:00-07:00. | run |
| services/set_thermal_parameters/fields/silent_mode_power_fraction/description | The fraction of nameplate electrical power the heat pump keeps inside a silent window, 0.6 to 1.0 (a lower value is refused); a measured silent-mode ceiling, where the pump exposes one, takes its place. | A measured ceiling below 60 % does not take the fraction's place as measured; it is raised to 60 % (range part holds). | run |
| services/simulate_plan/fields/dhw_windows/description | An empty string simulates having no windows configured: the plan then uses windows learned from your hot water use, or the whole day when the hot water schedule is off. | Only the main spec is emptied; per-weekday override and holiday windows still apply on top (dhw_planner.py:91). | run |
| services/apply_schedule/fields/dhw_setpoint/description | Tank temperature the plan heats toward. | The setpoint is only the upper clip (dhw_planner.py:887); the plan heats toward what expected draw needs, and strings.json:218 itself calls it a limit, not a target. | run |
| services/apply_schedule/fields/target_temperature/description | Indoor temperature the plan holds. | The plan holds the day/night comfort temperatures (optimizer.py:2838-2842), not target_temperature, which is the thermostat/reference figure (strings.json:82). | run |
| services/restore_learned_snapshot/description | Roll every learner back to the most recent weekly snapshot that was captured while all inputs were healthy and prediction accuracy was in band. | "All inputs" is false: snapshot health checks only indoor, outdoor and power readings (plus pump/external-heat freeze conditions), not e.g. tank probes. | run |
| services/restore_learned_snapshot/description | Nothing is lost permanently: learning simply continues from the restored point. | Restore overwrites and saves the learners with no snapshot of the current state first (coordinator.py:6782), so learning since the snapshot is lost. | run |

## Non-findings

- Every label of the setup and options pages belongs to a field, section or menu entry that production shows, and every shown field has a label: unlabelled_fields=0; no label unit differs from its field (`PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/labels.py`)
- The curve correction creeps at most 0.6 degrees in a week and returns at once after a miss: 0.6 K; 0.0 K (`PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py curve_weekly_creep`)
- The plan sensor publishes floor_breach_causes: 1 (`PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py breach_attribute`)
- The Frost hold help is shown under its fields; the copy under Room temperatures is unused: 2 of 2 fields with help (`PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py frost_help_hidden`)
- The 18 card pictures of pages.json match the live card: 18 of 18 structures equal; all browser checks passed (`HPO_PAGES_OUT=<dir> node tests/card_browser.mjs`)
- The three model figures are what their generator draws: 3 of 3 identical (`python3 docs/img/model/make_model_figures.py (scratch copy)`)
- The links of manifest.json and the blueprints answer: 8 of 8: 200 (`curl -sIL`)
- The wood blueprint is silent when its sensor returns from unavailable, and the manual plan blueprint when a solve releases slots: 0; 1 in all (`PYTHONPATH=<jinja2+pyyaml> python3 dev/audit/rounds/round13/D6/s2/probe_blueprints.py`)
- strings.json and translations/en.json are the same text: 0 of 2378 leaves differ (`leaf compare`)
- Quoted deciding code is live code, not a comment or docstring: 2286 quotes, 0 bad (`python3 dev/audit/rounds/round13/D6/s2/check.py dev/audit/rounds/round13/D6/s2/evidence/*.tsv`)

## Harnesses

- dev/audit/rounds/round13/D6/s2/build_ledger.py
- dev/audit/rounds/round13/D6/s2/unitmap.py
- dev/audit/rounds/round13/D6/s2/labels.py
- dev/audit/rounds/round13/D6/s2/check.py
- dev/audit/rounds/round13/D6/s2/probes.py
- dev/audit/rounds/round13/D6/s2/probes_b.py
- dev/audit/rounds/round13/D6/s2/probes_c.py
- dev/audit/rounds/round13/D6/s2/probes_d.py
- dev/audit/rounds/round13/D6/s2/probe_blueprints.py
- dev/audit/rounds/round13/D6/s2/black_figure.cjs

probe_blueprints.py and the notification probe need jinja2 and pyyaml on PYTHONPATH; the others need nothing beyond the gate environment.

## Not finished

- D6.M2: host blocked (www.daikin.eu): the yearly write limit in ab2e8a469d
- D6.M2: custom_components/heatpump_optimizer/services.yaml#b2198ae84e: obstacle: hassfest is not in the Home Assistant package on PyPI, and its repository is outside this session
- D6.M2: custom_components/heatpump_optimizer/services.yaml#8acb3a7ffb: obstacle: rests on hassfest, which is not in the Home Assistant package on PyPI
- D6.M2: custom_components/heatpump_optimizer/strings.json#45889e57ec: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#e4307f3436: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#bec1e06873: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#705d073eea: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#45889e57ec.1: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#e4307f3436.1: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#bec1e06873.1: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#705d073eea.1: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#2deca6724c: obstacle: the meaning of register value 7 is the pump maker's; no published register list was found
- D6.M2: custom_components/heatpump_optimizer/strings.json#f163589128: obstacle: the alarm registers belong to an external package that is not in the tree
- D6.M2: custom_components/heatpump_optimizer/strings.json#75576a060c: obstacle: the 600 s limit is described in pull requests of the SHI integrations, the 0.5 K and the silent discard are not; the maker's manual was not found
- D6.M2: custom_components/heatpump_optimizer/strings.json#e4065bf364: obstacle: the maker's SHI manual was not found in two searches; no source gives the ±5 K correction
- D6.M2: custom_components/heatpump_optimizer/strings.json#e4065bf364.1: obstacle: the maker's SHI manual was not found in two searches; no source gives the ±5 K correction
- D6.M2: custom_components/heatpump_optimizer/strings.json#5c4fea7997: obstacle: no Swedish company billing 15-minute peaks was found in two searches, nor a register that excludes one
- D6.M2: custom_components/heatpump_optimizer/strings.json#45889e57ec.2: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#f1281b2c6e: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#e4307f3436.2: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#bec1e06873.2: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#705d073eea.2: obstacle: concerns other makers' integrations and firmware; no source states it for "many" of them
- D6.M2: custom_components/heatpump_optimizer/strings.json#2deca6724c.1: obstacle: the meaning of register value 7 is the pump maker's; no published register list was found
- D6.M2: custom_components/heatpump_optimizer/strings.json#f163589128.1: obstacle: the alarm registers belong to an external package that is not in the tree
- D6.M2: custom_components/heatpump_optimizer/strings.json#b147736704: obstacle: makers differ (Grant runs it independent of the mode, others do not); nothing counts "many"
- D6.M2: custom_components/heatpump_optimizer/strings.json#3b60954eba: obstacle: 3 to 9 K is a house measurement; no data of a real loop is in the tree
- D6.M2: docs/img/card/make_card_figures.mjs#0d9ee93123: obstacle: needs a recorded error history of a real house; the tree has none

## How far the rows reach

- 2919 of 3740 true rows rest on the deciding statement found in live code (check.py), not on running it; 16 of the 91 false sentences of strings.json rest on reading as well.
- Rows marked no-claim hold no fact that code, data or a page can falsify: instructions, definitions of the user's own hardware, general physics and judgements without a measure.
- The install levels of check_scopes.py --population were run only where a probe names one (valve, emitters, combi store, duty control); other install-dependent rows rest on the code path.
- Solver-based probes use one or two houses and one price day each.
- The banner was compared by eye: its generator needs five font files that are not on this box.

## Leads

- custom_components/heatpump_optimizer/disinfection.py DisinfectionSwitch.turn_on: After two refused switch-ons the pump's disinfection program is not asked for again in that cycle, while the notice says it is retried on every update.
- custom_components/heatpump_optimizer/zone_groups.py zone_table: Slab floor thermal mass has no effect in a radiator house: plans are identical at 0.2 and 20 kWh/°C (probes_c.py p_2786fb5a5f), yet the presets derive it and the page offers it.
- custom_components/heatpump_optimizer/emitters.py radiator bend: The radiator rating changes nothing without a throttling valve and learned evidence: 3 kW and 30 kW give the same plan.
- custom_components/heatpump_optimizer/tank_memory.py tank_levels: On a combi store with only the hot water probe a fire earns no credit.
- custom_components/heatpump_optimizer/coordinator.py PROCESS_REPLY_TIMEOUT_S: A worker stall found after 60 s is reported as no answer within 30 minutes.
- custom_components/heatpump_optimizer/coordinator.py _fixed_mode_action: Comfort mode commands 3.5 kW at a room of 15 and of 28 °C alike.
- docs/dashboard-card.md hydronic-single-buffer.svg: Embeds the black figure of D6-s2-02.

## Exposure

docs/dashboard-card.md, docs/configuration.md and README.md, only for the lines that embed a figure of these cells. Comments in product and test code name issue numbers. No earlier report was opened. Two web searches on heat pump makers listed titles and short extracts of pull requests of this repository (3356, 3433, 1141, 1588, 4343); none was opened and no row rests on them.
