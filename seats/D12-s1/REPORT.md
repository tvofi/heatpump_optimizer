# D12-s1, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Steps D12.M1 and D12.M6. cloud container, 4 vCPU, Linux 6.18. Counts only, so box load does not matter.

## Method

The 165 accepted whole houses of tests/generality_matrix.py cover every pair a user can configure. Each ran through the real `_async_update_data`, with a live state for every mapped slot in the row's units, a price feed, a weather service and every platform. Pairs only refused configurations hold ran on the matrix's covering rows. Every optional slot was then switched one at a time, comparing what the solver is given. Two real Home Assistant cores took the version levels.

The slot sweep, the gated houses and the off-part scan stop the solve once its inputs are captured; the pair cells solve.

## Finding

### D12-s1-01 (medium): Hot water switched off in the options still has its set-point and pump mode commanded

With dhw_enabled off and Pump duty control at Control, the pump arbiter still writes the mapped dhw_setpoint_entity in 8 of 8 houses, and holds it at 30 degC for 9 h of a cold day.

pump_arbiter.desired builds the hot-water row (_dhw_write, and _dhw_gate_c on a space step) whenever the slot is mapped and never reads params.dhw_enabled. The plan holds no hot-water step, so a tank the pump does heat is parked at 30 degC while the house is heated; on idle steps the entity gets the integration's own dhw_setpoint (55 degC here), over whatever the owner set on the pump. On a pump with a mode select the only word sent is heat (3 writes in 12 h, against DHW, heat, heat, DHW with hot water on). The option's text says to leave it off unless the pump heats a tank and that the other fields only apply when it is on; nothing says a mapped set-point is still written.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/dhw_off_writes.py`
- Perturbation: in memory, desired() returns no hot-water value where params.dhw_enabled is false. written 8 -> 0 houses; parked hours -> 0.
- Null control: 0 writes on observe, 0 with no set-point entity mapped.
- In the whole population: all 26 accepted houses with hot water off and a mapped set-point are written (`off_part_writes.py`).
- Severity is medium because it needs hot water switched off on a pump that does heat a tank, and unmapping the entity avoids it.
- Seams: `grep -nE '_dhw_(write|target|gate_c)\(|"dhw_setpoint"|dhw_setpoint=' custom_components/heatpump_optimizer/pump_arbiter.py`

## Coverage

**D12.M1**: universe 28671, examined 28617, not reached 54. 28174 pairs on 165 accepted houses through _async_update_data, the other pairs on covering rows the options flow refuses by name (pairs_left=0); 186 levels witnessed by product_reads.py generality; 6 surfaces. The 54 levels not reached are the ledger's rule, not unrun cells: the read has no observable for units, language, operation mode, versions, tank and house size (all driven here outside it: unit_misreads=0, two real cores), the building presets act only in the options form, and the read can map the PV forecast list only as a bare string. C1/C2 name the older floor and typed versions; the baseline's are 2025.6.0 and 2026.12.4, both run on the real core. C3/C4: the enumerator prints no ._ file at this baseline. Known open D12-s3-03 not met.

**D12.M6**: universe 28671, examined 28671, not reached 0. Every accepted house rerun with one sensor, hot water, wood, solar power or a zone taken away: drop_sensor_houses=165 moved=165 plan_moved=120; drop_dhw_houses=95 moved=95 plan_moved=95; drop_wood_houses=86 moved=86 plan_moved=59; drop_pv_houses=18 moved=18 plan_moved=15; drop_zone_houses=102 moved=102 plan_moved=73. Every slot of every house switched (10667 switches, null_moved=0). Covering rows with every price source gone: 73 of 73 refused, from 62. Blueprints 0 to 4 faults under a rename; the card script stops with one layout renamed.

Not reached in D12.M1: CONF_PV_FORECAST_ENTITIES=absent, energy_unit=MWh, energy_unit=Wh, energy_unit=kWh, era=1960_1980, era=1980_2005, era=low_energy, era=post_2005, era=pre_1960, flow_unit=L/h, flow_unit=L/min, flow_unit=L/s, flow_unit=kg/h, flow_unit=kg/min, flow_unit=kg/s, flow_unit=m³/h, flow_unit=m³/s, foundation=crawlspace, foundation=heated_basement, foundation=none, ha_version_floor=2025.6.0, ha_version_typed=2026.12.4, house_size=default, house_size=max, house_size=min, language=da, language=de, language=en, language=fi, language=nb, language=sv, operation_mode=auto, operation_mode=boost, operation_mode=comfort, operation_mode=economy, operation_mode=off, power_unit=MW, power_unit=W, power_unit=kW, power_unit=mW, structure=concrete_slab, structure=masonry, structure=timber_crawlspace, structure=timber_slab, tank_volume=default, tank_volume=max, tank_volume=min, temperature_unit=C, temperature_unit=F, temperature_unit=K, temperature_unit=degC, temperature_unit=degF, temperature_unit=°C, temperature_unit=°F.

## Non-findings

- Every accepted house refreshes through the real coordinator, publishes a plan or names its refusal, and plans no hardware it lacks: fail_count=0 of 165 houses, 28174 of 28425 pairs. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/pair_cells.py --report DIR`
- Pairs no accepted house can hold are refused by name in the options flow, and none raises unnamed: unnamed=0, pairs_left=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/refused_and_gated_cells.py --houses H --cells DIR`
- Room sources, a second source, scenario, fans, presence and holiday switched on raise nowhere: gated_faults=0 of 165 houses; 165 with every price source taken away. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/refused_and_gated_cells.py --houses H --cells DIR`
- Switching any optional slot (mapped, unmapped, mapped with its entity gone) raises in no house: raising=0, gone_raising=0 of 10667 switches. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/slot_sweep.py --report DIR`
- The units of the sensors never move what the solver is given: unit_misreads=0 of 165 houses. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/slot_sweep.py --report DIR`
- Slots the sweep calls dead are gated features that were off, or a price entity beside a Tibber source: each moves once its feature is on: dead_slots=16 in the sweep; their levels are witnessed in the ledger. `python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s1/generality.tsv --repo . --jobs 1`
- The integration sets up, plans, reloads and unloads on real Home Assistant 2025.6.0 and 2026.12.4: real_core_failures=0 on both; 2 with HPO_BREAK=1. `<venv>/bin/python dev/audit/rounds/round13/D12/s1/realcore_setup.py`
- The levels the ledger read cannot observe raise nowhere; every one but the units moves the coordinator or the derived building, and the units move nothing: direct_faults=0, direct_moved=29 of 51, unit_inputs_moved=0 (22 unit levels). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/unread_levels.py`
- The five blueprints load on both real cores and name only entities, events, services and fields the integration has: blueprint_faults=0 of 5 on both; 4 with HPO_RENAME=1. `<venv>/bin/python dev/audit/rounds/round13/D12/s1/blueprint_cells.py`
- The card draws every install topology: card_failures=0, card_rc=0; the script stops (rc 1) with one layout renamed. `bash dev/audit/rounds/round13/D12/s1/card_cell.sh`
- The hot-water circulation pump is written with hot water off, as its help text says (left on): off_writes=68 on control (26 set-points are D12-s1-01, 42 circulation pumps), 42 on observe. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/off_part_writes.py --report DIR`
- The controller's minimum set-point sensor binds only in Follow the planned power and Frost hold, as documented; the maximum caps every heating step: 25 degC written with a 29 degC minimum mapped; 53 falls to 30 degC under a 30 degC maximum. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/flow_limits.py`
- Harness gap, disproved lead: plans that moved with the units were the solver landing elsewhere: canonical inputs scaled by 1+1e-12 moved the same plans; the solver's inputs did not move (solver_nudge.py). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/slot_sweep.py --report DIR`
- Harness gap, disproved lead: a sensor count that grew between runs was the stub's store shared under one entry id: null_moved=0 houses once every run has its own entry. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/slot_sweep.py --report DIR`

