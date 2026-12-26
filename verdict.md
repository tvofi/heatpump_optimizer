Design review: approve 40810414ff427966bb50d2bd6d5de59c5a650f43

Reviewed against `main` `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1) and prior verdict `a8e3ac01b817762d0d842544fc66e9bd0508021` (on `003ab3f17f2edc03a65ab71d3f5887308f10fddb`).
Binding orchestrator ruling honored: Option A (`1/7` nightly, `24` houses/night, 4–6 runners, full matrix weekly) is treated as settled; `design.md` faithfully reconciles `rows3.json` (max `25` weeks rotation after companion ordering fix; `13.3 CPU h` for `24` houses / `12.9 CPU h` annualized at `163/7`, vs r2's `13.0` / `12.6 CPU h`, with all 12/12 `(layout, buffer)` cells measured).

## Prior revise points (`a8e3ac01`)

- **1. `harness` (read proof): closed.** `spike/r3/read3.py` adds `CopyFilter` (`keys()` + insertion-order `__getitem__` in the same caller frame; `items()`/`values()`/`__iter__` suppressed), checks list-valued entity keys via `ENTITY_KEYS` (`_entity`/`_entities`/`_sensor`, excluding `CONF_TIBBER_TOKEN`), refuses non-empty `unread_ents` or `unread_stored` (and removes `"mapped entities nobody read"` from section 6), derives tariff/PV/cap/duty/away fields independently from `stored` + live HA state, and catches 5/5 coordinator-internal drops (`ec_diff=[]`), `unread_list_entities` (`ec_diff=[]`), and 12/12 r2 controls.
- **2. `harness` (`grid_fee_mode` twin confound): closed.** `spike/r3/gen3.py` removes `grid_fee_mode` from `base_axes`; `day` owns `CONF_GRID_FEE_MODE` exclusively (`none: 123, entity: 20, rules: 20`). `rows3.json` has `twin_confounded=0` across all 163 rows (`diff_keys <= DAY_OWNED_KEYS[day]`). All 7/7 special days have unconfounded alive proof (`confound_keys=[]`): `away` (`i=17`), `quiet_hours` (`i=14`, `over_cap=0.0`), `pump_held_off` (`i=1`), `grid_fee_rules` (`i=20, 24`), `grid_fee_entity` (`i=3, 13`) in `measured_r3.jsonl`; `own_solar` (`i=85` shoulder, `i=99` summer_warm) and `power_tariff` (`i=29` winter_cold default, `i=7` winter_mild max) in `verify_days3.out`.
- **3. `harness` (worst-case houses & shard cap): closed.** Sharding moves to `(house, arm, interval)` (4 shards/house: 3 × 48 cyc @ 30 m + 1 × 12 cyc @ 2 h = `156` cycles explicitly; `180`-cycle alternative priced for reference). `24` houses/night (`13.0` r2 / `13.3` r3 CPU h) is reconciled with `163/7 = 23.29` (`12.6` r2 / `12.9` r3 CPU h). `r2 i=130` (`83.42 s`), `r2 i=136` (`178.76 s` cold, `66.59 s` max cyc), 8 `r3` `small`-buffer valve houses (`n=3–4` per `valve+small` cell; 12/12 cells directly measured, zero proxies), and `r3 i=119` cycle-0 probe (`143.82 s` CPU, `115.1 min` for 48 cyc) are recorded. Provisional `120-min` shard cap explicitly awaits post-D2 quiet-box measurement of all 163 houses.

## Prior notes (`a8e3ac01`)

- Notes 1–8 addressed: companion ordering (`elastic_on_leg_off=0`, `free_on_leg_off=0`), `gate_switches_by_forms` in `gen3.py:main()` (`refused=0`; `68` `flow_curve_cop_enabled`, `1` `dhw_wood_coil_enabled` dropped), section 6 count (`25 config exercised`, `10 active`), `i=110` post-D2 `tot[:8]` re-check, pre-cold own-climate cycles (`2.7 min`), 8/8 `pump_mode.cooling_spellings()` on both `no_cooling_circuit=False` and `True`, coordinator-driven `quiet_windows.py` contract, and `.github/workflows/tests.yml` `fast` line (`189`, with `1655` noted as the `nightly_status.py` comment). Notes 9 and 10 carry forward below.

## Independent verification on Linux (against `d8f38327b8`)

- `spike/r3/combi_check3.py`: exact byte-for-byte match with committed `spike/r3/combi_check3.out` (8/8 `hold_all_ok`, 8/8 `return_all_ok`).
- `spike/r3/read3.py` on `spike/r3/rows3.json`: exact byte-for-byte match with committed `spike/r3/read3.out` (`copy_filter_ok=True`, `baseline_clean_fields=True`, `coord_controls_ok=True`, `list_entity_ok=True`, `r2_controls_ok=True`; ran cleanly on Python 3.14.7 as well as CPython 3.12 semantics).
- `spike/r3/verify_days3.py` on `spike/r3/rows3.json`: exact byte-for-byte match with committed `spike/r3/verify_days3.out` (`changed=True`, `confound_keys=[]` for `i=85, 99, 29, 7`).
- `spike/r3/rows3.json` recomputed: 163 houses, 93 base axes (233 levels, `dropped_base_axes=['grid_fee_mode']`), 127 total axes (309 levels), 47,271 total pairs (46,948 covered + 42 impossible [23 `slab_shunt` + 19 other] + 281 unmet `slab_shunt` = 323), 35 `DEFAULT_*_ENABLED` switches (30 off, 5 on; 3 without default: `CONF_DHW_ENABLED`, `CONF_HYBRID_SOURCE_ENABLED`, `CONF_WOOD_FURNACE_ENABLED`), every ON/OFF count exact, per-house resolved ON counts min 7 / median 14 / p95 21 / max 25 / mean 14.50 / sum 2,364, `p_max` histogram exact, `refused=0`, `twin_confounded=0`, `companion_clobber={elastic_on_leg_off:0, free_on_leg_off:0}`.
- Stratum-weighted timing recomputed from `measured27.jsonl` (27) + `measured_r2_worst.jsonl` (2) + `measured_r3_small_valve.jsonl` (8) = 37 houses (12/12 cells): `6,259.19 s` (`104.32 min`), `12.8000 s/cyc`, pre-cold `2.67 min` (r2: `2.74 min`), followed day `27.82 h` (48 cyc) / `90.41 h` (156 cyc) / `104.32 h` (180 cyc), Option A `13.31 h` (24 houses) / `12.92 h` (`163/7`); r2 `12.502 s/cyc` figures (`101.89 min`, `27.17 h`, `88.31 h`, `101.89 h`, `13.00 h`, `12.62 h`) all exact. `oc_diff=[]`, `tp_diff=[]`, `cap_diff=False`, `settle_src="plant"` on 20/20 r3 runs and `r2 i=136` (`r2 i=130` pre-fix `oc_diff=["peak_threshold_kw"]` transparently noted in `spike/r3/README.txt`). `r3 i=119` (`two_tank_4way, small, none, max, winter_mild, own_solar`): `143.82 s/cyc` -> `115.1 min` (48 cyc), `28.8 min` (12 cyc), `143.8 min` (60 cyc); `r3 i=112` `113.698 s/cyc` -> `91.0 min` (48 cyc).
- Simplicity & generality (owner 2026-12-25 ruling): no special-case threshold or gate for any single test row (`tot[:8]` is exact `(09:00 - 07:00) / 15 min` geometry at cycle 2; `p_max <= 1.0 -> p_min = 0.0` is general physics; `house_size=min` is a full axis level; `120-min` shard cap is provisional pending post-D2 quiet-box measurement).
- `origin/main` citations verified at `d8f38327b87267b91f14ac81d5583ce166e986e0`: `tariff.py:409`, `coordinator.py:2642, 5399, 5416, 6274, 8507-8511, 9065-9076, 9512-9516`, `config_flow.py:1783, 1799-1800, 3730, 3733`, `README.md:299`, `.github/workflows/tests.yml:182-183, 189, 1609, 1655, 2170, 2486`, `tests/closure.py:233-236`, `pump_mode.cooling_spellings()` (exact 8 spellings), and `const.py` (no entity-like keys outside `_entity`/`_entities`/`_sensor` except boolean `CONF_HEAT_METER_SEES_DHW`). No case-colliding paths in `40810414`.

## Notes for the fixer

1. `spike/r3/read3.py:85` (`SKIP_OC_RUNTIME`): `price_risk_lambda` is passed directly from `ctx._config.price_risk_lambda` (`coordinator.py:5416`), and `comfort_weight` / `cycling_cost` return configured values when `comfort_learning_enabled` / `wear_autotune_enabled` are `False` (`coordinator.py:9074-9075, 9514-9515`); check `price_risk_lambda` (and configured `comfort_weight`/`cycling_cost` when those flags are off) in `tests/setup_outcomes.py`.
   Carry: R12-OWNER-SETUP-TESTS
2. `spike/r3/read3.py:294` comment vs line 307: comment says `threshold is inf when enabled, 0.0 when disabled`, whereas line 307 unconditionally sets `exp_peak_thresh = float("inf")` (matching `coordinator.py:5399` and `tariff.py:409-410`); align the comment when porting to `tests/setup_outcomes.py`.
   Carry: R12-OWNER-SETUP-TESTS
3. `spike/r3/read3.py:133-158` vs `fault_hold.py:91`: suppressing `dict(config)` drops key reads made through the resulting plain dict (e.g. `InputReader(hass, dict(config)).read_bool(CONF_HEAT_PUMP_FAULT_ENTITY)` at `fault_hold.py:91`); verify in `tests/setup_outcomes.py` that no active entity key read only via a `dict(config)` copy is misreported as unread.
   Carry: R12-OWNER-SETUP-TESTS
4. `design.md:133`: `combi coil + mode select = 4` counts `i=37, 51, 93, 114`, though `gate_switches_by_forms` drops `dhw_wood_coil_enabled` on `i=114` (`combi_needs_store`), leaving 3 gated `combi + wood_coil + wood_tank + mode` rows (`i=37, 51, 93`); all 13/13 install combinations remain present (`i=51` covers `combi + wood_coil + switch + mode + own_solar`).
   Carry: R12-OWNER-SETUP-TESTS
5. `design.md:167-173`: values are formatted `day -> twin` (consistent across the section, though `twin -> day` reads more naturally for `i=17, 29, 7, 85`).
   Carry: R12-OWNER-SETUP-TESTS
6. `design.md:205`: `two_tank_4way, absent` `max single cyc` (`1.60 s`) is from `cold_rerun` (`[1.599, 1.296, 1.3]`), matching the `live` convention across all 12 cells; own-climate cycle 1 was `1.808 s`.
   Carry: R12-OWNER-SETUP-TESTS
7. `design.md:5`: cited handoff refs have moved since r2/r3 (`handoff/r12-owner-install-replay` `9d7b2d4c` -> `58a1c10d`; `handoff/r12-owner-circulation-planning` `64c2335a` -> `c1ed98e9`); re-pin when implementing p1.
   Carry: R12-OWNER-SETUP-TESTS
8. `design.md:10, 190, 250-255`: post-D2 quiet-box measurement must confirm full 163-house timings, rotation weeks (`rows3.json` max `25` weeks vs `rows2.json` max `21`), final shard cap (provisional `120 min`, checked against `r3 i=119` `143.82 s/cyc`), and `i=110` with `tot[:8]`.
   Carry: R12-OWNER-SETUP-TESTS
9. `design.md:154, 284`: outer-boundary HTTP/state feeds (`price_source="tibber"`, `weather_entity`, `solar_source="open_meteo"`) and seeded monthly `peak_tracker` peaks remain to be wired at the outer boundary in p1 `tests/setup_outcomes.py`.
   Carry: R12-OWNER-SETUP-TESTS
10. `gen3.py:249-253` + `design.md:277`: `generality_matrix.houses()` must keep `SWITCH_COMPANIONS` after the switch loop, `grid_fee_mode` owned exclusively by `day`, and `gate_switches_by_forms` enabled; `setup_outcomes.py` must drive quiet caps through `quiet_windows.py` and keep `own_solar` on sunny climates + `power_tariff` on `default`/`max` cold houses.
    Carry: R12-OWNER-SETUP-TESTS
11. Confirm `tests/house_plant.py` is imported (not copied) by `R12-OWNER-SLOW-DEVICE-FALLBACK` and `dev/audit/harnesses/r12_circulation_tank_stop.py`.
    Carry: R12-OWNER-CIRCULATION-PLANNING
12. House 23 (`switch.matrix_pump` on in 24/48 idle cycles) stays first to inspect in p2 / post-D2.
    Carry: R12-OWNER-SETUP-TESTS

Seat tokens: not reported by the harness for this seat.
