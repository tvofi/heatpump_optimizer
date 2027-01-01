# Audit Round 13 — D9-s3-twin (`D9.M2`) Report

- **Seat**: `D9-s3-twin` (independent twin of `D9-s3`, scope `[{"files":["**"],"steps":["M2"]}]`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Prior release compared**: `v11.3.5` (`84f71d783df4`)
- **Machine**: 4-core Linux `x86_64`, shared box (all wall/CPU/RSS numbers are `provisional: true`; counts/exit codes/booleans are contention-immune)
- **Exposure**: Worked from the baseline and tag `v11.3.5` only. Did not inspect `dev/audit/rounds/round13/D9/s3/`, earlier round directories, `probe/r13-find-*`, `handoff/audit-r13-*`, issues, or PRs.
- **Redispatched item**: `C1` (`D9.M2`: round 12 first-cut report not archived) -> `examined`.

## Coverage (`D9.M2`)

| step | enumerator | universe | examined | not_reached | redispatched |
|---|---|---:|---:|---|---|
| `D9.M2` | `python3 tools/audit/enumerate.py d9-solves` | 34 | 34 | `[]` | `C1`: `examined` |

Known open baseline items cited (not re-reported):
- `D9-s1-01` (two-zone continuation 288 SSE per gradient) sits on `_with_group_continuation` (`optimizer.py:1603`), which `m2_d9_solves_reach.py` verified is among the 15 sites never executed by `tests/stress.py`.
- `D9-s1-02` (`_gil_yield` `sleep(0)` starvation) is outside `D9.M2` and was not re-measured.

Unfinished caveat: `install-away.json` vs `v11.3.5` ran 2 cycles at `step_min=120` (pre-away + reload+away; `base` output printed inside a canceled run before `prev` finished, `prev` exited `rc=0` separately) rather than full 16 cycles at `step_min=15`, because each cycle took ~98.5–145 CPU-s on the busy shared box (exceeding the 10-minute command timeout). `synthetic-dhw-only.json` completed full 48 cycles × 2 alternating pairs (`AB`/`BA`).

## Method

Six standalone harnesses under `dev/audit/rounds/round13/D9/s3-twin/` (each pinned to 1 BLAS thread before numpy import, emitting `RESULT` lines plus `thread_factor`, `load1`, and `swapins`, using `git archive` into `$TMPDIR` for `v11.3.5`):

1. `m2_d9_solves_reach.py` — traces all 34 `enumerate.py d9-solves` lines across the 55-scenario `tests/stress.py` sweep and 21-scenario `calls_population` (cold + warm), plus priced-stop perturbation.
2. `m2_instruments_check.py` — checks `h8_single_scenario.py` and `h9_basin_coverage.py` against `stress.work_drift_compare` (with 3-arg compatibility shim perturbation), `per_call_cost_rounds` DHW wrapping, `tests/run.sh` PR skip regex, and `blas_ratios` handling in the detection check.
3. `m2_stress_inject.py` — runs a 55-scenario baseline and injects 2× regressions across cold `optimize()`, `_batch_fd_gradient()`, space kernels, `simulate_dhw_step` alone, non-kernel CPU (in/out of `calls_population`, 8/55 tariff minority, `peak_cost_batch`), and warm-start kernels.
4. `m2_stress_gaps.py` — tests disabling `thermal_model.parted()`, `summer/2z/space/wood-two-tank` `simulate_allowance`, `blas_ratios` detection arithmetic, `retention_readings` topology selection, and `vouched` compounding (`1.75× × 1.70× = 2.975×`).
5. `m2_release_replay.py` — alternating `AB`/`BA` comparison of `9b111749abb5` vs `v11.3.5` on `tests/replay/synthetic-dhw-only.json` (48 cycles, plus A/A null and 2× perturbation) and `tests/replay/install-away.json` (2 cycles at `step_min=120`).
6. `m2_release_stress.py` — `tests/stress.py:WORK_PROBE_DRIVER` comparison of `9b111749abb5` vs `v11.3.5` across all sweep scenarios with `reference_solve` bracketing, null control, and 2× perturbation.

## Findings

### `D9-s3-71` (high, `bug`, `I3`) — Non-kernel 2× CPU slowdown on one scenario or 8/55 tariff minority passes every `tests/stress.py` check
- **Harness**: `m2_stress_inject.py` (`rc=0`, `thread_factor=1.00002`, `load1=6.09863`, `swapins=0`, `provisional: true`).
- **Measured**:
  - `armE1` (`shoulder/tariff+pv+cycle`, not in `calls_population`): `cpu_ratio=2.07136`, `calls_ratio=1`, `caught_work_only=0`, `scen_over=0`, `ceil_over=0`.
  - `armE2` (`winter/tariff+pv+cycle`, in `calls_population`): `cpu_ratio=1.98843`, `calls_ratio=1`, `calls_over=0`, `caught_work_only=0`, `base_ratio_on_host=78.3303`, `recorded_ratio=70.67`, `scen_over=0`.
  - `armE3` (all 8 of 55 tariff scenarios at 2× CPU): `solve_median=1`, `solve_median_over=0`, `sweep_sum_ok=1`, `caught_work_only=0`.
  - `armE4` (`optimizer.peak_cost_batch` 2× on `winter/tariff`): `kernel_ratio=1.01428`, `cpu_ratio=1.21314`, `calls_ratio=1`, `calls_over=0`.
- **Null / positive controls**: `null.caught_work_only=0`, `armA_opt2x.caught=1`, `armB_bfg2x.caught=1`, `armC_space_kernel2x.caught=1`.

### `D9-s3-72` (medium, `bug`, `I3`) — `CALLS_PROBE_DRIVER` warm-start arm omits `kernel_ms` and `solve_cpu_ms`, missing a 2.14× warm kernel slowdown
- **Harness**: `m2_stress_inject.py` (`rc=0`, `thread_factor=1.00002`, `load1=6.09863`, `swapins=0`, `provisional: true`).
- **Measured**: `armF_warm_kernel2x` on `winter/1z/space`: `kernel_ratio=2.14134`, `solve_cpu_ratio=1.74347`, `eval_ratio=1`, `sim_ratio=1`, `calls_ratio=1`, `caught=0`.
- **Cause**: `tests/stress.py:2947-2958` records no `kernel_ms`/`solve_cpu_ms` for `warm`, and `tests/stress.py:5888-5894` passes `{}` as `observed_kernel` to `work_drift_compare`.

### `D9-s3-73` (medium, `bug`, `I2`) — 15 of 34 `enumerate.py d9-solves` sites are never executed by `tests/stress.py`
- **Harness**: `m2_d9_solves_reach.py` (`rc=0`, `thread_factor=1.00002`, `load1=1.83545`, `swapins=0`, exact counts).
- **Measured**: `d9_solves_total=34`, `stress_sweep.reached=19`, `stress_sweep.unreached=15`, `calls_pop_cold_warm.reached=19`, `calls_pop_cold_warm.unreached=15`.
- **Unreached sites**: `optimizer.py:{271,1603,5357}` (`zone_groups`/`nzone_active` continuation — where `D9-s1-01` lives), `optimizer.py:311` (unpriced descent on priced-stop installs), `optimizer.py:549` (priced-switch candidate), `optimizer.py:{1857,1915}` (coil self-priced descent), `optimizer.py:{4584,4615}` (safety-release repair/abandon), `optimizer.py:4643` (valve hold-schedule candidate), `optimizer.py:6222` (`optimize_in_process`), `whatif.py:223` (`reference_cost`), `coordinator.py:{1642,1665,8080}`.
- **Perturbation**: `cycling_cost=0.5, duty_switch_stop_probability=(0.5, 0.5)` newly reached `optimizer.py:311` (`hits=4`, `perturbation_newly_reached=1`).

### `D9-s3-74` (medium, `bug`, `I3`) — 2× `ThermalModel.simulate_dhw_step` slowdown passes `tests/stress.py` across 3 DHW scenarios
- **Harness**: `m2_stress_inject.py` (`rc=0`, `thread_factor=1.00002`, `load1=6.09863`, `swapins=0`, `provisional: true`) and `m2_instruments_check.py`.
- **Measured**: `armD_dhw2x.missed_count=3`:
  - `summer/1z/dhw`: `kernel_ratio=1.69774`, `solve_cpu_ratio=1.50411`, `cost_over=0`, `caught=0`.
  - `winter/1z/dhw`: `kernel_ratio=1.28364`, `solve_cpu_ratio=1.11777`, `cost_over=0`, `caught=0`.
  - `shoulder/2z/dhw`: `kernel_ratio=0.955271`, `solve_cpu_ratio=0.953245`, `cost_over=0`, `caught=0`.
  - `per_call_cost_rounds_wraps_dhw=0` (`tests/stress.py:2300-2319`).

### `D9-s3-75` (medium, `bug`, `new`) — Kept audit instruments `h8_single_scenario.py` and `h9_basin_coverage.py` crash with `TypeError`
- **Harness**: `m2_instruments_check.py` (`rc=0`, `thread_factor=1.00003`, `load1=1.47656`, `swapins=0`, exact).
- **Measured**: `work_drift_compare_required_args=5`, `h8.calls_arity_mismatch=2` (lines 186, 244), `h9.calls_arity_mismatch=2` (lines 160, 217), `total_arity_mismatches=4`, `h9_rc=1`, `h9_type_error=1`. Direct `h8_single_scenario.py` run also exited `rc=1` at line 244 with the same `TypeError` after 156.941 s.
- **Perturbation**: 3-arg compatibility adapter shim flips `h9_shimmed_rc=0`, `h9_shimmed_type_error=0` (`third_basin_cohort.covered=51`, `fires=0`, `real.judged_after_move=1`).

### `D9-s3-76` (medium, `bug`, `I3`) — Vouched compounding: `1.75×` simulate × `1.70×` per-call kernel (`2.975×` total) passes every `tests/stress.py` check
- **Harness**: `m2_stress_gaps.py` (`rc=0`, `thread_factor=1.00002`, `load1=2.19434`, `swapins=0`, exact arithmetic over real `shoulder/cycle` run).
- **Measured**: `sim_over=0`, `cost_over=0`, `solve_median_over=0`, `sweep_sum_ok=1`, `scen_over_at_recorded=0`. Because `work_drift_compare` multiplies `SCENARIO_KERNEL_FACTOR=1.80` by `vouched`, up to `3.24×` total kernel CPU can pass on one scenario (exceeding both `DETECTION_TARGET=2.0` and `SCENARIO_BUDGET_FACTOR=3.0`).

## Release Comparison (`9b111749abb5` vs `v11.3.5` / `84f71d783df4`)

All CPU/wall/RSS numbers are `provisional: true` (shared 4-core box).

| workload | metric | `v11.3.5` | `9b111749abb5` | ratio (`base/prev`) | note |
|---|---|---:|---:|---:|---|
| `stress.py` (54 shared scenarios) | `sum_solve_cpu_ms` | 198,803 ms | 123,449 ms | 0.6210× | ref-norm `0.6718×` (`ref_prev=84.0`, `ref_base=77.7 ms`) |
| `stress.py` (54 shared scenarios) | `sum_kernel_ms` | — | — | 0.5254× | `sum_evals=1.0101×`, `sum_sim=1.0110×`, `replanned=54`, `covered=0` |
| `synthetic-dhw-only.json` (48 cycles × 2 AB/BA pairs) | `dhw_steps` | 119,590 | 149,364 | 1.2490× | exact count; routed as lead to `D9-s1` |
| `synthetic-dhw-only.json` | `kernel_ms` | 4,159.1 ms | 5,188.0 ms | 1.2474× | `aa_ratio_solve_cpu=0.9834`, `pert2x_ratio_solve_cpu=1.8784` |
| `synthetic-dhw-only.json` | `cpu_ratio` | 2.3243 | 2.6526 | 1.1413× | near `2.7082` budget |
| `install-away.json` (2 cycles, `step_min=120`) | `proc_cpu_ms` | 289,597 ms | 196,903 ms | 0.6799× | `base` from canceled run (`ref=77.2`), `prev` `rc=0` (`ref=77.4`) |
| `install-away.json` | `kernel_ms` / `evals` / `sim` / `peak_kib` | 267,839 / 5,114 / 21,649,440 / 3,020.1 | 176,871 / 4,504 / 18,982,368 / 2,275.8 | 0.660× / 0.881× / 0.877× / 0.754× | major improvement vs `v11.3.5` |

## Non-Findings

- Cold-path positive controls (`m2_stress_inject.py`): `null.caught_work_only=0`, `armA_opt2x.caught=1`, `armB_bfg2x.caught=1`, `armC_space_kernel2x.caught=1`.
- `summer/2z/space/wood-two-tank` `simulate_allowance` (`factor=3.25` below `68093`): inert at baseline (`103392`) and `v11.3.5` (`103488`), so live factor is `1.8`.
- `blas_ratios` omitted in `tests/stress.py:6388` detection check: currently harmless on `tests/stress_budgets.json` because `max(Haswell) == max(plain) == 254.29` (`plain_detect_x=1.38484`).
- `tests/run.sh:831-835` skips `tests/stress.py` on production-only `pull_request` diffs: intentional policy (`#3885/P807`); push to `main` and `nightly.yml` run it.
- `armJ` short-warmup retention test (`30/30/30`) showed cache-turnover slope `288.228 B/solve` on clean non-DHW `summer/1z/space`, confirming `tests/stress.py:2422-2425`'s warmup warning; no finding claimed (routed as lead to `D9-s2`).

## Leads (outside `D9.M2`)

- **`D9-s1`** — `custom_components/heatpump_optimizer/zone_physics.py:parted`: disabling prefix sharing (`parted` returning zeros) reduced `kernel_ms` to `0.671×–0.962×`, `solve_cpu_ms` to `0.785×–0.966×`, and `production_calls` to `0.812×–0.973×` across 4 tested scenarios (`m2_stress_gaps.py`, `armG`).
- **`D9-s1`** — `custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner`: `simulate_dhw_step` calls rose `+24.9%` (`119,590 -> 149,364`) on `synthetic-dhw-only.json` between `v11.3.5` and `9b111749abb5`.
- **`D9-s2`** — `tests/stress.py:retention_readings`: probes only `summer/1z/space` (`dhw=False`, `two_zone=False`); verify DHW/2z/tariff/valve retention at full `200/180/60` warmup.
- **`D9-s1`** — `custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch`: provisional single-scenario CPU increases vs `v11.3.5` on `summer_negative/1z/space` (`1.699×`), `summer/1z/space/valve` (`1.560×`, identical evals/sim), and `summer/2z/space/wood-two-tank` (`1.403×`).

## Scripts Not Run

- Full `tests/stress.py` suite (as a single gate run against `GOLDEN_REF`): not run as one end-to-end command; exercised via `m2_stress_inject.py`, `m2_stress_gaps.py`, `m2_d9_solves_reach.py`, and `m2_release_stress.py`.
- Full `tests/replay.py` (all 16 cycles of `install-away.json`, plus sanitiser/controls/doubled arms): not run; `m2_release_replay.py` ran `synthetic-dhw-only.json` (full 48 cycles × 2 alternating pairs + A/A + 2×) and `install-away.json` (2 cycles at `step_min=120`).
- `tests/run.sh` (full CI lane runner): not run; `lane_stress` regex checked in `m2_instruments_check.py`.
- `dev/audit/harnesses/j5_gil.py`, `k1725_blas_kernel_gap.py`, `d907_kernel_band.py`, `d9_retention_arm.py`: not run (out of `D9.M2` or superseded by focused `m2_*` harnesses; `D9-s1-02` is already known open).
