Fix review: blocked df12bb7e673355569dce3f13c76e9da867dd0519 test-regression: tests/features_plan.py:11342 fails on head (passes on 1a1ffae6), comfort_band.py:210 selector-max boundary mutant survives, and D12 independent-plant comparison is missing
pending-ci: gate

Round 1 review of `df12bb7e673355569dce3f13c76e9da867dd0519` over base `1a1ffae66528975692628821187f5be7e50d9f2c` (batch D2 candidate, unmerged). Only this group's own diff (30 files, +406/-121) is judged. `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/structure_budgets.json`, and `tests/closures.json` are untouched. `dev/governance/roles/fix-review.md` matches `origin/main` (only `architect-planner.md` differs). All 9 commits use `hpo-fixer <70032254+tvofi@users.noreply.github.com>` with no trailers; `ref_privacy.py guard` exited 0.

## Blocking findings

- **Finding 1 (`test-regression`): `tests/features_plan.py:11342-11350` fails on head and passes on base `1a1ffae6`.**
  The check `"a bound the group does not store stays 0.5 K from the one it does, on both sides"` expects `zone_solver.own_figures` to clamp stored night figures at `bottom`. Because `zone_solver.py:115-127` now clamps night figures at `bottom - config.night_min_offset` (including when `zone.min_c` is `None` and `bottom` is derived from `zone.max_c - BAND_GAP_C`), three assertions flip:
  - `high` (`comfort_max_c=18.0`, `comfort_night_c=17.0`): `comfort_temp_night` `17.5` -> `17.0`
  - `under` (`comfort_max_c=18.0`, `comfort_night_c=18.0`, house weekend night `15.0`): `comfort_temp_night_weekend` `17.5` -> `17.0`
  - `wide` (`comfort_max_c=25.0`, `comfort_night_c=17.0`): `comfort_temp_night` `19.0` -> `18.5`
  Direct execution of `_nz_bounded` printed `BASE PASS=True` at `1a1ffae6` and `HEAD PASS=False` at `df12bb7e`. Either update the test (and confirm with tvofi that `max_c`-derived floors also drop by `night_min_offset` at night) or keep `bottom` when `zone.min_c is None`.
  Carry: r12-owner-night-minimum

- **Finding 2 (`mutation-vacuous`): `comfort_band.py:210` selector-max boundary mutant survives.**
  Mutating `if night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX:` to `< COMFORT_TEMP_NIGHT_SELECTOR_MAX` survived all 34 extracted checks from `tests/features_model.py:8233-8349`, `tests/config_flow_steps.py:1537-1600`, `tests/features_plan.py:5479-5527`, and `tests/entities.py:17417-17421`. `tests/config_flow_steps.py:1563-1565` sets `min_temperature=24.5, night_min_offset=0.5, comfort_temp_night=24.0` (`night == night_limit`, so `<` and `<=` behave identically). No test in the repository passes `night < night_limit == COMFORT_TEMP_NIGHT_SELECTOR_MAX` (for example `min_temperature=24.5, night_min_offset=0.5, comfort_temp_night=23.5`). Note: `tests/features_plan.py:11342` also covers `zone_solver.py:127` (`out[weekend] = inside(house[weekend] + moved, under)`), which survived the extracted 34-check subset because that test was not updated.
  Carry: r12-owner-night-minimum

- **Finding 3 (`class-open`): D12 combination matrix and independent-plant before/after comparison are missing (tvofi order and decision, 2026-12-25).**
  `BODY.md` explicitly records `"Not done: no independent-plant before/after per row for a night value in the band."` Its matrix collapses `"emitter kinds, valves, stores, heat sources, actuators, hot water, cooling, optional sensors"` into one `"unchanged"` row instead of enumerating the D12 axes (`tools/audit/check_scopes.py --repo . --population`: `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0`), and provides no one-number independent-plant comparison (bill plus product-weighted comfort terms, end heat priced by replacement cost) for the rows that move at default `0.5` (`null_zoned_inband`, `zone_own_min_house_night_18.5`) or at non-default `night_min_offset` (`0.0`, `3.0`).
  Carry: r12-owner-night-minimum

## Notes