## Leads

- unknown, `custom_components/heatpump_optimizer/optimizer.py` `HeatPumpOptimizer.optimize`: Inputs scaled by 1+1e-12 move the plan's predicted cost by 2.8 % on one house (12.125 to 12.470) and 0.3 % on another, while the same inputs twice give the identical plan: the solve lands in a different local optimum (solver_nudge.py).
- D9-s1, `custom_components/heatpump_optimizer/work.py` `budget`: One full solve of a large accepted house (heated area 1000 m2, 1 kW/K) took 109 s and 107 s of solve_time_ms on a 4 vCPU cloud box, against 57 s for a default-size two-zone house on a flat winter price (houses 87, 122, 155 of the matrix; box shared, provisional). On Raspberry-Pi-class hardware this may meet the 1800 s deadline and its shortened plans.
- unknown, `custom_components/heatpump_optimizer/setpoint_check.py` `_dhw`: Read, not run: the low hot-water set-point repair and its Fix button consult no dhw_enabled, so a house with hot water off may be offered a write to the same entity.

## Harnesses

- `dev/audit/rounds/round13/D12/s1/blueprint_cells.py`
- `dev/audit/rounds/round13/D12/s1/card_cell.sh`
- `dev/audit/rounds/round13/D12/s1/dhw_off_writes.py`
- `dev/audit/rounds/round13/D12/s1/flow_limits.py`
- `dev/audit/rounds/round13/D12/s1/level_high_off.py`
- `dev/audit/rounds/round13/D12/s1/level_high_on.py`
- `dev/audit/rounds/round13/D12/s1/level_house_cindoor1_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_curo_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_curp_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_fee_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_hol_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_nodhwsp_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_nohol_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_rooms_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_sw_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_tit_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_house_zone_solved.py`
- `dev/audit/rounds/round13/D12/s1/level_low_off.py`
- `dev/audit/rounds/round13/D12/s1/level_low_on.py`
- `dev/audit/rounds/round13/D12/s1/level_witness.py`
- `dev/audit/rounds/round13/D12/s1/off_part_writes.py`
- `dev/audit/rounds/round13/D12/s1/pair_cells.py`
- `dev/audit/rounds/round13/D12/s1/plant_cycle.py`
- `dev/audit/rounds/round13/D12/s1/realcore_setup.py`
- `dev/audit/rounds/round13/D12/s1/refused_and_gated_cells.py`
- `dev/audit/rounds/round13/D12/s1/slot_sweep.py`
- `dev/audit/rounds/round13/D12/s1/solver_nudge.py`
- `dev/audit/rounds/round13/D12/s1/unread_levels.py`

