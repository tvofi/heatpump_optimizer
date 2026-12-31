# D12-s3, round 13: heat-pump axes (M3) and the null control (M5)

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Two findings, 13 non-findings, 2 leads.

## Method

165 accepted whole houses from tests/generality_matrix.py were driven through real coordinator cycles with every mapped entity holding a reading in the row's own unit. The control surfaces, a short boost, unplanned charges and the redispatched files were then measured one at a time. Solves run in the test process, not the worker. Ten houses whose simulation takes more than ten sub-steps ran the sweep under a counted work budget; one was also solved in full.

## Findings

### D12-s3-01 (medium): A hot-water charge started while the plan idles is booked as space heating

On a pump with a tank thermometer and a power meter but no mode or duty entity, a charge the pump starts itself in an interval the plan left idle is booked entirely as space heating; the same charge books as hot water when the plan asked for space heat.

Mechanism: heat_energy.unplanned_charge requires `a.dhw <= 0.0 < a.space`. An idle plan has weight 0/0, so the tank's rise is ignored, and booked_dhw_share falls to dhw_share, where a split with no weight is all space. coordinator._accumulate_energy books kWh and cost on it, _settle_interval_diag apportions the diagnosis on it, and HeatEnergyMeter.dhw_heat_step reads the charge as no hot-water heat.

- Measured: 12.6 kWh over 5 simulated days (14 idle-plan charges of 0.9 kWh, of 30 charges) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/idle_charge.py`)
- Perturbation: heat_energy.unplanned_charge also accepts an interval planned idle (a.space <= 0, a.dhw <= 0): idle_charge.py --perturb -> 0.0
- Null control: 0.0 (same charges, the pump names its duty (heat_pump_duty_entity): nothing misbooked)
- Range over cells: 0.9 to 4.5
- Fix scope: heat_energy.unplanned_charge: let the tank's rise decide on an idle split as well; the callers stay as they are

### D12-s3-02 (medium): A boost on a pump with no power meter books up to 1.8 times what the pump can draw

With no power entity, an interval under a space and a hot-water boost books 1.80 times the pump's configured maximum electricity, in every one of six plants; a hot-water boost alone over a heating plan books up to 1.73 times.

Mechanism: boost.overlay sets space power to max_power and hot water to 0.8 x max_power (or adds the latter to the plan's space power) with no shared ceiling. With no meter coordinator._accumulate_energy takes planned_space + planned_dhw as the interval's real draw, so energy and cost totals gain electricity no pump used.

- Measured: 1.8 ratio to the pump's maximum (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/boost_unmetered.py`)
- Perturbation: boost.overlay's space draw is held to max_power less the hot-water draw: boost_unmetered.py --perturb -> 1.0
- Null control: 1.0 (same double boost with a power meter reading the pump's maximum; no boost at all reads 1.000)
- Range over cells: 1.8 to 1.8
- Fix scope: boost.overlay: share max_power between the two boosted circuits; or cap the unmetered draw where it is booked

D12-s3-01 resembles known D12-s3-03 but differs from it: there the house learner reads a counter span as space heat under a space plan; here the energy and cost totals book an interval the plan left idle.

## Non-findings

- Accepted whole houses through two real coordinator cycles, every sensor platform, a 15 min boost per channel and its expiry, and each operation mode: no raise, skipped step, non-finite value, invented hot water, unconfigured write or missing plan: 0 of 165 houses broken; 112104 entity reads, 260 boosts, 825 mode runs; 10 stiff houses solved under a counted work budget (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/cycle_houses.py --shard 0/1 --cycles 2 --out F`)
- All-pairs matrix: units, metadata, form refusals by name, solver: rows=73 passed=73 failed=0 accepted=11 expected_refused=62 levels=240/240 pairs=28425/28425 missing_levels=0 missing_pairs=0 (`PYTHONPATH=tests/hastub python3 tests/generality_matrix.py`)
- Space, hot-water and valve set-points land on the right service, in range and in unit, over number, input_number, climate and water_heater, degC and degF, indoor/flow/return, modulating and on/off: 0 of 76 cells broken, 0 unwritten; --fault (hot water, modulating) breaks 4 of 8 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/surfaces.py`)
- ECL110 topics (direct, legacy, both), heat-curve entity (offset, persistent) and frequency; no frequency write on an on/off pump; every surface restored on Off: 0 of 36 arms broken; --fault breaks 33 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/ecl_freq.py`)
- Null control: reference plants (coord_all_features, fully mapped, goldens everything_on and wood_two_tank) and six shrunk plants: 0 of 4 reference and 0 of 6 shrunk plants broken; available entities 61 -> 59 without the indoor sensor, 53 without hot water; --fault breaks the first of 4 (the integration logs a failing step once per process, so the later plants read clean; the unfaulted run and the house sweep log none at all) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/null_control.py`)
- quick_setup: the resolved plant is the one answered: 0 of 92160 answer sets differ; --fault 11520 of 23040 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/setup_probe.py`)
- prefill_offer: every labelled corpus device is offered, an empty one is not: 8 of 8 offered (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/setup_probe.py`)
- repairs: the hot-water fix lands 60 degC on every domain the slot offers, degF included: 0 of 5 offered entities miss; select and sensor, which the slot does not offer, clear the issue unwritten (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/repairs_probe.py`)
- The card on 13 off-reference houses' own plans, hot water or none: 0 of 13 broken; --fault 13 of 13 (`node dev/audit/rounds/round13/D12/s3/card_houses.mjs PLANS.json`)
- The five blueprints name only events, fields, attributes and services the integration has: 0 of 29 literals missing; --fault 1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/surface_dump.py`)
- known open D12-s3-03 still reproduces, at the reading: a charge's span is read whole as space heat. The house learner's gate stayed shut in this rig, so the fold itself was not shown: charge spans read as space: 2 of 4 (3 K rise), 2 of 4 (no tank probe), 1 of 4 (8 K rise); 0 of 4 with a duty entity (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/counter_spans.py`)
- A large zoned house on a throttling valve and a 35 L tank finishes its solve inside work.DEADLINE_S here: 122758 units, 218 s CPU (provisional: true) against 1800 s (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/solve_units.py 38`)
- Generality ledger read: RESULT read=generality universe=28671 examined=827 levels=152 pairs=675 reached-only=0 (`python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s3/generality.tsv --repo . --jobs 1`)

