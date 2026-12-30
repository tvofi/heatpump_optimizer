product-too

VERDICT: COMPLETE. Head 85255cf1e33cd19cdf69dc060c69cabedecd3052, base 1e387fe8b43698ca7b421966c7eeb04cf19b835d.

**Cause.** The cost of one `ThermalModel.simulate_step` call, not the number of calls. Head sends each single step through `simulate_nzone`, which prepares a whole horizon (zones, circuits, limits, step operators, result arrays) for one step: 0.17-0.24 ms a call against 0.007-0.011 ms at base on a house without a valve. Base makes the same number of calls.

**Decision.** The author's repair is right in kind: one batch row per rollout gives the same numbers to rounding. It is not enough alone:
1. On a live clock, whose intervals are unequal, a row per equal step length keeps only half to two thirds of the gain.
2. It leaves the other single-step callers 5 to 30 times slower than base. Two of them run every cycle.
3. It does not touch the one-zone solver's batch, which is 1.6 to 2.2 times dearer per call and is the largest cost in seconds. No stress channel failed on it.

## 1. Count and factor: confirmed
Six draws, three each of typical_slab (sigma 0.01) and heavy_old (0.05), `out/count_*.txt`:

| | `simulate_step` calls a draw | mean |
|---|---|---|
| head | 53,791 to 68,713 | 60,663 (author: 61,236) |
| base | 51,955 to 67,378 | 60,774 |

A draw is 22 `_lm_solve` runs, about 1,000 rollouts and about 60 steps a rollout.

Seconds a draw, two passes each (`out/draw_time.txt`):

| draw | head | base | factor |
|---|---|---|---|
| typical_slab 0 | 11.9, 11.9 | 0.64, 0.68 | 18 |
| typical_slab 1 | 13.5, 13.6 | 0.68, 0.68 | 20 |
| heavy_old 0 | 10.7, 11.2 | 0.54, 0.58 | 20 |
| heavy_old 1 | 10.3, 10.6 | 0.40, 0.43 | 25 |

So 18 to 25 here, against the author's "about 15". The harness runs 112 draws: about 20 minutes at head by extrapolation, against its stated 90 s. The whole harness was not run.

## 2. The product runs the same path
A plan is 96 steps and there is one plan a cycle; at the 30-minute interval that is 48 cycles a day. Solver work was hooked at the four public entries of `ThermalModel`. Times are of this box, head/base (`out/cycle_table.txt`, `out/micro_table.txt`).

| caller | engine calls, when | head/base ms | factor |
|---|---|---|---|
| `optimizer.objective_batch` -> `simulate_trajectory_batch` (solver) | 294-2,187 batches a plan | one zone 737-2,200 / 408-1,120; two zones and valves in the table | per call: one zone 1.7-1.9, one-zone valve 1.3, combi 1.6-2.6, two zones 0.8-1.0, three groups 0.4 |
| `optimizer._space_traj` -> `simulate_trajectory` | 16-47 a plan | 35-530 / 14-318 | 1.5-5.9 |
| `optimizer._played_plan`, `_walked_breach` -> `simulate_trajectory_with_dhw` | 2-4 a plan | 6-55 / 3-30 | 1.1-2.9 |
| `optimizer._compute_baseline_power` -> `simulate_step` | 96 a plan (one zone), 192 (two): 4,608 or 9,216 a day | 19-96 / 1-17 | 5.6-23 |
| `topology._advisor_replay` -> `simulate_step` | 96 a cycle (one zone), 192 (two): 4,608 or 9,216 a day | 18-94 / 1-12 | 7.6-31 |
| `thermal_learning.replay_step` | 1-2 a cycle, 48-96 a day | 0.5-1.7 / under 0.2 | 7-15 |
| `away.estimate_recovery_hours` | up to 96 per estimate, only while an away return is resolved | 17-43 / 0.7-3.3 | 13-27 |
| `diagnosis._room_after` | 1 a call; six calls timed; how often it runs was not traced | 1.1-2.7 / 0.08-0.25 | 11-17 |
| `flow_lift.coupling_sample` | 1 per space interval, joined tanks only | not timed | - |
| `sysid` (fit) | about 60,000 per experiment, below | seconds | 18-71 |
| what-if (`whatif.py`) | runs the same optimise and baseline paths | not timed alone | - |

Three zone groups are the exception: they already used this engine at base and are faster at head everywhere.

CPU of a whole cycle, second cycle, one reading each (s):

| house | head | base | factor |
|---|---|---|---|
| slab, one zone | 2.50 | 1.29 | 1.9 |
| slab, one zone, hot water | 2.84 | 1.65 | 1.7 |
| radiators | 1.00 | 0.62 | 1.6 |
| no buffer tank | 2.15 | 1.07 | 2.0 |
| valve, one zone | 5.99 | 4.05 | 1.5 |
| combi, one zone | 10.17 | 16.12 | 0.6 |
| two zones | 5.76 | 6.58 | 0.9 |
| two zones, hot water | 7.69 | 7.67 | 1.0 |
| valve, two zones | 24.79 | 27.71 | 0.9 |
| combi, two zones | 29.52 | 33.66 | 0.9 |
| three groups | 6.19 | 12.69 | 0.5 |

Null: the hot-water slab house run again gave 2.35 and 2.82 at head (first run 2.26, 2.84) and 0.91 and 1.74 at base (0.91, 1.65), so 1.6 and up is signal and 0.9 is not. The plans differ between the trees, so part of a cycle's ratio is a different number of batches; the per-call figures are the clean ones.

**System identification.** One experiment asks the worker for two heavy steps (`out/longest_step.txt`):

