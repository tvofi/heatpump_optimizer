# Audit Round 12 — D14-s3 (`nightly-replay` axis)

- Baseline SHA: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Delta anchor: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (467 changed + 29 closure-pulled = 496 paths in `W`)
- Scope: `M1+M2+M3+M4+M5`, axis `nightly-replay` (findings restricted to owning files in `W`)
- Findings: **4** (`2 high`, `2 medium`)

## Findings

| ID | Class | Severity | Owning files (in `W`) | Evidence | Perturbation |
|---|---|---|---|---|---|
| `D14-s3-01` | `P10` | `high` | `custom_components/heatpump_optimizer/flow_lift.py`, `custom_components/heatpump_optimizer/coordinator.py` | `2` count (event-loop simulate_step calls across 3 intervals) | `to_zero` -> `0` |
| `D14-s3-02` | `N-restore-race` | `medium` | `custom_components/heatpump_optimizer/room_record.py` | `1` count (closed t0 observations lost to stale load overwrite) | `to_zero` -> `0` |
| `D14-s3-03` | `N-event-misattribution` | `high` | `custom_components/heatpump_optimizer/external_heat.py` | `8.99` kWh (pump_origin_kwh lost on 1-cycle sensor dropout) | `to_zero` -> `0.0` |
| `D14-s3-04` | `N-order-coupling` | `medium` | `custom_components/heatpump_optimizer/coordinator.py`, `custom_components/heatpump_optimizer/flow_lift.py` | `4.0` ratio (true d_wood_k_per_h / computed d_wood_k_per_h) | `down` -> `1.0` |

### D14-s3-01 — P10: `flow_lift.coupling_sample` runs `ThermalModel.simulate_step` on the event loop

- Harness: `dev/audit/rounds/round12/D14/s3/p10_replay_coupling.py`
- Joined arm: `joined_loop_calls=2`, `joined_executor_calls=0`, `joined_worker_calls=0`, site `flow_lift.py:coupling_sample->simulate_step: 2` (`thread_factor=1.0000`, `load1=11.20`, `swapins=0`).
- Perturbations: `separate_loop_calls=0`, `patch_off_loop_calls=0`.
- Proposed barrier: route `coupling_sample` through `_await_off_loop` (matching `_replay_interval`) and add a joined two-tank arm to `tests/replay.py:KERNEL_ARMS` (~<1 s delta to unit tests; joined replay arm in nightly job).

### D14-s3-02 — N-restore-race: `room_record.async_note_cycle` loads without a lock

- Harness: `dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py`
- Concurrent arm: `restore_race_room_record_loads_in_flight=2`, `restore_race_room_record_rows_overwritten=1`, `restore_race_room_record_t0_missing=1` (`t0` value `2050` replaced by `None`; `thread_factor=1.0000`, `load1=8.15`, `swapins=0`).
- Perturbation (`--arm serial`): `restore_race_room_record_serial_loads=1`, `restore_race_room_record_serial_t0_missing=0`.
- Proposed barrier: per-`_Record` `asyncio.Lock` around `if not rec.loaded: await _load(rec)` in `room_record.py`, matching `off_restore._armed_record` (<0.1 s gate test).

### D14-s3-03 — N-event-misattribution: `external_heat.account_provenance` wipes `pump_origin_kwh` on one missing `pump_heat_kw` cycle

- Harness: `dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py`
- Base arm: `ext_heat_origin_before_kwh=8.9900`, `ext_heat_origin_after_gap_kwh=0.0000`, `ext_heat_origin_recovered_kwh=0.0000`, `ext_heat_fire_share_jump=1.0000`, `ext_heat_free_heat_before_kw=0.0000`, `ext_heat_free_heat_after_kw=2.4000` (`thread_factor=1.0000`, `load1=7.56`, `swapins=0`).
- Perturbation (`--arm prov-hold`): `ext_heat_origin_lost_kwh=0.0000`, `ext_heat_fire_share_jump=0.0000`, `ext_heat_free_heat_after_kw=0.0000`.
- Proposed barrier: retain prior `(pump_origin_kwh, fire_share)` when tanks are coupled and a transient sensor reading is `None`; reset only for separate tanks or `wood_energy_kwh` missing/zero (<0.1 s gate test).

### D14-s3-04 — N-order-coupling: `flow_lift.advance_coupling` skipped on no-pending cycles

- Harness: `dev/audit/rounds/round12/D14/s3/r12_coupling_anchor_order.py`
- Base arm: `base_dt_h=0.5000 h`, `base_d_wood_k_per_h=2.0000 K/h`, `base_coupling_phi=0.0328`, `base_rate_underestimate_factor=4.0000` (`thread_factor=1.0000`, `load1=7.77`, `swapins=0`).
- Perturbation (`--arm advance-every-cycle`): `advance_every_cycle_dt_h=0.2500 h`, `advance_every_cycle_d_wood_k_per_h=8.0000 K/h`, `advance_every_cycle_coupling_phi=0.1234`, `advance_every_cycle_rate_underestimate_factor=1.0000`.
- Proposed barrier: move `coord._flow_bias.advance_coupling(now, wood_c)` above `if pending is not None` in `coordinator._record_accuracy`, matching `_defrost_window.close(now)` (<0.1 s gate test).

## Non-findings

