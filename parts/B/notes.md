universe=1558 examined=1558

Seat D6-s1, part B, docs/configuration.md at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. All harnesses are under
/tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partB/h/ and run from the worktree root with
PYTHONPATH=tests/hastub. Perturbations ran in /home/user/wt-B, reverted after each (`git status --short` is empty).

Method: I read every one of the 1558 units (1555 sentences, 3 code blocks) in document order, lines 1-2016.
- The settings-table rows (409 rows, about 1050 units) go through `tables.py`. It maps each row to its option key by the strings.json label under the page heading (config or options step). It then compares Default with the registry default, `_Computed` or const `DEFAULT_*`, compares the Range min-max and 'N steps' with the production widget config (`_OPTION_FIELDS` widgets, `_ByHass` resolved with a stub hass), and with `--domains` compares the entity domains. With `--coverage` it lists any registry field that no row documents.
- The prose units were checked one by one against the deciding constant or code path. The groups and their numbers are below.
- Findings: 5 (findings.jsonl), covering 67 false units (54 + 8 + 2 + 2 + 1).

## Non-findings: claims that held

### Settings tables, mechanical (tables.py, --verbose, --coverage, --domains)
- Defaults: all 409 mapped rows match the production default. The default/range mismatch count is 0; every one of the 54 mismatches is a step row (finding 1). This covers select defaults (price source Tibber, solar Weather entity, mixing valve none, pump duty Off, freq Observe, meter sources auto, two-zone Automatic, combi Internal coil, heat-curve kind Offset, DSO None, grid fee None, scenario Template/Flat, wood Mixed/Packed, room source None/Both, After saving Menu, factory reset scope 'Settings and learned values', capacity window 60 = hourly). Numeric defaults match too, including compressor rated starts 100 000.
- Ranges: every 'a-b' range in the file equals the widget min/max. That includes `_ByHass` widgets (grid fee 0-5, contract 0-10, scenario flat 0-10, offset -10-10, replacement cost 0-100000, wood price 0-10000, hybrid cost 0-10) and the questionnaire (area 20-1000).
- Slider steps: 22 slider rows with a stated step match, e.g. L1513 0-120/5, L1262 15-360/15, L1256 50-3000/50.
- Coverage: `RESULT undocumented_option_fields=0`. Every options-registry field has a doc row, and every config-step strings field is documented.
- Entity domains: 0 doc-only domains except L721 (finding 5). Several rows understate what the picker accepts, which is true as a subset: L748-750 say 'a binary sensor' where the filter is binary_sensor/switch/input_boolean/sensor; L720 says 'an energy sensor' where the filter also takes number/input_number; L729 lists 4 flow units where `const.FLOW_UNIT_TO_KG_S` takes 8.
- Select choice labels match strings.json selector options: mixing valve, two-zone, compressor modulation, combi type, room source kinds and zones, DSO product labels incl. 'Ellevio — villa effekt (to 2026-05-31)', scenario source/template, wood type/packing, freq/pump-duty/disinfection modes, space set-point unit, building structure/era/foundation/emitter, reset scope.
- Harness artefact rows: L356 (After saving) is checked by hand: default `AFTER_SAVE_MENU`, choices menu/close (config_flow.py:1082). L1345 ('The six questionnaire fields') is checked by hand: `_questionnaire_fields` is shared by building_describe and building_preset.

### Setup wizard (setup_rows.py, driving async_step_*)
- 52 of 55 setup rows are rendered fields. The rendered key lists are temperature 7, thermal 10, zones 12, dhw 12, weather 2, building_extras 3, building_describe 6.
- Menu wording at config_flow.py:2960: four answers plus the AI Task one, and Quick setup is offered only when not yet taken.
- Basics screen: token validation; a network failure maps to cannot_connect (2744-2750). The name default is 'Heat Pump Optimizer'. The device name is fixed 'Heat Pump Optimizer' (coordinator.py:4294). The token field always shows (1218). Weather is Required.
- Quick setup: FIELD_QUESTIONS has 5 questions. SHIPPED_ANSWERS turns only hot water on. The buffer is 500 L (`QUICK_SETUP_BUFFER_VOLUME`). A lone top probe reads 5 °C colder (external_heat.py:94). Questionnaire defaults are timber_slab, 1980_2005, slab, 140 m², radiators, floor.
- COP-loss bound: `_partload_errors` uses `partload_derate_limit`. 4/9 = 0.44 and 1/6 = 0.17.
- DHW: the minimum sits at least 5 °C below the setpoint (`DHW_MIN_TEMP_SETPOINT_MARGIN`). A window must be at least 15 min (`dhw_schedule.MIN_WINDOW_MINUTES`). The AI Task limit is 60 s (`assistant_flow.AI_TASK_TIMEOUT_SECONDS`).
- Review screen 'All 84 entities': `entcount.py` drives each platform's real async_setup_entry and gives RESULT entities=84 (62 sensor, 6 binary_sensor, 7 button, 7 switch, 1 climate, 1 datetime).

### Options menu (menu_shape.py)
- 29 pages, 7 first-level entries and 6 groups all match. Each page-overview label matches a `_MENU_NODES` label.
- 'label [key]: value' text format: settings_index.py:262.
- Tibber token re-validated only when changed: config_flow.py:3678-3684.

