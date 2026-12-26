# R12-OWNER-SETUP-TESTS: architect note (size L, round 3)

Longer than two pages, because the order asks for the matrix, the budget and the list of what is not covered, and round 3 records the answer to every revise point and note from `a8e3ac01b817` (and round 2's closed points from `1a6f6df0`).

Base: `main` `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1). Prior notes: `9b941ffa2790dad144d5986f6de0d0229ec7d284` (r1), `003ab3f17f2edc03a65ab71d3f5887308f10fddb` (r2) (`refs/heads/design/r12-owner-setup-tests`). Reviews: `1a6f6df012434d19351cecfed65fc9c598659c3d` (r1), `a8e3ac01b817762d0d842544fc66e9bd0508021` (r2) (`refs/heads/design-verdict/r12-owner-setup-tests`). Combi RCA: `c9110dfb3e` (`refs/heads/probe/rca-r12-combi-plan-faults`). Install register: `9d7b2d4c` (`refs/heads/handoff/r12-owner-install-replay`, `dev/audit/config/bundles.json`). Circulation harness copy: `64c2335a` (`refs/heads/handoff/r12-owner-circulation-planning`, `dev/audit/harnesses/r12_circulation_tank_stop.py`). Order (tvofi, 26 December): "automated tests across all setups (to a reasonable/realistic degree)". No finder harness: owner report. Beside this note, never to merge: `spike/` (r1), `spike/r2/` (r2), and `spike/r3/` (r3). Batch D2 is not in `main`; section 7 says what to measure again once D2 lands (the build starts only then).

**Orchestrator ruling (verbatim):**
> **Option A is chosen**: `1/7` nightly (`24` houses/night; `163/7 = 23.29` annualized; `~13.0 CPU h`/night [`12.6 CPU h` annualized], 4–6 runners, full matrix covered weekly, max 21 weeks feature-toggle rotation).

*(Note on `rows3.json`: fixing companion ordering raised max resolved ON switches per house from `21` to `25`, so `rows3.json` rotates in median `14`, p95 `21`, **max `25` weeks** at `1/7` nightly; updated stratum-weighted CPU estimate with all 12/12 cells directly measured is `~13.3 CPU h`/night for `24` houses [`12.9 CPU h` annualized at `163/7`], `156` cycles/house = 3 arms × 48 cycles at 30 min + 1 baseline arm × 12 cycles at 2 h, sharded by `(house, arm, interval)`.)*

**Answer.** Yes, in two layers. **163 whole houses + 1 cooling house** cover every accepted plant (`150`), every possible pair (127 axes after `day` exclusively owns `grid_fee_mode`), all 30 shipped-off switches ON, and all 5 shipped-on switches OFF, with **`refused=0`**, **`twin_confounded=0`**, and **`0` companion clobbers** in `spike/r3/rows3.json`. Nightly checks (3 cycles + pre-cold own-climate cycles + cold rerun + unconfounded twin + settle + let-go + 55 combi 24 h rows + cooling across all 8 spellings) cost **~210 CPU min (~53 min on 4 cores)** (stratum-weighted from 37 completed houses covering **12/12 `(layout, buffer)` cells**, zero proxies; full 163-house quiet-box timing owed after D2). Following all 163 houses (`156` cycles/house: 3 arms at 30 min + 1 baseline arm at 2 h) costs **90.4 CPU h** (**88.3 CPU h** in r2); **Option A (`1/7` nightly, `24` houses)** costs **13.3 CPU h/night** (`12.9 CPU h` annualized at `163/7`; r2: `13.0` / `12.6 CPU h`), sharded by **`(house, arm, interval)`** under a **provisional 120-min shard cap** (see `r3 i=119`: `143.82 s/cyc`, `115.1 min` for 48 cycles — post-D2 quiet-box measurement locks the final cap). A pull request gets **five minutes**.

## 0. What changed in round 3 (verdict `a8e3ac01b817762d0d842544fc66e9bd0508021`)

Round-2 closed points preserved without regression: **Point 1 (feature switches)**, **Point 5 (settled start)**, **Point 6 (cooling)**.

| item | what changed in this note (and `spike/r3/`) |
|---|---|
| Revise 1 (read proof) | `spike/r3/read3.py` adds `CopyFilter` suppressing whole-mapping copies (`dict(config)`, `{**config}`, `items()`, `values()`, `__iter__`) — self-test `after_copies=[]`, `after_real_read=["dhw_tank_volume"]`. Checks list-valued entity keys (`CONF_PV_FORECAST_ENTITIES`, `CONF_ROOM_TEMPERATURE_ENTITIES`, `CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES`, via `ENTITY_KEYS` suffix match, excluding `CONF_TIBBER_TOKEN`). Refuses the row whenever `unread_ents` or `unread_stored` is non-empty (removed `"mapped entities nobody read"` from section 6). Derives expected `peak_price_per_kw`, `peak_threshold_kw`, `pv_export_price`, `power_caps_extra`, `baseline_load_kw`, `duty_switch_unlatched`, `mode_leg_dhw_min_minutes`, `mode_leg_heat_min_minutes`, `serves_duty_legs`, and away-folded `comfort_temp_day`/`comfort_temp_night`/`target_temp`/`min_temp`/`max_temp`/`dhw_min_temp`/`dhw_daily_consumption` from `stored` + live HA state -> **`oc_diff=[]`, `tp_diff=[]`, `cap_diff=False` on 20/20 r3 runs + `r2 i=136` + baseline full + clean minimal**. All **5/5** coordinator-internal drop controls (`ec_diff=[]`), unread list-entity control (`pv_forecast_entities`), and **12/12** r2 controls refused (section 3). |
| Revise 2 (`grid_fee_mode` twin) | `spike/r3/gen3.py` removes `grid_fee_mode` from `base_axes`; `day` owns `CONF_GRID_FEE_MODE` exclusively (`none: 123, entity: 20, rules: 20`). `twin_confounded=0` across all 163 rows in `rows3.json`. All **7/7** special days verified unconfounded and alive (`confound_keys=[]`): `away`, `quiet_hours`, `pump_held_off`, `grid_fee_rules`, `grid_fee_entity` (`measured_r3.jsonl`), `own_solar` on sunny `shoulder`/`summer_warm` with `_solar_radiation_forecast`, and `power_tariff` on `default`/`max` cold houses with seeded monthly `peak_tracker` peaks (`verify_days3.out`) (sections 2, 3). |
| Revise 3 (worst-case + shards) | Sharding moves to **`(house, arm, interval)`** (4 shards/house: 3 × 48 cyc @ 30 min + 1 × 12 cyc @ 2 h = **`156` cycles** explicitly; 3-arm `180`-cycle alternative also priced). Reconciled `24` houses/night (`13.0` r2 / `13.3` r3 CPU h) vs annualized `163/7 = 23.29` (`12.6` r2 / `12.9` r3 CPU h). Measured `r2 i=130` (`83.42 s`), `r2 i=136` (`178.76 s` cold, `66.59 s` max cyc), **8** completed `r3` `small`-buffer valve houses (`n=3–4` per `valve+small` cell; zero proxies), plus `r3 i=119` cycle-0 probe (**`143.82 s` CPU**, `218.98 s` wall at load 8.4). Provisional `120-min` cap explicitly awaits post-D2 quiet-box measurement of all 163 houses (section 5, 7). |
| Note 1 (companions) | `gen3.py` collects `SWITCH_COMPANIONS` and applies them **after** the switch loop (`elastic_on_leg_off=0`, `free_on_leg_off=0`; `CONF_DHW_LEGIONELLA_ENABLED` `on=83, off=80`). |
| Note 2 (`gate_switches_by_forms`) | `gen3.py:main()` calls `gate_switches_by_forms` -> committed `spike/r3/rows3.json` has **`refused=0`** (`68` `flow_curve_cop_enabled` and `1` `dhw_wood_coil_enabled` dropped). `generality_matrix.houses()` must call it. |
| Note 3 (table count) | Section 6 corrected from `27` to **`25 config exercised` and `10 active`** (matching the 35 rows of section 2's table). |
| Note 4 (`i=110`) | Added explicit post-D2 re-check of `i=110` (`hw=tank`, `p_max=3.0`, `over_cap=1.2` from pre-fix `tot[:12]` spillover) with `tot[:8]` in section 3 & 7. |
| Note 5 (own-climate cycles) | Included own-climate cycles run before triggering a cold rerun (`~2.7 min` projected: r2 `9/27 × 163 × 3.02 s = 2.74 min`; r2+r3 `13/37 × 163 × 2.80 s = 2.67 min`) in section 5's nightly table. |
| Note 6 (cooling spellings) | `spike/r3/combi_check3.py` verifies all **8** `pump_mode.cooling_spellings()` on both `CONF_NO_COOLING_CIRCUIT=False` (hold + resume: **8/8 OK**) and `CONF_NO_COOLING_CIRCUIT=True` (`supply_hold.return_heating`: **8/8 OK**) (section 3). |
| Note 7 (`quiet_windows`) | Explicit contract in sections 3 & 9 (and `spike/r3/README.txt`): `setup_outcomes.py` drives quiet caps through the coordinator (`quiet_windows.py`), never straight `np.full(96, 3.0)` to `solve_inputs`. |
| Note 8 (`tests.yml` line) | Section 9 fixes `.github/workflows/tests.yml` `fast` job line reference from `1655` to **`189`** (line `1655` is the `nightly_status.py` comment). |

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

- **`tests/generality_matrix.py`** stays the one matrix. It gains `houses()`: the `enumerate.py` axes minus `grid_fee_mode` (93 axes, 233 levels — `enumerate.py` itself stays untouched so the 236-level yardstick does not move), plus stores (2), `day` (1, owning `grid_fee_mode`), and derived `DEFAULT_*_ENABLED` switches (31), over houses the forms accept. `run_config_validators` is the single judge of "accepted"; **`generality_matrix.houses()` must call `gate_switches_by_forms`** so no house is refused.
- **`tests/setup_outcomes.py`** (new): builds each house, settles it with `tests/house_plant.py`, drives the coordinator (including `quiet_windows.py` caps — never `np.full(96, 3.0)` straight to `solve_inputs`), asserts outcomes, records copy-free reads and function reach, and prints what is not covered. Owns no axis and no expected number.
- **`tests/house_plant.py`** (new, **p1**): the single shared independent plant home, taken from `853350e6f2:proto/loop.py` (`class Plant`) with the `House` repairs of the slow-device harness. `R12-OWNER-SLOW-DEVICE-FALLBACK` and `dev/audit/harnesses/r12_circulation_tank_stop.py` (copy at `64c2335a`) import this one module instead of carrying copies.
- No production file changes, so plans are byte-identical and the architecture score has no production diff to read.

```
enumerate.py axes (93; grid_fee_mode moved to day) + stores (2) + day (1) + DEFAULT_*_ENABLED switches (31)
  -> generality_matrix.houses()  [judge: run_config_validators + gate_switches_by_forms]
  -> setup_outcomes.build + house_plant 1-day settle (p1)
  -> coordinator, 3 cycles @ 30 min, unconfounded ordinary-day twin, let-go -> checks -> copy-free read/reach
  -> nightly combi 24 h lane (55 rows @ 15 min + #4942 coordinator cap + #4939/#4941 one-step-vs-many)
  -> 1 dedicated cooling house (all 8 spellings; hold+resume & no_cooling_circuit return_heating)
  -> house_plant followed day (p2), 30 min + 2 h (1 arm), 3 arms @ 30 min (as set up, null, 1 feature off)
```

**The house set (`spike/r3/gen3.py`, `spike/r3/rows3.json`).** Whole-house axes added in `tests/generality_matrix.py`:

- `hot_water`: `["tank", "none", "combi"]` — sets `CONF_DHW_ENABLED = (hw != "none")` and **`CONF_DHW_COMBI_TANK_ENABLED = (hw == "combi")`**.
- `buffer`: `["absent", "small", "store"]` (`35.0`, `60.0`, `500.0` L).
- `day`: `["ordinary", "away", "quiet_hours", "pump_held_off", "grid_fee_rules", "grid_fee_entity", "power_tariff", "own_solar"]` — **`day` owns `CONF_GRID_FEE_MODE` exclusively** (`grid_fee_mode` removed from `base_axes`): `grid_fee_rules` sets `"rules"`, `CONF_GRID_FEE_RULES="06:00-10:00 = 1.5, 16:00-20:00 = 1.5"`, `CONF_GRID_FEE_FIXED=0.15`; `grid_fee_entity` sets `"entity"`, `CONF_GRID_FEE_ENTITY="sensor.matrix_grid_fee"` reading `"1.50"`, `CONF_GRID_FEE_FIXED=0.15`; all other days (including `ordinary`, `away`, `quiet_hours`, `pump_held_off`, `power_tariff`, `own_solar`) set `CONF_GRID_FEE_MODE="none"`. `ordinary_twin_row` therefore differs strictly in `DAY_OWNED_KEYS[day]` (**`twin_confounded=0`** across 163/163 rows). Resolved `grid_fee_mode` across 163 houses: `none 123, entity 20, rules 20`.
- **Feature switches derived from `const.py`:** **30** `DEFAULT_*_ENABLED = False` and **5** `DEFAULT_*_ENABLED = True` flags. Four are owned by `hot_water`/`day` (`CONF_DHW_COMBI_TANK_ENABLED`, `CONF_AWAY_ENABLED`, `CONF_PEAK_TARIFF_ENABLED`, `CONF_PV_ENABLED`); the remaining **31** become binary axes `["off", "on"]`, with `when=` preconditions from `config_flow.py` (`wood_fuel.wood_furnace_on`, `heat_curve.commanded`, `power_guard.has_lever`, `dhw_enabled`). `SWITCH_COMPANIONS` (including `CONF_DHW_LEGIONELLA_ENABLED = True` for elastic/free disinfection) are collected and applied **after** the switch loop (`elastic_on_leg_off=0, free_on_leg_off=0`). `gen3.py:main()` calls `gate_switches_by_forms` (dropped `68` `flow_curve_cop_enabled` and `1` `dhw_wood_coil_enabled`) → **`refused=0`**.
- Three `CONF_*_ENABLED` keys have no `DEFAULT_*_ENABLED` in `const.py`: `CONF_DHW_ENABLED` (owned by `hot_water`), `CONF_WOOD_FURNACE_ENABLED` (inferred via `wood_fuel.wood_furnace_on`), and `CONF_HYBRID_SOURCE_ENABLED` (literal `False` in `config_flow.py` `_F("building", ..., False)` — the fixer derives it from `_F` or adds a dedicated row alongside `CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY`, which is in 36 radiator houses and 11 combi houses in `rows3.json`).

**All 35 `DEFAULT_*_ENABLED` switches in `spike/r3/rows3.json` (163 houses, after companions + form gate):**

| shipped | switch | ON | OFF | plan-effect class (3-cycle / 1-day) |
|---|---|---:|---:|---|
| off | `CONF_AWAY_ENABLED` | 19 | 144 | active (`away`: unconfounded `r3 i=17` changed plan) |
| off | `CONF_BUILDING_PRESET_ENABLED` | 92 | 71 | active (derives thermal parameters) |
| off | `CONF_CAPACITY_CURVE_ENABLED` | 84 | 79 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_COMFORT_LEARNING_ENABLED` | 89 | 74 | config exercised; learner needs history (`learning`) |
| off | `CONF_CONFIDENCE_MARGINS_ENABLED` | 84 | 79 | config exercised; tuning needs error history (`tuning`) |
| off | `CONF_CURVE_LEARNING_ENABLED` | 51 | 112 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_DHW_COMBI_TANK_ENABLED` | 19 | 144 | active (`hot_water=combi` + 55 nightly 24 h rows) |
| off | `CONF_DHW_ELASTIC_LEGIONELLA_ENABLED` | 40 | 123 | config exercised; trigger needs overdue disinfection |
| off | `CONF_DHW_FREE_DISINFECTION_ENABLED` | 46 | 117 | config exercised; trigger needs overdue disinfection |
| off | `CONF_DHW_QUANTILE_TARGETS_ENABLED` | 52 | 111 | config exercised; learner needs draw history |
| off | `CONF_DHW_WOOD_COIL_ENABLED` | 70 | 93 | active on non-combi wood houses (1 dropped by `combi_needs_store`) |
| off | `CONF_EXTERNAL_HEAT_ENABLED` | 66 | 97 | active on wood houses |
| off | `CONF_FLOW_CURVE_COP_ENABLED` | 12 | 151 | active on direct plants (68 dropped by `flow_curve_needs_direct_plant`) |
| off | `CONF_FUSE_GUARD_ENABLED` | 82 | 81 | config exercised; trigger needs load near fuse limit |
| off | `CONF_IMMERSION_FEEDBACK_ENABLED` | 82 | 81 | config exercised; learner needs immersion pulse (`learning_features`) |
| off | `CONF_INTERNAL_GAINS_LEARNING_ENABLED` | 84 | 79 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_MOLD_GUARD_ENABLED` | 79 | 84 | config exercised; trigger needs high indoor humidity (spike feeds 40 %) |
| off | `CONF_OPEN_WINDOW_RELAX_ENABLED` | 93 | 70 | config exercised; trigger needs rapid drop (`learning_features`) |
| off | `CONF_OUTAGE_RECOVERY_ENABLED` | 80 | 83 | config exercised; trigger needs outage (`learning_features`) |
| off | `CONF_PEAK_GUARD_ENABLED` | 64 | 99 | config exercised; trigger needs peak event + lever |
| off | `CONF_PEAK_TARIFF_ENABLED` | 20 | 143 | active (`power_tariff`: unconfounded `r3 i=29, i=7` with seeded peaks) |
| off | `CONF_PRECIP_TYPE_ENABLED` | 80 | 83 | config exercised; trigger needs precip/snow (`learning_features`) |
| off | `CONF_PRICE_TILES_ENABLED` | 78 | 85 | config exercised (`tuning`) |
| off | `CONF_PV_ENABLED` | 22 | 141 | active (`own_solar`: unconfounded `r3 i=85, i=99` with solar feed) |
| off | `CONF_ROOM_LIFT_ENABLED` | 78 | 85 | config exercised; needs room list (install register rows) |
| off | `CONF_SCENARIO_SAVINGS_ENABLED` | 89 | 74 | config exercised; repair/offer path, no plan change |
| off | `CONF_SNOW_ROOF_FACTOR_ENABLED` | 86 | 77 | config exercised; trigger needs snow (`learning_features`) |
| off | `CONF_SOLAR_APERTURE_LEARNING_ENABLED` | 84 | 79 | config exercised; learner needs history (`learning_features`) |
| off | `CONF_SYSID_ENABLED` | 79 | 84 | config exercised; learner needs history (`learning`) |
| off | `CONF_WEAR_AUTOTUNE_ENABLED` | 75 | 88 | config exercised; learner needs history (`tuning`) |
| on | `CONF_COP_LEARNING_ENABLED` | 94 | 69 | config exercised; learner needs power history (`thermal_model`) |
| on | `CONF_DHW_LEGIONELLA_ENABLED` | 83 | 80 | active (when overdue; companion preserved after switch loop) |
| on | `CONF_DHW_SCHEDULE_ENABLED` | 46 | 117 | active (window demand; both on and off covered) |
| on | `CONF_PRICE_PRIOR_ENABLED` | 81 | 82 | config exercised (`learning`) |
| on | `CONF_STALENESS_ENABLED` | 81 | 82 | config exercised; trigger needs stale sensor (`learning`) |

Totals: **10 `active`**, **25 `config exercised`**. Resolved switches ON per house in `rows3.json`: **min 7, median 14, p95 21, max 25, mean 14.5** (**2,364** `(house, switch_on)` pairs total). Learner/trigger switches without seeded history or triggers are **printed as "config exercised; solver/plan effect not covered (reason)"**, never silently counted as plan-tested.

**Building the set:**
1. All 17,280 combinations of the 10 structural axes are put to `run_config_validators`: 1,800 accepted (67.9 s at load ~3).
2. Those collapse to **150 unique accepted plants** `(layout, mixing_valve_mode, two_zone_enabled, wood_tank_configured, hot_water, buffer)`. **Each gets a house.**
3. Remaining axes (including all 31 switch axes and 8 `day` levels) fill greedily for pairs:

| | houses | total pairs | impossible (`slab_shunt` + other) | unmet (`slab_shunt` non-struct) | refused |
|---|---:|---:|---|---|---:|
| r1, pairs only (98 axes) | 81 | 30,354 | 262 (`243` + `19`) | — | — |
| r1, every accepted plant + pairs | 164 | 30,354 | 262 (`243` + `19`) | — | — |
| r2, every accepted plant + pairs (129 axes) | 163 | 48,198 | 42 (`23` + `19`) | 284 (`slab_shunt`) | 73 (ungated) |
| r3, pairs only (127 axes) | 91 | 47,271 | 42 (`23` + `19`) | 281 (`slab_shunt`) | **0** |
| **r3, every accepted plant + pairs (127 axes)** | **163** | **47,271** | **42 (`23` + `19`)** | **281 (`slab_shunt`)** | **0** |

The 19 non-`slab_shunt` impossible pairs are exact (`spike/r3/rows3.json`): `price_source=entity` without `CONF_PRICE_ENTITY` (1); `valve_upper_direct_slab` with either wood-tank probe (2); `hot_water=combi` with `buffer=absent`/`small` (2), `layout=no_valve` (1), or `mixing_valve_mode=none` (1); `layout=no_valve` with `manual`/`smart_read`/`smart_write` (3); the 3 valve layouts with `mixing_valve_mode=none` (3); `two_tank_4way`/`valve_upper_direct_slab` with `two_zone_mode=auto`/`off` (4); `two_zone_mode=auto`/`off` with `valve_write_target=flow` (2). Total `slab_shunt` impossible pairs dropped from `307` (`23 + 284`) to `304` (`23 + 281`) because `grid_fee_mode` (3 levels) moved into `day`. Plus **1 dedicated cooling house** = **164 nightly houses**.

**A pair counts only where both settings are read and alive.** An axis level that changes no solver input or is never read is printed as not covered and forces another house to hold it (or disqualifies that level).

**Known installs (`dev/audit/config/bundles.json`, `9d7b2d4c`).** R12-OWNER-INSTALL-REPLAY owns the register (1 bundle `install-1`, 7 `described`: `#3225`, `#3289`, `#4001`, `#4242`, `#4244`, `#4239`, `#3616`). In `spike/r3/rows3.json` (`seed=0`), **all 13/13** combinations are present:

| combination | r1 | r2 (`seed=0`) | r3 (`seed=0`) |
|---|---:|---:|---:|
| on/off with return unit, duty control, backup heater | 23, 16, 29 | 7, 16, 22 | 22, 19, 31 |
| combi + switch; combi coil + switch / mode select / own solar | -, 7, 4, 1 | 11, 0, 4, 1 | 7, **1**, 4, 1 |
| switch + own solar; radiators + own solar | 14; 17 | 14; 14 | 12; 10 |
| radiators + hybrid; combi + hybrid | 37; 9 | 37; 8 | 36; 11 |
| large tank + buffer probe; large tank + own solar | 9; 0 | 11; 5 | 10; 2 |
| 750 L shared tank with boiler; room list; masonry heater with solar forecast | install register rows | install register rows | install register rows |

## 3. What each house asserts

| check | passes when | without it |
|---|---|---|
| accepted | `run_config_validators` returns `{}` (verified **0/163 refused** in `spike/r3/rows3.json` after `gate_switches_by_forms`) | 60 of 73 rows are no house |
| **settings read** | (a) every stored key is a declared `CONF_*` (or `"name"`); (b) **`dict(coord.effective_config.raw) == stored`** value-for-value; (c) `OptimizationConfig`, `ThermalParameters`, and `SolveLimits.power_caps_extra` handed to `optimize_in_process` match expected values **derived from `stored` + live HA state** (tariff/PV/cap/duty/away all checked, not skipped); (d) every stored key and mapped entity (**including list-valued keys** `CONF_PV_FORECAST_ENTITIES`, `CONF_ROOM_TEMPERATURE_ENTITIES`, `CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES`, excluding non-entity `CONF_TIBBER_TOKEN`) is recorded as read during init + 3 cycles **excluding whole-mapping copies (`dict(config)` / `{**config}` / `items()` / `values()` / `__iter__`)**; **any `unread_ents` or `unread_stored` refuses the row or disqualifies that level** | 120 special-day rows solved on the default house; `dict(config)` masked unused keys; lost non-`ThermalParameters` keys unseen |
| alive | plan is finite, neither empty nor saturated (except documented `house_size=min` physics); special day changes plan or writes against its **unconfounded ordinary-day twin** (`diff_keys <= DAY_OWNED_KEYS[day]`); no two non-`min` houses give identical `(kwh, dhw_kwh)` | dead houses pass trivially; r2 confounded twins masked `away`/`own_solar`/`power_tariff` |
| plan published | 3 cycles at 30 min from the `Plant`-settled start: status, length, finite, published attributes present | - |
| writes equal the plan | left state of each written entity equals the plan's step, or the published hold reason | a plan not carried out |
| released | `async_set_mode(MODE_OFF, refresh=False)`, one cycle, `async_shutdown(off_restore.async_unload(..., final=True))`: every written entity handed back and every hold names its end | a pump left standing |
| **limits (sum + cap)** | **`power_schedule[t] + dhw_power_schedule[t] <= min(max_power_kw, power_caps_extra[t])`** at every step `t`, tank maximum, quiet/silent and held-off windows (**driven through the coordinator and `quiet_windows.py`**, never `np.full(96, 3.0)` straight to `solve_inputs` — Note 7); **for combi houses, run over 24 h in 15-min steps (96 steps)** nightly (1 h and 6 h find 0/55 over `p_max`, 24 h finds 15/55) | #4938 (sum > `p_max`) and #4942 (sum > `power_caps_extra`) |
| combi step-size (#4939/#4941) | one step against many small ones for a tank that feeds the rooms, including **one row with no outlet limit and the tank near its rating** (nightly lane, ~1 s) | #4939/#4941 (charge refused while rooms draw) |
| cooling house | **all 8 `pump_mode.cooling_spellings()`** (`cool`, `cooldhw`, `cooling`, `coolinganddhw`, `coolingandhotwater`, `coolingdhw`, `coolinghotwater`, `coolonly`) on `CONF_NO_COOLING_CIRCUIT=False` (0 writes while cooling, resumes on `"Heating"`) **and** `CONF_NO_COOLING_CIRCUIT=True` (`supply_hold.return_heating` writes `select.mode` to `"Heating"` without touching `space_sp`/`switch.pump`, then resumes) | cooling circuit overwritten |
| no worse (followed day, p2) | the one number of section 4 | - |

**Outer boundary (Note 3).** Unlike `spike/r3/read3.py` (which stubbed `_fetch_*`), `tests/setup_outcomes.py` feeds prices, weather, and solar irradiance at the outer boundary (`FakeHass` entity states for `price_source="entity"`, `CONF_WEATHER_ENTITY`, and `CONF_PV_FORECAST_ENTITIES`; stubbed HTTP responses for `price_source="tibber"` and `solar_source="open_meteo"`).

**Read proof verified (`spike/r3/read3.py` -> `spike/r3/read3.out`, on `main` `d8f38327b8`):**
- **Copy exclusion:** `CopyFilter` tracks `keys()` + sequential `__getitem__(k)` in exact insertion order in the same caller frame (dropping the buffer on completion) and suppresses `items()`/`values()` views and `TrackedRaw.__iter__`. Self-test: `dict(ec)`, `{**ec}`, `list(ec.items())`, `list(ec.values())`, `list(iter(ec))` on `{"totally_unused_fake_key": 123, "dhw_tank_volume": 200.0}` record `[]`; direct `ec["dhw_tank_volume"]` records `["dhw_tank_volume"]`.
- **Derived fields (zero skipped tariff/PV/cap/duty/away fields):** `exp_peak_price` from `CapacityTariff.marginal_price_per_kw`; `exp_peak_thresh = float("inf")` on a fresh month (`tariff.py:409`, both enabled and disabled); `pv_export_price` from live export entity else static config; `baseline_load_kw` from live `house_power - heat_pump_power` else zeros; `duty_switch_unlatched` from `DutySwitchLearner().config_fields()`; `mode_leg_dhw_min_minutes`/`mode_leg_heat_min_minutes` from `EntryConfig.from_mapping(stored)`; `serves_duty_legs` from `OptimizationConfig.from_mapping(stored)`; away-folded `comfort_temp_day`/`comfort_temp_night`/`target_temp`/`min_temp`/`dhw_min_temp`/`dhw_daily_consumption` from `stored` + live `away_presence_entity`; `power_caps_extra` from `quiet_windows.compose_with_silent`. Only genuinely per-solve framing / learner internals remain in `SKIP_OC_RUNTIME` (`horizon_hours`, `time_step_minutes`, `cycling_cost`, `comfort_weight`, `holiday_dates`, `peak_today`, `duty_switch_stop_probability`, `duty_switch_off_seconds`, `duty_leg_before`, `duty_leg_stopped`, `dhw_approach_minutes`, `away_until`, `away_band`, `unwidened_min_temp`, `price_risk_lambda`) and the 5 live `ThermalParameters` fields (`dhw_inlet_current`, `defrost_derate`, `ambient_humidity`, `dhw_hourly_draw_pattern`, `buffer_room_current`).
- **Clean baselines:** `full_cfg` -> `unknown=[]`, `ec_diff=[]`, `tp_diff=[]`, `oc_diff=[]`, `cap_diff=False` (`unread_stored=24` and `unread_ents=12` caught and refused — conditional inactive entities plus `weather_entity`/`tibber_token` because `_fetch_*` is stubbed in spike). `min_cfg` -> `unknown=[]`, `ec_diff=[]`, `tp_diff=[]`, `oc_diff=[]`, `cap_diff=False` (`unread_ents=["weather_entity"]`, `unread_stored=["weather_entity"]`). Across round-3 house runs: `20/20` (`measured_r3.jsonl` + `measured_r3_small_valve.jsonl`) and `r2 i=136` gave `oc_diff=[]`, `tp_diff=[]`, `cap_diff=False`.
- **Planted controls (ALL refused):**
  - **5/5 coordinator-internal drops with `coord.effective_config.raw == stored` (`ec_diff=[]`):** `coord_drops_away_day` (`tp_diff=['dhw_daily_consumption', 'dhw_min_temp']`, `oc_diff=['comfort_temp_day', 'comfort_temp_night', 'target_temp']`), `coord_drops_quiet_silent_cap` (`cap_diff=True`), `coord_drops_peak_tariff` (`oc_diff=['peak_price_per_kw', 'peak_threshold_kw']`), `coord_drops_pv_export_price` (`oc_diff=['pv_export_price']`), `coord_drops_mode_leg_heat_min` (`oc_diff=['mode_leg_heat_min_minutes']`).
  - **Unread list-valued entity (`ec_diff=[]`):** `unread_list_entities` (`unread_ents=['pv_forecast_entities', 'weather_entity']`).
  - **12/12 round-2 controls (`given != stored`):** `wrapped`, `dhw_tank_volume_lost`, `compressor_modulation_lost`, `pump_duty_mode_lost`, `space_setpoint_unit_lost`, `grid_fee_mode_lost`, `peak_tariff_price_lost`, `special_day_away_lost`, `special_day_quiet_off_lost`, `special_day_grid_rules_lost`, `special_day_pv_lost`, `special_day_peak_lost`.
- **Implication for `generality_matrix.houses()` / `setup_outcomes.py`:** when a house sets a conditional optional entity (like `pv_production_entity` with `pv_enabled=False`, or `room_source_*_entity` with `room_source_*_kind=None`), that row **cannot** count that entity level as read — `setup_outcomes.py` refuses rows with unread active keys/entities and disqualifies unread optional levels so another house where the feature is active must read them (and outer-boundary feeds ensure `weather_entity`/`tibber_token` are read).

**Unconfounded special days vs ordinary twin (`spike/r3/measured_r3.jsonl`, `spike/r3/verify_days3.out`; `confound_keys=[]` on all 16):**
- **`away`** (`r3 i=17`, `no_valve, store, max, winter_mild`, `gfm=none`): `149.5654 → 156.5998 kWh`.
- **`quiet_hours`** (`r3 i=14`, `no_valve, store, default, summer_warm`, `gfm=none`): `2.059 → 2.4556 kWh` (`dhw 3.8728 → 3.822`), writes changed, `over_cap=0.0` (note: pre-fix r2 `measured27.jsonl` flagged `i=110` [`hw=tank, p_max=3.0, over_cap=1.2`] from `tot[:12]` spillover past `09:00`; re-check `i=110` with `tot[:8]` after D2 — Note 4).
- **`pump_held_off`** (`r3 i=1`, `no_valve, small, max, summer_warm`, `gfm=none`): `4.3571 → 4.9263 kWh` (`dhw 3.0294 → 3.4299`).
- **`grid_fee_rules`** (`r3 i=20`, `no_valve, store, max, shoulder`): `99.5801 → 102.4851 kWh` (`r3 i=24`: `9.7287 → 5.471 kWh`).
- **`grid_fee_entity`** (`r3 i=3`, `no_valve, absent, default, shoulder`): `6.8762 → 8.6232 kWh` (`r3 i=13`: `10.1603 → 13.2102 kWh`).
- **`own_solar`** (sunny climate + `coord._solar_radiation_forecast`, `coordinator.py:6274`; outer-boundary HTTP/state feed in `setup_outcomes.py`): `r3 i=85` (`shoulder, max, gfm=none`, `pv_surplus_kwh=9.036 vs 0.0`): **`68.4279 → 67.7057 kWh`**; `r3 i=99` (`summer_warm, max, gfm=none`, `pv_surplus_kwh=25.6779 vs 0.0`): writes `[2, 0, 0]` vs `[1, 0, 0]`. Without solar fed, `changed=False` (caught in `measured_r3.jsonl`).
- **`power_tariff`** (`default`/`max` cold house + seeded `peak_tracker` monthly peaks, because fresh-month `peaks=[]` returns `threshold_kw=+inf` per `tariff.py:409`): `r3 i=29` (`winter_cold, default, gfm=none`, peaks `[1.5, 1.5, 1.5]`): **`31.9873 → 38.25 kWh`**, `max_kw 2.0153 → 3.0`, writes `[2, 0, 1]` vs `[1, 0, 0]`; `r3 i=7` (`winter_mild, max, gfm=none`, peaks `[3.0, 3.0, 3.0]`): **`138.4076 → 139.1023 kWh`**. Without seeded peaks, `changed=False` (caught in `measured_r3.jsonl`).

**Pump sizing & colder climate:** `p_max = clamp(ceil_0.5(1.25 * hl * max(21 - min_out, 5) / cop_est), 1.0, 20.0)` (`config_flow.py` `_number(1, 20, 0.5, 'kW')`). Over `rows3.json` (163 houses): `1.0 kW: 77, 1.5: 21, 2.5: 5, 3.0: 6, 3.5: 8, 7.0: 20, 8.0: 16, 17.0: 10`. Any house planning `0.0 kWh` space heat on its own climate re-runs on `winter_cold` re-sized for `-16°C` (r2: space-alive `14/27 → 18/27`, `17/17` of `default`/`max`). `house_size="min"` (`0.01 kW/K`) loses `0.37 kW` at `-16°C` against `0.30 kW` internal gains (`0.07 kW` net deficit).

**#4942 (from r2, `spike/r2/combi_check.py 4942`) & cooling (`spike/r3/combi_check3.py`):**
- `#4942` reproduced on `main` `d8f38327b8`: combi row 6 hit **`5.444 kW`** on a `5.0 kW` pump with a `3.0 kW` cap (`+2.444 kW` over cap, `+0.444 kW` over `p_max`). In `setup_outcomes.py`, quiet caps must be driven through the coordinator (`quiet_windows.py`), not straight `np.full(96, 3.0)` to `solve_inputs` (Note 7).
- Cooling verified on `main` `d8f38327b8` (`spike/r3/combi_check3.out`): **8/8** `pump_mode.cooling_spellings()` hold writes and resume on `"Heating"` when `CONF_NO_COOLING_CIRCUIT=False` (`cool_calls=[]`, `heat_calls` writes `select.mode`, `number.space_sp`, `switch.pump`); **8/8** call `supply_hold.return_heating` (writing `select.mode` to `"Heating"` without touching `number.space_sp` or `switch.pump`) when `CONF_NO_COOLING_CIRCUIT=True`, then resume on the next cycle.

**Known red.** A table of `(house, check, open issue)`. An entry without an open issue fails, and so does an entry whose check passes. Nothing is skipped.

## 4. The followed day (p2; `Plant` itself moves to p1)

- **Plant (`tests/house_plant.py`):** two-node stores, a real valve, parameters up to 15 % off the planner's. Imports `valve_store.two_zone_uas`, `valve_store.valve_ua`, and `TM.DHW_WOOD_COIL_EFFECTIVENESS`; replaces `ThermalModel(p).dhw_draw_rates` with the household's own draw table.
- **Entity-driven actuation:** drives the plant from written entity states (`switch`, `number` setpoints, `select` mode, `mixing_valve_write`, `capacity_limited` switch), never plan arrays directly.
- **Settled start (every house, p1 & p2):** 1 day of `Plant` on the pump's own thermostat before cycle 0. Verified `settle_src="plant"` on **27/27** r2 houses (`0.034–0.057 s`) and **22/22** r3/r2w runs (`0.040–0.065 s`) = **49/49**.
- **Intervals & arms (explicit):** 3 arms at 30 min (`48` cycles each: as set up, millionth-moved-price null, 1 enabled feature off — rotating over both shipped-off and shipped-on switches that are ON) **plus 1 baseline arm (`as set up`) at 2 h (`12` cycles)** = **`156` cycles/house**. (The 3-arm 2-h alternative is `180` cycles/house, priced in section 5 for comparison.)
- **The one number:** `bill + comfort_terms - end_heat_value`, using `GridFeeSchedule.interval_fee`, `pv_export_price` on self-consumed share `min(total_kw, pv_kw[i])`, `tariff.peak_cost(total_power, baseline_load, bill)`, and `_comfort_terms_batch` less end heat. Missed hot water and any broken hard limit stand beside the number and are never bought with money.
- **Feature-toggle rotation:** at `1/7` nightly (`24` houses/night, each house followed once/week), rotation takes **median 14, p95 21, max 25 weeks** on `rows3.json` (`max 21` on `rows2.json`; `25` nights if all 163 run nightly).
- **House 23 (Note 10):** round 1's house 23 (`no_valve`, `store`, `hot_water=none`, `day=quiet hours`, `CONF_HEAT_PUMP_SWITCH_ENTITY=present`, `pump_duty_mode=off`, switch on in 24/48 idle cycles) stays first to inspect; known-red with an open issue if a product fault.

## 5. Time budget (measured, rounds 2 + 3)

**12/12 `(layout, buffer)` cells are now directly measured (zero proxy cells)** across **37 completed houses** (`27` in `spike/r2/measured27.jsonl` at load 14–20 + `2` r2 worst-case in `spike/r3/measured_r2_worst.jsonl` at load 5.0–6.7 + `8` r3 `small`-buffer valve in `spike/r3/measured_r3_small_valve.jsonl` at load 4.7–7.4), plus **`r3 i=119` cycle-0 probe** (`spike/r3/i119_probe.txt`, load 8.4):

| `(layout, buffer)` | pop (`r3`) | meas (`r2+r3`) | own 3 cyc mean | live 3 cyc mean | max single cyc |
|---|---:|---:|---:|---:|---:|
| `no_valve`, `absent` | 9 | 3 | 6.02 s | 6.02 s | 5.95 s |
| `no_valve`, `small` | 8 | 2 | 7.63 s | 7.63 s | 5.68 s |
| `no_valve`, `store` | 8 | 3 | 2.11 s | 5.66 s | 4.63 s |
| `single_tank_valve`, `absent` | 26 | 2 | 39.47 s | 39.43 s | 36.44 s |
| `single_tank_valve`, `small` | 29 | **4** | 41.07 s | **75.59 s** | 44.66 s |
| `single_tank_valve`, `store` | 39 | 6 | 22.74 s | 23.24 s | 31.68 s |
| `two_tank_4way`, `absent` | 7 | 1 | 4.95 s | 4.20 s | 1.60 s |
| `two_tank_4way`, `small` | 6 | **3** (+1 probe) | 114.60 s | **134.05 s** | **`113.70 s`** (probe **`143.82 s`**) |
| `two_tank_4way`, `store` | 9 | 2 | 41.10 s | 41.10 s | 19.85 s |
| `valve_upper_direct_slab`, `absent` | 7 | **6** | 4.90 s | 34.19 s | **66.59 s** (`r2 i=136`) |
| `valve_upper_direct_slab`, `small` | 6 | **4** | 60.87 s | **81.69 s** | 44.88 s (`r2 i=130`: `83.42 s` / 3 cyc) |
| `valve_upper_direct_slab`, `store` | 9 | 1 | 4.67 s | 4.67 s | 1.61 s |

**Worst-case houses measured individually (Revise 3):**
- **`r2 i=130`** (`valve_upper_direct_slab, small, tank, max, winter_mild, p_max=8.0`): `cyc=[16.814, 33.561, 33.046]` s (`83.42 s` total, matches r2's `83.9 s` proxy).
- **`r2 i=136`** (`valve_upper_direct_slab, absent, tank, default, summer_warm → winter_cold`): own `3.58 s`; cold `cyc=[49.545, 66.591, 62.626]` s (`178.76 s` total, `66.59 s` max cyc at load 6.5–6.7 vs r1 `132.95 s/cyc`).
- **`r3 i=112`** (`two_tank_4way, small, none, max, shoulder, power_tariff`): `cyc=[107.275, 109.194, 113.698]` s (`330.17 s` total, `113.70 s` max cyc -> `91.0 min` for 48 cyc).
- **`r3 i=119`** (`two_tank_4way, small, none, max, winter_mild, own_solar, p_max=8.0`): **cycle 0 = `143.82 s` CPU** (`218.98 s` wall at load 8.36; cycle 1 exceeded 240 s wall cap) -> **`115.1 min` CPU for 48 cyc** (`143.8 min` if combined with 12 cyc at 2 h!).

**Stratum-weighted totals (`r2` 12.502 s/cyc baseline vs `r2+r3` 12.800 s/cyc, 163 houses + 140 twins + 55 combi 24 h + 1 cooling):**

| run | houses | r2 CPU | **r3 CPU** | on 4 cores (`r3`) | shard sizing |
|---|---:|---:|---:|---:|---|
| nightly, live 3 cyc (after cold rerun) | 163 | 101.9 min | **104.3 min** | 26.1 min | — |
| nightly, pre-cold own-climate cycles (Note 5) | ~57 | 2.7 min | **2.7 min** | 0.7 min | `13/37 × 163 × 2.80 s` |
| nightly, ordinary-day twin (3 cyc) | 140 | 93.6 min | **93.6 min** | 23.4 min | r2 twin projection |
| nightly, settle + let-go | 163 | ~0.3 min | **~0.3 min** | ~0.1 min | — |
| nightly, 55 combi rows (24 h, 15 min) + #4939/#4941 | 55 | 8.8 min | **8.8 min** | 2.2 min | RCA `c9110dfb3e` |
| nightly, cooling house (8 spellings × 2 modes) | 1 | <0.2 min | **<0.2 min** | <0.1 min | `combi_check3.py` |
| **nightly total (p1)** | **164 + 55** | **~207 min** | **~210 min** | **~53 min** | **1 job (4 cores) or 2 shards × 27 min** |
| followed day, 1 arm @ 30 min (48 cyc, all) | 163 | 27.2 h | **27.8 h** | 7.0 h | longest: `r3 i=119` **`115.1 min` CPU** |
| followed day, 3 arms @ 30 min + 1 arm @ 2 h (**`156` cyc**, all) | 163 | 88.3 h | **90.4 h** | 22.6 h | shard by `(house, arm, interval)` |
| followed day, 3 arms @ 30 min + 3 arms @ 2 h (`180` cyc, alt.) | 163 | 101.9 h | **104.3 h** | 26.1 h | not chosen; reference only |
| **Option A: `1/7` nightly (`24` houses, `156` cyc)** | **24** | **13.0 h** | **13.3 h** | **3.3 h** | **4–6 shards by `(house, arm, interval)`** |
| Option A annualized (`163/7 = 23.29` houses, `156` cyc) | 23.29 | **12.6 h** | **12.9 h** | 3.2 h | reconciles `13.0` vs `12.6` (`13.3` vs `12.9`) |
| pull request (diff-reached, capped) | M ≤ N | 20 min | **20 min** | 5 min | 1 runner (4 cores) |

**Shard rule (`(house, arm, interval)`, provisional 120-min cap).** Each followed house produces **4 shards**: `(h, as_set_up, 30m)` [48 cyc], `(h, null, 30m)` [48 cyc], `(h, feature_off, 30m)` [48 cyc], and `(h, as_set_up, 2h)` [12 cyc] — so 30-min and 2-h runs **never** combine inside one shard past the cap. At `r3 i=119`'s probe speed (`143.82 s/cyc`), 48 cycles = **`115.1 min` CPU** (leaving `4.9 min` margin below `120 min`) and 12 cycles = **`28.8 min` CPU**; at `r3 i=112`'s `113.70 s/cyc`, 48 cycles = `91.0 min` and 12 cycles = `22.7 min` (whereas `(house, arm)` would hit `143.8 min` on `r3 i=119` and `132.9 min` at r1 `i=136`). **The `120-min` cap is provisional until the post-D2 quiet-box measurement of all 163 houses** (raise to `150–180 min` if the quiet-box max still exceeds `~125 s/cyc`). Longest-first bin packing onto 4–6 runners runs `24` houses in ~`33–50 min` avg wall (`13.3 CPU h / 4–6`).

**What a pull request runs (unchanged shape + module constants).** The nightly job writes a per-house function-reach map (`sys.monitoring` `PY_START`) as a **workflow artifact**, not a tracked file. A PR runs houses hitting any changed function, rarest first, then cheapest, until 5 min are full. Any diff touching a module-level assignment/constant (AST node outside `def`/`class`) or a non-Python data file (`dev/audit/config/objective.json`) is treated as **reaching all houses** and filled rare-first / cheapest-first to 5 min. Without a readable artifact it runs the cheapest houses covering every plant axis level. It always prints `reached N, run M, left to the night N-M`. `tests/closure.py` decides whether the script runs.

## 6. Printed as not covered

Three settings at once outside the plant axes; `slab_shunt` (`304` impossible pairs: `23` structural + `281` non-structural); the 19 other impossible pairs; `>2` zones and the room list until install-register rows are in; `CONF_HYBRID_SOURCE_ENABLED` until added via `_F` or install rows; **cooling as a heating/cooling plan** (`README.md:299`: "There is no cooling mode and no cooling plan"; hold+resume and `return_heating` across all 8 spellings are tested); **25 `config exercised` learner/trigger switches' plan effect** (vs **10 `active`** switches — matching the 35 rows of section 2's table; config ON is exercised, plan effect awaits history/trigger fixtures); `house_size=min` space-heat aliveness (`0.01 kW/K` loses `0.37 kW` at `-16°C` vs `0.30 kW` internal gains); a real recorder, real Home Assistant timing and slow computers (`tests/nightly_ha.py`); weather unlike its forecast (#4934, R12-CLASS-CLOSE-PRODUCT); houses reached and not run on a PR; houses not yet followed in the current weekly/`25`-week (`rows3.json`) rotation; any axis level that changes no solver input or is never read.

*(Removed from "not covered": **"mapped entities nobody read"** — unread entity keys, including list-valued keys, now refuse the row or disqualify the level in section 3.)*

Units, languages and Home Assistant versions stay axes (pairs ask for them; they cost ~0 s). `operation_mode` is not a stored setting: exercised via `async_set_mode`.

## 7. After D2

Batch D2 changes outcomes and timings and is not in `main` `d8f38327b8`. Once D2 lands, re-measure on a **quiet box** before building p2 (and before locking the shard cap):
1. Full **163-house** CPU seconds (3 cycles + pre-cold own-climate cycles + cold rerun + twin + settle + let-go), replacing the 37-house projection and explicitly re-measuring **`r3 i=112`, `r3 i=119`, `r2 i=130`, `r2 i=136`, and all `small`-buffer valve houses** before locking the shard cap (currently provisional `120 min`).
2. Every plan, alive count (including `own_solar` on sunny climate with solar fed, and `power_tariff` with seeded monthly peaks), `ec_diff`/`oc_diff`/`tp_diff`/`cap_diff`, and `unread_stored`/`unread_ents` output (with outer-boundary weather/price/solar feeds).
3. The 55 combi 24 h rows, #4942 coordinator-driven cap check (`row 6` must drop from `5.444 kW` to `<= 3.0 kW`), **`i=110` (`hw=tank, p_max=3.0`) re-check with `tot[:8]`** (Note 4), and #4939/#4941 one-step-vs-many check.
4. The four round-1 followed days (plus house 23 inspection), **final shard cap**, and **per-house null noise**.
The 163 houses and 150 plants come from the forms and move only when the forms do (`R12-MOVE-M4-OPTIONS-SCHEMA`, `R12-NZONE-CONFIG-FLOW`, `R12-OWNER-COMBI-LAYERED-P0`). Nothing is re-recorded because the set is built at run time.

## 8. Alternatives

- **Use today's 73 rows.** Lost: 60 are no house; 0 are combi (`CONF_DHW_COMBI_TANK_ENABLED`).
- **Keep `grid_fee_mode` in `base_axes` while `apply_day("ordinary")` forces `"none"`.** Lost: confounded 70/105 non-ordinary, non-grid-fee rows in `rows2.json`.
- **Shard by `(house, arm)` (combining 30 min + 2 h).** Lost: `r3 i=119` hits `143.8 min` CPU (r1 `i=136`: `132.9 min`), breaching the 120-min cap.
- **Keep `dict(config)` inside read tracking.** Lost: marks `"totally_unused_fake_key"` as read (`0/156` unread in r2 vs 24 caught on `full_cfg` in r3).
- **Run the 55 combi 24 h rows on every PR.** Lost: 2.2 min on 4 cores × ~1,668 runs/30 d = 3,670 min/30 d (RCA `c9110dfb3e`).
- **Follow all 163 houses every night (Option B).** Rejected by Orchestrator ruling (Option A chosen: `90.4 CPU h/night` vs `13.3 CPU h/night` [`13.0` r2]).
- **One axis for all 1,800 accepted combinations.** Lost: 1,800 × 8 price shapes.
- **File-level PR reach map.** Lost: 95 of 107 files are hit by every house.
- **Check `ThermalParameters` alone for settings read.** Lost: misses all non-`ThermalParameters` keys and coordinator-internal drops.

## 9. Evidence plan, order, files

1. **Failing first:** `houses()` refuses 60 of today's 73 rows; `read3.py` copy-filter self-test, 5/5 coordinator-internal drops (`ec_diff=[]`), unread list-valued entity (`pv_forecast_entities`), and 12/12 r2 controls all refused; combi sum check red on `main` `d8f38327b8` (`row 6` 5.444 kW > 3.0 kW cap, > 5.0 kW `p_max`; 15/55 over `p_max` at 24 h).
2. **Mutations, each red in ≥1 house:** write dropped; wrong step written; release removed; quiet hours / `power_caps_extra` ignored (driven via `quiet_windows.py`); `p_max` passed by 0.1 kW (sum); feature made worse on purpose; pump standing all day; unread key or list-valued entity; coordinator drops away / quiet cap / peak tariff / PV export price / mode-leg minimum while `effective_config.raw == stored`; cooling mode written through (all 8 spellings, both `no_cooling_circuit` values); two equal non-`min` houses; stale known-red entry; `grid_fee_mode` confounding ordinary twin.
3. **Null control:** same house twice is byte-identical; millionth-moved-price arm measures per-house noise.
4. **Goldens and claims:** none move. `tests/setup_outcomes.py` and `tests/house_plant.py` are classified in `tests/closures.json` and `tests/closure.py` (updating lines 233–236 of `tests/closure.py`).
5. **CI permissions & hot files:** `.github/workflows/tests.yml` sets workflow-level `permissions: contents: read` (lines 182–183); the PR job reading the nightly reach artifact adds job-level `permissions: actions: read` (matching existing jobs at lines 1609, 2170, 2486; **`fast` at line `189`** lacks it — Note 8; line `1655` is the `nightly_status.py` comment). Hot / code-owned files: `tests/generality_matrix.py`, `tests/setup_outcomes.py` (new), `tests/house_plant.py` (new, shared with `R12-OWNER-SLOW-DEVICE-FALLBACK` and `R12-OWNER-CIRCULATION-PLANNING`), `tests/closures.json`, `tests/closure.py` (`@tvofi`), `.github/workflows/nightly.yml` (`@tvofi`), `.github/workflows/tests.yml` (`@tvofi`).
6. **Two parts:**
   - **p1:** `tests/house_plant.py` (settled start), `generality_matrix.houses()` (with `grid_fee_mode` moved into `day`, derived 35 switches, companions after loop, **`gate_switches_by_forms`**, combi option ON, `sum` check in `validate_optimizer_result`), `tests/setup_outcomes.py` (copy-free read proof + list entity keys + derived field checks + unread refusal, outer-boundary weather/price/solar feeds, seeded monthly peaks for `power_tariff`, coordinator-driven `quiet_windows.py` caps, 3 cycles + pre-cold own-climate + cold rerun + unconfounded twin + let-go, 55 combi 24 h lane + #4942 + #4939/#4941, cooling house across all 8 spellings + `no_cooling_circuit=True`), `tests/closure.py`, `tests/closures.json`, nightly workflow artifact + PR selector (`actions: read`, module-constant rule).
   - **p2:** followed day at 30 min (3 arms) and 2 h (1 arm = `156` cyc) driven by written entity states, entity-priced one number (grid fee, peak tariff, own solar), feature rotation arm (shipped-off + shipped-on; max 25 weeks on `rows3.json`), known-red gate, **`(house, arm, interval)`** sharding with provisional 120-min cap locked after D2 quiet-box measurement.

After: `R12-SIMPLIFY-P08` and landing of batch D2. Shares rows with `R12-OWNER-INSTALL-REPLAY`; shares `tests/house_plant.py` with `R12-OWNER-SLOW-DEVICE-FALLBACK` and `R12-OWNER-CIRCULATION-PLANNING`.

**Rules and constants added:** 3 cycles; 5 min PR budget; **`1/7` nightly share** (Option A ruling); **`(house, arm, interval)`** sharding with provisional 120-min cap (to be locked post-D2); `1.25×` pump-sizing margin clamped to `[1, 20] kW`; 24 h / 15 min combi horizon; `SKIP_OC_RUNTIME` / 5 live `ThermalParameters` fields.

**Not proven in round 3:** full 163-house timing on a quiet box (`37` completed + `r3 i=119` cycle-0 probe under shared load 4.7–20); `r3 i=119` cycles 1–2 exceeded the 240 s probe cap; outer-boundary HTTP/state feeds for `price_source`/`weather`/`solar` (verified via `_solar_radiation_forecast` and `peak_tracker` seeding in `verify_days3.py`); followed day with written-entity actuation, grid/peak/PV pricing, and feature arm; `house 23` remains unexamined.

See `spike/r3/README.txt` for exact reproduction commands and committed output files. Seat tokens: not reported by the harness for this seat.