- P8 currency precedence holds across all 14 replayed monetary surfaces and scenario_offer.figure_currency with an EUR/kWh feed on a SEK instance; planted perturbation fires on 14/14 surfaces. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/p8_currency_replay.py` -> `eur_feed_mismatch_count=0/14, sek_feed_mismatch_count=0/14, plant_bad_mismatch_count=14/14 (thread_factor=1.0055, swapins=0)`)
- All 6 existing tests/replay.py P10 kernel_checks arms pass (0 loop calls; executor only on fallback arm). (`PYTHONPATH=tests/hastub python3 tests/replay.py --kernel-checks base fallback sysid away learner whatif` -> `6/6 ok: base worker=6895 loop=0; fallback executor=3895 loop=0; sysid worker=16899 loop=0; away worker=2578 loop=0; learner worker=6900 loop=0; whatif worker=13522 loop=0`)
- room_record.async_note_and_refresh runs identifiability_report off the event loop and report_of returns cached data only. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py --arm all` -> `room_record_report_loop_calls=0, room_record_report_offloop_calls=1 (thread_factor=1.0000)`)
- off_restore._armed_record serializes concurrent startup loads; coordinator.async_adopt_heat_loss_refit awaits _restored_stores; coordinator.async_set_manual_plan and async_clear_manual_plan await _manual_plan_store.async_wait_for_read(). (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py` -> `off_restore_concurrent_loads=1, adopt_refit_waits_for_read=1 (thread_factor=1.0000)`)
- N-future-clamp on real QuarantiningStore factories preserves legitimate +6 h future instants on away, boost, manual_plan, and scenario_offer; only past-timestamp updated_at fields on accuracy and thermal_learning are clamped at lead=0. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py --arm all` -> `real_stores_future_tested=6, real_stores_future_clamped=2 (accuracy:updated_at, thermal_learning:updated_at)`)
- N-period-rollover holds on room_history.note across 30-min, midnight, and month boundary (2026-01-31T23:00Z..2026-02-01T01:00Z). (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py` -> `period_rollover_room_history_missing=0, period_rollover_room_history_2330_power_ok=1`)
- N-registry-leak holds across W weak-keyed registries (log_latch, fabric_learning._JOINT_MOMENTS, room_record._RECORDS, circulation._COMMANDED) over 10 coordinator lifecycles; scenario_offer._BACKFILL_TASKS cleans up in finally and on_unload. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py` -> `registry_leak_live_after_gc=0, registry_leak_log_latch_delta=0, registry_leak_room_and_joint_delta=0`)
- N-unbounded-retention holds on W delta buffers across 800 cycles. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py` -> `retention_charge_offset_samples=96, retention_coupling_share_samples=96, retention_room_history_rows=672`)
- N-unordered-tiebreak holds on synthetic-dhw-only.json (2 h) under PYTHONHASHSEED=1 vs 2. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py --arm all` -> `hashseed_replay_diffs=0`)
- N-unreleased-hold holds on circulation.py + off_restore.py for on-start, off-start/on-cmd, and off-start/off-cmd restore paths. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py --arm all` -> `circ_restore_on_start=on, circ_restore_off_start_on_cmd=off, circ_restore_off_start_off_cmd=off`)
- fabric_learning.fold_house_heat_loss_step transitions smoothly into joint OLS at effective n=192. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py --arm all` -> `fabric_joint_scale_191=1.1061, fabric_joint_scale_192=1.1097, fabric_joint_switched=1`)
- Barriered detectors n_leaf_imports_solver.py and n_step_grid.py remain clean at baseline. (`PYTHONPATH=tests/hastub python3 tools/audit/classes/n_leaf_imports_solver.py && PYTHONPATH=tests/hastub python3 tools/audit/classes/n_step_grid.py --no-card` -> `leaf_seams=0 (129 modules); seams_total=3 (10 async_call sites)`)
- outside the round-12 delta: duty_switch.py:652 (unlocked async_load), tariff.py (PeakTracker rollover), ledger.py (monthly rollover), tests/replay.py, tests/replay/*.json, and tools/replay/*.py are not in the 496-path W.txt delta. (`git diff --name-status -M 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 3b7bae2f984dbdc4b29666e326816db30af4c2ce` -> `0 of those paths in W.txt (467 changed + 29 closure-pulled = 496 paths)`)

## Harnesses

- `dev/audit/rounds/round12/D14/s3/d14_ledger_census.py`
- `dev/audit/rounds/round12/D14/s3/p10_replay_coupling.py`
- `dev/audit/rounds/round12/D14/s3/p8_currency_replay.py`
- `dev/audit/rounds/round12/D14/s3/r12_state_races_replay.py`
- `dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py`
- `dev/audit/rounds/round12/D14/s3/r12_coupling_anchor_order.py`

## Unfinished

- `D14.M2`: C2 (N-name-sort, N-reap-lock) and 25 open classes outside the nightly-replay axis remain with D14-s1/D14-s2 (N-step-grid is now barriered).
- `D14.M3`: GitHub-API/origin-wall classes (C3-C5, C10-C13, C15, C25-C27, C32-C35, C37, C45-C47, C52-C55, C59), pre-fix historical re-finds (C22-C24), full tariff/ledger period-rollover sweep outside W (C6, C48), full call-order permutation across every destructively-read interval (C8, C50), covariate-error probe for barriered N-confounded-learner (C7, C18, C29, C40, C49), and full-fixture topology sweep (C58) were not reached.
- `D14.M4`: Non-replay barriered/detector classes (C44, C57, C60, C62) remain with D14-s2; quiet-window wall/CPU/RSS cycle_cost re-takes were not run (load1 was 7.36-11.20 during fan-out).

## Exposure

Read dev/audit/config/bugclasses.json (explicit D14.md exception to the earlier-findings wall), dev/audit/rounds/round12/finder-cut/{README.md,cut.py}, and git diff 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674..3b7bae2f984dbdc4b29666e326816db30af4c2ce inside the isolated worktree. Did not run gh or read earlier-round reports, verdicts, or other seats.
