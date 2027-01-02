# Audit Round 13 — Dimension D7, Seat `D7-s3-twin`

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Prior baseline SHA (for `D7.M5`)**: `8178ae9f36` (`v11.0.0`, round 12 start evaluation); post-`v12.0.0` (`d04c3bef18`) delta: 1 module (`schema_lib.py`)
- **Scope**: `D7-s3` — `D7.M5`, `D7.M6`, `D7.M8`, `D7.M9` across `custom_components/heatpump_optimizer/*.py` (160 modules)
- **Model**: `neon-high` (independent twin; did not inspect `dev/audit/rounds/round13/D7/s3/`)
- **Exposure**: none

## Method & Coverage

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
|---|---|---:|---:|---|---|
| `D7.M5` | `git -C . diff --name-status --diff-filter=A 8178ae9f36 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 -- 'custom_components/*.py'` | 31 | 31 | none | `C1`: `not_reached`, `C2`: `examined` |
| `D7.M6` | `python3 tools/audit/check_scopes.py --repo . --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D7-s3` | 160 | 160 | none | `C3`: `examined` |
| `D7.M8` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m8_duplicated_shapes.py --list` | 160 | 160 | none | `C4`: `examined` |
| `D7.M9` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m9_special_cases.py --list` | 71 | 71 | none | `C5`: `examined` |

## Findings (`D7-s3-71`..`D7-s3-81`)

### `D7.M5` — Added modules (`m5_added_modules.py`)
- **`D7-s3-71` (low, hygiene, `new`)**: **29 of 31 modules added since `v11.0.0` lack a living-doc prose paragraph** outside the 1-line module-map tree and bare HA-boundary import list in `docs/architecture.md`. Baseline `no_living_doc_prose=29` -> perturbed `28` (`thread_factor=1.000`, `load1=3.05`). Even the 2 matches (`thermal_learning`, `zone_groups`) are passing references rather than dedicated module descriptions.
- **`D7-s3-72` (low, hygiene, `new`)**: **`schema_lib.py` (the sole module added after `v12.0.0`) has no direct test import or test token reference**. Baseline `no_direct_test_import=1`, `no_test_token=1` -> perturbed `0`. It is a 16-line `TYPE_CHECKING` shim re-exporting `probatio`/`voluptuous` as `vol` (7 production importers, 32 closures).

### `D7.M6` — Dead code (`m6_dead_code.py`)
- **`D7-s3-73` (low, hygiene, `N-structure-blind`)**: **Two `OptimizationResult` dataclass fields (`optimizer.py:2512` `store_flux`, `optimizer.py:2551` `space_drivers`) have zero references** in production code, string literals, or tests. Baseline `unref_dataclass_fields=2` -> perturbed `0` (`thread_factor=1.000`, `load1=3.14`).
- **`D7-s3-74` (low, hygiene, `N-structure-blind`)**: **`EmitterLearner._last_separable` (`emitter_learning.py:736,891`) is written on every `observe()` call and never read** anywhere in production or tests. Baseline `write_only_self_no_test=1` -> perturbed `0`. Note: 8 additional `self` attributes are write-only in production and read only by tests (`sysid._slab_fit_used`, `thermal_model._step_dhw_refused`, `_step_dhw_floor_injected`, `_step_dhw_draw_kw`, `_step_buffer_refused`, `_step_wood_refused`, `_step_store_below_refused`, `_last_store_below_refused`).
- **`D7-s3-75` (low, hygiene, `N-structure-blind`)**: **Three dead local variables** (`zone_physics.py:961` `_step_valved_fast.held_limits`, `ledger.py:302` `_refilled.scenario`, `replay_doc.py:501` `sanitise.pv_err`), where `held_limits` calls `_PreparedPlant.direct_limits(dt_hours)` on every unmeasured valved step and discards the result. Baseline `dead_locals=3`, `wasted_direct_limits_calls=1` -> perturbed `2`, `0`.
- **`D7-s3-76` (low, hygiene, `N-structure-blind`)**: **Two unused external imports** (`dhw_charges.py:22` `dataclass`, `emitter_learning.py:23` `Callable`) escape `tests/structure.py`'s `unloaded_package_imports` check. Baseline `unused_ext_imports=2` -> perturbed `0`.

