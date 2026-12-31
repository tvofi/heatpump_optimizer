# Audit Round 13 — D1-s3-twin Report (`D1.M5`, `D1.M6`)

- **Dimension**: `D1`
- **Seat**: `D1-s3-twin` (independent twin of `D1-s3`, model `neon-high`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `[{"files":["**"],"steps":["M5","M6"]}]` (160 package file rows under `M5+M6` from `check_scopes.py --seat D1-s3`)
- **Exposure**: none (`""`); no earlier audit findings or paired seat directories were inspected.
- **Known open at baseline**: `D1-s1-02` (mid-solve mode write overwritten by AUTO plan) was not re-reported.

## Coverage Summary

| Step | Enumerator | Universe | Examined | Not reached | Redispatched | Findings |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `D1.M5` | `python3 tools/audit/enumerate.py d1-excepts` | 288 | 288 | 0 | `C1..C32` examined | `D1-s3-77..D1-s3-88` |
| `D1.M6` | `python3 tools/audit/enumerate.py d1-parsers` | 42 | 42 | 0 | `C33` examined | `D1-s3-71..D1-s3-76` |

- `D1.M5` prior sweep (`m5_excepts_sweep.py`): baseline `examined=172`, `not_reached=116` (`thread_factor=1.005`, `load1=1.04`, `swapins=0`, `rc=0`); `--perturb` dropped `examined` to `166` (`not_reached=122`, `rc=0`).
- `D1.M5` continuation sweep (`m5_remaining_sweep.py`): strictly body-traced all 116 remaining handlers (`target=116`, `examined=116`, `not_reached=0`, `thread_factor=1.013`, `load1=2.52`, `swapins=0`, `rc=0`); `--perturb` dropped `examined` to `107` (`not_reached=9`, `thread_factor=1.011`, `load1=2.83`, `swapins=0`, `rc=0`). Combined coverage: `288/288` (`0` unreached). Two post-handler stub `BLKERR` lines printed after target bodies had already executed (`coord._record_accuracy` after line 7088 and `opt._solve_space_only` after line 5368). `fd_gradient.py:261` (`_darwin_loaded_libraries`) executed its `AttributeError` handler natively on Linux; a real macOS `_dyld_image_count` `OSError` path is untested on Linux x86_64.
- `D1.M6` sweep (`m6_parsers.py`): baseline `examined_sites=42`, `defect_probes=11`, `parser_defects=3` (`thread_factor=1.000`, `load1=1.04`, `swapins=0`, `rc=0`); `--perturb` dropped `defect_probes=0`, `parser_defects=0` (`rc=0`).

## Findings (`D1-s3-71..D1-s3-88`)

| ID | Step | Severity | Class | Symbol / Site | Baseline -> `--perturb` | Harness |
| --- | --- | --- | --- | --- | --- | --- |
| `D1-s3-71` | `D1.M6` | medium | `P1` | `price_model.py:857-885` `prices_from_tibber_payload` | `crash_count: 7 -> 0` | `m6_tibber_shape.py` |
| `D1-s3-72` | `D1.M6` | medium | `P1` | `config_flow.py:443-444` `validate_tibber_token` | `misclassified_count: 3 -> 0` | `m6_tibber_token.py` |
| `D1-s3-73` | `D1.M6` | medium | `P1` | `assistant.py:513,533` `_parse_json_envelope` / `_shown_value` | `nonfinite_refused_count: 2 -> 0` | `m6_assistant_inf.py` |
| `D1-s3-74` | `D1.M6` | medium | `P2` | `debugger.py:254` `_read_stores` | `nonfinite_bundles: 2 -> 0` | `m6_debugger_nan.py` |
| `D1-s3-75` | `D1.M6` | high | `P1` | `replay_doc.py:125,185` `_pv_value` / `parse_pv_forecast_attributes` | `admitted_implausible: 1 -> 0` (`1.000e+305 -> 0.000e+00 kW`) | `m6_pv_unbounded.py` |
| `D1-s3-76` | `D1.M6` | medium | `P2` | `emitter_learning.py:567-577` `_parse_matrices` | `bool_matrices_accepted: 1 -> 0` | `m6_emitter_bool.py` |
| `D1-s3-77` | `D1.M5` | medium | `P1` | 14 narrow `except (TypeError, ValueError)` float/int guards | `overflow_crashes: 14 -> 0` | `m5_overflow_guards.py` |
| `D1-s3-78` | `D1.M5` | medium | `P6` | `coordinator.py:3265` `_async_setup_ecl110_state_subscription` (`C7`) | `silent_sub_failures: 1 -> 0` | `m5_ecl110_sub.py` |
| `D1-s3-79` | `D1.M5` | medium | `P6` | `open_meteo.py:388` `OpenMeteoSolar._fenced` | `unwarned_arm_failures: 2 -> 0` | `m5_open_meteo_fence.py` |
| `D1-s3-80` | `D1.M5` | medium | `N-reap-lock` | `coordinator.py:1371-1372,1466-1475` `_shutdown_process_pool` / `_run_in_process` (`C5`/`C6`) | `pool_guard_gaps: 3 -> 0` | `m5_shutdown_pool.py` |
| `D1-s3-81` | `D1.M5` | low | `N-no-expiry` | `coordinator.py:4677-4679` `_solar_location` | `recurrence_warnings: 0 -> 1` | `m5_solar_latch.py` |
| `D1-s3-82` | `D1.M5` | medium | `N-swallowed-failure` | `coordinator.py:8065,8075-8077` `async_simulate` (`C4`) | `stale_success_returned: 1 -> 0` | `m5_sim_stale_rl.py` |
| `D1-s3-83` | `D1.M5` | low | `P2` | `diagnosis.py:158` `diagnose_record` (`C12`) | `uncaught_keyerror: 1 -> 0` | `m5_diagnosis_when.py` |
| `D1-s3-84` | `D1.M5` | medium | `N-reap-lock` | `lockstep.py:66,75` `_Lane.proceed` / `_Lane.stop` | `stop_returned_within_cap: 0 -> 1` (`0.50 s -> 0.10 s`) | `m5_lockstep_wait.py` |
| `D1-s3-85` | `D1.M5` | medium | `N-swallowed-failure` | `optimizer.py:4071-4088` `HeatPumpOptimizer._co_optimize` | `leaked_state_count: 3 -> 0` | `m5_co_opt_leak.py` |
| `D1-s3-86` | `D1.M5` | medium | `P1` | `accuracy.py:583` `plan_promise` & `thermal_model.py:3088` `internal_gains_at` | `overflow_crashes: 7 -> 0` (`affected_sites: 2 -> 0`) | `m5_rem_overflow.py` |
| `D1-s3-87` | `D1.M5` | medium | `P2` | `thermal_learning.py:241-248` `_stored_learner` | `defect_count: 4 -> 0` (`survives_sanitize_mutations: 3 -> 0`) | `m5_stored_learner.py` |
| `D1-s3-88` | `D1.M5` | medium | `N-swallowed-failure` | `optimizer.py:4911-4916` `HeatPumpOptimizer._solve_space` | `escaped_from_except: 1 -> 0` | `m5_solve_space_except.py` |

All 18 finding metrics use `cpu_or_wall: "count"` with `tolerance: "exact"` (`m5_lockstep_wait.py` runs multi-threaded, yielding `thread_factor=1.915` baseline / `2.731` perturbed). `D1-s3-86` documents two additional sites sharing `D1-s3-77`'s `P1` missing-`OverflowError` phenomenon while preserving `D1-s3-77` intact.

### `D1-s3-77` Affected Sites (14)

`boost.py:1127`, `config_flow.py:784`, `config_flow.py:2079`, `coordinator.py:4677`, `debugger.py:311`, `dhw_learning.py:583`, `dhw_planner.py:867`, `diagnosis.py:105` (`C10`), `duty_legs.py:298`, `emitter_learning.py:285`, `inputs.py:1320`, `scenario_offer.py:251`, `thermal_model.py:286`, `thermal_model.py:305`.

### `D1-s3-86` Additional Sites (2)

`accuracy.py:583` (`plan_promise`: `space`, `dhw`, `prices`, `room` containing `10**400`), `thermal_model.py:3088` (`ThermalModel.internal_gains_at`: `hour_of_day=float("inf")`/`float("-inf")` and `profile=[10**400]*24`).

## Redispatched Items (`C1..C33`)

- `C1..C30` (`D1.M5`): all 30 directly driven in `m5_redispatched.py` (`redispatched_examined=30`, `c_defects=5`: `C4`, `C5`, `C7`, `C10`, `C12`; `--perturb` drops `c_defects=4`). Baseline notes: `C8` (`_check_pump_mode_expired`), `C18` (`_restore_baseline`), `C19` (`async_restore`), `C21` (`DhwSetpointRepairFlow.async_step_confirm`), `C28` (`wood_fuel_ready`), and `C29` (`_wood_override_fuel`) no longer contain their own `except` blocks at baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` and delegate where applicable.
- `C31` (`D1.M5`): resolved via direct drivers in `m5_redispatched.py`.
- `C32` (`D1.M5`): resolved via round-13 `D1.M5` sweeps (`m5_excepts_sweep.py` `172/288` + `m5_remaining_sweep.py` `116/116` -> `288/288`).
- `C33` (`D1.M6`): resolved via round-13 `D1.M6` sweep (`m6_parsers.py`, `42/42` examined).

## `silent_peer_waits.py` Review (8 Scanned Sites)

`silent_peer_waits.py --scan custom_components/heatpump_optimizer` reported `unbounded_sites=8` (`rc=0`):

1. `coordinator.py:1364 _shutdown_process_pool`: `worker.wait()` in `at_exit=True` path (unbounded wait noted alongside `D1-s3-80`).
2. `coordinator.py:1435 _run_in_process`: `with _PROCESS_LOCK:` (bounded in caller by `PROCESS_REPLY_TIMEOUT_S` and `_SHUTDOWN_LOCK_TIMEOUT_S`).
3. `coordinator.py:1442,1454,1491`: `with _JOB_LOCK:` (short non-blocking state updates only).
4. `lockstep.py:75 stop`: `self.thread.join()` with no deadline — reported as `D1-s3-84`.
5. `process_worker.py:73 run_worker`: `pickle.load(stdin)` (child loop waiting on parent pipe).
6. `worker_pipe.py:180 read_reply`: `pickle.load(frame_reader(fd, REPLY_FRAME_TIMEOUT_S))` (uses single monotonic deadline).

`silent_peer_waits.py --drive --cap 6 --silent 30 --reply-timeout 2` (`PYTHONPATH=tests/hastub:custom_components`) exited `rc=0` with `reply_elapsed_s=2.00` (`OUTCOME raised SolveDeadline`), `stop_elapsed_s=0.00`, `reply_released_after_stop=1`; null control `--answer` exited `rc=0` with `reply_elapsed_s=0.10`, `OUTCOME returned None`.

## Non-Findings & Observation Notes

- `off_restore.py:704`: `done = not log_held(...)` correctly keeps retries armed because `log_held` returns `active` (`True`).
- `coordinator.py:7759` (`_command_frequency`, `C2`): returning `True` on exception intentionally requests a retry on the next tick.
- `grid_fee.py`: rejects unicode digit `'2²'` cleanly with `GridFeeError`.
- `price_model.py:1069` (`pull_prices`): second HTTP POST on GraphQL errors is an intentional legacy fallback.
- `dhw_learning.py:519`, `slab_keep.py:53`, `tank_memory.py:187`: DEBUG logging on `store.async_load()` failure avoids duplicate ERROR logs because `QuarantiningStore.async_load` (`store.py:416`) emits a latched `log_held` warning/error.
- `comfort_learning.py:293,304` and `fabric_learning.py:451`: `bool`/`NaN`/`Infinity` values are scrubbed to `None` by `QuarantiningStore`'s `flags_apart(_sanitize(...))`; negative `evidence` in `ComfortLearner` is intentional signed evidence (`comfort_learning.py:97`).
- `coordinator.py:1970` (`_thermal_param_changes`): `parse_windows` and `parse_weekly_windows` agree on invalid DHW window specs (no partial update).
- `store.py:70`: `_DOWNGRADE` defaults to `()` safely when `UnsupportedStorageVersionError` is absent.
- `fd_gradient.py:261` (`_darwin_loaded_libraries`): catches `AttributeError` natively on Linux returning `[]` (real macOS `OSError` path untested on Linux x86_64).
- Remaining continuation handlers across `coordinator`, `worker_pipe.send_job`, `process_worker`, `debugger`, `services`, `assistant_flow`, `zone_flow`, `pump_arbiter`, `pump_mode`, `circulation`, `sysid`, and store parsers entered cleanly in `m5_remaining_sweep.py` without defect.
- Observations noted without promoting to findings: `coordinator.py:417` (`_parse_ecl110_state`) uses `errors="ignore"` on UTF-8 decoding; `snapshots.py:121-125` (`SnapshotRing.take`) calls `json.dumps` with default `allow_nan=True`.

## Relevant Scripts Not Run

`tests/entities.py`, `tests/features.py`, `tests/finite_boundary.py`, `tests/dst_checks.py`, `tools/audit/classes/*.py`, `pytest` / `tests/run.sh`.

## Harnesses

All 22 committed harnesses reside under `dev/audit/rounds/round13/D1/s3-twin/`: `m6_parsers.py`, `m6_tibber_shape.py`, `m6_tibber_token.py`, `m6_assistant_inf.py`, `m6_debugger_nan.py`, `m6_pv_unbounded.py`, `m6_emitter_bool.py`, `m5_excepts_sweep.py`, `m5_redispatched.py`, `m5_overflow_guards.py`, `m5_ecl110_sub.py`, `m5_open_meteo_fence.py`, `m5_shutdown_pool.py`, `m5_solar_latch.py`, `m5_sim_stale_rl.py`, `m5_diagnosis_when.py`, `m5_lockstep_wait.py`, `m5_remaining_sweep.py`, `m5_co_opt_leak.py`, `m5_rem_overflow.py`, `m5_stored_learner.py`, `m5_solve_space_except.py`.
