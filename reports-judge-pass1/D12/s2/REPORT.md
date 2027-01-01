# D12-s2, round 13: generalization, steps M2 and M4

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Linux x86_64, 4 vCPU, Python 3.14.7 (stub), real Home Assistant 2025.6.0 on 3.13 and 2026.12.4 on 3.14.

## Method

Two sessions of this seat; part 2 went on with the levels part 1 left open and re-ran none of its measurements but the ledger read.

A whole house is built from any subset of the axes (`plantlib.py`): every sensor has a state in the declared unit, Tibber and Open-Meteo answer on a scripted HTTP session, and the install goes through the real `async_setup_entry`, one solving refresh and every platform's entities.

- `cells.py` draws a seeded pairwise array from the enumerator's own cells and asserts each install.
- `levels.py` switches every level alone on two base houses.
- `realha.py` runs the package in a real core of each declared version; `card.mjs` and `blueprints.py` use the entities those installs published.
- `witness_*.py` with `witnesslib.py` are the asserting scripts behind `generality.tsv`. Their house gives a reading to every entity the entry maps, the one the read switches in included, as a house with that sensor would; without that, a switched-in entity is only a missing one. They solve in the calling process, production's own fallback, so that no solver outlives a re-run.

## Coverage

`python3 -I tools/audit/enumerate.py d12-cells --pairs`: 28671 lines; 28628 examined; not reached: 42 levels and 1 pair.

Ledger read: `RESULT read=generality universe=28671 examined=2349 levels=198 pairs=2151 reached-only=0`

