# D7-s4-twin Audit Report (Round 13, D7.M7)

- **Seat**: `D7-s4-twin` (independent twin of `D7-s4`, model `neon-high`)
- **Dimension / step**: `D7` / `D7.M7` (arch-score, all counters on)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: none (read only repository policy docs, `tools/audit/archscore/`, and baseline export source; no earlier-round reports, no paired `s4/` directory, no GitHub API)
- **Machine**: Linux x86_64, 4 vCPU, Python 3.14.7, `meteorjson` 3.13.0 (`meteorjson-orjson` 0.1.0), `numpy` 2.5.5, `scipy` 1.18.1

## Method & Coverage

- Enumerator: `python3 $REPO/tools/audit/check_scopes.py --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D7-s4`
- Universe: **160** modules (`custom_components/heatpump_optimizer/*.py`); Examined: **160**; Not reached: `[]`.
- Ran `tools/audit/archscore/vector.py` (all counters on), verified `weights.sha256` (`OK`), ran `tests/arch_score_head.py` (18/18 passed), and wrote/executed 8 standalone harnesses under `dev/audit/rounds/round13/D7/s4-twin/` (all `RC=0`, `thread_factor` 1.0000–1.0001, `swapins=0`).

### Baseline score vector (`9b111749`, all counters on)

| Metric | Value | Weight | Note |
|---|---:|---:|---|
| `hub_solve_writes` | 0 | 5.4429 | zeroed |
| `shared_inplace_writes` | 0 | 5.4429 | zeroed |
| `duplication_copies` | 3 | 8.9278 | C3-only (2 classes); `structure.py` reads 0; max dS = 17.8556 |
| `untyped_payload_keys` | 0 | 6.9045 | zeroed |
| `dead_members` | 0 | 1.0000 | zeroed |
| `family_splits` | 0 | 5.4660 | zeroed |
| `coord_footprint` | 2068 | 1.0000 | 188 charged functions (640 statements) |
| `coordinator_multiassigned_attrs` | 70 | 1.0000 | matches `structure_budgets.json` |
| `coordinator_private_reach` | 2 | 1.0000 | C5 `mode` only (`entity.py:493`, `solve_gate.py:523`) |
| `import_cycle_modules` | 0 | 1.0000 | zeroed |
| `params_over_10` | 6 | 1.0000 | exact match to `PARAMS_OVER_10_LEFT` |
| `layer_violations` | 1 | 1.0000 | `setpoint_check (0 -> 2)` |
| `private_cross_module` | 2 | 1.0000 | `manual_plan._pin_is_free` in `dhw_planner`, `optimizer` |
| `literal_clone_copies` | 97 | 1.0000 | 36 classes (55 genuine, 13 non-spec, 29 distinct/idiom) |
| `card_dead_definitions` | 0 | 1.0000 | zeroed |
| `card_clone_copies` | 38 | 1.0000 | 15 classes (`www/*.js`, outside D7 universe) |

Gate-only tripwires (weight 0): `public_unused=0`, `family_orphan_overrides=0`, `unread_private_globals=0`, `unused_boundary_imports=0`, `reflective_writes=13`, `computed_attr_access=26`, `shape_copies=21` (6 classes), `card_rule_copies=12` (5 classes). `_inlined_bases=0`.

## Redispatched Items (`C1..C19`)

