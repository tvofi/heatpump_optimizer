# D6-s3, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`, box B3. 39 files: `translations/en.json`, the modules j to p, `tools/policy/platform_antigravity.md`.

| step | universe | examined | not reached |
|---|---|---|---|
| D6.M1 | 4177 | 4177 | 0 |
| D6.M2 | 4177 | 4126 | 51 |
| D6.M3 | 4177 | 4177 | 0 |

## Method

Every unit has a row in `LEDGER.tsv`. Read-only helper agents located the deciding line for each distinct sentence (`located/HELPER.md`, `rows/`); the seat read each claim beside that line and judged it. Every sentence that looked wrong was then driven in production (`ui_claims.py`). A row is `false` only where the delivered value contradicts the sentence on a state the sentence covers.

`build_ledger.py` re-reads each deciding line; with the quotes shuffled among the rows, 2344 fail to resolve, against 0 as recorded.

Part 2 took up the 86 rows part 1 left undecided. Driving production (`more_claims.py`, `combi_grid.py`) and web searches decided 33 of them, 8 false and 25 true. Two are instructions, now no-claim rows. The other 51 stay undecided.

## Findings

### D6-s3-01 (low, hygiene) en.json: 28 sentences say something the code, when driven, does not do

28 distinct sentences of en.json (38 ledger rows with repeats) state a condition, scope, count or place that production contradicts on a reachable state.

