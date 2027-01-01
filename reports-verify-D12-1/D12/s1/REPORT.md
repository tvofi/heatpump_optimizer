# D12-s1, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Steps D12.M1 and D12.M6. cloud container, 4 vCPU, Linux 6.18. Counts only, so box load does not matter.

## Method

The 165 accepted whole houses of tests/generality_matrix.py cover every pair a user can configure. Each ran through the real `_async_update_data`, with a live state for every mapped slot in the row's units, a price feed, a weather service and every platform. Pairs only refused configurations hold ran on the matrix's covering rows. Every optional slot was then switched one at a time, comparing what the solver is given. Two real Home Assistant cores took the version levels.

Part 1 measured everything but 54 levels; part 2 (a second session) reached 13 of them, ran the set-point repair part 1 had only read, and re-ran nothing else but the ledger.

The slot sweep, the gated houses and the off-part scan stop the solve once its inputs are captured; the pair cells solve.

## Findings

### D12-s1-01 (medium): Hot water switched off in the options still has its set-point and pump mode commanded

With dhw_enabled off and Pump duty control at Control, the pump arbiter still writes the mapped dhw_setpoint_entity in 8 of 8 houses, and holds it at 30 degC for 9 h of a cold day.

pump_arbiter.desired builds the hot-water row (_dhw_write, and _dhw_gate_c on a space step) whenever the slot is mapped and never reads params.dhw_enabled. The plan holds no hot-water step, so a tank the pump does heat is parked at 30 degC while the house is heated; on idle steps the entity gets the integration's own dhw_setpoint (55 degC here), over whatever the owner set on the pump. On a pump with a mode select the only word sent is heat (3 writes in 12 h, against DHW, heat, heat, DHW with hot water on). The option's text says to leave it off unless the pump heats a tank and that the other fields only apply when it is on; nothing says a mapped set-point is still written.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/dhw_off_writes.py`
- Perturbation: in memory, desired() returns no hot-water value where params.dhw_enabled is false. written 8 -> 0 houses; parked hours -> 0.
- Null control: 0 writes on observe, 0 with no set-point entity mapped.
- In the whole population: all 26 accepted houses with hot water off and a mapped set-point are written (`off_part_writes.py`).
- Severity is medium because it needs hot water switched off on a pump that does heat a tank, and unmapping the entity avoids it.
- Seams: `grep -nE '_dhw_(write|target|gate_c)\(|"dhw_setpoint"|dhw_setpoint=' custom_components/heatpump_optimizer/pump_arbiter.py`

### D12-s1-02 (low): Hot water switched off in the options still raises the low hot-water set-point repair, and its Fix writes the pump

With dhw_enabled off and a mapped dhw_setpoint_entity at 45 degC, the repair dhw_setpoint_below_disinfection stands after one refresh in 8 of 8 houses, on observe as on control, and pressing Fix writes 60 degC to the entity in all 8.

setpoint_check._dhw compares the entity with the configured disinfection or minimum temperature and never reads params.dhw_enabled; its siblings _dhw_start and _dhw_maximum in the same file do. The option's text says to leave hot water off unless the pump heats a tank and that the other fields only apply when it is on, yet the owner gets a standing repair about hot water, and Fix sets a hot-water temperature on a pump said to heat none. Resembles D12-s1-01 (same option ignored), but another module and path: it needs no Pump duty control and fixing pump_arbiter leaves it.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/dhw_off_repair.py`
- Perturbation: in memory, _dhw is given no set-point entity where params.dhw_enabled is false. raised 8 -> 0 houses; with hot water on it stays 8.
- Null control: 0 raised with the entity at 65 degC, 0 with no entity mapped.
- In the whole population: all 26 accepted houses with hot water off and a mapped set-point raise it at 35 degC (0 perturbed), none at 52 degC, which is above their floor (`--houses H`, `--at 52`).
- Severity is low: nothing is written unless the owner presses Fix.
- Seams: `grep -nE '^def _dhw|ISSUE_DHW|dhw_enabled' custom_components/heatpump_optimizer/setpoint_check.py`

## Coverage