witness_houses.json holds the ledger's houses, generality.tsv the ledger. H is the file `python3 tests/generality_matrix.py --emit-houses H` writes; DIR is the folder the shards wrote.

## Not finished

- D12.M1: level CONF_PV_FORECAST_ENTITIES=absent: tried in product_reads.py generality: it maps the slot as a bare string where the integration takes a list, so the check cannot move
- D12.M1: level energy_unit=MWh: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level energy_unit=Wh: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level energy_unit=kWh: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level era=1960_1980: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level era=1980_2005: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level era=low_energy: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level era=post_2005: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level era=pre_1960: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level flow_unit=L/h: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=L/min: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=L/s: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=kg/h: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=kg/min: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=kg/s: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=m³/h: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=m³/s: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level foundation=crawlspace: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level foundation=heated_basement: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level foundation=none: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level ha_version_floor=2025.6.0: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; run on a real Home Assistant 2025.6.0: 0 failures
- D12.M1: level ha_version_typed=2026.12.4: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; run on a real Home Assistant 2026.12.4: 0 failures
- D12.M1: level house_size=default: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level house_size=max: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level house_size=min: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=da: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=de: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=en: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=fi: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=nb: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=sv: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=auto: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=boost: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=comfort: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=economy: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=off: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level power_unit=MW: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level power_unit=W: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level power_unit=kW: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level power_unit=mW: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level structure=concrete_slab: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level structure=masonry: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level structure=timber_crawlspace: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level structure=timber_slab: tried in product_reads.py generality: reached or not carried, never moved. No run-time code reads the option; the options form turns it into derived values. Driven directly in unread_levels.py: the derived building moves, nothing raises
- D12.M1: level tank_volume=default: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level tank_volume=max: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level tank_volume=min: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level temperature_unit=C: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=F: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=K: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=degC: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=degF: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=°C: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=°F: tried in product_reads.py generality: it answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must

## Exposure

dev/audit/config/bugclasses.json was read for class ids; its instance lists name earlier finding ids, which were not followed. No GitHub, no earlier report.