- **Note 1 (default `0.5` byte-identity and `zone_groups.py` consistency):**
  Direct `HeatPumpOptimizer.optimize` comparisons at `1a1ffae6` vs `df12bb7e` confirmed `IDENTICAL=True` for `null_1z`, `null_2z`, `null_dhw`, `null_zoned_high_night`, `band_night_18.5`, and `band_night_18.5_dhw`. Confirmed `IDENTICAL=False` at default `night_min_offset=0.5` for:
  1. `null_zoned_inband` (`ZoneGroupSpec("b", "b", comfort_night_c=18.5)`, `comfort_min_c=None`, house `min_temp=19.0`, `comfort_temp_night=19.5`): zone `b` night target moved `19.0` -> `18.5`, changing `power_schedule[:6]` from `[0.0, 3.465e-05, 0.00334946, 0.14418821, 3.93876548, 5.0]` to `[0.0, 0.0, 0.40268484, 0.70739443, 2.07998041, 3.52549826]`.
  2. `zone_own_min_house_night_18.5` (`ZoneGroupSpec("b", "b", comfort_min_c=19.0)`, house `comfort_temp_night=18.5`): zone `b` night target moved `19.0` -> `18.5`.
  3. `min_temperature=24.5, night_min_offset=0.5, comfort_temp_night=23.5`: previously exempt (`24.5 > 24`), now refused with `night_below_limit` because `night_limit=24.0 <= 24` (satisfiability sweep across `off in (0.0, 0.1, 0.5, 1.0, 2.5, 3.0)` found 0 unsatisfiable bands).
  Both (1) and (3) are disclosed in `BODY.md`. Separately, `zone_groups.py:199-202` `_check_group` still rejects `ZoneGroupSpec` with `comfort_night_c` in `[comfort_min_c - night_min_offset, comfort_min_c)` even though `zone_solver.py` supports it (disclosed in `BODY.md`; no setup/options form writes `ZoneGroupSpec`). At `night_min_offset=0.0` (`off0_night_19.0`), `get_temp_bounds(3.0) == get_temp_bounds(12.0) == (19.0, 23.0)`. At `night_min_offset=3.0` (`off3_night_16.0`), `get_temp_bounds(3.0) == (16.0, 23.0)` and economy-widened (`off3_econ_night_16.0`) gives `(15.0, 23.0)`.
  Carry: r12-owner-night-minimum

- **Note 2 (`BODY.md` red-list mismatch):**
  `BODY.md` claims `features_plan` has `"9 red (same as base)"`, which misses Finding 1 (`tests/features_plan.py:11342` passes on `1a1ffae6` and fails on `df12bb7e`).
  Carry: r12-owner-night-minimum

- **Note 3 (`BODY.md` `## Unpinned sites` omission):**
  `BODY.md` lists only `comfort_band.py` lines 199, 210, 220 (10 sites). `REFUSAL` also reports unpinned sites on lines touched by this group at `optimizer.py:3257` (`CLAMP_DROP*2`), `zone_solver.py:116` (`CLAMP_DROP*2`), and `zone_solver.py:188` (`CLAMP_DROP*2`).
  Carry: dismissed: paperwork omission in unpinned sites list, repaired on next handoff