| step | head s | base s | factor |
|---|---|---|---|
| start of the power step, `_declared_night_halfwidth` | 4.0-9.2 | 0.09-0.30 | 23-71 |
| end, `identify_slab` | 10.6-24.6 | 0.23-0.93 | 18-65 |

It runs only when armed, with at least 30 days between fits by default, and in the process worker, so the event loop does not carry it. If the worker is unusable it falls back to a thread of Home Assistant's own process.

**On a slow device.** D9's assumed F = 5 (not measured) makes the end step 53 to 123 s and the start step 20 to 46 s. Both are far below the worker's 1,800 s deadline. D9's B1 (60 s of solver CPU a cycle) holds for the one-zone houses above (5 to 30 s, combi 51 s). Two-zone valve and combi houses exceed it at base as well (124 and 148 s at head, 139 and 168 s at base), so the batch does not cause that.

## 3. One call's overhead, which is repeated work
Profile of one draw (`out/profile_head.txt`; the profiler inflates the seconds, so read shares): of 29.5 s in `simulate_step`, 21.8 s is `simulate_nzone`, and only 4.5 s of that is the walk itself (`_run_span`). The rest is preparation and packing: `zone_circuits` 6.0 s, `_horizon` 4.6 s.
- `build_step_operators` ran 62,664 times for 745 distinct inputs.
- `ThermalParameters.zones` is a property that rebuilds the zones on each read: 442,777 reads, 7 a step, about 4 s.

## 4. The batched path gives the same numbers
`harness/compare.py`: a probe that rolls one batch row per run of equal step length, against the stepped rollout. 13 houses (slab, radiators, no tank, two zones, valve, combi, three groups, the harness's two), three clocks, four candidates each.
- Largest difference anywhere: 7.1e-15 K. Null, the stepped path twice: 0.
- It is zero for radiators, two zones without a valve, two-zone valve and combi, three groups and the harness's plants. The rounding differences are on slab, no tank, one-zone valve and one-zone combi.

Through the whole fit (`out/draw_batched.txt`), UA and the profile half-width agree in every printed digit. The told-pair half-width differs by 5e-9 at most, and the rollout count by up to 5.

| draw at head | stepped s | batched s | base s |
|---|---|---|---|
| typical_slab, even clock | 21.2 | 2.0 | 0.6-0.7 |
| typical_slab, clock off by up to 20 s | 20.8 | 9.7 | 0.8-1.2 |
| heavy_old, even clock | 12.8 | 1.8 | 0.5-0.6 |
| heavy_old, clock off by up to 20 s | 17.5 | 9.4 | not run |

Stepped times moved up to 1.8 times between runs on this box. After the repair the harness stays about 3 times slower than base, and a live experiment about 10 times.

Head and base themselves differ, repair or not: UA/true 0.964039 against 0.964043 on typical_slab draw 0, and 0.9419 against 0.9450 on heavy_old draw 1. That is the engine change, not the batching.

## 5. What tests/stress.py and tests/cycle_lane.py do not see
There is no `tests/cycle.py`; the cycle script is `tests/cycle_lane.py`.
- **The one-zone solver batch.** All 54 sweep scenarios were solved on both trees and judged with stress.py's own `work_drift_compare` (`out/sweep_judged.txt`). All 54 count as re-planned, so its count and kernel channels judge none of them, and `solve_cpu_median` returns nothing. Only the sweep's sum is left: 0.90, a pass, because the dearer two-zone solves got faster. Median kernel cost per simulated step: one zone 1.83 (17 scenarios), two zones 0.98 (17). stress.py itself was not run; its recorded-table checks were not evaluated.
- **The sensor advisor**, every cycle, 7.6-31 times. stress.py does not run it. cycle_lane.py counts solves, bytes, yields and calls on the loop, not time, and skips what the worker does.
- **`_compute_baseline_power`**, every plan, 5.6-23 times. It is inside the solve, so stress.py does meter it, but it is at most 2 % of the plan's CPU at head.
- **`replay_step`, away's recovery estimate, `diagnosis._room_after`**, 7-27 times, milliseconds each.
- **The identification steps**, 18-71 times, the only one of these that costs seconds.

## What the author's repair must cover
1. Unequal intervals. `_slab_series` takes intervals from the recorded instants, and `simulate_trajectory_batch` takes one `dt_hours`. Without per-step lengths a live experiment becomes one batch per interval.
2. Metered heat behind a valve. `_valve_drive` passes `measured_heat_kw`; `simulate_trajectory_batch` has no argument for it. The probe refuses that case and it was not compared.
3. The state between batches, `upper_slab_temperature` included: `end_state` does not carry it.
4. The callers that step in a loop: `_compute_baseline_power` (each step's power depends on the state, so it cannot become one row), `_advisor_replay` and `estimate_recovery_hours` (constant power, so they can).

One general way to cover 1, 2 and 4, not built or measured here: let the engine prepare a plant once and step it many times, so a single step pays only for the walk. It needs no special case per caller and no size threshold. The one-zone batch cost needs its own look; its cause was not profiled.

## Limits
- Shared cloud box (Xeon 2.1 GHz), Python 3.14.7 and numpy 2.5.5, where CI pins 3.13. The 60,000 and 96/192 counts do not depend on it. Single readings moved up to 1.8 times, so factors under 1.3 are not findings.
- Timed runs had no other timed run beside them, but searches of the tree ran during the first draw timings.
- Cycles ran on the fake Home Assistant, the worker inline, two cycles a house, one winter day.
- Pi figures use D9's assumed F = 5.
- Rerun: from a tree's root, `PYTHONPATH=tests/hastub:<harness folder> python3 <harness folder>/<file>.py`; each file's head states its arguments.
