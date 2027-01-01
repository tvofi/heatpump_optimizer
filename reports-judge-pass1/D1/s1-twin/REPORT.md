# Audit Round 13 — D1 (`s1-twin`, model `neon-high`)

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `D1-s1` (`[{"files":["**"],"steps":["M1","M4"]}]`, 160 Python modules)
- **Steps owned**: `D1.M1`, `D1.M4`
- **Exposure**: none (`""`)
- **Machine**: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7 (shared container; all primary metrics are exact counts, contention-immune; wall/CPU/load1 values are provisional)

## Method & Coverage

| Step | Enumerator | Universe | Examined | Not reached | Redispatched | Findings |
| --- | --- | ---: | ---: | --- | --- | --- |
| `D1.M1` | `python3 tools/audit/enumerate.py d1-lifecycle` | 71 | 71 | *(none)* | `C1`: examined | `D1-s1-75`, `D1-s1-76`, `D1-s1-77`, `D1-s1-78`, `D1-s1-79` |
| `D1.M4` | `python3 tools/audit/enumerate.py d1-solve-state` | 4 | 4 | *(none)* | `C2`: examined | `D1-s1-71`, `D1-s1-72`, `D1-s1-73`, `D1-s1-74` |

- **`C1` (`D1.M1`)**: Examined by re-running the full 71-line `d1-lifecycle` universe on a real `asyncio` loop + `ThreadPoolExecutor` (no archived round-12 report consulted). All 6 entry points, 15 `async_on_unload`, 12 `async_add_executor_job`, 10 `async_track_state_change_event`, 9 `async_create_background_task`, 5 `async_listen_once`, 5 `async_track_time_interval`, 4 `async_call_later`, 3 `async_create_task`, 1 `add_update_listener`, and 1 `async_track_cycle` were exercised across `m1_real_loop_lifecycle.py`, `m1_leaks_and_races.py`, `m1_lifecycle_census.py` (including `notifier_save_seen=1`, `worker_alive_before_stop=1`, `worker_stop_poll=-15`), and `m1_worker_unreaped.py`.
- **`C2` (`D1.M4`)**: Examined by covering all 4 lines of `d1-solve-state` (`_hybrid_replayed` ×3, `_sysid_step_off_loop` ×1) plus unenumerated executor-boundary sites (`room_record._refresh`, `SolvePipeline._plan_and_commit`, `_run_system_identification`, `solve_gate.end_solve`, `_recovery_off_loop`, `_diagnose_payload`, `_with_sensor_advisor`, `async_simulate`, and `AUTO -> ECONOMY` mid-solve), and auditing `tools/audit/enumerate.py:d1solve`. Known open `D1-s1-02` was checked at the `run_solver` seam (`d1_s1_02_run_solver_auto_on_off=0`).

## Findings

| ID | Step | Severity | Class | Class Guess | Symbol | Result (base -> `HPO_PERTURB=1`) |
| --- | --- | --- | --- | --- | --- | --- |
| `D1-s1-71` | `D1.M4` | medium | bug | `N-restore-race` | `coordinator._sysid_step_off_loop` | `clobbered_mutations`: `3` -> `0` |
| `D1-s1-72` | `D1.M4` | high | bug | `new` | `room_record._refresh` | `race_failures`: `2` -> `0` |
| `D1-s1-73` | `D1.M4` | high | bug | `new` | `solve_pipeline.SolvePipeline._plan_and_commit` | `unguarded_seams`: `4` -> `0` |
| `D1-s1-74` | `D1.M4` | medium | hygiene | `new` | `tools/audit/enumerate.py:d1solve` | `missed_executor_sites`: `8` -> `0` |
| `D1-s1-75` | `D1.M1` | low | bug | `N-registry-leak` | `entry_tasks.EntryTasks.end_soon` | `failed_setup_coord_alive`: `1` (`left_done_tasks_retained=2`) -> `0` (`0`) |
| `D1-s1-76` | `D1.M1` | low | bug | `N-registry-leak` | `early_cutoff.arm` | `early_cutoff_released_wiring_leaked`: `1` (`on_unload=1`) -> `0` (`0`) |
| `D1-s1-77` | `D1.M1` | low | bug | `N-untracked-task` | `fault_log._request_save` | `fault_log_due_after_release_spawns`: `1` -> `0` |
| `D1-s1-78` | `D1.M1` | medium | bug | `N-untracked-task` | `legionella.watch_tank` | `legionella_post_unload_action`: `1` -> `0` |
| `D1-s1-79` | `D1.M1` | low | bug | `new` | `coordinator._shutdown_process_pool` | `unreaped_after_shutdown`: `1` (`poll_immediate=None`) -> `0` (`-9`) |