### Behavioural constants in the prose (each checked against the named production symbol)
- On/off switch minimum run and pause are 10 min (runs.MIN_RUN/MIN_PAUSE). Fault hold starts after 10 min (fault_hold.FAULT_HOLD_AFTER).
- Fault text allows 1-4 entities (FAULT_TEXT_ENTITIES_MAX). The fault log keeps 200 episodes (fault_log.EPISODES_MAX).
- 'estimat' id mark (const.ESTIMATE_ID_MARK).
- Flow meter: no-flow threshold 0.02 kg/s (flow_meter.MIN_RUN_FLOW_KG_S); house-flow unit list = FLOW_UNIT_TO_KG_S.
- Heat energy meter units Wh/kWh/MWh.
- Frequency control: at most one write per 300 s, 3 divergence ticks (freq_control).
- Frost hold clears 1 K above (frost_hold.CLEAR_K).
- Flow set-points (pump_arbiter): 25 °C flow gate, 30 °C DHW gate, 55 °C ceiling, 35 °C hold, 5 K return offset, 20 s echo grace, 90/30 min lease below -10 °C, 5 min retry.
- Power feedback: 3 min window, 5 min start hold, 0.2 K/min rate, 10 % deadband, 0.3 K below inlet.
- Duty switch: 3 min stop window, prior +5 (PRIOR_N = N_ON = 5; 3/8 check), 2 days, 14-day half-life.
- Split: 5 min minimum share (duty_legs.SPLIT_MIN_MINUTES). Boost: 8 h maximum, 15 min minimum.
- Duty ledger: 0.5 °C tank rise, 2 min edge, the 11 verdict names = duty_ledger.VERDICTS.
- Rooms: at most 32 rooms. Lift: 1 °C cap, 0.25 °C/h, 0.2 °C deadband. History: 30 min period, 14 days, 144 pairs = 3 days, saved every 12 rows = 6 h.
- Combi presets 0.85/30, 0.95/150, 0.75/0 (COMBI_TANK_PRESETS). Legionella force at or below 3 L. 51.2 °C example correct.
- Buffer room sensor stale after 6 h. Hybrid cost entity stale after 26 h.
- Room-source presets (room_source._PRESETS) match every number in L1309/L1321-1322.
- Supply bias: 15 K below, 75 °C maximum (flow_lift).
- COP map: 2-16 points, -40..40 outdoor, 20..80 supply, COP 1-10 (cop_law).
- Disinfection: 10 s write timeout, 30 min lost-switch window, 20 min hold, 12 h boost cap.
- PV forecast: 8 entities, 1440 min staleness, W/kW/MW/mW units.
- Learning features:
  - outage recovery: 2 h, 45 min
  - open window: 1 °C, floor 15
  - snow: 0.5 × for 2 days
  - capacity floor: 0.6
  - aperture: 0.3-2
  - confidence cap: 0.8
  - price tiles: 30 days, the three tile names
  - sweep: 5 levels
- On/off start price 0.1 (optimizer.CLAMPED_DEFAULT_START_PRICE).
- Economy mode: 1.5 K, 15 °C floor.
- Fee: 10 per kWh rate cap (grid_fee.IMPLAUSIBLE_FEE_SEK_PER_KWH).
- Assistant: at most 12 suggestions, 12 kB cap, 300 s staging.
- Manual plan expires after 20 h by default.
- Debug collection: 15 min self-test budget, 8 MiB inline cap.
- Plan horizon 24 h.

### Services (svc_dump.py over services.SERVICE_SCHEMA_* and async_register_services)
- 18 services in total. 10 are admin, and the admin list matches name for name. 14 take entry_id: optional on 13, required on factory_reset.
- Return columns match supports_response.
- Field counts: set_thermal_parameters has 31 fields plus entry_id, simulate_plan 19, apply_schedule 10 plus entry_id. Every set_thermal_parameters range in L1860-1877 equals its vol.Range.
- set_boost: duration and extend are exclusive, channel all is accepted.
- assign_entity: 38 keys (topology.ASSIGNABLE_KEYS), and the doc list is the same set. manual_setpoint 0-30.
- Layout catalog requirements = const.topology_layout_valid.

### Links
- md_anchors.py: RESULT links=70 unresolved=0. These are internal and relative links plus anchors, with GitHub slug rules. Null control: renaming '### Hot water' makes 7 unresolved.

## Coverage gaps
- 3 external links were not reached, because the brief forbids reading GitHub: github.com/tvofi/esphome-heating-monitor, github.com/tvofi/tuya_heat_pump, and the PR 3372 comment.
- Luxtronik / ha-luxtronik-shi controller facts were not verifiable from this repository: inputs 10103/10104/10107, parameters 979/87, 600 s drop, 30 s polling, error 816. The same goes for the GCHV register addresses in the pre-fill table, which come from an external package, and the 'about 27 sensors, 11 to 17 MB' write-volume estimate.
- Long behavioural paragraphs were checked to the level of their constants and the deciding branch, not by a full replay of every conditional: Pump duty control (L771-1134), the mode select (L1136-1195), disinfection switch control (L1502) and the room-source learner prose (L1309).
- 'described once here rather than twenty-four times below' (L343): not settled. 25 pages save, and the assistant's first page shows no After-saving field, so 24 is plausible but was not measured.

## Leads (outside my cell; no harness)
- D5: docs/configuration.md:716 repeats a phrase ('predicted cost gets a real counterpart, predicted cost gets a real counterpart').