## Coverage

- D12.M3: 28671 of 28671. tests/generality_matrix.py passed on rows drawing all 240 levels and 28425 pairs; of these 239 levels and 28175 pairs were also carried by a house through real coordinator cycles (coverage.py). The rest are refused by name or drawn by the matrix alone. Card and five blueprints: card_houses.mjs, surface_dump.py. Heat-pump axes: surfaces.py, ecl_freq.py, idle_charge.py, boost_unmetered.py, counter_spans.py. Ledger: 152 levels witnessed; 41 levels (units, language, HA versions, operation mode, sizes) have no observable in that read. Known open D12-s3-03 met.
- D12.M5: 28671 of 28671. The harness that covered each cell was run on the reference plants: null_control.py (the cycles), the degC number arm of surfaces.py, the metered and duty-entity arms of the two findings, reference_all in card_houses.mjs, and the matrix’s own null controls (tests/generality_matrix.py --self-test passed). None failed, so no failure is handed to another dimension except the lead on peak_threshold_kw.

## Not shown

- no mover: ['level CONF_AWAY_PRESENCE_ENTITY=absent', 'level CONF_DHW_HYSTERESIS_ENTITY=absent', 'level CONF_DHW_SETPOINT_ENTITY=absent', 'level CONF_HOLIDAY_CALENDAR_ENTITY=absent', 'level CONF_LOWER_FAN_ENTITY=absent', 'level CONF_MIXING_VALVE_WRITE_ENTITY=absent', 'level CONF_PRICE_ENTITY=absent', 'level CONF_PV_EXPORT_PRICE_ENTITY=absent', 'level CONF_PV_FORECAST_ENTITIES=absent', 'level CONF_SCENARIO_ENTITY=absent', 'level CONF_SPACE_HYSTERESIS_ENTITY=absent', 'level CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY=absent', 'level CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY=absent', 'level CONF_UPPER_FAN_ENTITY=absent', 'level CONF_VVC_PUMP_ENTITY=absent', 'level combi_tank=internal_coil', 'level era=1980_2005', 'level era=post_2005', 'level foundation=crawlspace', 'level foundation=none', 'level layout=no_valve', 'level layout=slab_shunt', 'level price_source=tibber', 'level pump_duty_mode=observe', 'level space_setpoint_unit=return', 'level structure=masonry', 'level structure=timber_slab', 'level CONF_LOWER_FAN_ENTITY=present', 'level CONF_PRICE_ENTITY=present', 'level CONF_SCENARIO_ENTITY=present', 'level CONF_SPACE_HYSTERESIS_ENTITY=present', 'level CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY=present', 'level CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY=present', 'level CONF_UPPER_FAN_ENTITY=present', 'level combi_tank=external_station', 'level combi_tank=tank_in_tank', 'level era=1960_1980', 'level era=low_energy', 'level era=pre_1960', 'level foundation=heated_basement', 'level layout=two_tank_4way', 'level price_source=entity', 'level structure=concrete_slab', 'level structure=timber_crawlspace', 'level two_zone_mode=auto', 'level two_zone_mode=on', 'level valve_write_target=indoor']
- Price, weather and irradiance fetches are stubbed, so the price and solar source levels move only what the configuration itself changes.
- The stub does not echo a set-point write back in the house sweep, so its `does not hold a write` warnings are the rig's.

## Leads