### Finding Notes

- **`D1-s1-71`**: `coordinator.py:1517-1527` unconditionally calls `vars(experiment).update(state)` after awaiting `_await_off_loop(...)`, clobbering concurrent `stand_down()`, `restore_state()` (`last_run`/`probe_missed`), and `follow_plant()` (`_slab_prior`) mutations (`null_control_active=1`).
- **`D1-s1-72`**: `room_record.py:118-120` (via `coordinator.py:3850`) passes the live mutable `room_history.History` into `zone_learning.group_identifiability_report` off-loop without snapshotting. Concurrent `drop_ahead()` raises `ValueError: operands could not be broadcast together with shapes (672,) (672,) (11,) (672,)`; concurrent `note()` caches `pairs=200` under stale pre-mutation key `(200, 29480610)` (`null_control_pairs=199`).
- **`D1-s1-73`**: Resembles `D1-s1-02` and `N-dropped-refresh`, on awaits outside `run_solver`. `solve_pipeline.py:170-175` re-checks `released()`/`mode_superseded()` only after `run_solver`; `prepare()` (163), `experiment()` (184), `tail()` (185), and `_run_system_identification()` (`coordinator.py:7909-7927`) lack those checks, so `MODE_OFF` landing during `experiment()` or `tail()` still actuates `heat_pump_on=True` under `mode=off` and `solve_gate.end_solve` (`solve_gate.py:302-307`) clears `gate.trailing=False`. Contrast at `run_solver`: `d1_s1_02_run_solver_auto_on_off=0`.
- **`D1-s1-74`**: `tools/audit/enumerate.py:d1solve` returns 4 lines across 2 functions (`_hybrid_replayed`, `_sysid_step_off_loop`), omitting 8 of 10 enclosing `coordinator.py` functions (12 call sites): `_async_update_data`, `_held_solve`, `_learning_ports`, `_pipeline`, `_with_sensor_advisor`, `async_diagnose_interval`, `async_simulate`, and `estimate`.
- **`D1-s1-75`**: `entry_tasks.py:109-111` adds tasks to `_LEFT[self._entry]` without `add_done_callback` pruning or empty-bucket cleanup, pinning the torn-down coordinator after `ConfigEntryAuthFailed`.
- **`D1-s1-76`**: `early_cutoff.py:179-195` registers `on_unload(lambda: detach(held))` and assigns `held.wiring = CutoffInputs(...)` before checking `inp.entry_released`.
- **`D1-s1-77`**: `fault_log.py:282-285` spawns `_save(rec)` inside the `_due` callback without checking `rec.closed`.
- **`D1-s1-78`**: `legionella.py:90-99` neither cancels an in-flight `tick` nor re-checks release after `await guard.async_sample()`, allowing `guard.follower.async_follow()` and `await refresh()` to run post-unload.
- **`D1-s1-79`**: `coordinator.py:1368-1372` calls `worker.kill()` without `worker.wait()` after `worker.wait(timeout=2)` expires (`at_exit=False`), returning with `poll_immediate=None` (`poll_after_50ms=-9`, `shutdown_elapsed=2.001 s`, `null_control_unreaped=0` with `null_control_poll=-15`).

## Non-Findings

