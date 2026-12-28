# SkylakeX Probe Report: PR #4952 (r12-pr4952-r9g)

- **Job**: `r12-post1500-p0-skylakex-4952-r9g`
- **PR**: `#4952`
- **Branch Ref**: `origin/handoff/r12-pr4952-r9g-p1`
- **Head SHA**: `d036fe5100e05b4aa099b8363e0c4679839b8335`
- **Base SHA**: `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`
- **Nonce**: `bc68a5db`

## Host & Runtime Environment

- **Architecture**: `x86_64` (4 CPUs)
- **CPU Model**: `Intel(R) Xeon(R) CPU @ 2.00GHz` (AVX-512F/DQ/CD/BW/VL)
- **Python**: `3.14.7`
- **NumPy / SciPy**: `2.5.5` / `1.18.1`
- **OpenBLAS Kernel**: `OPENBLAS_CORETYPE=SkylakeX` (no SIGILL; Haswell/Nehalem fallback not needed)

## Check Results

| Check | Command | Exit Code | Summary |
|---|---|---|---|
| (a) Golden drift | `OPENBLAS_CORETYPE=SkylakeX PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f` | `1` | 0 stale claims, 0 unclaimed drift; `1 COMMITTED FIXTURE(S) ARE STALE` (`fuse_guard` structural `dhw_floor_breach_*` keys); 8 `may-drift` plan-only movers |
| (b) Plan seam features | `OPENBLAS_CORETYPE=SkylakeX PYTHONPATH=tests/hastub python3 tests/features_plan.py` | `0` | `ALL 655 FEATURE CHECKS (PLAN SEAM) PASSED` |
| (c1) H9 24h | `OPENBLAS_CORETYPE=SkylakeX H9_HORIZON=24 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D9/h9_batch_cost_loop.py` | `0` | `cost_terms_batch_calls_per_gradient=1`, `batch_rows_per_gradient=97`, `null_control_batched_calls_per_gradient_delta=0`, `cpu_ratio_vs_reference=0.0653221` |
| (c2) H9 12h | `OPENBLAS_CORETYPE=SkylakeX H9_HORIZON=12 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D9/h9_batch_cost_loop.py` | `0` | `cost_terms_batch_calls_per_gradient=1`, `batch_rows_per_gradient=49`, `null_control_batched_calls_per_gradient_delta=0`, `cpu_ratio_vs_reference=0.0289814` |

## (a) `env_drift.py --all` Details

- **Claims evaluation vs `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`**:
  - 57 scenarios captured for both `branch` and `baseline`.
  - All 20 bare claim entries in `tests/golden/claimed_drift.txt` matched (`CLAIMED`), with **0 stale claims** and **0 unclaimed drift**.
  - 8 `may-drift` scenarios moved in plan keys only: `capacity_tariff_15min` (593 leaves), `confidence_margins` (4 leaves), `direct_flow_carnot` (3 leaves), `flat_prices` (58 leaves), `fuse_guard` (386 leaves), `narrow_band` (305 leaves), `precip_snow` (117 leaves), `shoulder` (334 leaves); `cycling_cost` did not move.
  - Because there are 0 stale claims and 0 unclaimed drift leaves in `tests/golden/claimed_drift.txt`, no adjustment commit was pushed to `refs/heads/handoff/r12-pr4952-r9g-skylakex-claims`.
- **Cause of Exit Code `1` (`fixture_staleness`, #347)**:
  - `fuse_guard` moved under SkylakeX (`MAY-DRIFT fuse_guard: 386 leaves moved`) into a plan with a DHW floor breach (`dhw_floor_breach_c=0.419`, `dhw_floor_breach_causes=['idle_fuse']`), causing conditional `predictive_info` keys to be emitted on `branch` that are absent in committed `tests/golden/fuse_guard.json` and `baseline`.

Exact staleness block from `logs/2a_env_drift.log`:

```text
########## committed fixtures: staleness (#347) ##########
  57 fixture(s) compared against this tree's capture; 1 of them float-free and compared exactly.
  STALE fuse_guard: 3 path(s) differ in STRUCTURE from the committed file
         fuse_guard.predictive_info.dhw_floor_breach_c: present on one side only (the code produces it)
         fuse_guard.predictive_info.dhw_floor_breach_causes: present on one side only (the code produces it)
         fuse_guard.predictive_info.dhw_floor_breach_causes[]: present on one side only (the code produces it)

  values (reported, never failed): 55 fixture(s), 35108 leaf/leaves differ from the committed files in value alone.
  A float-bearing fixture can only be re-recorded honestly in the environment
  that records them all; a dev box would poison it. Nothing here is failed on.

1 COMMITTED FIXTURE(S) ARE STALE
```

## (b) `tests/features_plan.py` Details

- Exit code: `0`
- Summary line: `ALL 655 FEATURE CHECKS (PLAN SEAM) PASSED`
- Full output: `logs/2b_features_plan.log`

## (c) `h9_batch_cost_loop.py` Details

### `H9_HORIZON=24` (`logs/2c_h9_24.log`)

- `reference_solve_cpu_s=85.4063 s`
- `winter_typical.njev=779 grads`, `winter_typical.cost_terms_batch_calls_per_gradient=1 calls/grad`, `winter_typical.batch_rows_per_gradient=97 rows/grad`
- `winter_typical.comfort_terms_cpu_share_pct=0.14528 pct`, `winter_typical.cost_terms_family_share_pct=12.6519 pct`, `winter_typical.simulate_batch_cpu_share_pct=75.6346 pct`
- `flat_NULL.njev=672 grads`, `flat_NULL.cost_terms_batch_calls_per_gradient=1 calls/grad`, `flat_NULL.batch_rows_per_gradient=97 rows/grad`
- `cost_terms_batch_calls_per_gradient=1 calls/grad`
- `batch_rows_per_gradient=97 rows/grad`
- `null_control_batched_calls_per_gradient_delta=0 calls/grad`
- `cpu_ratio_vs_reference=0.0653221`
- `concurrent_gate_procs=0`

### `H9_HORIZON=12` (`logs/2c_h9_12.log`)

- `reference_solve_cpu_s=68.4586 s`
- `winter_typical.njev=598 grads`, `winter_typical.cost_terms_batch_calls_per_gradient=1 calls/grad`, `winter_typical.batch_rows_per_gradient=49 rows/grad`
- `winter_typical.comfort_terms_cpu_share_pct=0.369924 pct`, `winter_typical.cost_terms_family_share_pct=10.8223 pct`, `winter_typical.simulate_batch_cpu_share_pct=65.086 pct`
- `flat_NULL.njev=653 grads`, `flat_NULL.cost_terms_batch_calls_per_gradient=1 calls/grad`, `flat_NULL.batch_rows_per_gradient=49 rows/grad`
- `cost_terms_batch_calls_per_gradient=1 calls/grad`
- `batch_rows_per_gradient=49 rows/grad`
- `null_control_batched_calls_per_gradient_delta=0 calls/grad`
- `cpu_ratio_vs_reference=0.0289814`
- `concurrent_gate_procs=0`