| ID | State | Baseline measurement (`9b111749`) |
|---|---|---|
| C1 | examined | `__init__.py`: `literal_clone_copies=1` (line 163, `dt_util.as_utc(dt_util.now())`, non-spec) |
| C2 | examined | `accuracy.py`: `literal_clone_copies=2` (line 367 x2, mutated list `_local_specs` false positive) |
| C3 | examined | `comfort_band.py`: `params_over_10=0` (cleared) |
| C4 | examined | `config_flow.py`: `literal_clone_copies=33` (22 genuine + 11 distinct-range), `private_cross_module=0` |
| C5 | examined | `datetime.py`: `private_cross_module=0` (cleared) |
| C6 | examined | `debugger.py`: `literal_clone_copies=2` (lines 534, 566, `began = time.monotonic()` false positive) |
| C7 | examined | `defrost.py`: `literal_clone_copies=6` (genuine repeated `range(len(..._EDGES) - 1)`) |
| C8 | examined | `dhw_learning.py`: `literal_clone_copies=1` (line 831, `dt_util.now().date().isoformat()`, non-spec) |
| C9 | examined | `dhw_planner.py`: `private_cross_module=1` (`manual_plan._pin_is_free`) |
| C10 | examined | `dhw_schedule.py`: `literal_clone_copies=2` (lines 126, 155, `[0, 1, 2, 3, 4]`, genuine) |
| C11 | examined | `inputs.py`: `duplication_copies=0` (cleared under both C3 and `structure.py`) |
| C12 | examined | `name_match.py`: `literal_clone_copies=7` (two `Role(...)` tuples, 4 + 3, genuine) |
| C13 | examined | `narrative.py`: `literal_clone_copies=2` (lines 244, 278, zero-bucket dict, genuine) |
| C14 | examined | `services.py`: `literal_clone_copies=0` (cleared) |
| C15 | examined | `store.py`: `literal_clone_copies=1` (line 384, `dt_util.as_utc(dt_util.now())`, non-spec) |
| C16 | examined | `thermal_model.py`: `duplication_copies=0`, `literal_clone_copies=6` (dataclass `field(...)`), `params_over_10=2` (`simulate_step`, `simulate_trajectory_with_dhw`) |
| C17 | examined | `wood_fuel.py`: `literal_clone_copies=0` (cleared) |
| C18 | examined | All named metrics re-measured (`hub_solve_writes=0`, `shared_inplace_writes=0`, `duplication_copies=3`, `layer_violations=1`, `private_cross_module=2`, `params_over_10=6`, `literal_clone_copies=97` in 36 classes). Suite re-runs not executed (read-only pass, no production edits). |
| C19 | not_reached | Round 12 first-cut report archive check is outside this read-only baseline export (finder wall). |

## Findings

