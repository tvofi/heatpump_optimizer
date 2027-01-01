# Round 13 Audit Report — D16-s3-twin (`D16.M5`, `D16.M6`)

- **Dimension**: `D16` (Actuator write)
- **Scope**: `D16-s3` (`[{"files":["**"],"steps":["M5","M6"]}]`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Enumerator**: `python3 -I tools/audit/enumerate.py d16-writes --cells` (`1022` lines = `73` sites × `14` states)
- **Prior pass (preserved, not re-run)**: commit `068f7c1277e37c6f23cf9ead421b325a156b918e` (`m5_m6_ledger.py` + `product_reads.py operation` → exit `0`, `RESULT read=operation universe=1022 examined=55 moved=15 reached=40`; `m5_hold_transition_audit.py`; `m6_restore_matrix.py`; `f71`–`f76`)
- **Tool limit (named once)**: `product_reads.py` cannot witness writers outside the arbiter pass or the states `boost-partial`, `disinfection`, and `upgrade`.
- **Full-coverage continuation**: `m5_m6_full_coverage.py` drove all remaining `967/1022` cells directly on real production modules/coordinator (including `boost-partial`, `disinfection`, and `upgrade` seeded with store payloads captured verbatim from tag `v11.3.5`) without re-running the `55` cells already witnessed (`RESULT remaining_examined=967 count`, `RESULT already_examined_skipped=55 count`, `RESULT total_accounted=1022 count`, `RESULT defects_detected=16 count`, `RESULT v1135_upgrade_ok=1 count`; per-cell evidence in `full_coverage_967.tsv`).
- **Unfinished**: none

## Redispatched Items

| ID | Step | State | Answer |
|---|---|---|---|
| `C1` | `D16.M6` | `examined` | `m6_restore_matrix.py` passed `19/19` C1 checks: `switch.pump_silent` (initial `off` and `on`, `quiet_silent_windows="22:00-06:00"`), Modbus GCHV night-mode 4 registers (`binary_sensor.hp_night_mode_frequency_reduction_active` + 4 `number.hp_night_mode_*` entities), and `space_circulation_pump_entity` (`_space_pump_to_drive` / `circulation.SPACE` including `tank_stop` + `EVENT_HOMEASSISTANT_STOP`) through `mode_off` (double Off restore-once), `unload(final=True)`, `unload(final=False)` reload (same and changed `pump_duty_mode`), and `remove`. Fault/edge-case probing preserved `D16-s3-71`, `D16-s3-72`, `D16-s3-73`, `D16-s3-74`, and `D16-s3-76`. |
| `C2` | `D16.M5` | `examined` | All `63` hold sites from baseline audited via `m5_hold_transition_audit.py` (`23` non-actuator/persistence holds, `40` actuator holds; `1` actuator hold with no automatic release path: `D16-s3-75`) and expanded across all `14` states via `m5_m6_full_coverage.py` (uncovering `D16-s3-78`). |
| `C3` | `D16.M6` | `examined` | All restore paths (`11` writers total including C1 and `DisinfectionSwitch`) audited via `m6_restore_matrix.py` (`8/8` other writers passed; `19/19` C1 checks passed) and expanded across all `10` write sites × `14` states via `m5_m6_full_coverage.py` (uncovering `D16-s3-77`). |

## Coverage Summary

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
|---|---|---:|---:|---:|---|
| `D16.M5` | `python3 -I tools/audit/enumerate.py d16-writes --cells` | 1022 | 1022 | 0 | `C2`: examined |
| `D16.M6` | `python3 -I tools/audit/enumerate.py d16-writes --cells` | 1022 | 1022 | 0 | `C1`: examined, `C3`: examined |

Per-outcome breakdown of the `967` continuation cells in `full_coverage_967.tsv` (plus `55` previously witnessed = `1022`):

| Outcome | Cells | Description |
|---|---:|---|
| `ok` | 541 | Actuator write/hold/release passed state oracle |
| `gates_no_write` | 238 | `17` hold sites × `14` states verified not to gate any actuator write |
| `persistence_hold` | 56 | `store.py:401,416,475,509` × `14` states (documented unread/newer-release protection) |
| `helper` | 28 | `log_latch.py:124,126` × `14` states (generic latch helper) |
| `non_actuator_call` | 14 | `assistant_flow.py:141` (`ai_task.generate_data`) × `14` states |
| `defect:hc_publish_ignores_async_arm` | 84 | `D16-s3-78` (`6` `heat_curve.py` MQTT sites × `14` states) |
| `defect:switch_supply_unavail` | 3 | `D16-s3-77` (`pump_arbiter.py:1899,1913,1917` on `unavailable`) |
| `defect:pump_mode` | 3 | `D16-s3-77` (`pump_mode.py:384,387,389` on `unavailable`) |

## Findings

| ID | Step | Severity | Class | Title | Primary Result | Perturbed |
|---|---|---|---|---|---|---|
| `D16-s3-71` | `D16.M6` | `high` | `N-unload-return` | Deferred ROW unload restore blocked by `fault_hold._RELEASED_HOLDING` and never retried | `unrestored_row_slots=2`, `reload_row_still_armed=1`, `unrestored_on_remove=2` | `0`, `0`, `0` |
| `D16-s3-72` | `D16.M6` | `medium` | `N-unload-return` | `pump_arbiter._held_back` blocks `release=True` restores during `held.retry` cooldown | `unload_unrestored=2`, `mode_off_immediate_unrestored=2`, `clear_silent_unrestored=1` | `0`, `0`, `0` |
| `D16-s3-73` | `D16.M6` | `medium` | `N-unload-return` | `_release_row` and `_return_own` short-circuit before restoring available silent and night-mode slots | `gchv_tail_unrestored=3`, `silent_unrestored_when_mode_fails=1` | `0`, `0` |
| `D16-s3-74` | `D16.M6` | `medium` | `N-unload-return` | `ArbiterState.night_before` stores no `entity_id` and writes old baseline onto a replacement entity | `wrong_entity_writes=1`, `old_entity_restored=0` | `0`, `1` |
| `D16-s3-75` | `D16.M5` | `medium` | `N-unreleased-hold` | `coordinator._freq_fallback` has no automatic release, leaves Hz unrestored, and trips under `fault_hold` | `writes_after_recovery=0`, `restored_on_trip=0`, `fault_hold_trips_fallback=1` | `writes_after_recovery=1`, `fallback_tripped=0` |
| `D16-s3-76` | `D16.M6` | `high` | `N-unload-return` | Unavailable select mode entity makes `baseline_row.mode=None` and permanently disarms ROW | `mode_off_row_still_armed=0`, `mode_off_restored_after_recovery=0`, `unload_final_restored=0` | `1`, `1` |
| `D16-s3-77` | `D16.M6` | `medium` | `N-record-before-send` | `switch_supply` and `pump_mode.write_mode` omit `delivers_to()` and record writes on unavailable entities | `unavail_sent_or_recorded=3`, `switch_on_ledger_delta=1`, `switch_off_ledger_delta=1`, `pump_mode_returned_true=1` | `0` |
| `D16-s3-78` | `D16.M5` | `medium` | `N-restore-race` | `heat_curve.publish` ignores `off_restore.async_arm` returning `False` and publishes during restore | `busy_mqtt_publishes=2`, `baseline_sent_returned=1`, `baseline_arm_returned=0` | `0` |

### Notes on Non-Findings & Known Open Items

- `m5_m6_full_coverage.py`: all `967` continuation cells accounted for (`ok=541`, `gates_no_write=238`, `persistence_hold=56`, `helper=28`, `non_actuator_call=14`, `defect:*=90`; `v1135_upgrade_ok=1`).
- `assistant_flow.py:141`: invokes only `ai_task.generate_data` (non-actuator suggestion service) across all `14` states.
- `store.py` (`401`, `416`, `475`, `509`): `QuarantiningStore` intentionally keeps unreadable/newer-release documents without overwriting, and `off_restore._save` documents that save failures never block writes.
- `coordinator.py:4574`: `weather.get_forecasts` (read-only domain, excluded by `enumerate.py d16-writes`); no other `services.async_call` sites exist in `custom_components/heatpump_optimizer/`.
- Preserved from `068f7c1277e37c6f23cf9ead421b325a156b918e`: `m6_restore_matrix.py` clean C1 checks `19/19`, other writers `8/8`; `m5_hold_transition_audit.py` `63/63` hold sites classified; known-open references `D16-s1-02`, `D16-s1-03`, `D16-s1-04` (not re-reported).
- `exposure`: none (read only baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`, tag `v11.3.5` store fixture, and own prior continuation commit `068f7c1277e37c6f23cf9ead421b325a156b918e`).

## Harnesses

- `dev/audit/rounds/round13/D16/s3-twin/f71_deferred_row_fault_hold.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/f72_retry_blocks_release.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/f73_release_row_short_circuit.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/f74_night_before_no_entity_id.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/f75_freq_fallback_no_auto_release.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/f76_mode_unavail_disarms_row.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/f77_unavail_writes_recorded.py` (new)
- `dev/audit/rounds/round13/D16/s3-twin/f78_hc_publish_ignores_arm_false.py` (new)
- `dev/audit/rounds/round13/D16/s3-twin/m5_hold_transition_audit.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/m6_restore_matrix.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/m5_m6_ledger.py` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/m5_m6_full_coverage.py` (new)
- `dev/audit/rounds/round13/D16/s3-twin/operation.tsv` (preserved)
- `dev/audit/rounds/round13/D16/s3-twin/full_coverage_967.tsv` (new)
