# Pin Job Summary: r12-post1500-p0-pin-4952-r9g-shard4

- Status: FAIL (blocked: `tests/env_drift.py` red on Haswell VM and driver runtimes exceed ~590s per-command timeout)
- Base ref: `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`
- Head commit: `d036fe5100e05b4aa099b8363e0c4679839b8335` (`handoff/r12-pr4952-r9g-p1`)
- Shard: `4/4` (`130` of `532` new unpinned sites across `32` production files; inventory `775` unpinned of `12232` candidate sites, `247` at base)
- Pins ref (`refs/heads/handoff/r12-pr4952-r9g-pins-s4`): NOT pushed (`0` newly written `tests/mutation_ledger/killed_by/*.json` files)

## Root Causes

1. **Exact command hit ~590s timeout under concurrent 4-CPU VM load.**
   Command: `TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f --pin-killed --shard 4/4`
   Exited with code `-1` after ~591s while running dual `tests/env_drift.py --all 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f` captures (baseline and null control; `load average: 8.5-11.4` on 4 CPUs). Leftover processes and temp dirs were cleaned up.

2. **`tests/env_drift.py` baseline is red on this Haswell VM (no AVX-512).**
   Host CPU: Intel Xeon `CPU family 6, Model 63` (no `avx512`), `scipy-openblas` `0.3.34.237.2` `DYNAMIC_ARCH` Haswell.
   Direct `golden.capture` diff of `d036fe5100` vs `8eb4a0f4f7`:
   - `dhw_cold_tank`: 2 unclaimed leaf diff(s):
     - `dhw_cold_tank.slab_temp_trajectory[34]: 24.463998 vs 24.463999`
     - `dhw_cold_tank.slab_temp_trajectory[81]: 19.266178 vs 19.266177`
   - `start_below_band`: 0 leaf diff(s) (stale SkylakeX claim)
   Commit `e0222dce6b7b3ac4458166bf54b5fbc74b090f8e` removed `dhw_cold_tank` and added the SkylakeX `start_below_band` claim in `tests/golden/claimed_drift.txt`. Because `tests/env_drift.py` is the only non-deferred driver in `--pin-killed`, `mutation_table.py` cannot clear baseline on Haswell with `tests/env_drift.py` enabled.

3. **Non-`env_drift.py` drivers exceed budget and timeout limits here.**
   Excluding `tests/env_drift.py` keeps the exact 130/532 shard assignment (`only_ed: []`):
   - Running all 40 non-`env_drift.py` drivers with `--jobs 2 --budget-minutes 6.5` exited `1`: `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 130 not started for --budget-minutes` (`recorded_seconds()` sums `16394.9s` incl. `features_plan.py` `1890.8s`, `stress.py` `2826.0s`, `features.py` `3182.7s`, `entities.py` `4064.8s`).
   - Solo timing probes (`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`):
     - Passed: `tests/wood_advisor.py` (1s), `tests/boost_duration.py` (1s), `tests/solar_alignment.py` (2s), `tests/debug_collect.py` (4s), `tests/deployment_shape.py` (6s), `tests/assistant.py` (7s), `tests/plan_view.py` (8s), `tests/features_cycle.py` (10s), `tests/guard_pins.py` (28s).
     - Timed out: `tests/typing_ruler.py` (>25s), `tests/validate.py` (>30s), `tests/block_duty.py` (>30s), `tests/edge.py` (>30s), `tests/manual_plan.py` (>30s), `tests/features_dhw.py` (>120s with `OPENBLAS_NUM_THREADS=1`; >10m at ~98% CPU without `OPENBLAS_NUM_THREADS=1`; `faulthandler` at 12s showed `optimizer.py:389` `_store_short` inside `objective_batch` during `tests/features_dhw.py:623` `_aw_plan("combi store")`).

4. **Fast-8 subset probe (32/32 scoped files covered, exact 130/532 shard 4/4).**
   Drivers: `tests/solar_alignment.py`, `tests/wood_advisor.py`, `tests/boost_duration.py`, `tests/plan_view.py`, `tests/debug_collect.py`, `tests/deployment_shape.py`, `tests/assistant.py`, `tests/features_cycle.py`.
   - With default `--timeout 1200`: mutated runs of `tests/plan_view.py` and `tests/features_cycle.py` ran >5m; canceled and cleaned up to avoid the ~590s command timeout.
   - With `--jobs 3 --timeout 45 --budget-minutes 5.5`: exited `1` with `PIN KILLED: 0 pinned, 130 left unpinned (7 survived, 123 not started for the budget, 0 exclusive tails cut, 0 timed out, 0 skipped)`.

## Killed

None (`0` pinned).

## Survived (fast-8 only; 7 evaluated)

- `custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP`
- `custom_components/heatpump_optimizer/comfort_floor.py:15 CONST`
- `custom_components/heatpump_optimizer/coordinator.py:4554 RETURN_DEL`
- `custom_components/heatpump_optimizer/cop_law.py:141 BOOLOP`
- `custom_components/heatpump_optimizer/dhw_charges.py:191 RETURN_DEL`
- `custom_components/heatpump_optimizer/dhw_charges.py:196 CMP_BOUND`
- `custom_components/heatpump_optimizer/dhw_charges.py:205 RETURN_DEL`

## Not Run (123 sites `skip-budget` in fast-8 probe)

All remaining 123 sites of shard 4/4 (`dhw_charges.py:502` through `zone_solver.py:543`) were not started due to `--budget-minutes 5.5`. Full shard 4/4 pinning needs a SkylakeX / CI runner matching `tests/golden/claimed_drift.txt` without the ~590s per-command cap.