1. **`D7-s4-71` (`medium`, `bug`, `N-structure-blind`)** — `C5` (`counters.passthrough_properties`) detects only `@property def` returning `self._x`, missing 7 public `_view("_...")` descriptors (16 external reads across `binary_sensor`, `datetime`, `debugger`, `entity`, `sensor`, `services`, `setpoint_check`, `switch`). Rewriting `mode` as `mode = _view("_mode")` drops `coordinator_private_reach` `2 -> 0` (`+1.5850` dS admissible), and `def mode(self): return getattr(self, "_mode")` also yields `0`. Patching `C5` to include `_view()` raises baseline to `18` and holds `18` under the rewrite. (`c5_view_blindspot.py`)
2. **`D7-s4-72` (`medium`, `bug`, `N-structure-blind`)** — `literal_clones._local_specs` inlines mutated local containers (`pred`, `act`, `rows`, `targets`, `row_dts` -> `[]`, joining 5 `np.asarray(..., dtype=float)` calls in `accuracy.py:367` and `sysid.py:2360-2362`) and impure calls (`began = time.monotonic()` in `debugger.py:534,566`). Patching `_local_specs` moves `literal_clone_copies` `97 -> 90` (`-7`, `dS=+0.1069`) while preserving a synthetic constant local-hop control (`2` copies). `is_spec` also admits 4 runtime clock calls and 2 numpy slice tuples (`13` non-specs of `97`). (`literal_clones_unsound_inline.py`)
3. **`D7-s4-73` (`medium`, `hygiene`, `N-duplicated-rule`)** — Two C3-only `duplication_copies` classes (`3` copies, `dS=+17.8556`) remain invisible to `tests/structure.py` (`gap=0` reads `0`): `sysid._held_groups` / `valve_store._nzone_top_equilibrium` (bent-emitter slab-series conductance) and `zone_physics._step_unvalved_1z` / `_step_unvalved_fast` / `_step_valved_fast` (step setup/writeback). Removing dead `held_limits` at `zone_physics.py:961` leaves `3` copies (`dS=0.0000`). (`c3_duplication_census.py`)
4. **`D7-s4-74` (`low`, `hygiene`, `N-leaf-imports-solver`)** — The sole `layer_violations` edge (`setpoint_check (0 -> 2)`) occurs only because `setpoint_check.py` leaves `hass: Any` untyped with no direct `homeassistant` import, unlike all 6 other callers of `issues.py`; both its callers (`coordinator`, `repairs`) are rank 2. Typing `hass: HomeAssistant` clears `1 -> 0` (`dS=+1.0000`) with zero decoupling. `13` rank-0 modules take `hass`/`coord` or `TYPE_CHECKING` HA imports. (`layering_rank0_glue.py`)
5. **`D7-s4-75` (`low`, `hygiene`, `N-structure-blind`)** — Both remaining `private_cross_module` crossings import `manual_plan._pin_is_free` (`dhw_planner.py:52`, `optimizer.py:79`; 7 call sites) alongside public `PIN_*` constants. Renaming to `pin_is_free` clears `2 -> 0` (`dS=+1.5850`, noting `ABOUT.md` attempt 59 marks private->public rename as this metric's cheapest move). (`private_cross_census.py`)
6. **`D7-s4-76` (`medium`, `hygiene`, `new`)** — At baseline `9b111749`, 7 of 16 scored metrics (`26.2563 / 43.1841 = 60.80%` of frozen weight) sit at `0`. A 30% fall across all 9 non-zero metrics gives `6.6174` dS (`150%` = `9.9262`), vs Decision 0015's `+22.2214` target. Zeroing `duplication_copies` (`3 -> 0`) supplies `+17.8556` (`80.35%` of target; needs `+26.7834` non-dup to meet the 40% cap), and even `3 -> 1` supplies `+8.9278` (`40.18%` of target; needs `+13.3917` non-dup). (`target_headroom.py`)
7. **`D7-s4-77` (`low`, `hygiene`, `N-duplicated-rule`)** — Partition of all `97` `literal_clone_copies` (36 classes): **55 genuine** repeated declarations (20 classes: `config_flow` 22, `sysid` 15, `name_match` 7, `defrost` 6, `dhw_schedule` 2, `narrative` 2, `setup_page` 1), **13 non-specs** (5 classes), **29 distinct/idiom/collision** entries (11 classes). Extracting `N_TEMP_BUCKETS` / `N_HUMIDITY_BUCKETS` in `defrost.py` moves `97 -> 91` (`dS=+0.0911`). (`genuine_literal_clones.py`)
8. **`D7-s4-78` (`low`, `bug`, `new`)** — `archscore.gate.self_test()` crashes with `CalledProcessError rc=128` inside git-less audit exports (`tests/arch_score.py --stored` fails) because `gate.main()` runs `git -C score.REPO merge-base` before invoking the stubbed `vector_at`. Stubbing `gate.subprocess.run` yields `10/10` passing assertions. (`gate_selftest_no_git.py`)

## Non-Findings

- `weights.json` matches `weights.sha256` (`OK`).
- `tests/arch_score_head.py`: `RC=0`, `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- Zeroed scored metrics (7): `hub_solve_writes`, `shared_inplace_writes`, `untyped_payload_keys`, `family_splits`, `dead_members`, `import_cycle_modules`, `card_dead_definitions`.
- Zeroed gate-only tripwires (4): `public_unused`, `family_orphan_overrides`, `unread_private_globals`, `unused_boundary_imports`.
- Cleared redispatched items: `C3` (`comfort_band.py` `params_over_10=0`), `C5` (`datetime.py` `private_cross_module=0`), `C11` (`inputs.py` `duplication_copies=0`), `C14` (`services.py` `literal_clone_copies=0`), `C17` (`wood_fuel.py` `literal_clone_copies=0`), `thermal_model.py` `duplication_copies=0`.
- `params_over_10=6` matches `tests/arch_score_head.py:PARAMS_OVER_10_LEFT` exactly.
- `coord_footprint=2068` (188 charged functions, 640 statements) and `coordinator_multiassigned_attrs=70` measured cleanly (`_inlined_bases=0`).

## Leads (outside D7-s4 cells or D7 universe)

- `D7-s3` — `custom_components/heatpump_optimizer/zone_physics.py:_step_valved_fast`: `held_limits` (line 961) is computed and never read.
- `D7-s3` — `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.solve_failures`: two-hop `_view("_solve_failures")` -> `_view("_pipeline.hub.failures")` (lines 2715, 2718).
- `unknown` — `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: 6 HTML builders joined under `card_clone_copies` on repeated `esc(L(S))` sequences (`www/*.js` is outside D7's universe).

## Unfinished

- `C19`: round 12 first-cut report archive check is outside this read-only baseline export (finder wall).
- `C18` suite runs (`golden.py`, `features.py`, `boost_drift_replay.py`, `stress.py`, `validate.py`, `rolling.py`, `env_drift.py`, `typing_ruler.py`): not executed because no production files were edited.
- `tests/arch_score.py` full live calibration (requires `.git` for `cases.PINNED` and `gate.self_test()`): not executed in the git-less export (`--stored` failed at `gate.py:130`, filed as `D7-s4-78`).