**D12.M1**: universe 28671, examined 28630, not reached 41. 28174 pairs on 165 accepted houses through _async_update_data, the other pairs on covering rows the options flow refuses by name (pairs_left=0); 199 levels witnessed by product_reads.py generality (RESULT levels=199 reached-only=0, exit 0; part 2 added 13: the building presets through the options page's own save, and no PV forecast: form_levels.py); 6 surfaces. The 41 levels not reached are of 10 axes for which the read has no observable whatever the check (units, language, operation mode, versions, tank and house size). All were still driven outside it: unit_misreads=0, unread_levels.py direct_faults=0, two real cores for the versions. C1/C2 name the older floor and typed versions; the baseline's are 2025.6.0 and 2026.12.4, both run on the real core. C3/C4: the enumerator prints no ._ file at this baseline. Known open D12-s3-03 not met.

**D12.M6**: universe 28671, examined 28671, not reached 0. Every accepted house rerun with one sensor, hot water, wood, solar power or a zone taken away: drop_sensor_houses=165 moved=165 plan_moved=120; drop_dhw_houses=95 moved=95 plan_moved=95; drop_wood_houses=86 moved=86 plan_moved=59; drop_pv_houses=18 moved=18 plan_moved=15; drop_zone_houses=102 moved=102 plan_moved=73. Every slot of every house switched (10667 switches, null_moved=0). Covering rows with every price source gone: 73 of 73 refused, from 62. Blueprints 0 to 4 faults under a rename; the card script stops with one layout renamed.

Not reached in D12.M1: energy_unit=MWh, energy_unit=Wh, energy_unit=kWh, flow_unit=L/h, flow_unit=L/min, flow_unit=L/s, flow_unit=kg/h, flow_unit=kg/min, flow_unit=kg/s, flow_unit=m³/h, flow_unit=m³/s, ha_version_floor=2025.6.0, ha_version_typed=2026.12.4, house_size=default, house_size=max, house_size=min, language=da, language=de, language=en, language=fi, language=nb, language=sv, operation_mode=auto, operation_mode=boost, operation_mode=comfort, operation_mode=economy, operation_mode=off, power_unit=MW, power_unit=W, power_unit=kW, power_unit=mW, tank_volume=default, tank_volume=max, tank_volume=min, temperature_unit=C, temperature_unit=F, temperature_unit=K, temperature_unit=degC, temperature_unit=degF, temperature_unit=°C, temperature_unit=°F.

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
- Every building preset, posted on the options page as rendered, saves, derives the building the coordinator reads, and refreshes without a fault; so does a house with solar power and no forecast: 6 of 6 checks pass; 13 of 13 levels witnessed in the ledger, and 12 building levels fall to reached-only with HPO_NO_FORM=1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/form_levels.py`
- Harness gap: the building page refused the matrix house, by name (emitter_kinds_against_answer), because the matrix stores emitter kinds that contradict the emitter answer; the page itself stores the two together: 0 refusals once the house drops them. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/form_levels.py`

## Leads

- unknown, `custom_components/heatpump_optimizer/optimizer.py` `HeatPumpOptimizer.optimize`: Inputs scaled by 1+1e-12 move the plan's predicted cost by 2.8 % on one house (12.125 to 12.470) and 0.3 % on another, while the same inputs twice give the identical plan: the solve lands in a different local optimum (solver_nudge.py).
- D9-s1, `custom_components/heatpump_optimizer/work.py` `budget`: One full solve of a large accepted house (heated area 1000 m2, 1 kW/K) took 109 s and 107 s of solve_time_ms on a 4 vCPU cloud box, against 57 s for a default-size two-zone house on a flat winter price (houses 87, 122, 155 of the matrix; box shared, provisional). On Raspberry-Pi-class hardware this may meet the 1800 s deadline and its shortened plans.

## Harnesses

- `dev/audit/rounds/round13/D12/s1/blueprint_cells.py`
- `dev/audit/rounds/round13/D12/s1/card_cell.sh`
- `dev/audit/rounds/round13/D12/s1/dhw_off_repair.py`
- `dev/audit/rounds/round13/D12/s1/dhw_off_writes.py`
- `dev/audit/rounds/round13/D12/s1/flow_limits.py`
- `dev/audit/rounds/round13/D12/s1/form_levels.py`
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

- D12.M1: level energy_unit=MWh: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level energy_unit=Wh: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level energy_unit=kWh: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=L/h: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=L/min: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=L/s: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=kg/h: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=kg/min: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=kg/s: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=m³/h: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level flow_unit=m³/s: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level ha_version_floor=2025.6.0: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; run on a real Home Assistant 2025.6.0: 0 failures
- D12.M1: level ha_version_typed=2026.12.4: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; run on a real Home Assistant 2026.12.4: 0 failures
- D12.M1: level house_size=default: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level house_size=max: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level house_size=min: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=da: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=de: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=en: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=fi: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=nb: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level language=sv: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=auto: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=boost: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=comfort: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=economy: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level operation_mode=off: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level power_unit=MW: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level power_unit=W: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level power_unit=kW: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level power_unit=mW: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level tank_volume=default: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level tank_volume=max: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level tank_volume=min: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: it moves the coordinator, nothing raises
- D12.M1: level temperature_unit=C: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=F: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=K: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=degC: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=degF: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=°C: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must
- D12.M1: level temperature_unit=°F: obstacle, tried again in part 2 with a ledger row for each: product_reads.py observables() has no entry for this axis, so the read answers 'no witness: no observable in the stub' whatever the check; driven directly in unread_levels.py: the units move nothing, as they must

## Exposure

dev/audit/config/bugclasses.json was read for class ids; its instance lists name earlier finding ids, which were not followed. No GitHub, no earlier report.
