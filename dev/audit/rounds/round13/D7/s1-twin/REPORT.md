# Audit Round 13 — D7-s1-twin (Step D7.M1)

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `D7-s1` (`D7.M1`: ratchet metrics in `tests/structure.py` vs `tests/structure_budgets.json`)
- **Exposure**: none (earlier rounds and registers stripped; paired finder directory not read; `gh` not run)
- **Enumerator**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/enumerate_m1.py` (`universe=25`, `examined=25`, `not_reached=[]`)

## Method

1. Ran `tests/structure.py` at baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` (`115` counting rules ok, all `25` budget keys exact, `thread_factor=1.0`).
2. Addressed `C1` by building and running `independent_census.py` (no imports of `tests/structure.py` engines) with independent package indexing, receiver-type resolution, role/alias propagation, member reachability, and seam-cut engines covering `coordinator_attrs`, `coordinator_multiassigned_attrs`, `coordinator_private_reach`, `coordinator_module_reach`, `dead_methods`, `name_kept_members`, and `seam_cut_total`.
3. Addressed `C1`'s open `_dhw_confidence_band` reading via `h_dhw_relabel.py`, testing all `14` current `dhw` units relabelled individually to `views` versus merging all `14`.
4. Recounted the remaining `18` metrics and below-threshold readings via `h_rest_m1.py`.
5. Wrote targeted perturbation harnesses for every confirmed discrepancy (`h_onespelling_indirection.py`, `h_static_callee_skip.py`, `h_dotted_view_seam.py`, `h_const_dynamic_reads.py`, `h_multiassigned_mutators.py`). All metrics are deterministic AST counts (`cpu_or_wall="count"`), immune to box load.

## Redispatched Items

