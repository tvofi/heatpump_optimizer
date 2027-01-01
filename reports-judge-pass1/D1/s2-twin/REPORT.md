# D1-s2-twin Audit Report (Round 13)

- Dimension: `D1` (robustness and stability)
- Scope: `D1-s2` (`D1.M2`, `D1.M3`, all `custom_components/heatpump_optimizer/*.py`)
- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Machine: Linux x86_64 4-core container, Python 3.14.7, single-threaded BLAS (`thread_factor=1.000` on all harnesses)
- Exposure: none

## Coverage

| Step | Enumerator | Universe | Examined | Not Reached | Redispatched | Findings |
|---|---|---:|---:|---:|---|---|
| D1.M2 | `python3 tools/audit/enumerate.py d1-stores` | 57 | 57 | 0 | C1: examined | D1-s2-71, D1-s2-72 |
| D1.M3 | `python3 tools/audit/enumerate.py d1-inputs` | 71 | 71 | 0 | C2: examined | D1-s2-73, D1-s2-74, D1-s2-75 |

Unfinished: none. Leads: none.

## Method

- **D1.M2 (`h_m2_store_fuzz.py`, `h_m2_races.py`)**: Seeded 220 JSON-valid corrupt mutants per item across all 25 stores (5,500 runs) and all 32 upgrade rows (7,040 runs) covering type swaps, missing keys, poisoned strings (`NaN`, `Infinity`, `1e300`, `1e309`, `1e15`), negative/huge numbers, wrong nesting, truncation, special dict keys (`""`, `"~"`, `"NaN"`, `"1e20"`), and malformed/extreme datetimes. Added bare `NaN` JSON `orjson` drop checks, v+1/v8 downgrade checks, future-clock (+48 h) restart checks, legacy pre-migration records driven to `off_restore`/`pump_duty`, concurrent mid-load save races across 16 savers, and overlapping double-load `_Reads.latest` race probing on a real `asyncio` loop.
- **D1.M3 (`h_m3_staleness.py`)**: Exercised all 71 `CONF_*` inputs across `unknown`, `unavailable`, future `last_reported` (+10 min) with warn-once latch verification, polling/on-change staleness, `InputReturnWatch` missing→return→flap suppression (68 single-entity inputs), `Europe/Stockholm` spring-forward and fall-back DST transitions, and watchdog toggle. Also drove coordinator lost-sensor pinning, `away.watch_away_inputs` listener registration, price fetch outages (while covered, stopped/past list, after expiry), weather forecast outages (first raise, first empty, all-past), forward (+4 h) and backward (-2 h) clock jumps across coordinator/diagnostics/legionella, and frozen-clock un-injected `InputReader` sites.

## Findings

### D1-s2-71 — `high` — `N-restore-race` — `D1.M2`
**Store savers build payloads before `async_wait_for_read`, overwriting persisted state mid-load.**
- `coordinator.py:2784-2800` spawns 14 startup loads concurrently without awaiting them. `QuarantiningStore.async_save(data)` waits on `async_wait_for_read()` only after `data` was already constructed.
- Five siblings (`thermal_learning.py:534`, `coordinator.py:5734, 5776, 5814, 5854`) explicitly await `async_wait_for_read()` before building payloads (`# D1-s2-52`).
- Ten siblings do not: `dhw_learning.py:611` (`async_save_profile`, un-gated caller at line 843), `dhw_learning.py:628` (`async_save_draws`, un-gated caller at line 779), `coordinator.py:5919` (`_async_save_manual_plan`, un-gated caller at line 5953), `coordinator.py:6797` (`_async_save_snapshots`), `boost.py:787` (`persist`), `arbiter_record.py:280` (`persist_record`), `legionella.py:451` (`async_save`), `notifier.py:294` (`_async_save`), `room_record.py:97` (`_persist`), and `tank_memory.py:198` (`async_note`). Caller-side gates guard `coordinator.py:4193`, `5981`, `6007`, `6684`, `legionella.py:476`, and `away.async_set_away`.
- Evidence: `h_m2_races.py` → `clobbered_savers=10 count` (`safe_savers=6`); `--perturb wait_before_payload` → `clobbered_savers=8 count` (`dhw_profile`, `dhw_draws` move to safe). `thread_factor=1.000`.

### D1-s2-72 — `medium` — `N-restore-race` — `D1.M2`
**`QuarantiningStore._in_flight` overwrites `_Reads.latest`, unblocking waiters before an older load ends.**
- `store.py:366-376` keeps only one `Future` in `_Reads.latest` per store key. When a second `async_load()` overlaps an earlier one and finishes first, `async_wait_for_read()` returns while the older load is still active.
- Evidence: `h_m2_races.py` → `double_load_early_unblock=1 flag`; `--perturb track_all_reads` → `double_load_early_unblock=0 flag`. `thread_factor=1.000`.

### D1-s2-73 — `medium` — `N-staleness` — `D1.M3`
**`CONF_MIXING_VALVE_TARGET_ENTITY` pins last good `mixing_valve_target` after input loss and has no `max_age`.**
- `coordinator.py:4293-4295` publishes `mixing_valve_target` only when `valve_target.ok`, with no `else` branch clearing it (contrast `floor_return` line 4275 and `solar_radiation` lines 4310-4316). Downstream readers include `optimizer.py:4988`, `valve_store.py:961, 1227, 1247`, `sysid.py:322`, `coordinator.py:5233` (`_command_valve_target`), and `coordinator.py:5640` (`valve_target_recommendation.configured_target`).
- Evidence: `h_m3_staleness.py` → `stuck_after_loss=1 count`, `valve_target_after_loss=22.5 degC` (`cycle2_published_valve_configured_target=22.5`); `--perturb clear_valve_target` → `stuck_after_loss=0 count`, `valve_target_after_loss=0.0 degC`. `thread_factor=1.000`.