Every pair but one ran inside a whole install (cells.py: 70 installs drawn by a seeded pairwise generator, 27948 pairs; realha.py: the pairs with a Home Assistant version, in real 2025.6.0 and 2026.12.4). The remaining pair names two Home Assistant versions, which one install cannot run. Levels are counted only by product_reads.py generality on generality.tsv: RESULT read=generality universe=28671 examined=2349 levels=198 pairs=2151 reached-only=0. Every level not counted was still run and asserted in cells.py and levels.py; the read prints no witness for it (no observable: operation mode, units, language, tank, house size, versions). The building and combi levels are witnessed through production's own save-time derivation, which the options form runs. C6 and C7 name versions the baseline no longer declares; both were run in real Home Assistant all the same: 2026.11.1 loaded 16 of 16 installs with 0 error records, 2025.2.0 (below the declared floor 2025.6.0) loaded 0 of 16, refused in setup because async_register_admin_service there takes no supports_response. The declared 2025.6.0 and 2026.12.4: 32 of 32 loaded, planned and unloaded. Surfaces: card.mjs and blueprints.py on those installs' entities. Part 2: the ledger read now counts 198 levels (RESULT read=generality universe=28671 examined=2349 levels=198 pairs=2151 reached-only=0). Added: both levels of the heating-start hysteresis (witness_start_lift*.py: a warm hot-water tank and 18.9 degC indoors put the pump on a heating step below full power, where the sensor raises the written set-point from 36 to 39 degC; part 1's 96-pair probe charged hot water at that hour and was blind), and layouts no_valve and two_tank_4way (witness_stale_*.py: the layout stored before the valve or the wood probe changed, which production folds back to a derived one).

| not reached | obstacle |
|---|---|
| `level CONF_PV_FORECAST_ENTITIES=absent` | tried on a PV house: the read writes the sensor as a bare string, which production parses to an empty list (ledger_reach.py: inert_list_levels=1, 0 when written as a list), so the switched run equals the unswitched one; finding D12-s2-05 |
| `level energy_unit=MWh` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level energy_unit=Wh` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level energy_unit=kWh` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=L/h` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=L/min` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=L/s` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=kg/h` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=kg/min` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=kg/s` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=m³/h` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level flow_unit=m³/s` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level ha_version_floor=2025.6.0` | tried: 16 real installs of this version, all loaded and planned; the read has no observable for a version (ledger_reach.py), finding D12-s2-05 |
| `level ha_version_typed=2026.12.4` | tried: 16 real installs of this version, all loaded and planned; the read has no observable for a version (ledger_reach.py), finding D12-s2-05 |
| `level house_size=default` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level house_size=max` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level house_size=min` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level language=da` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level language=de` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level language=en` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level language=fi` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level language=nb` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level language=sv` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level operation_mode=auto` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level operation_mode=boost` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level operation_mode=comfort` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level operation_mode=economy` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level operation_mode=off` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level power_unit=MW` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level power_unit=W` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level power_unit=kW` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level power_unit=mW` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level tank_volume=default` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level tank_volume=max` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level tank_volume=min` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=C` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=F` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=K` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=degC` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=degF` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=°C` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `level temperature_unit=°F` | tried: run and asserted in cells.py and levels.py; the read has no observable for this axis (ledger_reach.py: 41 of 240 levels), so no script can make it count, finding D12-s2-05 |
| `pair ha_version_floor=2025.6.0 & ha_version_typed=2026.12.4` | one install runs one Home Assistant version; every other pair of each version was run in real Home Assistant |

## Findings

### D12-s2-01 (high): A house the pump cannot hold is shown a false negative saving, down to -44 % on equal energy

On a house colder than its pump can hold, plan and reference thermostat buy the same 120 kWh, yet the published saving is -14.65 to -43.86 % instead of 0.

- Mechanism: _compute_baseline_power starts the reference from _thermostat_held_state, a house steadily held at the target, while the plan starts from the measured house. When the pump cannot reach the held state the reference carries heat into the day that this pump could never have stored, and _settle_horizon books the difference against the plan as deferred energy; _start_gap_cost does not undo it. A second seam errs the other way: _baseline_dhw_economics adds the reference tank's power on top of a space schedule already at heat_pump_max_power, so the reference buys up to 7.41 kWh a day that the pump cannot draw.
- Number: {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/saturated.py", "harness_path": "dev/audit/rounds/round13/D12/s2/saturated.py", "value": -27.91, "unit": "%", "baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "machine": "Linux x86_64, 4 vCPU, Python 3.14.7", "cpu_or_wall": "n/a", "contention_note": "other runs of this seat on the box; the number is a count or a deterministic model output, no timing: mean published savings_percentage over the six grid cells where plan and reference buy the same energy", "tolerance": "+-5 %", "load1": 4.01, "thread_factor": 1.0}
- Perturbation: in memory, _thermostat_held_state returns the measured state it was given (arm measured_start); second: heat_pump_max_power 5 -> 14 kW -> 0.00 to 1.52 % (measured start); at least 5.31 % at 14 kW
- Null control: -70.54 to -10.82 % (flat prices: nothing can be shifted, so the honest saving is about 0; the false loss is larger there, which places it in the reference and not in price shifting)
- Property: The reference the published saving is measured against must be a day the configured pump could have run: its starting heat reachable with that pump, and its space plus hot-water power within heat_pump_max_power at every step. A plan that buys the same schedule as the reference publishes a saving of 0.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/saturated.py  (cells with equal energy and saving != 0, and reference_over_pump_dhw_max > 0)`
- Fix scope: Start the reference from a state its pump can hold (the measured state where the held one is unreachable) and bound the reference's space plus hot-water power by the pump, in optimizer.py and dhw_planner.py; a test that equal schedules publish 0.

### D12-s2-02 (medium): Live grid fee saved without its sensor: no price, 0.00 booked for real energy, and nothing says why

With grid_fee_mode=entity and the sensor slot empty, the form reports no error, current_price is unknown, the plan leaves the fee out, 2.8 kWh is booked at 0.00, and no surface names the missing sensor.

- Mechanism: live_price_errors returns no error when the slot is empty, record_secondary records only a mapped sensor, and _with_current_fee turns an unknown fee into an unknown price; fee_vector falls back to the fixed fee, so the plan is solved on the energy price alone.
- Number: {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/fee_entity.py", "harness_path": "dev/audit/rounds/round13/D12/s2/fee_entity.py", "value": 0, "unit": "count", "baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "machine": "Linux x86_64, 4 vCPU, Python 3.14.7", "cpu_or_wall": "count", "contention_note": "other runs of this seat on the box; the number is a count or a deterministic model output, no timing: entity_empty_told: form errors + problem inputs + repair notices + warnings + input health not ok", "tolerance": "exact", "load1": 8.06, "thread_factor": 1.0}
- Perturbation: fill the same slot with an unavailable sensor (arm entity_dead): same outputs, but now told -> 2
- Null control: 4.62 SEK booked, price published (grid_fee_mode=none on the same house and meter)
- Property: A feature switch whose own text requires a sensor is either refused at save without it, or the running integration names the missing sensor on a surface the user sees.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/switches.py  (every RESULT silent_<switch>=1; at the baseline grid_fee_entity, valve_smart_write, mold_guard)`
- Fix scope: Refuse the empty slot at save as frequency control and disinfection already do, and record an empty required slot in input health for installs already saved so.

### D12-s2-03 (medium): A Tibber account whose first home has no subscription never sets up, though another home has prices

When the first home in the Tibber answer has no current subscription and the second has one, setup fails on every attempt with 'Price feed covers no step at now'; the same account with the homes swapped plans normally.

- Mechanism: prices_from_tibber_payload reads homes[0] only and returns an empty list when its currentSubscription is null; the coordinator then reports missing coverage. The token check asks only for the viewer's name, so the form accepts the account, and no option picks a home.
- Number: {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/sources.py", "harness_path": "dev/audit/rounds/round13/D12/s2/sources.py", "value": 0, "unit": "bool", "baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "machine": "Linux x86_64, 4 vCPU, Python 3.14.7", "cpu_or_wall": "count", "contention_note": "other runs of this seat on the box; the number is a count or a deterministic model output, no timing: homes_subscribed_second_planned", "tolerance": "exact", "load1": 7.71, "thread_factor": 1.0}
- Perturbation: swap the two homes in the scripted answer (homes_subscribed_first) -> 1
- Null control: 1 (single-home account (homes_single_planned))
- Property: An account with a live Tibber subscription on any home yields prices, or setup names the home problem; the order of homes in the answer decides nothing silently.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/sources.py  (every homes_* arm with a live subscription and planned=0)`
- Fix scope: Use the homes that carry a subscription, let the user choose when there are several, and name the case of none.

### D12-s2-04 (high): Two floors behind a mixing valve, one with two kinds of emitter: every solve crashes and no plan is ever made

A two-zone house with any mixing valve mode on, where at least one floor lists two emitter kinds, gets no plan: every solve raises 'operands could not be broadcast together', in 20 of 20 installs.

- Mechanism: emitter_circuits returns one circuit per listed emitter (3 or 4), while valve_store._zone_balance, reached through _settled_groups and _nzone_steady, combines them with one value per zone (2). The one-zone and the valveless paths do not reach it.
- Number: {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/emitters_multi.py", "harness_path": "dev/audit/rounds/round13/D12/s2/emitters_multi.py", "value": 20, "unit": "count", "baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "machine": "Linux x86_64, 4 vCPU, Python 3.14.7", "cpu_or_wall": "count", "contention_note": "other runs of this seat on the box; the number is a count or a deterministic model output, no timing: installs without a plan of the 20 two-kind installs behind a valve", "tolerance": "exact", "load1": 3.86, "thread_factor": 1.0}
- Perturbation: list one emitter kind per floor instead of two, same house, valve and weather -> 0
- Null control: 0 of 31 (one kind per floor (0 of 18), the same lists with no valve (0 of 10), in one zone or with no list (0 of 3))
- Property: Every emitter list the options form accepts solves in every valve mode and zone layout: per-circuit and per-zone arrays are never combined without the circuit-to-zone map.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/emitters_multi.py  (every two-kind cell with planned=0; RESULT two_kinds_<valve>_unplanned)`
- Fix scope: Fold circuits to zones in valve_store's steady-state balance by the circuit's own zone, and add a two-kind, two-zone, valve install to the solve tests.

### D12-s2-05 (low): The generality ledger can never count 42 of its 240 levels, whatever a seat runs

product_reads.py generality has no observable for 41 of the 240 declared levels (operation mode, four unit axes, language, tank volume, house size, both version axes), and it switches the PV forecast list in as a bare string, which production reads as no sensor; so its count stops at 198 although every one of those levels was run.

- Mechanism: observables() knows only OPTION_KEYS, PROFILE_AXES and CONF_ presence axes and answers "no witness" for the rest; switch_of writes UNHELD_ENTITY as a string for every presence axis, and entry_config._entities returns an empty tuple for a string.
- Number: {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/ledger_reach.py", "harness_path": "dev/audit/rounds/round13/D12/s2/ledger_reach.py", "value": 41, "unit": "count", "baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "machine": "Linux x86_64, 4 vCPU, Python 3.14.7", "cpu_or_wall": "count", "contention_note": "a count, no timing: unobservable; inert_list_levels=1 beside it", "tolerance": "exact", "load1": 2.02, "thread_factor": 1.0}
- Perturbation: in memory, OPTION_KEYS gains a key for operation_mode (41 -> 36); the switched-in PV forecast sensor written as a list instead of a string (inert_list_levels 1 -> 0) -> 36
- Control: 4 of 5 (distinct delivered outputs over the five operation modes on one house: the axis the read calls unobservable does show in the stub)
- Property: Every level of the ledger's universe has a switch that can change a run, or is not in the universe the ledger is measured against; a switched-in value has the type its slot is read as.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/ledger_reach.py  (the axes it prints, and the list under inert_list_levels)`
- Fix scope: Give the option-like axes (operation mode, language, sizes) their keys and the unit axes a state switch in product_reads.py, run the version axes elsewhere or take them out of this ledger's universe, and switch list slots in as lists.

## Non-findings

- Setup, plan, payload, entities, readings and writes hold on every install of the pairwise array, apart from finding 02 (emitter lists are not an axis of the enumerator; finding 04 came from the ledger's directed installs): 70 installs, 15 failing, all of them the undisclosed fee of D12-s2-02; pairs 27948. Perturbed read (--break): 10 of 10 fail (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/cells.py --cells <pairs> --out <jsonl>`)
- Units, language and price source change nothing in the plan (same facts, other spelling): 478 installs; largest plan change 0.899 kW, on one bare house read in F, where rounding the reading moves the solver to a neighbouring plan costing 0.05 SEK more; 0 to 0.004 kW elsewhere. A mislabelled power unit makes 4 of 10 installs fail (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/levels.py --cells <cells> --out <jsonl>`)
- The shipped package loads, plans and unloads in real Home Assistant 2025.6.0 and 2026.12.4: 32 of 32 installs loaded, 0 error records, 238 levels in each version. A failing price answer (--drop-price) turns the Tibber install to setup_retry (`<venv>/bin/python dev/audit/rounds/round13/D12/s2/realha.py --cells <pairs> --out <jsonl>`)
- Tibber and Open-Meteo failures are named, and Open-Meteo's never stop the plan: Tibber 500, 401, connect error, API error, no home, no token: setup refused by name (401 starts reauthentication); quarter-hour query refused: hourly fallback plans; Open-Meteo 500, connect error, API error: plan published, one warning (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/sources.py`)
- The recorded real house, the recorded hot-water-only house and the golden installs (null control, coord_all_features among them) work, whole and with each mapped sensor dropped: 39 installs, 0 failing, 1 refused by name (price entity dropped from an entity-priced house); perturbed read: 8 of 8 fail (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/known_installs.py`)
- The card finds and draws the plan on real installs: 32 installs, 6 languages: 0 threw, 0 empty, 0 without a plan entity; with both plan sensors removed the not-found notice appears on 16 of 32 (the other 16: see leads) (`node dev/audit/rounds/round13/D12/s2/card.mjs <states>`)
- The five blueprints validate and their default entities exist in both versions: 0 of 5 failing, 0 default entities absent, in 2025.6.0 and 2026.12.4; with an input renamed 5 of 5 fail (`<venv>/bin/python dev/audit/rounds/round13/D12/s2/blueprints.py --states <states>`)
- Identical inputs give the identical plan (a lead disproved: two plans for one install came from the stub's Store, which outlives an install under a shared entry id): 1 distinct plan of 12, and 1 of 8 serially (`CELLS=<cells> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/repeat.py bare 12 4`)
- An entity-priced install without its price entity is refused by name: ConfigEntryNotReady: Price entity is empty (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/cells.py --cells <pairs> --out <jsonl>`)
- The heating-start hysteresis sensor works: it raises the written flow set-point on a heating step (part 1 reported no effect; that was a harness gap, its grid charged hot water at the traced hour): an 8 K sensor against none: 39 against 36 degC in the second cycle, 45 against 43.5 in the third; both levels witnessed (`python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s2/generality.tsv --repo . --jobs 1  (rows witness_start_lift.py, witness_start_lift_empty.py)`)
- A layout stored before the valve or the wood probe changed is folded back to one the plant allows and still gives a working plan: 2 of 2 installs pass every check; both levels witnessed by the ledger read (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/witness_stale_no_valve.py ; the same with witness_stale_two_tank.py`)
- The package loads and plans in Home Assistant 2026.11.1, and does not load in 2025.2.0, so the declared floor 2025.6.0 rightly shuts it out: 2026.11.1: 16 of 16 loaded, 0 with error records; 2025.2.0: 0 of 16 loaded (async_register_admin_service has no supports_response there) (`<venv of that version>/bin/python dev/audit/rounds/round13/D12/s2/realha.py --cells <pairs> --out <jsonl>`)

## Leads

- unknown: `custom_components/heatpump_optimizer/emitters.py` `still_fans`: In a one-zone house heated only by fan convectors behind a valve, a fan sensor reading off takes the circuit to 0.0 kW/K, yet the plan changes by 0.0000 kW in every step (emitters_multi.py --fans, 4 pairs): the fan sensor changes nothing the plan does. For the feature-effect seat.
- unknown: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` `diagnose`: With both plan sensors removed from the state machine (as when a user disables them), the card names the missing entity on 16 of 32 real installs and shows no notice on the other 16 (card.mjs --drop-plan; e.g. 2025.6.0 install 1, da). Cause not looked into. For the card seat.
- unknown: `custom_components/heatpump_optimizer/optimizer.py` `HeatPumpOptimizer.optimize`: One install of the array (two-zone, smart_write valve, on/off compressor, wood coil, 1.0 kW/K house, capacity tariff and fuse guard on) needed 586 696 work units and 153 s for a single solve on this 4-vCPU box (provisional); a Raspberry-Pi-class host takes a multiple. For the CPU seat.
- unknown: `custom_components/heatpump_optimizer/optimizer.py` `HeatPumpOptimizer.optimize`: A 1e-7 K change of the outdoor reading (F rounding) moved a bare house to a different plan, up to 0.9 kW in a step at 0.16 % higher cost. For the price-optimality seat.

## Not finished

Both steps: the 43 cells tabled under Coverage, each with its obstacle.

## Exposure

dev/audit/config/bugclasses.json was printed to choose class_guess; it lists earlier findings' ids per class. No earlier report, register or GitHub record was opened.

## Harnesses

- `dev/audit/rounds/round13/D12/s2/baseline_cap.py`
- `dev/audit/rounds/round13/D12/s2/blueprints.py`
- `dev/audit/rounds/round13/D12/s2/card.mjs`
- `dev/audit/rounds/round13/D12/s2/cells.py`
- `dev/audit/rounds/round13/D12/s2/emitters_multi.py`
- `dev/audit/rounds/round13/D12/s2/fee_entity.py`
- `dev/audit/rounds/round13/D12/s2/inert_probe.py`
- `dev/audit/rounds/round13/D12/s2/known_installs.py`
- `dev/audit/rounds/round13/D12/s2/ledger_reach.py`
- `dev/audit/rounds/round13/D12/s2/levels.py`
- `dev/audit/rounds/round13/D12/s2/plantlib.py`
- `dev/audit/rounds/round13/D12/s2/realha.py`
- `dev/audit/rounds/round13/D12/s2/repeat.py`
- `dev/audit/rounds/round13/D12/s2/saturated.py`
- `dev/audit/rounds/round13/D12/s2/sources.py`
- `dev/audit/rounds/round13/D12/s2/switches.py`
- `dev/audit/rounds/round13/D12/s2/witness_auto_zone.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_100.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_108.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_110.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_114.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_121.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_129.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_135.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_136.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_137.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_147.py`
- `dev/audit/rounds/round13/D12/s2/witness_bare_148.py`
- `dev/audit/rounds/round13/D12/s2/witness_blind.py`
- `dev/audit/rounds/round13/D12/s2/witness_curve_offset.py`
- `dev/audit/rounds/round13/D12/s2/witness_curve_persistent.py`
- `dev/audit/rounds/round13/D12/s2/witness_direct_slab.py`
- `dev/audit/rounds/round13/D12/s2/witness_displace_offset.py`
- `dev/audit/rounds/round13/D12/s2/witness_displace_persistent.py`
- `dev/audit/rounds/round13/D12/s2/witness_fan_lower.py`
- `dev/audit/rounds/round13/D12/s2/witness_fan_lower_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_fan_upper.py`
- `dev/audit/rounds/round13/D12/s2/witness_fan_upper_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_holds_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_holds_mapped.py`
- `dev/audit/rounds/round13/D12/s2/witness_holiday_only.py`
- `dev/audit/rounds/round13/D12/s2/witness_hybrid_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_limits.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_100.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_114.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_121.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_129.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_130.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_133.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_135.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_136.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_140.py`
- `dev/audit/rounds/round13/D12/s2/witness_mapped_147.py`
- `dev/audit/rounds/round13/D12/s2/witness_price_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_rooms_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_rooms_flags.py`
- `dev/audit/rounds/round13/D12/s2/witness_rooms_surface_a.py`
- `dev/audit/rounds/round13/D12/s2/witness_rooms_surface_b.py`
- `dev/audit/rounds/round13/D12/s2/witness_saved_0.py`
- `dev/audit/rounds/round13/D12/s2/witness_saved_1.py`
- `dev/audit/rounds/round13/D12/s2/witness_saved_2.py`
- `dev/audit/rounds/round13/D12/s2/witness_saved_3.py`
- `dev/audit/rounds/round13/D12/s2/witness_saved_4.py`
- `dev/audit/rounds/round13/D12/s2/witness_stale_no_valve.py`
- `dev/audit/rounds/round13/D12/s2/witness_stale_two_tank.py`
- `dev/audit/rounds/round13/D12/s2/witness_start_lift.py`
- `dev/audit/rounds/round13/D12/s2/witness_start_lift_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_switch_only.py`
- `dev/audit/rounds/round13/D12/s2/witness_two_masses.py`
- `dev/audit/rounds/round13/D12/s2/witness_water_flow.py`
- `dev/audit/rounds/round13/D12/s2/witness_water_flow_control.py`
- `dev/audit/rounds/round13/D12/s2/witness_water_limits.py`
- `dev/audit/rounds/round13/D12/s2/witness_water_limits_empty.py`
- `dev/audit/rounds/round13/D12/s2/witness_water_return.py`
- `dev/audit/rounds/round13/D12/s2/witnesslib.py`