- custom_components/heatpump_optimizer/coordinator.py `_build_data_dict`: peak_threshold_kw is infinite in the published payload of coord_all_features, the reference plant, with a peak tariff on and no peak booked yet (D8's matter)
- custom_components/heatpump_optimizer/zone_physics.py `nzone_substeps`: a throttling valve on the default 35 L tank takes 8 explicit sub-steps per plan step, 25 on the largest declared house; one full solve there took 218 s CPU on a 2.8 GHz Xeon, and work.refusal denies zoned houses without a store the shortened solve (D9's matter)

## Harnesses

- dev/audit/rounds/round13/D12/s3/boost_unmetered.py
- dev/audit/rounds/round13/D12/s3/card_houses.mjs
- dev/audit/rounds/round13/D12/s3/counter_spans.py
- dev/audit/rounds/round13/D12/s3/coverage.py
- dev/audit/rounds/round13/D12/s3/cycle_houses.py
- dev/audit/rounds/round13/D12/s3/ecl_freq.py
- dev/audit/rounds/round13/D12/s3/gen_levels.py
- dev/audit/rounds/round13/D12/s3/idle_charge.py
- dev/audit/rounds/round13/D12/s3/lv_000.py
- dev/audit/rounds/round13/D12/s3/lv_001.py
- dev/audit/rounds/round13/D12/s3/lv_002.py
- dev/audit/rounds/round13/D12/s3/lv_003.py
- dev/audit/rounds/round13/D12/s3/lv_004.py
- dev/audit/rounds/round13/D12/s3/lv_005.py
- dev/audit/rounds/round13/D12/s3/lv_006.py
- dev/audit/rounds/round13/D12/s3/lv_007.py
- dev/audit/rounds/round13/D12/s3/lv_008.py
- dev/audit/rounds/round13/D12/s3/lv_009.py
- dev/audit/rounds/round13/D12/s3/lv_010.py
- dev/audit/rounds/round13/D12/s3/lv_011.py
- dev/audit/rounds/round13/D12/s3/lv_012.py
- dev/audit/rounds/round13/D12/s3/lv_014.py
- dev/audit/rounds/round13/D12/s3/lv_018.py
- dev/audit/rounds/round13/D12/s3/lv_019.py
- dev/audit/rounds/round13/D12/s3/lv_029.py
- dev/audit/rounds/round13/D12/s3/lv_033.py
- dev/audit/rounds/round13/D12/s3/lv_036.py
- dev/audit/rounds/round13/D12/s3/lv_037.py
- dev/audit/rounds/round13/D12/s3/lv_040.py
- dev/audit/rounds/round13/D12/s3/lv_043.py
- dev/audit/rounds/round13/D12/s3/lv_058.py
- dev/audit/rounds/round13/D12/s3/lv_068.py
- dev/audit/rounds/round13/D12/s3/lv_075.py
- dev/audit/rounds/round13/D12/s3/lv_078.py
- dev/audit/rounds/round13/D12/s3/lv_082.py
- dev/audit/rounds/round13/D12/s3/lv_085.py
- dev/audit/rounds/round13/D12/s3/lv_100.py
- dev/audit/rounds/round13/D12/s3/lv_102.py
- dev/audit/rounds/round13/D12/s3/lv_134.py
- dev/audit/rounds/round13/D12/s3/lv_150.py
- dev/audit/rounds/round13/D12/s3/lv_165.py
- dev/audit/rounds/round13/D12/s3/lv_166.py
- dev/audit/rounds/round13/D12/s3/lv_167.py
- dev/audit/rounds/round13/D12/s3/lv_168.py
- dev/audit/rounds/round13/D12/s3/lv_169.py
- dev/audit/rounds/round13/D12/s3/lv_171.py
- dev/audit/rounds/round13/D12/s3/lv_177.py
- dev/audit/rounds/round13/D12/s3/lv_178.py
- dev/audit/rounds/round13/D12/s3/lv_180.py
- dev/audit/rounds/round13/D12/s3/lv_181.py
- dev/audit/rounds/round13/D12/s3/lv_182.py
- dev/audit/rounds/round13/D12/s3/lv_184.py
- dev/audit/rounds/round13/D12/s3/lv_185.py
- dev/audit/rounds/round13/D12/s3/lv_187.py
- dev/audit/rounds/round13/D12/s3/lv_189.py
- dev/audit/rounds/round13/D12/s3/lv_191.py
- dev/audit/rounds/round13/D12/s3/lv_199.py
- dev/audit/rounds/round13/D12/s3/null_control.py
- dev/audit/rounds/round13/D12/s3/repairs_probe.py
- dev/audit/rounds/round13/D12/s3/setup_probe.py
- dev/audit/rounds/round13/D12/s3/solve_units.py
- dev/audit/rounds/round13/D12/s3/substeps.py
- dev/audit/rounds/round13/D12/s3/surface_dump.py
- dev/audit/rounds/round13/D12/s3/surfaces.py

## Exposure

None.

## Token ledger

publish-cloud exited 0.