### `D7.M8` — Duplicated shapes (`m8_duplicated_shapes.py`)
Enumerated 160 seam sites across 5 rule families (`numeric_coercion=51`, `isinstance_num_no_bool=21`, `clamp_min_max=52`, `clamp_max_min=23`, `fromisoformat=7`, `leaf_sanitizer=6`), yielding `disagree_total=17` -> perturbed `6` (`thread_factor=1.000`, `load1=3.12`):
- **`D7-s3-77` (medium, bug, `N-duplicated-rule`)**: **Hand-rolled `try/float` coercions diverge from owner `const.finite_float`** (`disagree_numeric_coercion=6` -> perturbed `2`). `boost._due_inside_horizon` returns `True` for `bool(True)`, `bool(False)`, and `-inf`, and raises uncaught `OverflowError` on `10**400`; `pump_slots.observed` returns `1`/`0` for `bool(True)`/`bool(False)`.
- **`D7-s3-78` (medium, bug, `N-duplicated-rule`)**: **21 `isinstance(x, (int, float))` sites omit `bool` rejection** (owner `const.typed_number`), and all 5 probed helpers (`tariff._stored_peaks`, `dhw_draws.DrawStats.from_dict`, `diagnostics._over_age`, `assistant._number_widget_spec`, `notifier._comfort`) accept `bool` as `1`/`0`. Baseline `disagree_isinstance_bool=5` -> perturbed `0`.
- **`D7-s3-79` (medium, bug, `N-duplicated-rule`)**: **75 manual clamps split 52 `min(max)` vs 23 `max(min)` with opposite `NaN` outcomes**. On `NaN`, `defrost.derate_from_duty` returns `0.55` (`DERATE_MIN`), while `battery.VirtualBattery.round_trip_efficiency` and `dhw_schedule.overlap_fraction` return `1.0`. Baseline `disagree_clamp_nan_order=1` -> perturbed `0`.
- **`D7-s3-80` (low, hygiene, `N-duplicated-rule`)**: **`entity._finite` and `store._sanitize` disagree on 5 of 9 probes** (`1e300`, `'NaN'`, `'1e300'`, `{nan: 1}`, and `np.float32(nan)` — `store._sanitize` passes `np.float32(nan)` through unchanged). Baseline `disagree_leaf_sanitizers=5` -> perturbed `4`.

### `D7.M9` — Special cases (`m9_special_cases.py`)
- **`D7-s3-81` (low, hygiene, `new`)**: **4 HA API guards target versions below `hacs.json`'s declared `2025.6.0` floor**: `coordinator.py:4537` (`async_start_reauth`, HA 2024.1), `debugger.py:648` (`last_reported`, commented pre-2024.3), and `inputs.py:267,354` (`last_reported`). Baseline `sc_pre_floor_ha_shim=4`, `pre_floor_shim_last_reported_accepted=1` -> perturbed `2`, `0` (`thread_factor=1.000`, `load1=3.10`). Separated from 15 `unloaded_runtime_data_guard` checks that guard unloaded `ConfigEntry` objects.

## Non-Findings
1. `D7.M5`: All 31 added modules have an entry in `docs/architecture.md`'s module map (`no_arch_map_entry=0`), `>=1` production importer (`no_prod_importer=0`), and `>=1` measured closure (`no_closure=0`).
2. `D7.M5`: 30 of 31 added modules are directly imported in `tests/*.py` (`no_direct_test_import=1`, `schema_lib.py` only).
3. `D7.M6`: `tests/structure.py` passed (`rc=0`): `dead_top_level_symbols=0`, `dead_methods=0`, `dead_nested_functions=0`, `unloaded_package_imports=0`, `import_cycle_modules=0`, `duplication_copies=0`, `in_function_copies=0` (`dead_class_constants=4`, `name_kept_members=33`).
4. `D7.M6`: All 4 `const.py` `DYNAMIC_REFERENCES` are proven live at runtime via sentinel substitution (`dynamic_sentinels_live=4`).
5. `D7.M8`: `fromisoformat` seam (`drift.stored_instant`, `price_model._raw_start`, `replay_doc._pv_time`) agreed on accept/reject across all 6 ISO-8601 probes (`disagree_fromisoformat=0`).
6. `D7.M9`: `sc_vendor_branch=1` (`debugger.py:636` `tibber`) and `sc_version_branch=5` (`__init__.py:183,194`; `store.py:461,463,569`) reflect explicit user configuration and schema migration.

## Leads (outside `D7-s3` cells)
- `D6-s1` — `docs/architecture.md` (lines 229 and 246): `zone_learning.py` appears twice in the module-map tree with two different descriptions.
- `D2-s2` — `custom_components/heatpump_optimizer/zone_physics.py:_step_valved_fast` (line 961): computes `held_limits` via `plant.direct_limits(dt_hours)` without passing it to `_valved_flows`; confirm whether valved plants should enforce or ignore direct limits.
- `unknown` — `custom_components/heatpump_optimizer/zone_groups.py:ZoneActuationSlot` (lines 66-75, 110): parsed and validated on load, documented as "acted on by nothing yet".

## Unfinished
- **`D7.M5` (`C1`)**: Function-level deletion mutants for 102 functions across 17 modules and 18 across 7 C2-group modules were not re-driven through the 70-96 s tier and long scripts (`tests/features.py`, `finite_boundary.py`, `backtest.py`, `optimality.py`, `boost_drift_replay.py`, `manual_plan.py`, `dst_checks.py`), and `env_drift.py --all` cannot run in a `.git`-less export. `m5_train.py` is stripped from the baseline export.
- **`D7.M9`**: `audit/r12-special-cases-judge` is not present in the local baseline checkout; classification used the standalone AST census and `hacs.json` floor (`2025.6.0`).

## Harnesses
- `dev/audit/rounds/round13/D7/s3-twin/m5_added_modules.py`
- `dev/audit/rounds/round13/D7/s3-twin/m6_dead_code.py`
- `dev/audit/rounds/round13/D7/s3-twin/m8_duplicated_shapes.py`
- `dev/audit/rounds/round13/D7/s3-twin/m9_special_cases.py`