- **C1 (`examined`)**: Independent role/type/seam census built and executed (`independent_census.py`); `_dhw_confidence_band` open reading resolved (`h_dhw_relabel.py`).
  - `indep_coordinator_private_reach=0` (exact match, full role/alias/type engine, not spelling only).
  - `indep_coordinator_module_reach_direct=9` (exact match), `indep_coordinator_module_reach_with_attrgetter=16` (`+7`, finding `D7-s1-71`).
  - `indep_coordinator_attrs_direct=101`, `indep_coordinator_multiassigned_direct=70` (exact matches); `indep_coordinator_multiassigned_plus_mut=75` (`+5`, finding `D7-s1-75`).
  - `indep_dead_methods=0` (exact match). `indep_name_kept_members=102` (conservatively wider than `tests/structure.py`'s `33` because the independent engine omits constructor-return/attribute-store fixpoint typing).
  - `indep_seam_cut_raw=298` and `indep_seam_cut_dotted_views=275` (same seam unit counts `dhw=14, learning=30, fetch=26, grid=25, views=18`; omits `StateFlow` lambda-closure escape propagation, which accounts for the `306 -> 411` delta in `D7-s1-73`).
  - `_dhw_confidence_band` is absent from `coordinator.py` and `tests/seam_map.json` (moved to `published_plan.py:54` `dhw_confidence_band`). Relabelling each of the `14` current `dhw` units singly to `views` leaves `seam_cut_total=306` on `10/14` units and moves it on `4/14` (`_dhw_probe_temperature` `+3`, `_file_dhw_lead_predictions` `+1`, `_immersion_dhw_margin` `+2`, `_init_dhw_learning` `-1`); merging all `14` moves it `306 -> 283` (`-23`). Because `seam_cut_total` counts distinct `(seam, attr/callee)` boundary pairs, a single unit whose accesses are already shared by both `dhw` and `views` (or shift symmetrically) need not move the total.
- **C2 (`not_reached`)**: Archiving the round 12 first-cut report is outside this seat's stripped read-only baseline scope. All `25` D7.M1 keys were freshly examined in full instead of a delta pass.

## Findings

| ID | Severity | Class | Summary | Baseline -> Perturbed |
|---|---|---|---|---|
| `D7-s1-71` | medium | `N-structure-blind` | `_OneSpelling` misses dict-bound `LEARNERS` and `_read` wrapper `attrgetter` reads in `CoordinatorDiagnostics` (`coordinator.py:1848-1887`). | `coordinator_module_reach`: `9 -> 16` (`+7`) |
| `D7-s1-72` | medium | `N-structure-blind` | `Package.callee` (`tests/structure.py:2909-2915`) returns `skip=1` on `@staticmethod` calls via `self`/`cls`, misbinding `CoordinatorDiagnostics._read` to `path` instead of `coord`. | live misbound: `1 -> 0`; synth `_secret`/`_benign`: `(0, 3) -> (3, 0)` |
| `D7-s1-73` | medium | `N-structure-blind` | `seam_metrics` (`tests/structure.py:2465`) drops all `8` dotted `_view('a.b.c')` descriptors because `_const_name` requires `.isidentifier()`. Four non-core seams (`dhw`, `grid`, `learning`, `views`) touch `core._pipeline` unrecorded; isolated `_learned`/`_fuse` views yield `+0` only because those seams already touch `_learned`/`_fuse` directly. | `seam_cut_total`: `306 -> 411` (`+105`), `cross_edges`: `196 -> 219`, `lost_transparent=11`, `new_pipeline_buckets=4` |
| `D7-s1-74` | medium | `N-structure-blind` | `const_names_read` (`tests/structure.py:4732-4772`) ignores `vars(const)` and `getattr(const, ...)`, counting `debugger.py` (which passes `vars(const)` to `replay_doc.conf_keys` reading all `315` `CONF_*` symbols) as `7`. | `debugger.py`: `7 -> 321`; `const_modules_over_50`: `4 -> 5` |
| `D7-s1-75` | low | `N-structure-blind` | `coordinator_writers` (`tests/structure.py:3996-4014`) records `ast.Store` only, omitting in-place attr/subscript mutations that `_reach_sites` charges as `3x` writes (`_energy_totals`, `_external_heat`, `_sysid`, `_thermal_model`; plus `_peak_guard` via `MUTATOR_METHODS`, which conflates domain `.update()` with `dict.update()`). | `coordinator_multiassigned_attrs`: `70 -> 74` (`75` with `MUTATOR_METHODS`) |

## Non-Findings and Readings

- `tests/structure.py` passes cleanly (`115` counting rules ok, all `25` budgets exact, `thread_factor=1.0`).
- `coordinator_private_reach=0`, `coordinator_attrs=101`, `coordinator_multiassigned_attrs=70` (strict `ast.Store`), `dead_methods=0`, `methods_over_200=4`, `methods_over_150=7`, `max_method_loc=333`, `functions_cc_over_25=5`, `functions_cc_over_15=23`, `max_cc=44`, `class_excess_loc=13990` (`13420 + 570` helpers), `inherited_excess_loc=747`, `max_class_loc=5446`, `module_excess_loc=16678`, `const_modules_over_50=4` (static spelling), `import_cycle_modules=0`, `unloaded_package_imports=0`, `dead_class_constants=4` (all `4` verified write-only in `custom_components/heatpump_optimizer/`).
- Control check in `h_onespelling_indirection.py`: literal-tuple `setattr` loops (like `coordinator.py:2835-2837`) are already normalized by `_OneSpelling.literals` (`loop_setattr_writers=2`).
- Unpriced / threshold readings (no bug claimed where documented or policy-chosen):
  - `151/160` modules (`72,793` of `107,471` AST-end LOC, `67.7%`) sit at or below `MODULE_LOC_LIMIT=2000` and cost `0` in `module_excess_loc`.
  - `149` functions across `26` modules outside `coordinator.py` take a `coord`/`coordinator` parameter (outside `class_excess_loc`, `seam_cut_total`, and `coordinator_private_reach` when reading public views).
  - `services.py` is at `48/50` `.const` names; `config_flow.py` (`507/744`) is uncapped above `50` in `const_modules_over_50`.
  - `7` functions with `CC > 15` include nested-def complexity (documented in `tests/structure.py`).
  - `max_class_loc` (`5446`) excludes the `570` coordinator helper LOC included in `class_excess_loc` (documented in `tests/structure.py`).
  - No subpackages, no `importlib.import_module` calls, no `TYPE_CHECKING` `.const` imports, and no unused plain `ast.Import` of the package exist.

## Leads (Outside D7.M1)

- `D7-s3` (`D7.M8`): `h_rest_m1.py` counts `50` clone classes in `20..29` AST nodes (below `DUP_MIN_NODES=30`) and `2` single-statement clones `>= 40` AST nodes (below `DUP_WINDOW_STATEMENTS=2`), e.g. `binary_sensor.py:287` vs `sensor.py:2329`.
- `D7-s3` (`D7.M6`): `4` write-only `ThermalModel` class attributes (`_step_dhw_refused`, `_step_dhw_floor_injected`, `_step_dhw_draw_kw`, `_step_house`), plus `3` top-level `async_setup` functions (`circulation.py:215`, `fault_log.py:297`, `off_restore.py:756`) and `10` class constants kept alive in `live_census` only by untyped `x.name` loads.

## Harnesses

- `dev/audit/rounds/round13/D7/s1-twin/enumerate_m1.py`
- `dev/audit/rounds/round13/D7/s1-twin/independent_census.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_onespelling_indirection.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_static_callee_skip.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_dotted_view_seam.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_const_dynamic_reads.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_multiassigned_mutators.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_dhw_relabel.py`
- `dev/audit/rounds/round13/D7/s1-twin/h_rest_m1.py`

## Unfinished

- `D7.M1` (`C2`): round 12 first-cut report archival is outside this seat's stripped read-only baseline scope; all `25` D7.M1 keys were freshly examined in full this round.
