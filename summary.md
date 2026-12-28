# Pin Shard 3/4 Summary: r12-post1500-p0-pin-4952-r9g-shard3

- Status: FAIL (0 pins written; env_drift baseline red/timeout on Haswell, plus driver slowdown/timeout)
- Head: `d036fe5100e05b4aa099b8363e0c4679839b8335` (`handoff/r12-pr4952-r9g-p1`)
- Base: `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`
- Shard: `3/4` (`136` of `532` new unpinned site(s) across `32` production file(s))
- Inventory: `775` unpinned site(s) of `12232` candidate sites (`247` at base)
- Command: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f --pin-killed --shard 3/4` (`TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`)
- Pins ref (`refs/heads/handoff/r12-pr4952-r9g-pins-s3`): NOT pushed (0 `tests/mutation_ledger/killed_by/*.json` files written)

## Findings

### 1. Exact command stalls/fails at `tests/env_drift.py` baseline

- Prior commit `22d3766308c2e4cfdf237ab399e806679204355e` (kept as parent) recorded `baseline tests/env_drift.py: rc=1 failed=2 129s`, yielding `MUTATION TABLE INCONCLUSIVE` (exit 0, 0 pins):
  - Unclaimed drift: `dhw_cold_tank` (2 leaves: `power_schedule[24]`, `slab_temp_trajectory[34]`, `1e-6` move)
  - Stale claim: `start_below_band` (no drift on this runner; commit `e0222dce6b` removed the `dhw_cold_tank` claim and added SkylakeX claims including `start_below_band`)
- On this retry, the exact command hit the 600s command timeout (exit `-1`) while running the two parallel traced `tests/env_drift.py --all 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f` baseline/null-control captures under host load `8.40-11.27` on 4 vCPUs (each capture had accumulated `~4m33s-4m36s` CPU time before being stopped).
- Runner environment: `OPENBLAS_CORETYPE=Haswell` (Intel Xeon @ 2.30GHz, AVX2 without AVX-512), `numpy 2.5.5`, Python `3.14.7`.

### 2. Excluding `tests/env_drift.py` exposes scale and `tests/features_dhw.py` slowdown

- Excluding `tests/env_drift.py` via `--scripts` preserved the exact same `32` production file(s) and `136` of `532` site(s) in shard `3/4` across `40` of `40` recorded closures (all 34 remaining drivers lazy/deferred).
- Those 34 drivers sum to `15384.8s` of `recorded_seconds()` (top entries: `tests/entities.py` `4064.8s`, `tests/features.py` `3182.7s`, `tests/stress.py` `2826.0s`, `tests/features_plan.py` `1890.8s`, `tests/doc_claims.py` `444.9s`, `tests/harness_headers.py` `399.2s`, `tests/boost_drift_replay.py` `341.1s`, `tests/optimality.py` `296.2s`, `tests/features_model.py` `253.7s`, `tests/structure.py` `249.3s`).
- With `--jobs 2 --budget-minutes 7`, `mutation_table.py` exited `1`:
  `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 136 not started for --budget-minutes`.

### 3. Direct timing of fastest drivers (30s cap)

With `TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub`:

| Driver | `recorded_seconds()` | Result | Elapsed |
|---|---:|---|---:|
| `tests/solar_alignment.py` | 0.8s | rc=0 | 1s |
| `tests/wood_advisor.py` | 0.8s | rc=0 | 2s |
| `tests/typing_ruler.py` | 0.9s | rc=124 | >30s |
| `tests/boost_duration.py` | 1.7s | rc=0 | 1s |
| `tests/plan_view.py` | 2.9s | rc=0 | 5s |
| `tests/debug_collect.py` | 3.0s | rc=0 | 4s |
| `tests/deployment_shape.py` | 3.3s | rc=0 | 5s |
| `tests/assistant.py` | 4.9s | rc=0 | 6s |
| `tests/features_dhw.py` | 7.0s | rc=124 | >30s |
| `tests/features_cycle.py` | 9.5s | rc=0 | 11s |
| `tests/block_duty.py` | 18.0s | rc=124 | >30s |
| `tests/guard_pins.py` | 22.1s | rc=0 | 28s |
| `tests/manual_plan.py` | 25.9s | rc=124 | >30s |
| `tests/config_flow_steps.py` | 32.2s | rc=124 | >30s |
| `tests/validate.py` | 45.0s | rc=124 | >30s |
| `tests/edge.py` | 67.5s | rc=124 | >30s |

An earlier `tests/features_dhw.py` run without `OPENBLAS_NUM_THREADS=1` ran for `9m46s` CPU at `98.4%` before being killed. A 10s `faulthandler` traceback (with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`) caught it inside the `#4437` away hot-water check:

```text
tests/features_dhw.py:623 in <module> (_aw_plan -> _aw_solve)
custom_components/heatpump_optimizer/optimizer.py:4847 optimize -> _solve -> _optimize_with_dhw -> _lowest_arm -> arm_through -> solve_space -> _solve_space -> _relaxed_plans
custom_components/heatpump_optimizer/lockstep.py:299 run_sequentially -> run_together
custom_components/heatpump_optimizer/optimizer.py:1787 descend -> run -> _lbfgsb_run -> run_once -> _unit_stride_minimize -> _scoped_minimize
scipy/optimize/_minimize.py:784 minimize (_minimize_lbfgsb)
custom_components/heatpump_optimizer/fd_gradient.py:101 batch_fd_gradient -> centred -> objective_batch
custom_components/heatpump_optimizer/thermal_model.py:4146 simulate_trajectory_batch -> _batch_cop (line 4003)
```

## Killed

None (0 evaluated).

## Survived

None (0 evaluated).

## Next steps

Run pinning on a SkylakeX-matching runner (or after reconciling `tests/golden/claimed_drift.txt` across Haswell and SkylakeX), and inspect why `tests/features_dhw.py` (`#4437` away hot-water setups) exceeds its `7.0s` recorded runtime by >80x on `d036fe5100`.
