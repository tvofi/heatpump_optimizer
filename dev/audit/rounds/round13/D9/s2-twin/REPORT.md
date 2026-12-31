# Audit Round 13 — D9-s2-twin (`retained_bytes`, `payload_bytes`)

- **Seat**: `D9-s2-twin` (independent twin of `D9-s2`, scope `D9-s2`, step `D9.M1`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Host**: Linux x86_64, 4 vCPU, 15 GiB RAM, Python 3.14.7, numpy 2.5.5, scipy 1.18.1 (shared cloud container; other audit probes ran concurrently during parts of the session).
- **Ruler**: `tests/stress.py:reference_solve()` = `90.58 ms` wall, `85.38 ms` CPU/thread (`thread_factor=1.0000`, `load1=1.86`, `swapins=0`).
- **Known open (not re-reported)**: `D9-s1-01`, `D9-s1-02` (both on `D9-s1`'s axes).

## Coverage

- **Step**: `D9.M1`
- **Enumerator**: `python3 tools/audit/enumerate.py d9-collections; python3 tools/audit/enumerate.py d9-attributes`
- **Universe / Examined**: `68 / 68` (`10` `d9-collections` + `58` `d9-attributes`; `not_reached: []`).
- **Package scan**: All `161` scoped files (`160` `*.py` + `www/heatpump-optimizer-card.js`) scanned statically for module-level mutables, `WeakKeyDictionary` side tables (`43` module-level assignments across the package), unbounded `deque()` calls (`0`), mutating calls, and `_unrecorded_attributes`.
- **Instrument observation**: `enumerate.py d9-collections` prints only the `10` container attributes in `coordinator.py` and omits the `43` module-level `WeakKeyDictionary` side tables and helper-class containers (`_accuracy`, `_ledger`, `_dhw_learner`, `_learned`, etc.). `h_retained.py` walks those directly.

## Findings

### `D9-s2-71` — low (hygiene, `class_guess: "new"`)
**`MonthlySavingsSensor` records `savings_months` (`8,497 B/cycle`), 24.5% of B6 daily budget**

- `custom_components/heatpump_optimizer/sensor.py:522` excludes `receipts`, `plan_replay`, and `scenario_savings` from the recorder, but leaves `savings_months` recorded.
- Full valid 90-entity worst case (`h_payload.py --mode full --months 24 --rooms 32 --stale-inputs`, 4 `fault_text`, 8 `pv_forecast`, PV+wood+hybrid, real `freeze_month_report`):
  - `data_dict_compact`: `88,251 B` (`orjson`: `88,253 B`)
  - `all_attrs_compact`: `169,975 B`, `unrec_attrs_compact`: `136,415 B`
  - `rec_attrs_compact`: `33,724 B/cycle` = **`4,856,256 B/day`** @ 10 min (`97.1%` of `5,000,000 B/day`, **`143,744 B/day` headroom** — NOT yet over B6 compact!)
  - `rec_enabled_attrs_compact`: `31,520 B/cycle` = `4,538,880 B/day` (`90.8%`)
  - `rec_attrs_default_json` (spaced stdlib `json.dumps`): `36,466 B/cycle` = `5,251,104 B/day` (`> 5,000,000 B/day`)
  - `MonthlySavingsSensor` alone: `8,613 B` compact (`9,411 B` default JSON; `savings_months` = `8,497 B`, `1,223,568 B/day`, rewriting 23 closed months every cycle; still `<= 16,384 B`).
- **Perturbation (`--exclude-savings-months`)**: `rec_attrs_compact` drops from `33,724 B` to **`25,210 B`** (`-8,514 B/cycle` = `-1,226,016 B/day`, `3,630,240 B/day` = `72.6%` of B6); max single-entity recorded size drops `8,613 -> 4,039 B` (`InputHealthBinarySensor`).

### `D9-s2-72` — low (hygiene, `class_guess: "new"`, **provisional**)
**In-process fallback coordinator RSS reaches `129.72 MiB` (`> 128 MiB` B5) on owner fixture**

- Normal production solving child (`process_worker.py`, spawned from a tiny stdlib-only parent to avoid Linux `fork()` `ru_maxrss` inheritance and verified via `/proc/<pid>/status` `VmHWM`) **passes B5**:
  - Null control (`--no-solve`): `vmhwm=0.01 MiB`, `ru_maxrss=13.33 MiB`, `attrib=0.00 MiB`.
  - `synthetic-dhw-only.json`: `vmhwm=98.18 MiB`, `ru_maxrss=98.17 MiB`, `attrib=9.15 MiB` (baseline `89.02 MiB`).
  - `install-away.json`: `vmhwm=101.23 MiB`, `ru_maxrss=101.23 MiB`, `attrib=12.30 MiB` (baseline `88.94 MiB`).
- In-process fallback (`InProcessWorker` inside `HeatPumpOptimizerCoordinator`, Python 3.14.7 / numpy 2.5.5 / scipy 1.18.1, no `tracemalloc`):
  - `install-away.json` (2 cycles): `ru_maxrss=129.72 MiB` (`132,832 KiB`), `attrib=19.47 MiB` (baseline `110.25 MiB`, `load1=3.90`, `thread_factor=1.0002`, `swapins=0`).
  - Null control (`--no-solve`, 2 cycles): `ru_maxrss=117.90 MiB` (`120,728 KiB`), `attrib=4.53 MiB` (delta `-11.82 MiB`).
  - Also corroborated on `synthetic-dhw-only.json`: 1,100 cycles `--no-tracemalloc` = `130.35 MiB` (`attrib=16.89 MiB`); 200 cycles `--perturb-cap 100 --no-tracemalloc` = `129.95 MiB` (`attrib=19.73 MiB`).
- Note: provisional on Python 3.14.7 / numpy 2.5.5 / scipy 1.18.1 (import baseline is `110.25-113.37 MiB` for `coordinator` vs `88.94 MiB` for `optimizer` and `~75 MiB` recorded for `optimizer` in `tests/stress_budgets.json`).

## Non-findings

| Check | Harness / Command | Measured result |
| --- | --- | --- |
| 10 `d9-collections` (B4) | `h_retained.py --fixture synthetic --cycles 1100 --warmup 700 --sample-every 50 --tm-from 700` | End `45,707 B`, post-700 slope **`18.14 B/cycle`** (`<< 199 B/cycle`): `_month_reports=14.79` (capped `KEEP_MONTHS=24`), `_score_day=3.34` (resets daily), others `0.00-0.01` |
| `_accuracy.samples` plateau (C10, C15) | `h_retained.py` (1,100 cycles + `--perturb-cap 100`) | `199@200`, `399@400`, `599@600`, **`672@800`**, **`672@1000`**, `max=672`, `calls=1,099`, `lead_pending=92`, `promises=2`; `--perturb-cap 100` -> `max=100`, `final=100`; post-700 helper slope `0.00 B/cycle` |
| Helpers & 43 `WeakKeyDictionary`s | `h_retained.py` (owner-excluded `seen` set) | Helpers: `_ledger=11.72`, `_start_counter=10.42` (both `KEEP_MONTHS=24`), `_price_learner=5.64` (`_newest_days`), `_dhw_learner=1.27`, others `0.00`. Weak tables: `boost:_PLAN_BASES=10.47` (single dict replaced wholesale), `cycle_draw:_DRAWS=0.01`, others `0.00` |
| Late `tracemalloc` diff (`--tm-from 700`) | `h_retained.py --tm-from 700` & `--no-tracemalloc` | `1,213.04 B/cycle` traced diff is `FakeServices.calls`/`call_flags` (`tests/harness.py:328-329`) + ring-buffer replacement of pre-700 allocations (`coordinator.py:7064` `count_diff=400`, `worker_pipe.py:180`). Without `tracemalloc`, RSS stepped only `+132 KiB` from cycle 800 to 1,100 (`133,344 -> 133,476 KiB`) |
| `process_worker.py` RSS (B5) | `h_rss.py --mode worker` | `synthetic`: `98.17 MiB` peak / `9.15 MiB` attrib; `owner`: `101.23 MiB` peak / `12.30 MiB` attrib (null control: `vmhwm=0.01 MiB`, `ru_maxrss=13.33 MiB`) |
| C1-C4 (`power_guard`, `pump_schedule`, `open_meteo`, `notifier`) | `h_features_c1_c4.py --events 1500` | Deltas `0`, `-28`, `0`, `-489 B`; payloads `503`, `127`, `312`, `21 B` (`notifier` perturb 21 distinct keys: `2,260 B`, payload `691 B`) |
| C5-C9, C18 (`device_prefill`, `name_match`, `prefill_offer`, `quick_setup`, `repairs`) | `h_setup_repairs_c5_c9.py --iters 2000 --warmup 500` | `globals_delta=0 B` for all 5; `tm_delta` flat/down 500→2,000 iters: `8,497->8,410`, `4,038->4,061`, `128->96`, `160->128`, `13,347->9,855 B`; payloads `135`, `465`, `266`, `646`, `60 B` |
| 6 golden scenarios (B6) | `h_payload.py --mode scenarios` | `rec_bytes=7,774-8,397 B/cycle` (`1,119,456-1,209,168 B/day` @ 10m), max entity `645-689 B` |
| Replay payloads (B6) | `h_payload.py --mode fixture` | `synthetic` 160c: `max_rec=10,623 B/cycle` (`509,904 B/day` @ 30m, `1,529,712 B/day` @ 10m), max entity `916 B`; `owner` 2c: `max_rec=12,810 B/cycle` (`1,229,760 B/day` @ 15m, `1,844,640 B/day` @ 10m), max entity `1,321 B` |
| Full payload perturbations (B6) | `h_payload.py --mode full` | `months=1`: `25,639 B` (`3.69 MB/day`); `rooms=0`: `26,003 B` (`3.74 MB/day`); `rooms-stale`: `31,682 B` (`4.56 MB/day`); `SpaceHeatingPlanSensor` `all=37,117 B`, `rec=928 B` |
| Card JS retention | `node --expose-gc dev/audit/rounds/round13/D9/s2-twin/h_card_retained.mjs` | `1,239,566 B` card; `heap_after_warmup=8,828,232 B`, `delta_400a=81,056 B`, `delta_100_cycles=17,032 B`, `delta_400b=18,656 B` (`46.64 B/update`), `delta_after_disconnect=116,736 B` |
| `store.py` & `debugger.py` | static + 7-day size estimate | `store.py` `_READS`/`_NEWER_ON_DISK`/`_UNREAD` grow only per removed config entry (~3 KB/entry); `DebugCollector` is opt-in and auto-stops at 7 days (`~2.76 MB` serialized) |

## Redispatched Items (`C1`–`C19`)

- **Examined**: `C1` (`power_guard.py`), `C2` (`pump_schedule.py`), `C3` (`open_meteo.py`), `C4` (`notifier.py`), `C5` (`device_prefill.py`), `C6` (`name_match.py`), `C7` (`prefill_offer.py`), `C8` (`quick_setup.py`), `C9` (`repairs.py`), `C10` & `C15` (clean `ru_maxrss` + 1,100-cycle `_accuracy` plateau), `C18` (dynamic C5–C9 check).
- **Not reached**:
  - `C11`, `C12`, `C13`, `C14`, `C17`: `D9-s1`'s axes (routed as leads).
  - `C16`: full owner-fixture 1,100-cycle retained / 160-cycle payload (~10–11 h / ~90 min at ~36–38 s/solve; short arms completed).
  - `C19`: round 12 first-cut report archive absent.

## Leads for `D9-s1`

1. **B1 CPU budget**: Single `install-away.json` solve in `process_worker.py` took `36.35 s` CPU (`38.04 s` wall, `load1=3.56`, `thread_factor=0.9556`) = `426x` `reference_solve` (`85.38 ms` CPU); × assumed `F=5` ≈ `182 Pi s >> 60 Pi s` B1 budget (provisional on shared host).
2. `C11` / `C17`: quiet-window `gil_hold` and `contyield` re-take (`optimizer.py:_gil_yield`, relates to `D9-s1-02`).
3. `C12` / `C17`: `solves_per_cycle` shadow/what-if and `async_diagnose_interval` paths (`coordinator.py`).
4. `C13` / `C17`: DHW planning loops' SSE per gradient split (`optimizer.py:_multi_start_minimize`, relates to `D9-s1-01`).
5. `C14`: `loop_thread_work` for `power_guard.py`, `pump_schedule.py`, `open_meteo.py`, and `notifier.py` with features configured.

## Harnesses

- `dev/audit/rounds/round13/D9/s2-twin/h_retained.py`
- `dev/audit/rounds/round13/D9/s2-twin/h_payload.py`
- `dev/audit/rounds/round13/D9/s2-twin/h_rss.py`
- `dev/audit/rounds/round13/D9/s2-twin/h_features_c1_c4.py`
- `dev/audit/rounds/round13/D9/s2-twin/h_setup_repairs_c5_c9.py`
- `dev/audit/rounds/round13/D9/s2-twin/h_card_retained.mjs`