- **Note 4 (`REFUSAL` attribution and `merge-tree`):**
  All 40 predicted reds in `REFUSAL` come from the unmerged base D2, 0 from `1a1ffae6..df12bb7e`: 1 `governance / wave-script AGREEMENT UNMERGED`, 1 `tests / closures UNDER-SCOPED` (`published_plan.py`, 5 scripts), and 38 `ledger STALE PIN` (`dhw_planner.py` 4, `fd_gradient.py` 1, `optimizer.py` 21 — none in `get_temp_bounds`, `pump_schedule.py` 1, `thermal_model.py` 9, `valve_store.py` 2). This group already deleted its 7 stale pins (6 in `comfort_band.py`, 1 in `optimizer.py` `get_temp_bounds`). `git merge-tree --write-tree origin/main` reports the exact same 10 content conflicts on `1a1ffae6` and `df12bb7e` (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`); `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, `tests/closures.json`, and `dev/audit/rounds/round4/D6/claims.{md,json}` resolved automatically via merge drivers.
  Carry: dismissed: inherited from unmerged base D2

- **Note 5 (mutation proof summary, `comfort_band.py:257`):**
  12 targeted mutants were killed (`zone_own_night_clamp_min`, `zone_house_night_clamp_min`, `zone_house_day_gets_offset`, `zone_own_day_gets_offset`, `cb_day_gets_offset`, `cb_night_lt_to_le`, `cb_night_limit_to_min`, `cb_holiday_gets_night_limit`, `cb_night_over_max_deleted`, `opt_bounds_hardcode_05`, `opt_bounds_day_gets_offset`, `opt_widened_hardcode_05`). `cb_day_loses_holiday_exempt` is covered by `tests/entities.py:19574`. `cb_night_drop_round` (`comfort_band.py:257`) survived; an exhaustive check over `min` in `14.0..25.0` step `0.5` and `offset` in `0.0..3.0` step `0.1` showed 0 cases where `min - offset != round(min - offset, 2)`, so the rounding is harmless defense for non-slider writes.
  Carry: dismissed: defensive rounding matches zero float differences across slider grid

- **Note 6 (structure budgets and architecture score):**
  Measured directly against `1a1ffae6`:
  - `class_excess_loc`: budget `15430`, base `15539` (`+109`), head `15541` (`+111`), delta `+2` (matches `BODY.md`).
  - `module_excess_loc`: budget `19923`, base `20245` (`+322`), head `20254` (`+331`), delta `+9` (matches `BODY.md`).
  - `max_class_loc`: budget `6817`, base `6812`, head `6812`, delta `+0` (inherited improvement from base D2).
  - `methods_over_150`: budget `11`, base `10`, head `10`, delta `+0` (inherited improvement from base D2).
  `tools/audit/archscore/vector.py` run one metric group per subprocess across `1a1ffae6` and `df12bb7e` (via `score.tree_of`): all 14 measured groups (`structure`, `shared_inplace_writes`, `untyped_payload_keys`, `family_splits`, `public_unused`, `footprint`, `layering`, `literal_clone_copies`, `card`, `shape_copies`, `reflective_writes`, `computed_attr_access`, `family_orphan_overrides`, `unread_private_globals`) showed `diffs={}`, yielding `Architecture score: dS +0.0000 NULL`. `_pair_violations` has exactly 10 parameters (at cap, not over). No budget was raised or re-recorded.
  Carry: r12-owner-night-minimum

- **Note 7 (`hub_solve_writes` not measured):**
  `hub_solve_writes` was skipped (OOM on a 15 GB box, matching `BODY.md`). The diff `1a1ffae6..df12bb7e` adds no writes into live config hubs.
  Carry: dismissed: shared 15 GB box cannot run hub_solve_writes and diff adds no hub write

- **Note 8 (verified passing checks and translations):**
  - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1300 checks PASSED`.
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `claims_extracted=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2` (C109, C111), `config_defaults_compared=106`, `config_ranges_compared=112`.
  - `strings.json` and all 6 translations (`da`, `de`, `en`, `fi`, `nb`, `sv`) contain `night_min_offset` in setup temperature and options comfort `band` section, `night_below_limit` in both error maps, `comfort_band_night_below_limit`, and `comfort_band_contradiction_night_below_limit` with placeholders `{night}`, `{limit}`, `{count}`.
  - `tests/golden/config_flow.json` diff adds only the 3 `night_min_offset` selector blocks and increments the 2 option-index dropdown lists (`263->264`, `227->228`) for `comfort/night_min_offset`.
  - `tests/features_model.py` and `tests/features_plan.py` full runs timed out under shared-box load (`exit -1`); targeted extraction of the night-limit blocks (34/34 passing) and `_nz_bounded` (`BASE PASS=True`, `HEAD PASS=False`) ran directly instead.
  Carry: dismissed: full scripts exceeded timeout under shared load while targeted checks completed

- **Note 9 (minor untouched checks and docs):**
  - `tests/entities.py:18079` `_error_codes` does not list `"night_below_limit"` (all 7 JSON files verified above).
  Carry: dismissed: all seven translation files already verified with placeholders
  - `docs/setup.md:309` caption still says `"seven sliders"` (setup temperature page now has eight).
  Carry: dismissed: stale screenshot caption outside changed files
  - `tests/config_flow_steps.py` `night_min_offset_field()` checks `(min, max, step) == (0, 3, 0.1)` without checking `unit_of_measurement == 'K'` or default `0.5` (pinned by `tests/golden/config_flow.json`).
  Carry: dismissed: unit and default pinned by golden config_flow.json
  - `whatif.py` / `services.py` (`simulate_plan`) do not accept `night_min_offset`, and `entry_config.py:310` uses `finite_float` without range clamping (matching `min_temperature` / `max_temperature`).
  Carry: dismissed: matches existing entry_config and simulate_plan scope