Measured: 28 sentences; 26 under `--perturb` (In memory (--perturb): room_source.refusal accepts any probe, and prices_from_entity_attributes stops reporting a published series as absent). Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/ui_claims.py`.

- "Choose at least one sensor or switch for this room heat source" -- [room_source:refusal] stove with a power sensor chosen: {'room_source_a_kind': 'room_source_needs_input'}; with a surface sensor: {}
- "After each scheduled optimization, price one what-if tile" -- [price_tiles:take] 8 of 12 half-hourly optimizations priced a tile
- "Frozen: saved mode cannot be modelled on this layout while the switch is on and the source" -- [hybrid_source:_freeze_reason] the same text while availability is ['manual', 'stale', 'unknown']
- "heavy floors are counted under slab_thermal_mass instead" -- [presets:derive] one-zone radiator house, 100 m2: {'timber_slab': (7.5, 0.2), 'masonry': (12.5, 0.2)} kWh/K as (house, slab)
- "Same grammar as the ordinary windows." -- [thermal_model:_holiday_dhw_windows] ordinary field Mon [(6.0, 8.5)] Sun [(8.0, 9.5)]; holiday field [(6.0, 9.5)] on every day
- "Home Assistant sends the text shown here and the description you type to the AI Task entit" -- [assistant:_sanitize_reason] 599 characters typed, 200 sent
- "unless the buffer is a combi tank whose hot water probe reads" -- [tank_memory:tank_levels] combi store, hot-water probe 50 C, no buffer probe: heat-pump side [None, None]
- "a fire earns no credit unless a combi tank's hot water probe reads" -- [tank_memory:tank_levels] combi store, hot-water probe 50 C, no buffer probe: heat-pump side [None, None]
- "a power switch plus a setpoint and no frequency entity counts as on/off, anything else as " -- [thermal_model:duty_cycle_realizable] power switch with no set-point: modulating=False; nothing mapped: modulating=True
- "its hottest water is then {value} each time" -- [setup_check:outlet_limit] raised with 55.0 C though 8 of 12 runs ended at 45 C
- "One sensor is chosen for two different waters" -- [setup_check:same_sensor] raised for roles [('indoor', 'outdoor')]: room air and outdoor air
- "only while that schedule has a day set" -- [modbus_prefill:infer] day bits 0xfe; register 1 (no day bit) suggests '06:00-08:00', register 0 None
- "not from a reading of your unit - so check them." -- [modbus_prefill:infer] entity reads 48.0 / 52.0, suggestion [48.0, 52.0]
- "under House and heating system, to modulating" -- [config_flow:_MENU_NODES] no page among 40 menu nodes, and no label, has that name
- "the price entity publishes no today/tomorrow series." -- [price_model:prices_from_entity_attributes] raw_today published with one implausible row: Price entity published no today/tomorrow series
- "the comfort floor rises by exactly that expected error" -- [coordinator:_confidence_margins] expected error 0.6 C, trust 0.5, floor rise 0.300 C
- "Configured: the measured maximum agrees with it" -- [draw_range:solve_band] configured 4 kW; reason by measured maximum: {3.0: 'measured_below_configured', 4.0: 'not_below_configured', 8.0: 'not_below_configured'}
- "The write is retried on every update" -- [disinfection:DisinfectionSwitch.turn_on] 2 writes in 10 updates of one cycle
- "The anti-legionella cycle was due {overdue_days} day(s) ago" -- [legionella:LegionellaGuard.check_mode_block] hours overdue -> days stated: {1.0: 1, 25.0: 2, 49.0: 3}
- "no cycle is planned until one opens" -- [dhw_charges:place_legionella_step] longest free run one 15-min step: cycle placed at step 92
- "the integration learns how fast the buffer tank loses heat instead of relying on the confi" -- [thermal_learning:ThermalLearning.async_learn_buffer] folds of one quiet hour by valve mode: {'none': 1, 'manual': 0}
- "Only these two are reset:" -- [thermal_learning:ThermalLearning.async_reset] loss ratios reset: ['lower floor', 'attic']
- "On its own the learned offset is recorded only." -- [pump_arbiter / thermal_model:curve_flow_temp] supply curve at -5 C with offset 0 / 4 K, pricing off: [24.34285714285714, 28.34285714285714]; written through pump_arbiter._flow_target
- "Find a setting searches every page." -- [settings_index:index] 233 settings listed over 23 of 31 pages; of the zones page: 0
- "Every setting on the settings pages and its current value" -- [settings_index:index] 233 settings listed over 23 of 31 pages; of the zones page: 0
- "gave no answer within {minutes} minutes and was restarted" -- [coordinator:_run_in_process] ProcessWorkerTimeout: starts 1 (the job's own), kills 1, worker running afterwards: False
- "Off, hot-water runs record no measured COP." -- [thermal_model:InstallCapability.cop_measured] COP sensor covering hot water, this switch off: hot-water run measured=True (24 of 432 installs, capability_grid.py)
- "The heat pump reports a fault; the plan is suspended" -- [fault_hold:gate] while the hold stands the plan's switch-on passes (True), only its switch-off is withheld (None); en.json's fault_hold text: the plan keeps being made

Fix scope: Correct the sentences in strings.json and en.json and their translations; for room_source_needs_input the alternative is to accept or name the sensor the kind needs.

### D6-s3-02 (low, hygiene) price_model.py reports a published price series as not published when every row was dropped

prices_from_entity_attributes returns "Price entity published no today/tomorrow series" for an entity whose raw_today was published and whose rows were all refused.

Measured: 1 sentences; 0 under `--perturb` (In memory (--perturb): the function returns no failure for a published series). Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/ui_claims.py`.

- "Price entity published no today/tomorrow series" -- [price_model:prices_from_entity_attributes] raw_today published with one implausible row: Price entity published no today/tomorrow series

Fix scope: Give the all-rows-dropped branch its own message and failure class.

### D6-s3-03 (low, hygiene) optimizer.py logs "Buffer cap tightened N step(s)" with the refused steps, not the tightened ones

With four refused steps of which one cap is lowered, _tighten_buffer_caps logs 4 steps tightened.

Measured: 1 sentences; 0 under `--perturb` (In memory (--perturb): np.count_nonzero in optimizer returns the one lowered step). Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/ui_claims.py`.

- "Buffer cap tightened %d step(s); re-solving" -- [optimizer:_tighten_buffer_caps] log says 4 tightened, 1 lowered

Fix scope: Count the caps that were lowered.

### D6-s3-04 (low, hygiene) platform_antigravity.md names the wrong source for a generated skill and claims to be the only place

The orchestrator SKILL.md header says it is generated from orchestrator.md, but it changes only with this file; and Antigravity text is also hard-coded in agy_sync_from_claude.py.

Measured: 2 sentences; 1 under `--perturb` (In memory (--perturb): render_policy_rules_skill returns no text of its own). Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/ui_claims.py`.

