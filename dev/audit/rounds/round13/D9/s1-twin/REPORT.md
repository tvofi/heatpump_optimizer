# Audit Round 13 — Dimension D9, Seat `D9-s1-twin`

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Model**: `neon-high`
- **Scope (`D9-s1`)**: `M1` on axes `sse_per_gradient`, `solves_per_cycle`, `gil_hold`, `loop_thread_work`
- **Exposure**: `""` (baseline only; did not read paired finder `D9/s1/`, `probe/r13-find-*`, `handoff/audit-r13-*`, earlier findings, issues, or PRs)
- **Machine**: Linux x86_64, Intel(R) Xeon(R) CPU @ 2.00 GHz (4 vCPU, 1 thread/core, 15 GiB RAM), Python 3.14.7, numpy 2.5.5, scipy 1.18.1, orjson 3.13.0
- **Pi extrapolation**: `F = 5` assumed per `D9-criteria.md`. All wall/CPU/GIL figures are **`provisional: true`** (shared host `load1` ranged `1.051–6.083`; re-take on a quiet container by the judge batch re-runner).

## Coverage (`D9.M1`)

- **Enumerator**: `python3 tools/audit/enumerate.py d9-solves` → **`universe = 34`**
- **Dynamically examined**: **`34 / 34`** (`not_reached = []`) across `sse_per_gradient.py`, `solves_per_cycle.py`, `gil_hold.py`, and `unreached_solves.py`:
  - The 4 previously unreached sites were dynamically executed and line-traced via `unreached_solves.py` (`rc=0`, exact `sys.settrace` line hits):
    1. `path _solve <- custom_components/heatpump_optimizer/optimizer.py:4584 HeatPumpOptimizer.optimize` (`opt_4584 = 8`: natural `pin_release_natural` 1, `pin_abandon_natural_attempt` 1, forced 1z/2z 3 each)
    2. `path _solve <- custom_components/heatpump_optimizer/optimizer.py:4615 HeatPumpOptimizer.optimize` (`opt_4615 = 2`: `pin_abandon_forced_1z` 1, `pin_abandon_forced_2z` 1 via `tests/manual_plan.py`'s 1-step/round spy)
    3. `path _solve <- custom_components/heatpump_optimizer/optimizer.py:4654 HeatPumpOptimizer.optimize (ref)` (`opt_4654 = 3`, `opt_5061 = 4` inside `_repair_throttled_buffer_caps`; natural hot 50 L/35 L triggers → **`D9-s1-77`**)
    4. `path optimize_in_process <- custom_components/heatpump_optimizer/coordinator.py:1665 _await_optimize (ref)` (`coord_1665 = 3` across `winter_single_dhw`, `winter_two_zone_dhw`, `wood_coil` on a real asyncio loop + `ThreadPoolExecutor`)
  - Sanity check also traced `optimizer.py:4643` (`opt_4643 = 1` on `valve_storage_smart_write`), `optimizer.py:4554` (`opt_4554 = 16`), and `coordinator.py:1642` (`coord_1642 = 4`).
- **Golden scenarios**: **50 / 50** `golden.SCENARIOS` + 11 extra scenarios (**61 total**) measured in `sse_per_gradient.py` (`total_scalar_fd_lbfgsb_calls = 0`).
- **GIL matrix**: **14 / 14** `gil_hold.py` scenarios × **5 yield arms** = **70 / 70** scenario-arm cells (2 repeats each; 6×5=30 preserved from initial run, 8×5=40 completed in continuation).

### Redispatched items (`C1..C19`)

| ID | State | Disposition |
|---|---|---|
| C1 | examined | `power_guard.py`: `cycle:feat_power_guard` 35.147 ms, `burst:power_guard_60evt` 18.100 ms (`suppressing=True`) |
| C2 | examined | `pump_schedule.py`: `cycle:feat_pump_schedule` 21.472 ms, `hook:pump_schedule_drive` 0.199 ms |
| C3 | examined | `open_meteo.py`: `cycle:feat_open_meteo_1x` 63.677 ms (`overlay` 32.886 ms = 51.6%); finding **`D9-s1-75`** |
| C4 | examined | `notifier.py`: `cycle:feat_notifier` 20.969 ms, `hook:notifier_all5_fire` 0.191 ms (`events=6, saves=1`) |
| C5–C9 | examined | `device_prefill`, `name_match`, `prefill_offer`, `quick_setup`, `repairs`: 0 periodic cycle calls; `quick_setup` 0.165 ms, `repairs` 0.951 ms; `prefill_offer`/`name_match` → finding **`D9-s1-73`** (`retained_bytes` half is C18/`D9-s2`) |
| C10 | not_reached | Out of `D9-s1` scope (`D9-s2` `retained_bytes` axis per `scopes.json` and `D9.md`: `ru_maxrss` subprocess, `>672`-cycle `_accuracy` plateau); routed as lead to `D9-s2` |
| C11 | examined | `gil_hold.py` all 14×5=70 cells (`baseline`, `no_yield`, `sleep_1ms`, `sleep_2ms`, `contyield_5ms`, provisional); `D9-s1-02` reproduced on `wood_coil`, `wood_two_tank`, `two_zone_dhw_48h` and via `coordinator.py:1665`; **`D9-s1-74`** found |
| C12 | examined | `solves_per_cycle.py` (incl. `--perturb disable_steady` and `--perturb no_price_tiles`): `price_tile:turn_0..3`, `async_simulate:*`, `whatif:reference_cost`, `fuse_advisor:cold`, `combined_cycle`, `diagnose:settled_two_zone` (`opt=0`, `sim_step=6`, 2.6 ms); finding **`D9-s1-72`** |
| C13 | examined | DHW planning loops split out across 40 golden + 10 extra DHW scenarios (50 total); finding **`D9-s1-76`** + `_StoreProgram.plan` (non-finding note) + `_dhw_coil_wood_forecast` (in `D9-s1-71`) |
| C14 | examined | All 4 features configured in `loop_thread_work.py` (`power_guard`, `pump_schedule`, `open_meteo`, `notifier`) |
| C15 | not_reached | Out of `D9-s1` scope (`D9-s2` `retained_bytes` axis per `scopes.json`: duplicate carry of C10 for `ru_maxrss` subprocess and `>672`-cycle `_accuracy` plateau); routed as lead to `D9-s2` |
| C16 | not_reached | Out of `D9-s1` scope (`D9-s2` `retained_bytes` and `payload_bytes` axes per `scopes.json`: owner fixture `tests/replay/install-away.json` `retained.py`/`payload.py` runs); routed as lead to `D9-s2` |
| C17 | examined | Redispatched C1/C2/C3 handed to `D9-s1`; answered under C11/C12/C13 |
| C18 | not_reached | Out of `D9-s1` scope (`D9-s2` `retained_bytes` axis per `scopes.json`: dynamic retained-bytes check for C5–C9; `D9-s1` `loop_thread_work` side is already examined); routed as lead to `D9-s2` |
| C19 | not_reached | Out of `D9-s1` scope (round-12 archival process note `rotation.json` U1, not a baseline cell on any `D9-s1` axis; earlier rounds must not be read per `COMMON.md`) |

## Known open findings check

- **`D9-s1-01`** (`optimizer.py`, two-zone continuation 288 vs 97 SSE/grad): **did NOT reproduce** at baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. `optimizer.py:5358` passes `free_batch` to `_with_continuation`; `winter_two_zone_no_dhw` `_with_continuation` measured `evals=567, min=97, avg=97.0, max=97, sfd=0`. Across all 61 scenarios, `total_scalar_fd_lbfgsb_calls = 0`. Note: `horizon_6h` printed a raw `OUTLIER max=125` in `sse_per_gradient.py` solely because `lockstep.py:57` runs multiple starts concurrently against the probe's global non-thread-local `in_grad` counter (`avg=25.0`, `evals=34`, `bcalls=17`, `scalar_steps=0`).
- **`D9-s1-02`** (`optimizer.py`, `_gil_yield`'s `sleep(0)`): **STILL reproduces**. In `gil_hold.py` (`baseline`, `yc > 0, sl = 0`): `winter_single_dhw` `max_gap=40.79 ms` (`starv=0.388`), `winter_two_zone_dhw` `51.13 ms` (`0.067`), `two_zone_dhw_48h` `103.70 ms` (`0.064`), `wood_coil` `368.85 ms` (`0.761`, `>100=5`), `wood_two_tank` `161.80 ms` (`0.806`, `>100=1`; repeats `161.80, 125.16 ms`), and `valve_storage` `starv=0.7915`. Even `sleep_1ms` (`528.83 ms`), `sleep_2ms` (`235.32 ms` / `166.62 ms`), and `contyield_5ms` (`290.93 ms` / `105.02 ms`) fail to bound `wood_coil`/`wood_two_tank` because single gradient evaluations inside `_run_span` exceed 100 ms with no inner yield. Also reproduces directly through `coordinator.py:1665` (`worker_fallback_wood_coil`: `max_gap=196.29 ms`, `starv=0.5980`).

## Findings (`D9-s1-71..77`)

### `D9-s1-71` (high, `N-solve-recompute`) — Valved & two-tank per-substep Python loop explodes solver CPU (up to 398.5 s Pi, 6.6× B1)

Measured via `wood_valved_cost.py` (`rc=0`, `ref_proc_ms=81.144 ms`, `load1=5.846`, `tf=1.0000`, `swapins=0`, exact `cost_match` & `status_match`, provisional: true):

| Scenario | `n_sub` | Host CPU (ms) | Pi (s, F=5) | `ref_x` | Total SSE | ms / 1k SSE | vs direct | `_valved_flows` | `wood_share` | `all_r1/r2/r3` | `_dhw_coil_wood_forecast` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `winter_two_zone_no_dhw` (null) | 1 | 2,671.1 | 13.36 | 32.9× | 62,775 | 42.55 | 1.00× | 0 | 0 | — | 0 |
| `valve_storage` | 1 | 6,952.4 | 34.76 | 85.7× | 45,608 | 152.44 | 3.58× | 46,272 | 0 | — | 0 |
| `valve_storage_small_tank` | 9 | 79,691.3 | 398.46 | 982.1× | 78,686 | 1,012.78 | 23.80× | 711,936 | 0 | — | 0 |
| `wood_two_tank` | 1 | 22,783.4 | 113.92 | 280.8× | 86,739 | 262.67 | 6.17× | 86,976 | 86,976 | 5,430 / 17,620 / 63,926 | 0 |
| `wood_coil` | 1 | 15,047.5 | 75.24 | 185.4× | 52,698 | 285.54 | 6.71× | 55,104 | 55,104 | 3,438 / 11,751 / 39,944 | 9 (527.9 ms) |

Also in `sse_per_gradient.py` batch B (`load1=2.099`, `ref_proc_ms=75.213 ms`): `valve_storage_small_tank = 81,724.2 ms` (`408.621 s` Pi), `wood_two_tank_smart_write = 39,659.7 ms` (`198.3 s` Pi), `valve_storage_smart_write = 16,692.8 ms` (`83.5 s` Pi). Perturbations: `--perturb horizon_6h` drops `wood_two_tank` from `86,976 -> 1,512` `_valved_flows` calls and `22,783.40 -> 524.46 ms` (`2.622 s` Pi). `--perturb wood_share_fast_r1` confirms exact parity and a `3.78×` hot-only microbench speedup (`1,964.19 -> 519.00 ms`), **but** regresses mixed rows (`2,022.08 -> 2,298.91 ms`) and yields no solve speedup (`22,952.18 ms`) because only `6.2%` of calls are all-`r1`.

### `D9-s1-72` (high, `N-solve-recompute`) — Priced-stops wood-coil self-pricing fan-out (`msm = 8–16`, `290.1–340.8 s` Pi)

Measured via `solves_per_cycle.py` (`rc=0`, `ref_proc_ms=77.971 ms`, `load1=2.089`, `tf=1.0001`, `swapins=0`, provisional: true):
- `coord:coord_minimal` (null): `opt=1, msm=1, lbf=10, 429.0 ms (2.15 s Pi)`
- `opt:cycling_cost_dhw`: `opt=1, msm=2, lbf=18, 649.7 ms (3.25 s Pi)`
- `opt:priced_stops_dhw`: `opt=1, msm=8, lbf=72, 1,924.3 ms (9.62 s Pi)`
- `opt:wood_coil`: `opt=1, msm=3, lbf=18, 16,076.8 ms (80.38 s Pi)`
- `opt:priced_stops_wood_coil`: `opt=1, msm=8, lbf=62, 58,021.0 ms (290.11 s Pi, 744.1× ref)`
- `opt:priced_stops_wood_coil_branch`: `opt=1, msm=16, lbf=124, 68,164.0 ms (340.82 s Pi, 874.2× ref)`

Cause: `optimizer.py:1817-1871` (`_self_priced_rounds` / `_self_priced_descent`).

### `D9-s1-73` (medium, `P10`) — Synchronous `prefill_offer.offered` / `name_match.score_name` stalls event loop `283–1,258 ms`

Measured via `name_match_loop.py` (real asyncio 1 ms heartbeat, `config_flow.py:2891`, `name_match.py:278-302`, provisional: true):
- `--perturb null_humidity` (`load1=1.909`): `score=0, tok=300, thr=3.931 ms, max_gap=5.13 ms`
- Main table (`load1=4.762`, `tf=1.0000`): `temp_20_1dev` `score=1,800, thr=76.77 ms, gap=79.07 ms (0.384 s Pi)`; `temp_50_5dev` `score=4,500, thr=279.65 ms, gap=283.10 ms (1.398 s Pi)`; `temp_100_10dev` `score=9,000, thr=376.45 ms, gap=379.98 ms (1.882 s Pi)`; `temp_300_10dev` `score=27,000, tok=57,900, thr=1,236.49 ms, gap=1,257.61 ms (6.182 s Pi)`
- `--perturb entities_300` (`load1=1.909`, `tf=1.0000`): `score=27,000, tok=57,900, thr=1,195.935 ms, max_gap=1,228.55 ms (5.980 s Pi)`

### `D9-s1-74` (medium, `P10`) — Executor-thread `whatif.reference_days` starves event loop `135–227 ms` (96–98% starvation)

Measured via `gil_hold.py --repeats 2` (`load1_start=2.397`, `load1=2.115`, `tf=1.0100`, `swapins=0`, provisional: true). `coordinator.py:8074` dispatches `whatif.reference_days` via `_await_off_loop` (not `optimize_in_process`), with `yc=0` across all 5 arms:
- `baseline`: `wall=174.8 ms, max_gap=135.11 ms, p99=134.11 ms, starv=0.9705, yc=0`
- `no_yield`: `wall=209.6 ms, max_gap=186.21 ms, starv=0.976, yc=0`
- `sleep_1ms`: `wall=240.1 ms, max_gap=227.48 ms, starv=0.974, yc=0`
- `sleep_2ms`: `wall=255.3 ms, max_gap=26.51 ms, starv=0.172, yc=0` (OS switchinterval timing luck; still `yc=0`)
- `contyield_5ms`: `wall=163.7 ms, max_gap=157.59 ms, starv=0.963, yc=0`

### `D9-s1-75` (medium, `N-solve-recompute`) — Open-Meteo `IrradianceSeries.mean_over` linear scan (`51.6%` of cycle loop CPU, `1.65 s` Pi at 10x)

Measured via `open_meteo_scan.py` (sorted `self.times` scanned linearly on every query at `open_meteo.py:142-150`, provisional: true):
- `--perturb null_empty` (`load1=1.909`): `calls=192, iters=0, thr=0.103 ms (0.0005 s Pi)`
- Main table (`load1=4.762`, `tf=1.0000`): `base_1x_24h` `57,600 iters, 32.999 ms (0.1650 s Pi)`; `base_1x_48h` `140,544 iters, 85.767 ms (0.4288 s Pi)`; `base_10x_24h` `576,000 iters, 336.534 ms (1.6827 s Pi, ratio_10x_to_1x=10.20)`
- Perturbations (`load1=1.900–1.909`, `tf=1.0000`): `scale_10x` `329.332 ms (1.6467 s Pi, 3.3× B3)`; `horizon_48h` `79.896 ms (0.3995 s Pi, 80% of B3)`
- End-to-end `loop_thread_work.py` (`load1=1.900`): `cycle:feat_open_meteo_1x = 63.677 ms`, `hook:open_meteo_overlay_1x = 32.886 ms (51.6%)`, `scale:open_meteo_overlay_10x = 335.394 ms`.

### `D9-s1-76` (low, `N-solve-recompute`) — `DhwPlanner._apply_dhw_min_run` refreshes rejected suffix to horizon (`30,444` step-eq on 48h)

Measured via `sse_per_gradient.py` (`dhw_planner.py:1889`, exact step-eq counts):
- `horizon_6h` (null): `builds=1, eq=0, ms=0.0`
- `winter_single_dhw`: `builds=2, eq=9,784, ms=41.7` (`27.9%` of `149.3 ms` DHW build)
- `dhw_schedule_off`: `builds=2, eq=13,544, ms=59.8` (`35.0%` of `170.7 ms` DHW build)
- `horizon_48h`: `builds=2, eq=30,444, ms=133.8` (`25.1%` of `533.8 ms` DHW build; `extra_two_zone_dhw_48h`: `eq=30,444, ms=128.4`)

### `D9-s1-77` (high, `N-solve-recompute`) — Throttled buffer cap repair re-solves 2× on hot small tanks (`384.3–543.7 s` Pi, `6.4×–9.1×` B1)

Measured via `unreached_solves.py` (`optimizer.py:4651-4655, 5031-5068`, `swapins=0`, exact line hits `opt_4654=3, opt_5061=4` in default run and `opt_4654=1, opt_5061=4` in `--perturb cap_repair_35l`, provisional: true):

| Case | Tank (L / init °C / max °C) | `msm` | `lbf` | Total SSE | `_valved_flows` | `cap_repair_solves` | Host CPU (ms) | Pi (s, F=5) | `ref_x` | `load1` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `cap_repair_cold_null` (standalone null) | 50 / 25.0 / 70.0 | 1 | 15 | 39,718 | 182,016 | 0 | 26,783.34 | 133.92 | 305.5× | 1.051 |
| `cap_repair_cold_null` (batch) | 50 / 25.0 / 70.0 | 1 | 15 | 39,718 | 182,016 | 0 | 26,649.91 | 133.25 | 338.5× | 4.310 |
| `cap_repair_v3` | 50 / 44.5 / 45.0 | 3 | 47 | 104,731 | 521,472 | 2 | 76,860.77 | 384.30 | 976.2× | 4.310 |
| `cap_repair_35l` (`--perturb cap_repair_35l`) | 35 / 44.5 / 45.0 | 3 | 47 | 100,491 | 771,264 | 2 | 108,730.57 | 543.65 | 1,315.2× | 3.020 |

Note: `cap_repair_cold_null` already exceeds B1 (`133.92 s` Pi) due to `D9-s1-71`'s per-substep valve physics; `_repair_throttled_buffer_caps` multiplies it by `2.88×` (up to `4×` with `_SAFETY_REPAIR_ROUNDS = 3` and default `work_budget = None`).

## Continuation verification (formerly unreached `d9-solves` & unrun scripts)

### Manual-pin safety release & abandonment (`optimizer.py:4584`, `4615`) and valve hold (`4643`)

Measured via `unreached_solves.py` (`rc=0`, `ref_proc_ms=78.735 ms`, `load1=4.310`, `tf=1.0002`, `swapins=0`, provisional: true):
- `pin_release_null`: `msm=1, lbf=12, sse=3,312, rel=0/0, cpu=496.66 ms (2.48 s Pi, 6.3× ref)`
- `pin_release_natural` (`space_pins=0`): `msm=2, lbf=24, sse=3,423, rel=96/0, cpu=677.70 ms (3.39 s Pi, opt_4584=1)`
- `pin_abandon_natural_attempt` (separated off-blocks): `msm=2, lbf=24, sse=33,276, rel=24/0, cpu=2,999.18 ms (15.00 s Pi, opt_4584=1)`
- `pin_abandon_forced_1z` (`tests/manual_plan.py` 1-step/round spy): `msm=5, lbf=60, sse=3,781, rel=96/0, cpu=1,735.40 ms (8.68 s Pi, opt_4584=3, opt_4615=1)`
- `pin_abandon_forced_2z` (1-step/round spy): `msm=5, lbf=70, sse=67,730, rel=96/0, cpu=5,723.48 ms (28.62 s Pi, opt_4584=3, opt_4615=1)`
- `valve_hold_check` (`valve_storage_smart_write`): `msm=2, lbf=20, sse=111,875, valved=112,800, cpu=22,487.03 ms (112.44 s Pi, opt_4643=1, opt_4654=1)`

### `ProcessWorkerUnavailable` fallback (`coordinator.py:1665`, real asyncio + `ThreadPoolExecutor`)

- `worker_fallback_capped_null` (`fb=WORKER_FALLBACK_CAP`): `inproc=0, raised=UpdateFailed, fb=4, max_gap=2.39 ms, starv=0.0000` (standalone `--perturb fallback_capped` `rc=0`)
- `worker_fallback_single`: `inproc=1, fb=1, exec=384.8 ms, max_gap=24.01 ms, starv=0.3699 (coord_1665=1)`
- `worker_fallback_two_zone`: `inproc=1, fb=1, exec=3,961.5 ms, max_gap=45.64 ms, starv=0.0751 (coord_1665=1)`
- `worker_fallback_wood_coil`: `inproc=1, fb=1, exec=19,387.5 ms, max_gap=196.29 ms, starv=0.5980 (coord_1665=1)` (corroborates `D9-s1-02`)

### `solves_per_cycle.py` perturbations

- `--perturb disable_steady` (`rc=0, load1=5.397, tf=1.0001, swapins=0`): `async_simulate:cap_steady_cold` `opt=1, msm=1, 675.2 ms (3.38 s Pi)` (down from `opt=3, msm=4, 1,967.0 ms`); `schedule_steady` `opt=1, msm=2` (down from `opt=3, msm=6`); `base_nonbinding_cap` `rd=0` (down from `1`).
- `--perturb no_price_tiles` (`rc=0, load1=3.594, tf=1.0001, swapins=0`): `price_tile:turn_0..3` all `opt=0, msm=0, 0.0 ms` (vs `turn_0` `opt=1`, `turn_1` `opt=1`, `turn_3` `opt=3` enabled). Both runs also reproduced `opt:priced_stops_wood_coil_branch` at `msm=15` (`354.98–358.78 s` Pi).

### Remaining 8 × 5 `gil_hold.py` matrix (40 cells completing 70 / 70, `repeats=2`, provisional: true)

| Scenario | `baseline` gap / starv | `no_yield` gap / starv | `sleep_1ms` gap / starv | `sleep_2ms` gap / starv | `contyield_5ms` gap / starv |
|---|---|---|---|---|---|
| `winter_single_no_dhw` | 26.42 ms / 0.238 | 14.14 ms / 0.275 | 29.83 ms / 0.198 | 20.57 ms / 0.136 | 35.42 ms / 0.204 |
| `winter_two_zone_no_dhw` | 43.35 ms / 0.081 | 30.82 ms / 0.094 | 28.03 ms / 0.191 | 74.13 ms / 0.136 | 51.33 ms / 0.060 |
| `horizon_48h` | 44.32 ms / 0.121 | 47.04 ms / 0.172 | 48.27 ms / 0.120 | 74.41 ms / 0.084 | 81.04 ms / 0.167 |
| `valve_storage` | 56.40 ms / 0.791 | 87.88 ms / 0.754 | 60.02 ms / 0.722 | 66.99 ms / 0.577 | 90.25 ms / 0.663 |
| `everything_on` | 42.41 ms / 0.071 | 59.68 ms / 0.091 | 68.18 ms / 0.064 | 59.54 ms / 0.058 | 51.10 ms / 0.058 |
| `nzone_3_dhw` | 42.85 ms / 0.101 | 34.41 ms / 0.107 | 42.27 ms / 0.060 | 64.43 ms / 0.073 | 64.56 ms / 0.073 |
| `priced_stops_2z_dhw` | 54.97 ms / 0.074 | 53.12 ms / 0.072 | 58.12 ms / 0.107 | 52.71 ms / 0.064 | 58.51 ms / 0.070 |
| `wood_two_tank` | 161.80 ms / 0.806 | 132.78 ms / 0.787 | 75.11 ms / 0.767 | 166.62 ms / 0.724 | 105.02 ms / 0.729 |

(`load1_start` ranged `1.062–4.381`, `thread_factor` `1.0001–1.0206`; 2-repeat `wood_two_tank` `max_gap_ms` values were `baseline [161.80, 125.16]`, `no_yield [132.78, 123.33]`, `sleep_1ms [75.11, 70.56]`, `sleep_2ms [166.62, 42.78]`, `contyield_5ms [73.41, 105.02]`. Note `gil_hold.py` selects `sorted(runs)[len(runs)//2]`, which equals `worst` when `repeats=2`.)

## C13 DHW note (`_StoreProgram.plan`)

When `cycling_cost > 0`, `dhw_charges._StoreProgram.plan` consumes `94–100 ms` per call (`51.5–61.5%` of DHW build): `cycling_cost` `c=2, 188.9/366.8 ms`; `everything_on` `c=1, 98.4/160.0 ms`; `extra_priced_stops_two_zone_dhw` `c=8, 669.4/1,234.4 ms`. Recorded as a non-finding note rather than a finding because no redundant recompute perturbation was isolated inside `plan()`.

## Harnesses

- `dev/audit/rounds/round13/D9/s1-twin/sse_per_gradient.py`
- `dev/audit/rounds/round13/D9/s1-twin/solves_per_cycle.py`
- `dev/audit/rounds/round13/D9/s1-twin/gil_hold.py`
- `dev/audit/rounds/round13/D9/s1-twin/loop_thread_work.py`
- `dev/audit/rounds/round13/D9/s1-twin/open_meteo_scan.py`
- `dev/audit/rounds/round13/D9/s1-twin/name_match_loop.py`
- `dev/audit/rounds/round13/D9/s1-twin/wood_valved_cost.py`
- `dev/audit/rounds/round13/D9/s1-twin/unreached_solves.py`

## Relevant scripts not run

- `D9-s2` harnesses (`retained.py`, `payload.py`, `ru_maxrss` subprocess) and `D9-s3` (`M2` stress gate 2× injection) — out of scope for `D9-s1`.
- All `D9-s1` harnesses, perturbations (`solves_per_cycle.py --perturb disable_steady` / `no_price_tiles`, `unreached_solves.py --perturb no_pins` / `cap_repair_cold` / `cap_repair_35l` / `fallback_capped`), and the full 14 × 5 `gil_hold.py` matrix (70/70 cells) were executed.