### D1-s2-74 — `medium` — `N-future-clamp` — `D1.M3`
**Three age helpers clamp future-stamped elapsed time to `0.0` instead of returning `None`.**
- Unlike `inputs.age_of` (`inputs.py:1736`) and `diagnostics.stored_age_seconds` (`diagnostics.py:264, 291`), which return `None` when a stamp is ahead of `now`, `coordinator.py:5255` (`_plan_age_minutes`), `coordinator.py:4657` (`weather_stale_hours`), and `legionella.py:834` (`hours_since`) clamp negative elapsed time to `0.0`.
- Evidence: `h_m3_staleness.py` → `bwd_future_clamped_zero=3 count` (`bwd_plan_age_min=0.0`, `bwd_plan_stale=False`, `bwd_weather_stale_h=0.0`, `bwd_legionella_h=0.0`, vs `bwd_diag_plan_age=None`); `--perturb bwd_age_none` → `bwd_future_clamped_zero=0 count` (all three `None`). `thread_factor=1.000`.

### D1-s2-75 — `low` — `P2` — `D1.M3`
**`pump_arbiter._reader` omits `now=dt_util.now`, bypassing HA's clock for `InputReader` freshness.**
- `pump_arbiter.py:620` defaults to `datetime.now(UTC)`, so under a frozen `dt_util.now()` a 1-minute-old power sensor reads `stale` (`504461.0` min old). `quiet_windows.py:387` has the same omission (plus `enabled`/`scale`) in its `reader is None` default branch, though both coordinator callers (`coordinator.py:4068, 8122`) pass `reader=reader`.
- Evidence: `h_m3_staleness.py` → `uninjected_clock_readers=2 count`; `--perturb inject_arbiter_clock` → `uninjected_clock_readers=1 count`. `thread_factor=1.000`.

## Non-Findings

- 25/25 stores × 220 JSON-valid mutants (5,500 runs): `store_crashes=0`, `store_nonfinite_escapes=0`.
- 32/32 upgrade rows × 220 mutants (7,040 runs) + v8→7 config entry and v+1 store downgrade checks: `upgrade_crashes=0`, `upgrade_nonfinite_escapes=0`, `upgrade_downgrade_clobbers=0`.
- Bare `NaN` JSON (`orjson` drop semantics) rejected across 25/25 stores (`orjson_drops=22`; `away`, `dhw_legionella`, and `thermal_learning` dropped then saved fresh defaults).
- Future-clock instants (+48 h) across restart: `future_clock_issues=0`.
- Five `D1-s2-52`-guarded savers (`thermal_learning`, `price_model`, `ledger`, `accuracy`, `energy`) plus `room_source` (empty pre-load dump) preserved sentinel data during mid-load saves.
- Legacy pre-migration records (`pump_duty`, `off_restore`, `manual_plan`, `boost`) loaded cleanly, synthesized `night_before["silent"]=False`, dropped invalid entries, and cleared `off_restore.async_restore` (`legacy_off_restore_remaining=0`). Legacy `away` without `migrated_helpers` overwrote `active=True` to `False` from empty helpers during one-off migration.
- Repeat quarantine warnings across fresh restarts against un-rewritten corrupt JSON (`store_repeat_warns=266`): expected because `QuarantiningStore._scrubbed` does not overwrite disk on partial scrub.
- All 71/71 `d1-inputs` reject `unknown`/`unavailable`, flag future `last_reported` as `stale` with one latched warning, pass `InputReturnWatch` missing→return→flap suppression (68 single-entity inputs), and compute exact UTC ages across `Europe/Stockholm` spring-forward and fall-back DST (`dst_mismatches=0`).
- All 44 finite-limit inputs reject stale polling readings (`inputs_stale_ok_with_limit=0`); 20 keys intentionally carry `math.inf` in `INPUT_ON_CHANGE_MAX_AGE_MINUTES` (`const.py:2060-2068`) and 9 keys intentionally set `quiet=True` via `QUIET_WHEN_PUSHED_KEYS`. `--perturb disable_watchdog` moves `inputs_future_not_stale` `0→71` and `inputs_stale_ok_with_limit` `0→44`.
- Price outages: `price_raised_while_covered=0`, `price_stopped_kept_old_coverage=1`, `price_raised_after_expiry=1`.
- Weather outages: `wx_first_raise_len=48`, `wx_first_empty_len=0`, `wx_all_past_kept_len=12`, `wx_all_past_stale_h=0.0`.
- Forward (+4 h) clock jump & diagnostics backward (-2 h) jump: `fwd_plan_age_min=240.0`, `fwd_plan_stale=True`, `fwd_diag_input_age=250.0`, `bwd_diag_plan_age=None`, `bwd_diag_input_age=10.0`.
- `away.watch_away_inputs` registers a `state_changed` listener for `CONF_AWAY_PRESENCE_ENTITY` (`presence_listener_registered=True`).
- `DHWTemperatureSensor` availability after loss: `cycle2_reading_ok_dhw=False` (entity unavailable via `sensor.py:357`), while raw `data["dhw_temperature"]` keeps `50.0` via `ThermalState.dhw_shown`.

## Harnesses

- `dev/audit/rounds/round13/D1/s2-twin/h_m2_store_fuzz.py`
- `dev/audit/rounds/round13/D1/s2-twin/h_m2_races.py`
- `dev/audit/rounds/round13/D1/s2-twin/h_m3_staleness.py`
