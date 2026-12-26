# R12-OWNER-SETUP-TESTS: architect note (size L, round 2)

Longer than two pages, because the order asks for the matrix, the budget and the list of what is not covered, and round 2 records the answer to every revise point and note from `1a6f6df0`.

Base: `main` `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1). Prior note: `9b941ffa2790dad144d5986f6de0d0229ec7d284` (`refs/heads/design/r12-owner-setup-tests`). Review: `1a6f6df012434d19351cecfed65fc9c598659c3d` (`refs/heads/design-verdict/r12-owner-setup-tests`). Combi RCA: `c9110dfb3e` (`refs/heads/probe/rca-r12-combi-plan-faults`). Install register: `9d7b2d4c` (`refs/heads/handoff/r12-owner-install-replay`, `dev/audit/config/bundles.json`). Circulation harness copy: `64c2335a` (`refs/heads/handoff/r12-owner-circulation-planning`, `dev/audit/harnesses/r12_circulation_tank_stop.py`). Order (tvofi, 26 December): "automated tests across all setups (to a reasonable/realistic degree)". No finder harness: owner report. Beside this note, never to merge: `spike/` (round 1) and `spike/r2/` (round 2). Batch D2 is not in `main`; section 7 says what to measure again once D2 lands (the build starts only then).

**Answer.** Yes, in two layers, and round 2 shows the real bill is roughly **2.5×** round 1's nightly cost once pump sizing, colder-climate reruns, settled starts, the ordinary-day twin, let-go, all 35 `DEFAULT_*_ENABLED` switches, grid-fee days, the combi 24 h lane and the cooling house are included. **163 whole houses + 1 cooling house** cover every accepted plant, every possible pair, all 30 shipped-off switches ON, and all 5 shipped-on switches OFF. Nightly checks (3 cycles + cold rerun + twin + settle + let-go + 55 combi 24 h rows + cooling) cost **~205 CPU min (~51 min on 4 cores)** (stratum-weighted from 27 measured houses in 11/12 `(layout, buffer)` cells under VM load 14–20; full 163-house quiet-box timing owed after D2). Following all 163 houses across 3 arms at 30 min + 2 h costs **88.3 CPU h (22.1 h on 4 cores)**; **a seventh each night (24 houses)** costs **12.6 CPU h**, sharded by `(house, arm)` under a **120-min shard cap** sized to the longest single house (not `total / 4`). A pull request gets **five minutes**.

## 0. What changed in round 2 (verdict `1a6f6df0` and inbox notes)

| item | what changed in this note (and `spike/r2/`) |
|---|---|
| Revise 1 (switches) | Derived all 30 `DEFAULT_*_ENABLED = False` and 5 `DEFAULT_*_ENABLED = True` switches from `const.py` (`spike/r2/gen2.py`); 4 owned by `hot_water`/`day`, 31 added as binary axes gated by `run_config_validators` (0 refused). Every shipped-off switch is ON in 13–89 houses; every shipped-on switch is OFF in 68–121 houses. Named the 3 `CONF_*_ENABLED` switches without `DEFAULT_*_ENABLED`. Feature arm covers shipped-on too. Rotation weeks stated (section 4, 5). |
| Revise 2 (read proof) | `spike/r2/read2.py` compares the whole `coord.effective_config.raw` against `stored`, compares `OptimizationConfig` and `ThermalParameters` (excluding named live/away-folded/per-cycle fields), and records runtime `EntryConfig` attribute + `raw` mapping + entity reads. Unread key/entity refuses the row or marks the level not covered. All 12 planted controls refused, including all 5 non-`ThermalParameters` keys and all 5 special-day drops (section 3). |
| Revise 3 (grid fee) | Added `grid_fee_rules` and `grid_fee_entity` (numeric `"1.50"`, not `"off"`) to `day` with the same ordinary-day twin alive check; resolved `grid_fee_mode`: `entity 55, rules 54, none 54` (sections 2, 3). |
| Revise 4 (time budget) | Applied physics-based pump sizing (`config_flow.py` `[1.0, 20.0] kW`), colder-climate rerun (`winter_cold`), `Plant` settled start, let-go, and ordinary-day twin in `spike/r2/house2.py`. Measured 27 stratified houses (11/12 cells); gave stratum-weighted CPU projections, noted `i=130`/`i=136` timeouts under load 19–20, and sized shards by the longest single house (section 5). |
| Revise 5 (settled start) | Every nightly house (and its twin) starts from 1 day of `Plant` on the pump's own thermostat (`0.034–0.057 s`, `27/27` settled). Moved `tests/house_plant.py` into **p1** so p1 and p2 match (sections 3, 9). |
| Revise 6 (cooling) | Quoted `README.md` ("There is no cooling mode and no cooling plan") and added 1 dedicated cooling house reading `"Cool"` from `pump_mode.cooling_spellings()`, asserting 0 writes while cooling and control returning on `"Heating"` — verified on `main` `d8f38327b8` (`spike/r2/combi_check.py cooling`) (sections 2, 3, 6). |
| Note 1 (`Plant` deps) | Removed `"No line of ThermalModel is in it"`; named exact imports (`valve_store.two_zone_uas`, `valve_store.valve_ua`, `TM.DHW_WOOD_COIL_EFFECTIVENESS`) and replaced `dhw_draw_rates` with the household's own draw table (section 4). |
| Note 2 (written entities) | Real followed-day plant steps from written entity states (`switch`, `number`, `select`, valve target, capacity-limited switch), never plan arrays directly (section 4). |
| Note 3 (outer boundary) | Prices, weather and solar fed at the outer boundary (`FakeHass` states / stubbed HTTP), never by replacing coordinator `_fetch_*` methods (section 3). |
| Note 4 (one number) | Stated exact pricing of grid fee (`GridFeeSchedule.interval_fee`), power tariff (`tariff.peak_cost`), and own solar (`pv_export_price` on self-consumed share) (section 4). |
| Note 5 (impossible pairs) | Corrected split: round 1's 262 impossible pairs are **243** with `slab_shunt` (23 structural + 220 other axes) and **19** others; round 2's 326 are **307** with `slab_shunt` (23 + 284) and the same **19** others (section 2). |
| Note 6 (module constants) | Diff touching module-level constants (no `PY_START` function call) or data files reaches **all houses**, filled rare-first / cheapest-first to 5 min (section 5). |
| Note 7 (CI permissions/files) | Named job-level `permissions: actions: read` (as `.github/workflows/tests.yml` lines 1609, 2170, 2486 already do), `@tvofi` code ownership on `/.github/workflows/` and `/tests/closure.py`, line 233–236 of `tests/closure.py`, and missing roster entries (section 9). |
| Note 8 (house 23) | House 23 (`no_valve`, `store`, `hot_water=none`, `day=quiet hours`, `pump_duty_mode=off`, switch on in 24/48 idle cycles in round 1) stays first to inspect; known-red with an open issue if a product fault (section 4). |
| Note 9 (one plant home) | Settled on **`tests/house_plant.py`** as the single module; `R12-OWNER-SLOW-DEVICE-FALLBACK` and `dev/audit/harnesses/r12_circulation_tank_stop.py` (copy at `64c2335a`) import it rather than carrying copies (sections 2, 9). |
| Note 10 (after D2) | Added shard sizes and per-house noise to section 7's re-measurement list. |
| Inbox: combi RCA `c9110dfb3e` | Combi sets `CONF_DHW_COMBI_TANK_ENABLED=True` (not only tank type — 0 of 73 today). Power check asserts the **SUM** `power_schedule + dhw_power_schedule <= max_power_kw` at every step (also in `validate_optimizer_result`). Combi 55 rows run **24 h in 15-min steps nightly** (not PR). Added one-step-vs-many check + no-outlet-limit-near-rating row (#4939/#4941). Any axis level changing no solver input is printed as not covered (sections 2, 3, 5, 6). |
| Inbox: issue #4942 | Sum check enforces `min(max_power_kw, power_caps_extra[t])` on capped steps (`quiet_hours` silent window). Reproduced on `main` `d8f38327b8`: `spike/r2/combi_check.py 4942` row 6 hit **5.444 kW** on a 5.0 kW pump with a 3.0 kW cap (+2.444 kW over cap, +0.444 kW over `p_max`) (section 3). |

## 1. What stands today, measured

| fact | figure |
|---|---|
| rows of `tests/generality_matrix.py` | 73, solved directly for 1 h; no coordinator, no writes, no plant |
| of those, houses the options forms accept | **13**. 51 have a layout their plant cannot have, 32 lack the price entity, 25 aim the valve at a flow without two zones |
| pairs held by the 13 | 18,778 of 27,477 |
| rows with a combi store (`CONF_DHW_COMBI_TANK_ENABLED=True`) / without hot water | **0** / **0** (all 73 set `CONF_DHW_COMBI_TANK_TYPE` only; 55 qualify when enabled) |
| `validate_optimizer_result` power check today | heating `power_schedule` alone against `max_power_kw`; `dhw_power_schedule` checked only for finite and `>= 0` |

The 73-row test stays as it is (proving the documented refusals), with `validate_optimizer_result` upgraded to check the **sum** `power_schedule + dhw_power_schedule <= max_power_kw` (zero extra time, covers all 73 rows). It is not a test of whole houses.

## 2. Owner and shape

- **`tests/generality_matrix.py`** stays the one matrix. It gains `houses()`: the same 94 axes (236 levels) from `tools/audit/enumerate.py`, the same goal, over houses the forms accept. `run_config_validators` is the single judge of "accepted"; no hand-written compatibility list exists.
- **`tests/setup_outcomes.py`** (new): builds each house, settles it with `tests/house_plant.py`, drives the coordinator, asserts outcomes, records reads and function reach, and prints what is not covered. Owns no axis and no expected number.
- **`tests/house_plant.py`** (new, **moved to p1**): the single shared independent plant home, taken from `853350e6f2:proto/loop.py` (`class Plant`) with the `House` repairs of the slow-device harness. `R12-OWNER-SLOW-DEVICE-FALLBACK` and `dev/audit/harnesses/r12_circulation_tank_stop.py` (which holds a copy from `64c2335a`) import this one module instead of carrying copies (Note 9).
- No production file changes, so plans are byte-identical and the architecture score has no production diff to read.

```
enumerate.py axes (94) + stores (2) + day (1) + DEFAULT_*_ENABLED switches (31)
  -> generality_matrix.houses()  [judge: run_config_validators]
  -> setup_outcomes.build + house_plant 1-day settle (p1)
  -> coordinator, 3 cycles @ 30 min, ordinary-day twin, let-go -> checks -> read/reach
  -> nightly combi 24 h lane (55 rows @ 15 min + #4942 cap + #4939/#4941 one-step-vs-many)
  -> 1 dedicated cooling house (hold writes -> resume)
  -> house_plant followed day (p2), 30 min + 2 h, 3 arms (as set up, null, 1 feature off)
```

**The house set (`spike/r2/gen2.py`).** Whole-house axes added in `tests/generality_matrix.py` (not in `tools/audit/enumerate.py`, so the 236-level yardstick does not move):

- `hot_water`: `["tank", "none", "combi"]` — sets `CONF_DHW_ENABLED = (hw != "none")` and **`CONF_DHW_COMBI_TANK_ENABLED = (hw == "combi")`** (fixing the combi RCA's 0-of-73 gap).
- `buffer`: `["absent", "small", "store"]` (`35.0`, `60.0`, `500.0` L).
- `day`: `["ordinary", "away", "quiet_hours", "pump_held_off", "grid_fee_rules", "grid_fee_entity", "power_tariff", "own_solar"]` — `away` sets `person.matrix_away="not_home"`; `quiet_hours` sets `CONF_QUIET_SILENT_WINDOWS="00:00-09:00,22:00-24:00"`, `CONF_SILENT_MODE_FRACTION=0.6`, and `CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY="switch.matrix_heat_pump_capacity_limited"` (exercising #4942 `power_caps_extra`); `pump_held_off` sets `CONF_QUIET_OFF_WINDOWS="06:00-09:00"`; `grid_fee_rules` sets `CONF_GRID_FEE_MODE="rules"`, `CONF_GRID_FEE_RULES="06:00-10:00 = 1.5, 16:00-20:00 = 1.5"`, `CONF_GRID_FEE_FIXED=0.15`; `grid_fee_entity` sets `CONF_GRID_FEE_MODE="entity"`, `CONF_GRID_FEE_ENTITY="sensor.matrix_grid_fee"` reading `"1.50"`, `CONF_GRID_FEE_FIXED=0.15`; `ordinary` sets `grid_fee_mode="none"`. Resolved `grid_fee_mode` across 163 houses: `entity 55, rules 54, none 54`.
- **Feature switches derived from `const.py`:** `const.py` defines **30** `DEFAULT_*_ENABLED = False` and **5** `DEFAULT_*_ENABLED = True` flags. Four are owned by `hot_water`/`day` (`CONF_DHW_COMBI_TANK_ENABLED`, `CONF_AWAY_ENABLED`, `CONF_PEAK_TARIFF_ENABLED`, `CONF_PV_ENABLED`); the remaining **31** become binary axes `["off", "on"]`, with `when=` preconditions from `config_flow.py` (`wood_fuel.wood_furnace_on`, `heat_curve.commanded`, `power_guard.has_lever`, `dhw_enabled`) and form-page companions (`SWITCH_COMPANIONS` in `spike/r2/gen2.py`). After generation, `gate_switches_by_forms` asks `run_config_validators` and flips off any refused switch key (caught 70 `flow_curve_needs_direct_plant` and 3 `combi_needs_store` where `CONF_DHW_WOOD_COIL_ENABLED` met `hot_water="combi"`, preferring the structural `combi` axis) → **0 refused houses**.
- Three `CONF_*_ENABLED` keys have no `DEFAULT_*_ENABLED` in `const.py`: `CONF_DHW_ENABLED` (owned by `hot_water`), `CONF_WOOD_FURNACE_ENABLED` (inferred via `wood_fuel.wood_furnace_on`), and `CONF_HYBRID_SOURCE_ENABLED` (literal `False` in `config_flow.py` `_F("building", ..., False)` — the fixer derives it from `_F` or adds a dedicated row alongside `CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY`, which is already in 37 radiator houses and 8 combi houses).

**All 35 `DEFAULT_*_ENABLED` switches in the 163 rebuilt houses (after form gate):**

| shipped | switch | ON | OFF | plan-effect class (3-cycle / 1-day) |
|---|---|---:|---:|---|
| off | `CONF_AWAY_ENABLED` | 21 | 142 | active (`away`: 2/2 alive changed plan) |
| off | `CONF_BUILDING_PRESET_ENABLED` | 79 | 84 | active (derives thermal parameters) |
| off | `CONF_CAPACITY_CURVE_ENABLED` | 80 | 83 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_COMFORT_LEARNING_ENABLED` | 85 | 78 | config exercised; learner needs history (`learning`) |
| off | `CONF_CONFIDENCE_MARGINS_ENABLED` | 74 | 89 | config exercised; tuning needs error history (`tuning`) |
| off | `CONF_CURVE_LEARNING_ENABLED` | 40 | 123 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_DHW_COMBI_TANK_ENABLED` | 22 | 141 | active (`hot_water=combi` + 55 nightly 24 h rows) |
| off | `CONF_DHW_ELASTIC_LEGIONELLA_ENABLED` | 44 | 119 | config exercised; trigger needs overdue disinfection |
| off | `CONF_DHW_FREE_DISINFECTION_ENABLED` | 50 | 113 | config exercised; trigger needs overdue disinfection |
| off | `CONF_DHW_QUANTILE_TARGETS_ENABLED` | 39 | 124 | config exercised; learner needs draw history |
| off | `CONF_DHW_WOOD_COIL_ENABLED` | 67 | 96 | active on non-combi wood houses (3 dropped by `combi_needs_store`) |
| off | `CONF_EXTERNAL_HEAT_ENABLED` | 69 | 94 | active on wood houses |
| off | `CONF_FLOW_CURVE_COP_ENABLED` | 13 | 150 | active on direct plants (70 dropped by `flow_curve_needs_direct_plant`) |
| off | `CONF_FUSE_GUARD_ENABLED` | 80 | 83 | config exercised; trigger needs load near fuse limit |
| off | `CONF_IMMERSION_FEEDBACK_ENABLED` | 74 | 89 | config exercised; learner needs immersion pulse (`learning_features`) |
| off | `CONF_INTERNAL_GAINS_LEARNING_ENABLED` | 82 | 81 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_MOLD_GUARD_ENABLED` | 85 | 78 | config exercised; trigger needs high indoor humidity (spike feeds 40 %) |
| off | `CONF_OPEN_WINDOW_RELAX_ENABLED` | 84 | 79 | config exercised; trigger needs rapid drop (`learning_features`) |
| off | `CONF_OUTAGE_RECOVERY_ENABLED` | 78 | 85 | config exercised; trigger needs outage (`learning_features`) |
| off | `CONF_PEAK_GUARD_ENABLED` | 66 | 97 | config exercised; trigger needs peak event + lever |
| off | `CONF_PEAK_TARIFF_ENABLED` | 22 | 141 | active (`power_tariff`: 1/2 alive changed plan) |
| off | `CONF_PRECIP_TYPE_ENABLED` | 74 | 89 | config exercised; trigger needs precip/snow (`learning_features`) |
| off | `CONF_PRICE_TILES_ENABLED` | 84 | 79 | config exercised (`tuning`) |
| off | `CONF_PV_ENABLED` | 22 | 141 | active (`own_solar`: 1/2 alive changed plan; weak winter sun) |
| off | `CONF_ROOM_LIFT_ENABLED` | 81 | 82 | config exercised; needs room list (install register rows) |
| off | `CONF_SCENARIO_SAVINGS_ENABLED` | 76 | 87 | config exercised; repair/offer path, no plan change |
| off | `CONF_SNOW_ROOF_FACTOR_ENABLED` | 81 | 82 | config exercised; trigger needs snow (`learning_features`) |
| off | `CONF_SOLAR_APERTURE_LEARNING_ENABLED` | 81 | 82 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_SYSID_ENABLED` | 74 | 89 | config exercised; learner needs history (`learning`) |
| off | `CONF_WEAR_AUTOTUNE_ENABLED` | 89 | 74 | config exercised; learner needs history (`tuning`) |
| on | `CONF_COP_LEARNING_ENABLED` | 95 | 68 | config exercised; learner needs power history (`thermal_model`) |
| on | `CONF_DHW_LEGIONELLA_ENABLED` | 50 | 113 | active (when overdue; both on and off covered) |
| on | `CONF_DHW_SCHEDULE_ENABLED` | 42 | 121 | active (window demand; both on and off covered) |
| on | `CONF_PRICE_PRIOR_ENABLED` | 84 | 79 | config exercised (`learning`) |
| on | `CONF_STALENESS_ENABLED` | 80 | 83 | config exercised; trigger needs stale sensor (`learning`) |

Switches ON per house across the 163 houses: **min 5, median 14, p95 19, max 21, mean 13.9** (**2,267** `(house, switch_on)` pairs total). Learner/trigger switches without seeded history or triggers are **printed as "config exercised; solver/plan effect not covered (reason)"**, never silently counted as plan-tested.

**Building the set:**
1. All 17,280 combinations of the 10 structural axes are put to `run_config_validators`: 1,800 accepted (309 s under load 17; 23 s idle in round 1).
2. Those collapse to **150 unique accepted plants** `(layout, mixing_valve_mode, two_zone_enabled, wood_tank_configured, hot_water, buffer)`. **Each gets a house.**
3. Remaining axes (including all 31 switch axes and 8 `day` levels) fill greedily for pairs:

| | houses | total pairs | impossible (`slab_shunt` + other) |
|---|---:|---:|---|
| round 1, pairs only (98 axes) | 81 | 30,354 | 262 (`243` `slab_shunt` = 23 + 220; `19` other) |
| round 1, every accepted plant + pairs | 164 | 30,354 | 262 (`243` `slab_shunt`; `19` other) |
| round 2, pairs only (129 axes) | 89 | 48,198 | 326 (`307` `slab_shunt` = 23 + 284; `19` other) |
| **round 2, every accepted plant + pairs** | **163** | **48,198** | **326 (`307` `slab_shunt`; `19` other)** |

The 19 non-`slab_shunt` impossible pairs are exact (verified in `spike/r2/rows2.json`): `price_source=entity` without `CONF_PRICE_ENTITY` (1); `valve_upper_direct_slab` with either wood-tank probe (2); `hot_water=combi` with `buffer=absent`/`small` (2), `layout=no_valve` (1), or `mixing_valve_mode=none` (1); `layout=no_valve` with `manual`/`smart_read`/`smart_write` (3); the 3 valve layouts with `mixing_valve_mode=none` (3); `two_tank_4way`/`valve_upper_direct_slab` with `two_zone_mode=auto`/`off` (4); `two_zone_mode=auto`/`off` with `valve_write_target=flow` (2). Total: **19**. Adding 31 switch axes added **0** houses past the 150-plant baseline (163 vs 164). Plus **1 dedicated cooling house** = **164 nightly houses**.

**A pair counts only where both settings are read and alive.** An axis level that changes no solver input (like `combi_tank` without `CONF_DHW_COMBI_TANK_ENABLED`) is printed as not covered and forces another house to hold it.

**Known installs (`dev/audit/config/bundles.json`, `9d7b2d4c`).** R12-OWNER-INSTALL-REPLAY owns the register (1 bundle `install-1`, 7 `described`: `#3225`, `#3289`, `#4001`, `#4242`, `#4244`, `#4239`, `#3616`). This group reads its rows and drives them through the same checks. In `spike/r2/rows2.json` (`seed=0`):

| combination | round 1 | round 2 (`seed=0`) |
|---|---:|---:|
| on/off with return unit, duty control, backup heater | 23, 16, 29 | 7, 16, 22 |
| combi + switch; combi coil + switch / mode select / own solar | -, 7, 4, 1 | 11, **0** (alive-pair rule adds it), 4, 1 |
| switch + own solar; radiators + own solar | 14; 17 | 14; 14 |
| radiators + hybrid; combi + hybrid | 37; 9 | 37; 8 |
| large tank + buffer probe; large tank + own solar | 9; **0** | 11; **5** |
| 750 L shared tank with boiler; room list; masonry heater with solar forecast | install register rows | install register rows (no level in `enumerate.py` today) |

## 3. What each house asserts

| check | passes when | without it |
|---|---|---|
| accepted | `run_config_validators` returns `{}` (verified 27/27 in round 2, 0 refused in 163 after gate) | 60 of 73 rows are no house |
| **settings read** | (a) every stored key is a declared `CONF_*` (or `"name"`); (b) **`dict(coord.effective_config.raw) == stored`** value-for-value; (c) `ThermalParameters` and `OptimizationConfig` handed to `optimize_in_process` match `stored` (less named live/away-folded/per-cycle fields); (d) every key and mapped entity is recorded as read during init + 3 cycles (`EntryConfig` attribute + `raw` mapping + `hass.states.get`, ignoring `EntryConfig.from_mapping`'s eager copy); unread key refuses the row (or marks the level not covered) | 120 special-day rows solved on the default house; lost non-`ThermalParameters` keys unseen |
| alive | plan is finite, neither empty nor saturated (except documented `house_size=min` physics, below); special day changes plan or writes against its **ordinary-day twin**; no two non-`min` houses give identical `(kwh, dhw_kwh)` | dead houses pass trivially |
| plan published | 3 cycles at 30 min from the `Plant`-settled start: status, length, finite, published attributes present | - |
| writes equal the plan | left state of each written entity equals the plan's step, or the published hold reason | a plan not carried out |
| released | `async_set_mode(MODE_OFF, refresh=False)`, one cycle, `async_shutdown(off_restore.async_unload(..., final=True))`: every written entity handed back and every hold names its end | a pump left standing |
| **limits (sum + cap)** | **`power_schedule[t] + dhw_power_schedule[t] <= min(max_power_kw, power_caps_extra[t])`** at every step `t`, tank maximum, quiet/silent and held-off windows; **for combi houses, run over 24 h in 15-min steps (96 steps)** nightly (1 h and 6 h find 0/55 over `p_max`, 24 h finds 15/55) | #4938 (sum > `p_max`) and #4942 (sum > `power_caps_extra`) |
| combi step-size (#4939/#4941) | one step against many small ones for a tank that feeds the rooms, including **one row with no outlet limit and the tank near its rating** (nightly lane, ~1 s) | #4939/#4941 (charge refused while rooms draw) |
| cooling house | 1 house with `CONF_HEAT_PUMP_MODE_ENTITY` reading `"Cool"` (`pump_mode.cooling_spellings()`): 0 writes while cooling and repair raised; switch to `"Heating"` at +30 min: control resumes | cooling circuit overwritten |
| no worse (followed day, p2) | the one number of section 4 | - |

**Outer boundary (Note 3).** Unlike `spike/house.py` and `spike/r2/read2.py` (which stubbed `_fetch_tibber_prices`, `_fetch_weather_forecast`, `_fetch_solar_forecast`), `tests/setup_outcomes.py` feeds prices, weather and solar at the outer boundary: `FakeHass` entity states for `price_source="entity"`, `CONF_WEATHER_ENTITY` and `CONF_PV_FORECAST_ENTITIES`, and stubbed HTTP responses for `price_source="tibber"` and `solar_source="open_meteo"`.

**Read-proof controls (`spike/r2/read2.py`, run on `main` `d8f38327b8`).** All **12/12** planted controls returned `refused=True`: `wrapped` (`unknown=['config']`), `dhw_tank_volume_lost`, `compressor_modulation_lost`, `pump_duty_mode_lost`, `space_setpoint_unit_lost`, `grid_fee_mode_lost`, `peak_tariff_price_lost`, `special_day_away_lost`, `special_day_quiet_off_lost`, `special_day_grid_rules_lost`, `special_day_pv_lost`, `special_day_peak_lost` — each caught in `unknown` or `ec_diff`. Non-`stored` live/folded fields excluded from `tp_diff`/`oc_diff` are: the 5 live `ThermalParameters` fields (`dhw_inlet_current`, `defrost_derate`, `ambient_humidity`, `dhw_hourly_draw_pattern`, `buffer_room_current`), away-folded fields (`comfort_temp_day`, `comfort_temp_night`, `dhw_min_temp`, `dhw_daily_consumption`), and per-cycle derived `OptimizationConfig` fields (`horizon_hours`, `time_step_minutes`, `cycling_cost`, `power_caps_extra`, `target_temp`, `min_temp`, `max_temp`, `baseline_load_kw`, `duty_switch_unlatched`, `mode_leg_dhw_min_minutes`, `mode_leg_heat_min_minutes`, `peak_price_per_kw`, `peak_threshold_kw`, `pv_export_price`, `serves_duty_legs`). In round 2, `tp_diff` caught a spike-helper bug where `away_presence_entity` reported `"not_home"` even when `CONF_AWAY_ENABLED=False` (fixed in `spike/r2/read2.py`). Also ignore non-entity strings like `CONF_TIBBER_TOKEN` when matching `"matrix"` entity IDs.

**Alive, pump sizing, colder climate (27 measured houses).**
- **Pump sizing** (`spike/r2/gen2.py`): `p_max = clamp(ceil_0.5(1.25 * hl * max(21 - min_out, 5) / cop_est), 1.0, 20.0)` using `config_flow.py`'s range `_number(1, 20, 0.5, 'kW')`. Distribution over 163 houses: `1.0 kW: 74, 1.5: 21, 2.5: 15, 3.0: 11, 3.5: 14, 7.0: 9, 8.0: 10, 17.0: 9`.
- **Colder-climate rerun:** any house planning `0.0 kWh` space heat on its own climate re-runs on `winter_cold` with its pump re-sized for `-16°C`. On the 27 measured houses: space-alive rose from **14/27 → 18/27** (**17/17 = 100 % of `default` and `max` houses**). All 7 identical `(0.0, 0.0)` houses (`1, 6, 24, 129, 132, 143, 146`) are `house_size="min"` (`0.01 kW/K`): at `-16°C` (`ΔT = 37 K`), heat loss is `0.37 kW` against `0.30 kW` internal gains, leaving `0.07 kW` net deficit (only `i=5` heated slightly, `2.61 kWh`). One house (`i=109`, `two_tank_4way`, `small`, `max`, `winter_cold`, `p_max=17.0`) stayed at `99 %` load (`403.75 kWh`, `sat=True`).
- **Special days vs ordinary twin (alive houses):** `away 2/2`, `grid_fee_entity 5/5`, `grid_fee_rules 1/1`, `pump_held_off 1/1`, `quiet_hours 5/5`, `own_solar 1/2` (weak 45 W/m² `winter_cold` sun — run `own_solar` alive check on `shoulder` when solar is flat), `power_tariff 1/2` (`i=44` had only `1.0 kWh` space heat in `summer_cool`).
- **#4942 reproduced on `main` `d8f38327b8`:** `spike/r2/combi_check.py 4942` (first 5 combi rows, 24 h / 15 min, `power_caps_extra = 3.0 kW` over `00:00–24:00` on a 5.0 kW pump): **row 6 hit `5.444 kW`** (+2.444 kW over the 3.0 kW cap, +0.444 kW over `p_max`). Note: in the pre-fix `measured27.jsonl` run, `house2.py` checked `tot[:12]` on cycle 2 (07:00 start), spilling 1 h past the `09:00` quiet window and flagging `i=37` (+6.8 kW) and `i=139` (`hw=none`, +6.8 kW) falsely; fixed to `tot[:8]` in `spike/r2/house2.py`.
- **Cooling house verified on `main` `d8f38327b8` (`spike/r2/combi_check.py cooling`):** while `select.mode` reads `"Cool"`, `cool_calls = []` (logged `"Pump duty: the pump's mode reads Cooling while asked for heat; leaving it alone"`); after switching to `"Heating"` at +30 min, `heat_calls = [number.set_value(number.space_sp, 23), switch.turn_on(switch.pump)]`.

**Known red.** A table of `(house, check, open issue)`. An entry without an open issue fails, and so does an entry whose check passes. Nothing is skipped.

## 4. The followed day (p2; `Plant` itself moves to p1)

- **Plant (`tests/house_plant.py`):** two-node stores, a real valve, parameters up to 15 % off the planner's. **Correction (Note 1):** `Plant` is not free of product modules — it imports `valve_store.two_zone_uas`, `valve_store.valve_ua`, and `TM.DHW_WOOD_COIL_EFFECTIVENESS`, and the slow-device harness's `House` called `ThermalModel(p).dhw_draw_rates`. `tests/house_plant.py` replaces `dhw_draw_rates` with the household's own draw table so draw physics do not share `ThermalModel`.
- **Entity-driven actuation (Note 2):** unlike `spike/day.py` (which passed plan arrays `sp[k], hw[k]` to `Plant.step`), `tests/house_plant.py` drives the plant from the **written entity states** (`switch`, `number` setpoints, `select` mode, `mixing_valve_write`, `capacity_limited` switch), so a dropped or wrong write shows up in the room temperature, DHW and one number.
- **Settled start (every house, p1 & p2):** 1 day of `Plant` on the pump's own thermostat before cycle 0. Measured `settle_src="plant"` on **27/27** houses in **`0.034–0.057 s`** (median `0.049 s`).
- **Interval:** 30 minutes (`48` cycles/day), and 2 hours (`12` cycles/day) beside it.
- **The one number (Note 4):**
  `bill + comfort_terms - end_heat_value`, where `bill` sums quarter-hour steps using:
  - **grid fee:** `GridFeeSchedule.interval_fee` added to the spot price (same schedule object the product builds);
  - **own solar:** self-consumed `min(total_kw, pv_kw[i])` priced at `pv_export_price` (opportunity cost of not exporting), grid import `max(0, total_kw - pv_kw[i])` at `import_price[i]` (matching `optimizer.py` `pv.import_margin`); collapses identically when PV is off;
  - **power tariff:** `tariff.peak_cost(total_power, baseline_load, bill)` added to the day's bill from the realised quarter-hour power trace;
  - **comfort terms & end heat:** the product's own `_comfort_terms_batch` weights less end heat priced at what it costs to make again. Missed hot water and any broken hard limit stand beside the number and are never bought with money.
- **Arms:** (1) as set up, (2) prices moved by a millionth (the null; measures each house's noise), (3) one feature flipped off — rotating over **all** enabled switches in that house (both shipped-off switches that are ON and shipped-on switches that are ON, so shipped-on features are compared against off too). Rotation takes **median 14, p95 19, max 21 weeks** at 1/7 nightly (**21 nights / 3 weeks** if all 163 run nightly).
- **House 23 (Note 8):** round 1's house 23 (`no_valve`, `store`, `hot_water=none`, `day=quiet hours`, `CONF_HEAT_PUMP_SWITCH_ENTITY=present`, `pump_duty_mode=off`) left `switch.matrix_pump` on in 24/48 idle cycles (8/12 at 2 h). It remains the first thing the fixer inspects; if a product fault, it enters Known Red with an open issue owner.

## 5. Time budget (measured, round 2)

Measured in `spike/r2/measured27.jsonl`: **27 stratified houses** covering **11/12 `(layout, buffer)` cells**, all 8 `day` levels, all 3 `hot_water`, all 3 `house_size`, all 5 `climate` — on a 4-core VM under shared load average **14–20** (`time.process_time()` CPU seconds; wall columns divide CPU seconds by 4 dedicated cores). `i=130` (`valve_upper_direct_slab`, `small`) and `i=136` (`valve_upper_direct_slab`, `absent`) exceeded the 600 s wall timeout (~`>120` CPU s across own + cold + twin at load 20), so `valve_upper_direct_slab + small` uses the valve+`small` proxy (`83.9 s`) below.

**Per `(layout, buffer)` cell, CPU s for 3 cycles (`live` = after colder-climate rerun):**

| `(layout, buffer)` | pop (163) | meas (27) | own 3 cyc mean | live 3 cyc mean | live max | twin 3 cyc mean |
|---|---:|---:|---:|---:|---:|---:|
| `no_valve`, `absent` | 10 | 3 | 6.0 s | 6.0 s | 15.6 s | 4.7 s |
| `no_valve`, `small` | 8 | 2 | 7.6 s | 7.6 s | 13.7 s | 5.2 s |
| `no_valve`, `store` | 8 | 3 | 2.1 s | 5.7 s | 11.1 s | 2.8 s |
| `single_tank_valve`, `absent` | 24 | 2 | 39.5 s | 39.4 s | 77.3 s | 42.1 s |
| `single_tank_valve`, `small` | 26 | 1 | 2.1 s | **98.9 s** | **98.9 s** | 98.9 s |
| `single_tank_valve`, `store` | 41 | 6 | 22.7 s | 23.2 s | 79.3 s | 24.8 s |
| `two_tank_4way`, `absent` | 7 | 1 | 4.9 s | 4.2 s | 4.2 s | 4.2 s |
| `two_tank_4way`, `small` | 6 | 1 | 10.3 s | 68.9 s | 68.9 s | 68.9 s |
| `two_tank_4way`, `store` | 11 | 2 | 41.1 s | 41.1 s | 44.8 s | 54.5 s |
| `valve_upper_direct_slab`, `absent` | 6 | 5 | 5.2 s | 5.3 s | 12.5 s | 7.1 s |
| `valve_upper_direct_slab`, `small` | 6 | 0 | 6.2 s | 83.9 s* | — | 83.9 s* |
| `valve_upper_direct_slab`, `store` | 10 | 1 | 4.7 s | 4.7 s | 4.7 s | 5.7 s |

\*Proxy: mean of measured `valve + small` cells (`i=25`, `i=109`); `i=130` timed out at load 20. Measured cycles 2–3 across 27 houses (mean / median / p95 / max): own climate `5.16 / 1.51 / 25.06 / 36.44 s`; live after cold rerun **`7.74 / 2.61 / 36.44 / 44.66 s`**. Notice why round 1 underestimated: `single_tank_valve + store` rose from 5.9 s (round 1) to 23.2 s (**3.9×**); `two_tank_4way + store` from 9.1 s to 41.1 s (**4.5×**); `i=25` jumped `2.15 → 98.9 s` (**46×**) when moved to `winter_cold`; `i=109` jumped `10.3 → 68.9 s` (**6.7×**). Conversely, sizing `i=139` (`17.0 kW`) dropped it from 152.2 s (round 1) to 12.5 s!

**Stratum-weighted totals (163 houses + 144 twins + 55 combi 24 h + 1 cooling):**

| run | houses | CPU time | on 4 cores | shard sizing (by longest house) |
|---|---:|---:|---:|---|
| nightly, own climate 3 cyc only | 163 | 45.6 min | 11.4 min | — |
| nightly, live 3 cyc (after cold rerun) | 163 | 101.9 min | 25.5 min | — |
| nightly, ordinary-day twin (3 cyc) | 144 | 93.6 min | 23.4 min | — |
| nightly, settle (163+144) + let-go (163) | 163 | ~0.3 min | ~0.1 min | — |
| nightly, 55 combi rows (24 h, 15 min) + #4939/#4941 | 55 | 8.8 min | 2.2 min | RCA `c9110dfb3e` |
| nightly, cooling house | 1 | <0.2 min | <0.1 min | — |
| **nightly total (p1)** | **164 + 55** | **~205 min** | **~51 min** | **1 job (4 cores) or 2 shards × 26 min** |
| followed day, 1 arm at 30 min (all) | 163 | 27.2 h | 6.8 h | longest arm: `i=25` 36 min (`i=136` r1: **106 min**) |
| followed day, 3 arms at 30 min (all) | 163 | 81.5 h | 20.4 h | shard by **`(house, arm)`**, 120-min cap |
| followed day, 3 arms 30 min + 2 h (`156` cyc, all) | 163 | 88.3 h | 22.1 h | 12 × 2 h runners (~110 min avg, ≤120 min max) |
| **followed day, 1/7 nightly (`24` houses, 3 arms + 2 h)** | **24** | **12.6 h** | **3.15 h** | **4–6 shards by `(house, arm)`, 120-min cap** |
| pull request (diff-reached, capped) | M ≤ N | 20 min | 5 min | 1 runner (4 cores) |

**Shard rule (sized by longest single house, not `total / 4`).** A followed day is sequential per `(house, arm)`: `i=25` (`cyc2 = 44.66 s`) takes **35.7 min** for 1 arm (48 cycles) and **116 min** for 3 arms + 2 h; round 1's `i=136` (`cyc3 = 132.95 s`) took **106 min** for 1 arm and **346 min (~5.8 h)** for 3 arms + 2 h. So round 1's "4 shards of 40 min" cannot hold. The real job shards by **`(house, arm)`** (longest-first bin packing) with a **120-min runner timeout** — 4 runners average ~48 min for 1/7 nightly (6 runners ~32 min), and every shard fits even a 133 s/cycle single arm.

**What a pull request runs (unchanged shape + Note 6).** The nightly job writes a per-house function-reach map (`sys.monitoring` `PY_START`) as a **workflow artifact**, not a tracked file. A PR runs the houses that hit any changed function, rarest first, then cheapest, until 5 minutes are full. **Module-level constant rule (Note 6):** any diff touching a module-level assignment/constant (AST node outside `def`/`class`) or a non-Python data file (such as `dev/audit/config/objective.json`) executes no function in `PY_START`, so it is treated as **reaching all houses** and filled rare-first / cheapest-first to 5 min. Without a readable artifact it runs the cheapest houses covering every plant axis level. It always prints `reached N, run M, left to the night N-M`. `tests/closure.py` decides whether the script runs.

**decision: orchestrator.** With round 2's measured figures:
- **Option A — 1/7 nightly (`24` houses, recommended):** **12.6 CPU h/night**, 4–6 runners (120-min cap, ~32–48 min avg wall), **max 21 weeks** (median 14) to rotate every `(house, enabled_switch)` pair.
- **Option B — all 163 nightly:** **88.3 CPU h/night**, 12 runners (120-min cap, ~110 min avg wall), **3 weeks (21 nights)** for full switch rotation.
Recommend **Option A** until `R12-OWNER-SLOW-DEVICE-FALLBACK` shrinks the unbuffered-valve tail, plus a manual dispatch flag to run all 163 before a release stamp.

## 6. Printed as not covered

Three settings at once outside the plant axes; `slab_shunt` (307 impossible pairs); the 19 other impossible pairs; mapped entities nobody read; `>2` zones and the room list until install-register rows are in; `CONF_HYBRID_SOURCE_ENABLED` until added via `_F` or install rows; **cooling as a heating/cooling plan** (`README.md`: "There is no cooling mode and no cooling plan"; only the hold-while-cooling + resume contract is tested); **27 learner/trigger switches' plan effect** (config ON is exercised in 13–89 houses, but plan effect awaits history/trigger fixtures — table in section 2); `house_size=min` space-heat aliveness (0.01 kW/K loses 0.37 kW at `-16°C` vs 0.30 kW internal gains); a real recorder, real Home Assistant timing and slow computers (`tests/nightly_ha.py`); weather unlike its forecast (#4934, R12-CLASS-CLOSE-PRODUCT); houses reached and not run on a PR; houses not yet followed in the current weekly/21-week rotation; any axis level that changes no solver input or is never read.

Units, languages and Home Assistant versions stay axes (pairs ask for them; they cost ~0 s). `operation_mode` is not a stored setting: exercised via `async_set_mode`.

## 7. After D2 (Note 10)

Batch D2 changes outcomes and timings and is not in `main` `d8f38327b8`. Once D2 lands, re-measure on a **quiet box** before building p2:
1. Full **163-house** CPU seconds (3 cycles + cold rerun + twin + settle + let-go), replacing the 27-house stratum-weighted projection and measuring `i=130` and `i=136` directly.
2. Every plan, alive count (including `own_solar` on a sunny climate), and `ec_diff`/`read_keys` output.
3. The 55 combi 24 h rows, #4942 cap check (`row 6` must drop from `5.444 kW` to `<= 3.0 kW`), and #4939/#4941 one-step-vs-many check.
4. The four round-1 followed days (plus house 23 inspection), **shard sizes** (from the true max single house), and **per-house null noise**.
The 163 houses and 150 plants come from the forms and move only when the forms do (`R12-MOVE-M4-OPTIONS-SCHEMA`, `R12-NZONE-CONFIG-FLOW`, `R12-OWNER-COMBI-LAYERED-P0`). Nothing is re-recorded because the set is built at run time.

## 8. Alternatives

- **Use today's 73 rows.** Lost: 60 are no house; 0 are combi (`CONF_DHW_COMBI_TANK_ENABLED`).
- **Pack whole followed days into 4 × 40 min shards.** Lost: `i=25` alone takes 116 min (round 1 `i=136`: 346 min) sequentially for 3 arms + 2 h.
- **Run the 55 combi 24 h rows on every PR.** Lost: 2.2 min on 4 cores × ~1,668 runs/30 d = 3,670 min/30 d (RCA `c9110dfb3e`).
- **Follow all 163 houses every night by default.** Lost on cost right now (88.3 CPU h/night); open as Option B above.
- **One axis for all 1,800 accepted combinations.** Lost: 1,800 × 8 price shapes.
- **File-level PR reach map.** Lost: 95 of 107 files are hit by every house.
- **Check `ThermalParameters` alone for settings read.** Lost: misses all non-`ThermalParameters` keys (134/134 special-day drops passed in round 1).

## 9. Evidence plan, order, files

1. **Failing first:** `houses()` refuses 60 of today's 73 rows; all 12 `read2.py` controls refused (`wrapped`, `dhw_tank_volume`, 5 non-`ThermalParameters` keys, 5 special days); combi sum check red on `main` `d8f38327b8` (`row 6` 5.444 kW > 3.0 kW cap, > 5.0 kW `p_max`; 15/55 over `p_max` at 24 h).
2. **Mutations, each red in ≥1 house:** write dropped; wrong step written; release removed; quiet hours / `power_caps_extra` ignored; `p_max` passed by 0.1 kW (sum); feature made worse on purpose; pump standing all day; unread setting; non-`ThermalParameters` setting dropped; cooling mode written through; two equal non-`min` houses; stale known-red entry.
3. **Null control:** same house twice is byte-identical; millionth-moved-price arm measures per-house noise.
4. **Goldens and claims:** none move. `tests/setup_outcomes.py` and `tests/house_plant.py` are classified in `tests/closures.json` and `tests/closure.py` (updating line 233–236 of `tests/closure.py`, which currently describes `generality_matrix.py` as on-demand-only).
5. **CI permissions & hot files (Note 7):** `.github/workflows/tests.yml` sets workflow-level `permissions: contents: read` (line 182–183); the PR job reading the nightly reach artifact adds job-level `permissions: actions: read` (matching existing jobs at lines 1609, 2170, 2486; `fast` at line 1655 lacks it). **All hot / code-owned files** (roster currently lists only `tests/generality_matrix.py` and `tests/setup_outcomes.py`, `hot_files: []`):
   - `tests/generality_matrix.py`
   - `tests/setup_outcomes.py` (new)
   - `tests/house_plant.py` (new, shared with `R12-OWNER-SLOW-DEVICE-FALLBACK` and `R12-OWNER-CIRCULATION-PLANNING`)
   - `tests/closures.json`
   - `tests/closure.py` (`@tvofi` code-owned)
   - `.github/workflows/nightly.yml` (`@tvofi` code-owned)
   - `.github/workflows/tests.yml` (`@tvofi` code-owned)
6. **Two parts (revised for Revise 5):**
   - **p1:** `tests/house_plant.py` (moved here so every nightly house starts settled), `generality_matrix.houses()` (with derived 35 switches, grid-fee days, combi option ON, `sum` check in `validate_optimizer_result`), `tests/setup_outcomes.py` (read proof, 3 cycles + cold rerun + twin + let-go, 55 combi 24 h lane + #4942 + #4939/#4941, cooling house), `tests/closure.py`, `tests/closures.json`, nightly workflow artifact + PR selector (`actions: read`, module-constant rule).
   - **p2:** followed day at 30 min and 2 h driven by written entity states, entity-priced one number (grid fee, peak tariff, own solar), feature rotation arm (shipped-off + shipped-on), known-red gate, `(house, arm)` sharding with 120-min cap.

After: `R12-SIMPLIFY-P08` and landing of batch D2. Shares rows with `R12-OWNER-INSTALL-REPLAY`; shares `tests/house_plant.py` with `R12-OWNER-SLOW-DEVICE-FALLBACK` and `R12-OWNER-CIRCULATION-PLANNING`.

**Rules and constants added:** 3 cycles (start, warm, release check); 5 min PR budget (order: "in minutes"); 1/7 nightly share (weekly; Recommendation Option A); 120-min shard cap (longest single arm: 36 min `i=25`, 106 min `i=136` r1); `1.25×` pump-sizing margin (standard cold-day design headroom clamped to `config_flow.py` `[1, 20] kW`); 24 h / 15 min combi horizon (RCA `c9110dfb3e`: 1 h/6 h find 0/55, 24 h finds 15/55); the named live/away-folded/per-cycle excluded fields. Without the first there is no second write to compare; without the budget/shard constants there is no bound on CI time; without the 24 h combi horizon #4938 is invisible.

**Not proven in round 2:** full 163-house timing on a quiet box (27/163 measured under load 14–20; `i=130` and `i=136` timed out >120 CPU s); the followed day with written-entity actuation, grid/peak/PV pricing, and the feature arm were designed and not re-run; outer-boundary HTTP/state feeds for `price_source`/`weather`/`solar` were designed and not run; `house 23` remains unexamined.

To run the round 2 spike from the root of a checkout at `main` `d8f38327b8` (with `853350e6f2` fetched): `python3 spike/r2/gen2.py rows2.json`, `read2.py rows2.json`, `combi_check.py cooling`, `combi_check.py 4942`, `house2_fast.py rows2.json measured.jsonl --idx ...`. Note: `spike/r2/measured27.jsonl` was recorded before two post-run helper fixes in `spike/r2/` (`away_presence_entity` gated on `CONF_AWAY_ENABLED`; quiet-window cap check tightened from `tot[:12]` to `tot[:8]`). See `spike/r2/README.txt`. Seat tokens: not reported by the harness for this seat.