- **Known open `D1-s1-02` at `run_solver`**: did not reproduce at baseline (`d1_s1_02_run_solver_auto_on_off=0`; `AUTO -> OFF` mid-`run_solver` yielded `mode=off, hp_on=False, power=0.0`). Unguarded sibling seams are reported as `D1-s1-73`.
- **`_hybrid_replayed` (`d1-solve-state` lines 1–3)**: `replay_model` deep-copies `ThermalModel` (`hybrid_model_copied=1`, `hybrid_replayed_ok=1`).
- **`_recovery_off_loop`**: copies `ThermalModel` and `ThermalState`; `ThermalState` has `0` mutable fields (`recovery_ramp_h=4.00 h`).
- **`_diagnose_payload`**: returns `_last_interval_record` by reference (rebound per cycle, never mutated in place) and copies params (`diagnose_record_shared=1`, `diagnose_params_copied=1`).
- **`_with_sensor_advisor`**: mutates only its local `data` dict after `_entry_released=True` (`advisor_mutated_after_release=1`).
- **`AUTO -> ECONOMY` mid-`run_solver`**: preserves trailing refresh (`econ_mid_solve_trailing_kept=1`, `econ_mid_solve_min_temp=19.00 C`).
- **`async_simulate`**: completes cleanly (`async_simulate_ok=1`).
- **Real-loop lifecycle (`m1_real_loop_lifecycle.py`)**: `migrate_ok=1`, `setup1_ok=1`, `setup2_ok=1`, `setup3_ok=1`, `c3_cycle_ok=1`, `override_preserved=1`, `update_options_noop_reloads=0`, `update_options_changed_reloads=1`, `reload_unload_*=0`, `unload2_*=0`, `remove_*=0`, `scenario_offer_bus_delta=1_0`, `escaped_errors=0`.
- **`off_restore` 300 s reload grace**: `grace_unload_coord_alive=1`, `grace_unload_timers=1`, `grace_timer_active=1`, `grace_holds_coord=1` — intentional per owner ruling "B" (#3529), cleared on setup/remove.
- **Census (`m1_lifecycle_census.py`)**: `worker_alive_before_stop=1`, `worker_stop_poll=-15`, `notifier_save_seen=1`, `worker_reload_ok=1`, `worker_stop_ok=1`, `census_groups_ok=13`, `all_after_unload_zero=1`.

## Harnesses & Commands

All commands run from repository root with `PYTHONPATH=tests/hastub python3 <path>` (perturbation runs set `HPO_PERTURB=1`). Every run exited `0`.

- `dev/audit/rounds/round13/D1/s1-twin/m1_real_loop_lifecycle.py` (`load1=1.21`, `thread_factor=1.030`, `swapins=0`, `deliberate_thread_cpu=0.0625 s`)
- `dev/audit/rounds/round13/D1/s1-twin/m1_leaks_and_races.py` (base `m1_defects=4`, `load1=1.34`, `thread_factor=1.038`; perturb `m1_defects=0`, `load1=1.31`, `thread_factor=1.034`)
- `dev/audit/rounds/round13/D1/s1-twin/m1_lifecycle_census.py` (`census_groups_ok=13`, `worker_reload_ok=1`, `worker_stop_ok=1`, `all_after_unload_zero=1`, `load1=1.67`, `thread_factor=1.061`, `deliberate_thread_cpu=4.0770 s`)
- `dev/audit/rounds/round13/D1/s1-twin/m1_worker_unreaped.py` (base `unreaped_after_shutdown=1`, `load1=1.21`, `thread_factor=1.000`; perturb `unreaped_after_shutdown=0`, `load1=1.21`, `thread_factor=1.000`)
- `dev/audit/rounds/round13/D1/s1-twin/m4_sysid_clobber.py` (base `clobbered_mutations=3`, `load1=1.56`, `thread_factor=1.291`; perturb `clobbered_mutations=0`, `load1=1.52`, `thread_factor=1.256`)
- `dev/audit/rounds/round13/D1/s1-twin/m4_room_history_race.py` (base `race_failures=2`, `load1=1.52`, `thread_factor=1.384`; perturb `race_failures=0`, `load1=1.52`, `thread_factor=1.169`)
- `dev/audit/rounds/round13/D1/s1-twin/m4_post_solve_mode_and_unload.py` (base `unguarded_seams=4`, `load1=1.40`, `thread_factor=1.084`; perturb `unguarded_seams=0`, `load1=1.34`, `thread_factor=1.070`)
- `dev/audit/rounds/round13/D1/s1-twin/m4_enumerate_solve_state_gap.py` (base `missed_executor_sites=8`, `load1=1.34`, `thread_factor=1.000`; perturb `missed_executor_sites=0`, `load1=1.34`, `thread_factor=1.000`)
- `dev/audit/rounds/round13/D1/s1-twin/m4_sweep.py` (`enum_covered=4`, `extra_checked=5`, `load1=1.25`, `thread_factor=1.108`)

## Leads (outside `D1-s1` cells; no harness)

- `D1-s2` | `custom_components/heatpump_optimizer/fault_log.py` | `_now_s`: calls wall-clock `datetime.now(timezone.utc)` instead of `dt_util.utcnow()`; when `dt_util` is frozen behind the host clock it logs `stored instant ... is ahead of the clock; bounded to ...` and diverges from Home Assistant's clock helper under clock skew.

## Unfinished

None. Both `D1.M1` and `D1.M4` closed their full enumerator universes.