- "AUTO-GENERATED from {ref}:dev/governance/roles/orchestrator.md." -- [agy_sync_from_claude:compute_targets] SKILL.md changes with orchestrator.md: False; with the platform file's section: True
- "Hand-written, and the only place they are." -- [agy_sync_from_claude:compute_targets] Antigravity text generated with the platform file's sections emptied: {'skills/hpo-policy-rules/SKILL.md': ['Synced from `REF`. Claude Code loads these lazily via `.claude/rules/*.md` path globs; in ']}

Fix scope: Name platform_antigravity.md as the source in the generated header, and move the hard-coded sentence into this file.

### D6-s3-05 (low, hygiene) en.json: four pieces of settings advice disagree with the program or with the makers' sheets

Four distinct sentences of en.json (8 ledger rows with repeats) give advice that the model contradicts: the defaults suit a well-insulated house, an air-to-water COP of 3 to 4 is typical, 0.3 is typical for triple glazing, and comfort weight is the most effective setting.

Measured: 4 sentences; 2 under `--perturb` (In memory (--perturb): the default heat loss becomes the building table's figure for a house built after 2005, and the COP reference point moves to -7 C). Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/more_claims.py`.

- "Default values work for a typical well-insulated Scandinavian house with slab floor heatin" -- [presets:derive] default 0.150 kW/K on the default 140 m2; the building table gives {'pre_1960': 0.217, '1960_1980': 0.161, '1980_2005': 0.112, 'post_2005': 0.077, 'low_energy': 0.049}; leakier than ['1980_2005', 'post_2005']
- "Check the data sheet; 3 to 4 is typical for air-to-water, 4 to 5 for ground source." -- [thermal_model:ThermalModel._cop_law] the setting is the COP at 7 C air / 35 C water (model returns it there: True); 9 of 9 makers' A7/W35 figures lie outside 3 to 4: 4.48 to 5.72
- "Typical values: 0.3 (triple low-e) to 0.8 (single clear)." -- [thermal_model:ThermalModel.compute_solar_gain] the settings page calls 0.6 typical of the same glazing; gain at 500 W/m2 2.10 kW against 1.05 kW
- "The counterweight to the setting above, and the most effective knob you have." -- [optimizer:HeatPumpOptimizer.optimize] swept over its offered range, this setting moves the day's cost most in 1 of 10 price and weather cells and the mean room most in 0; median spread (cost, K): {'comfort_weight': (9.4, 1.13), 'price_weight': (14.2, 1.26), 'comfort_temp_day+night': (6.0, 1.58)}

Flat-price cells are among the ten of the last line; with any one cell dropped the setting is the strongest in at most 1 of 9. The COP figures are quoted from search results (Bosch, Panasonic, Stiebel Eltron, Bulex, Wolf, Viessmann, a KEYMARK example, a sheet on camdocs.camden.gov.uk), not from opened sheets. For glazing, published figures for triple units run from 0.25 to 0.64, so the fault is the disagreement of the two texts.

Fix scope: Lower the default heat loss or describe the house it fits; say that the COP field means air at 7 C and water at 35 C and give the range for it; give one glazing range in both texts; drop "the most effective knob you have". Same in strings.json and the translations.

## Non-findings

- text_ledger.py check --plant refuses a skipped unit and finds none: unrowed=0 orphan=0 malformed=0 plant_refused=1 (`python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round13/D6/s3/LEDGER.tsv --plant --seat D6-s3 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`)
- Six meter-dependent sentence rules hold on every one of 432 installs (power, heat, COP sensor and their flags): 0 violations each; the seventh is the heat_meter_sees_dhw sentence of D6-s3-01 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/capability_grid.py`)
- 2549 claim rows agree with their deciding line, experiment or source: rows_true=2549 anchor_missing=0; control with the quotes shuffled among rows (--control): 2344 missing (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/build_ledger.py dev/audit/rounds/round13/D6/s3/ui_claims.log dev/audit/rounds/round13/D6/s3/more_claims.log`)
- Disproved lead: the learned internal-gains ceiling exceeds 3 times the configured value below 0.05 kW: default 0.3 kW is the only value; ceiling is exactly 3 times (`config_flow._F and const have no internal_gains setting`)
- Disproved lead: solve_failures says "until recently acting on" while the plan is still followed: 3 failures at the default 30 min interval = 90 min = the stale limit (`coordinator constants`)
- Physical or outcome sentences hold when the model or solver is driven (mass, loss, zones, sun, snow, comfort weight, evening coast, ...): 13 of 13 hold (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/physics.py`)
- known open D6-s6-05 still reproduces: 1: steps tagged before colder weather at a constant 0 C with rising wind (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/known_open.py`)
- known open D6-s6-11 still reproduces: 1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/known_open.py`)
- With the staleness limit off a dead indoor sensor corrupts the learned heat loss, and a restart keeps it, as en.json says: scale 1.064 to 1.346 in one day, healthy 1.068, limit on 1.089; equal after a restart (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/more_claims.py flatline`)
- A lower night temperature saves money, as en.json says: 0.0 to 12.4 % over ten price and weather cells; 0.0 in the three where the pump runs at full power (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/more_claims.py night`)
- Six more sentences hold when driven or timed (stale reading, exchanger, response time, insight switch, loop seed, busy computer): 6 of 6 hold; the busy-computer wall is provisional (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/more_claims.py dead_battery exchanger dwell insight loop_warm cpu`)
- Not reproduced, not disproved: hard cold keeps a combi store's due cycle from completing: 0 of 24 installs in the plan; the harness has no real plant behind the plan, so the two rows stay undecided (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/combi_grid.py`)

## Not finished

- D6.M2: 51 claim rows stay undecided: behaviour of third-party devices, opinions, sensor placement, sources on GitHub (barred to this dimension) or antigravity.google (cannot be opened here), and the orchestrator host's state directory and plugin install. LEDGER.tsv names the obstacle for each.
- D6.M2: Of the 2549 true rows most rest on the deciding line of code, located by read-only helper agents and read by the seat beside the sentence; they were not each driven. Where a sentence leaves out a condition but states nothing false, the row says so under [limits: ...].
- D6.M2: Meter-dependent claims ran on every combination of the meter levels; the other axes of --population (28425 pairs) were used only where a claim names them.

## Leads

- D6-s2: `custom_components/heatpump_optimizer/strings.json`: strings.json carries every en.json sentence of D6-s3-01 verbatim
- D6-s2: `custom_components/heatpump_optimizer/strings.json`: strings.json is the source text of the four en.json sentences of D6-s3-05

## Exposure

Read: the known-open list in the seat brief. Public web pages were searched for market and vendor claims; two search results listed GitHub pages, none was opened there except a documentation file of the P1P2MQTT project fetched from raw.githubusercontent.com, which holds no record of this repository. The docs/ tree, this repository on GitHub and earlier reports were not read. Part 2: web searches only; the pages themselves could not be opened from this box. One search result quoted pull requests of this repository on GitHub (the Luxtronik search); none was opened and no row rests on them.

## Harnesses

- `dev/audit/rounds/round13/D6/s3/ui_claims.py`
- `dev/audit/rounds/round13/D6/s3/physics.py`
- `dev/audit/rounds/round13/D6/s3/capability_grid.py`
- `dev/audit/rounds/round13/D6/s3/build_ledger.py`
- `dev/audit/rounds/round13/D6/s3/known_open.py`
- `dev/audit/rounds/round13/D6/s3/more_claims.py`
- `dev/audit/rounds/round13/D6/s3/combi_grid.py`
