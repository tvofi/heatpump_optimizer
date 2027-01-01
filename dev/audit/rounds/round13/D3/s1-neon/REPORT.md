# Audit Round 13 — D3-s1-neon Partial Progress Report

- **Dimension**: D3 (Test-suite gaps & resource use)
- **Scope**: `D3-s1` (12 files: `batchmath.py`, `coordinator.py`, `defrost.py`, `dhw_planner.py`, `flow_lift.py`, `grid_fee.py`, `optimizer.py`, `price_model.py`, `process_worker.py`, `sysid.py`, `tariff.py`, `thermal_model.py`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Merged parent tip**: `43bc75f757` (preserving all `s1-twin/m2_results/` and `s1-neon/m2_fork/` rows)
- **Status**: **partial / non-final** (`1,525 / 3,270` strictly decided, `46.6%`; `1,745` undecided debt, `53.4%`)
- **Note on denominator**: `43bc75f757`'s `REPORT.json` counted raw shard rows as `2244 / 5658`. The actual `D3-s1` universe from `d3_m1_census.py` is **`3,270`** sites; after deduplicating strictly by normalized `site_id` + verified `anchor` (`0` mismatches), strictly decided coverage is **`1,525 / 3,270` (`46.6%`)**.
- **Contention note**: Shared 4-vCPU box (`load1` 11.00–20.36); all wall/CPU times are provisional (`swapins=0`, `thread_factor` 1.0000–1.0003).

## Method & Key Fixes

- Deduplicated all prior measured rows (`43bc75f757` `m2_fork/` + `m2_results/` and prior local `r_guard_pins.jsonl`) strictly by normalized `site_id` (`s1_<int>`) verified against `sites.json[site_id]['anchor']` (`0` mismatches; 124 anchors carry multiple same-line rewrites).
- `d3_s1_fast_runner.py`: fixed Python 3.14 `dataclasses.py:814` `NoneType.__dict__` crash by registering a real `types.ModuleType` in `sys.modules`; added PEP 669 `PY_START -> set_local_events(LINE)` tracing and `Results.check` `_FastFail` abort with exact-span NULL control.
- `build_fast_patch_cache.py`: precompiled all 3,270 patches via enclosing-function compilation with module imports (`31.5s`, `8.4 MB`, `10/10` exact bytecode cross-check vs full-file `compile()`), reporting `code_swap=3174`, `subprocess=83`, `bytecode_identical=13`.
- `d3_s1_unit_killer.py`: section-grouped (`R.section(...)` boundaries) unit-level COW fork killer with `_exec_safe_defs` for skipped sections, `--max-unit-cost` wall caps, and `null_ok=True` verification on every recorded kill (`method=fork_code_swap_unit`).

## D3.M2 Honest Coverage Summary

- **Universe**: `3270` sites
- **Strictly decided**: **`1525 / 3270` (`46.6%`)**
  - `killed`: `1507` (`1507/1507` with `null_ok=True`)
  - `survived`: `5` (s1_1020 (dhw_planner.py:1334 BOOLOP, script=tests/plan_view.py, state=killed, kb=tests/plan_view.py), s1_1689 (optimizer.py:3112 CMP_BOUND, script=tests/features_model.py, state=equivalent, kb=None), s1_1933 (optimizer.py:5419 GUARD_OFF, script=tests/plan_view.py, state=killed, kb=tests/plan_view.py), s1_2092 (price_model.py:254 CLAMP_DROP, script=tests/features_cycle.py, state=equivalent, kb=None), s1_2144 (price_model.py:618 GUARD_OFF, script=tests/features_cycle.py, state=killed, kb=tests/typing_ruler.py))
  - `bytecode_identical`: `13` (confirmed `orig_co == mut_co`)
- **Undecided debt**: **`1745 / 3270` (`53.4%`)**
  - `deferred_attempted`: `621` (`{'needs_subprocess': 80, 'timeout_only': 41, 'slow_only': 373, 'null_failed': 63, 'not_hit': 64}`)
  - `never_attempted`: `1124`
- **Unique winning sources**: `474` new kills from this session's `r_*_uk.jsonl` runs (621 total emitted; 147 corroborated `43bc75f757`), `6` from prior local `r_guard_pins.jsonl`, `1045` from `43bc75f757`.
- **By method**: `{'fork_code_swap': 1038, 'compile_eq': 13, 'fork_code_swap_unit': 474}`

### Coverage by File

| File | Decided | Total | Remaining |
|---|---:|---:|---:|
| `batchmath.py` | 9 | 15 | 6 |
| `coordinator.py` | 300 | 784 | 484 |
| `defrost.py` | 70 | 105 | 35 |
| `dhw_planner.py` | 74 | 210 | 136 |
| `flow_lift.py` | 62 | 89 | 27 |
| `grid_fee.py` | 54 | 69 | 15 |
| `optimizer.py` | 346 | 783 | 437 |
| `price_model.py` | 72 | 148 | 76 |
| `process_worker.py` | 0 | 3 | 3 |
| `sysid.py` | 215 | 440 | 225 |
| `tariff.py` | 109 | 197 | 88 |
| `thermal_model.py` | 214 | 427 | 213 |

### Coverage by `killed_by` Driver

| Driver | Decided | Total | Remaining |
|---|---:|---:|---:|
| `tests/features.py` | 524 | 1360 | 836 |
| `tests/guard_pins.py` | 568 | 798 | 230 |
| `None` | 26 | 217 | 191 |
| `tests/features_model.py` | 126 | 208 | 82 |
| `tests/typing_ruler.py` | 67 | 102 | 35 |
| `tests/features_actuation.py` | 60 | 72 | 12 |
| `tests/plan_view.py` | 67 | 69 | 2 |
| `tests/manual_plan.py` | 0 | 64 | 64 |
| `tests/features_plan.py` | 0 | 61 | 61 |
| `tests/env_drift.py` | 21 | 50 | 29 |
| `tests/features_surface.py` | 0 | 33 | 33 |
| `tests/features_cycle.py` | 30 | 30 | 0 |
| `tests/entities.py` | 0 | 29 | 29 |
| `tests/finite_boundary.py` | 0 | 28 | 28 |
| `tests/solar_alignment.py` | 18 | 27 | 9 |
| `tests/features_dhw.py` | 0 | 23 | 23 |
| `tests/structure.py` | 12 | 22 | 10 |
| `tests/features_inputs.py` | 0 | 18 | 18 |
| `tests/block_duty.py` | 0 | 13 | 13 |
| `tests/config_flow_steps.py` | 0 | 11 | 11 |
| `tests/debug_collect.py` | 2 | 7 | 5 |
| `tests/harness_headers.py` | 4 | 6 | 2 |
| `tests/deployment_shape.py` | 0 | 5 | 5 |
| `tests/doc_claims.py` | 0 | 5 | 5 |
| `tests/validate.py` | 0 | 4 | 4 |
| `tests/optimality.py` | 0 | 3 | 3 |
| `tests/setup_check.py` | 0 | 2 | 2 |
| `tests/cycle_lane.py` | 0 | 1 | 1 |
| `tests/boost_drift_replay.py` | 0 | 1 | 1 |
| `tests/edge.py` | 0 | 1 | 1 |

## Preserved Findings (`D3-s1-71` .. `D3-s1-75`)

All five findings from `s1-twin/REPORT.json` (`59dd67ffab`) are preserved verbatim with original IDs in `REPORT.json`.

## D3.M3 — Top Candidate Survivors (Quiet-Window Gate NOT RUN)

1. `NB-073` — `optimizer.py:1459 GUARD_OFF` (`D3-s1-71`)
2. `DEBT-27` — `sysid.py:1125 GUARD_OFF` (`D3-s1-72`)
3. `DEBT-28` — `sysid.py:1137 GUARD_OFF` (`D3-s1-73`)
4. `DEBT-23` — `sysid.py:1061 GUARD_OFF` (`D3-s1-74`)
5. `DEBT-24` — `sysid.py:1097 CMP_BOUND` (`_slab_ua_profile_halfwidth`)
6. `DEBT-26` — `sysid.py:1125 CMP_BOUND` (`beta2 <= 1e-12` vs `<`)
7. `s1_1020` — `dhw_planner.py:1334 BOOLOP` (`and` -> `or`, `tests/plan_view.py` stdout byte-identical: `2804B`, `sha256:c024da0134f71851`, exit `0`)
8. `s1_1933` — `optimizer.py:5419 GUARD_OFF` (`if factors is None:` -> `if False:`, `tests/plan_view.py` stdout byte-identical: `2804B`, `sha256:c024da0134f71851`, exit `0`)
9. `s1_2144` — `price_model.py:618 GUARD_OFF` (`if not starts_at or total is None:` -> `if False:`, survived `tests/features_cycle.py` in `43bc75f757`; recorded `killed_by=tests/typing_ruler.py`)

*(Two additional merged `survived` rows are already triaged `equivalent`: `s1_1689` `optimizer.py:3112 CMP_BOUND` and `s1_2092` `price_model.py:254 CLAMP_DROP`.)*

## D3.M4 — Verifier's Question (Partial)

- All 41 `guard_pins.py` survivors remain answered in `s1-twin/REPORT.md`.
- `s1_1020` (`dhw_planner.py:1334`, `if space_demand is not None and p_total_max is not None:` -> `or`): a check passing non-`None` `space_demand` with `p_total_max=None` (or vice versa) should fail rather than invoke `refill_premium(..., None, dt)`.
- `s1_1933` (`optimizer.py:5419`, `if factors is None:` -> `if False:`): a check exercising `HeatPumpOptimizer._grid_report` with `bill.window_factors=None` should fail when bypassing `realised_peak` into `billed_windows(windows, None)`.
- `s1_2144` (`price_model.py:618`, `if not starts_at or total is None:` -> `if False:`): a behavioral check passing empty `starts_at` or `total=None` should fail (currently pinned to non-behavioral `tests/typing_ruler.py`).
- `s1_1689` (`optimizer.py:3112 CMP_BOUND`) and `s1_2092` (`price_model.py:254 CLAMP_DROP`): already triaged `equivalent` in `mutation_budgets.json`.
- `1745` undecided sites remain debt and are not individually answered.

## D3.M1 & D3.M5 Re-Executed Summary

- `d3_m1_census.py` (`rc=0`, `load1=11.17`, `thread_factor=1.0000`, `swapins=0`): `total_all=13417`, `total_s1=3270`, `killed=3053`, `triaged=184`, `debt_s1=33`, `unrecorded=0`, `non_behavioral_killed_by=130` (`typing_ruler=102`, `structure=22`, `harness_headers=6`).
- `d3_m5_resources.py` (`rc=0`, `load1=12.12`, `thread_factor=1.0000`, `swapins=0`): `s1_closure_scripts=40`, `total_recorded_s=18067.1`, `low_check_per_solve_scripts=4`, `arch_score_recorded_s=749.7`, `env_drift_recorded_s=1.2`, `batchmath_closure_scripts=40`.
- Full 3,270-site kill-overlap matrix across all 40 closure scripts: **NOT RUN**.

## Command Exit Codes (`rc.txt`)

```text
tests/features.py rc=1 RuntimeError: No def main() in tests/features.py
tests/manual_plan.py rc=0 RESULT swapins=0 count
tests/features_plan.py rc=1 RuntimeError: No def main() in tests/features_plan.py
tests/env_drift.py rc=0 RESULT swapins=0 count
tests/guard_pins.py rc=0 RESULT swapins=0 count
tests/features_model.py rc=1 RuntimeError: No def main() in tests/features_model.py
tests/features_actuation.py rc=1 RuntimeError: No def main() in tests/features_actuation.py
tests/plan_view.py rc=1 RuntimeError: No def main() in tests/plan_view.py
gp_uk1 rc=0 RESULT swapins=0 count
gp_uk2 rc=0 RESULT swapins=0 count
feat_uk1 rc=0 RESULT swapins=0 count
feat_uk2 rc=0 RESULT swapins=0 count
feat_uk3 rc=0 RESULT swapins=0 count
feat_uk4 rc=0 RESULT swapins=0 count
feat_uk5 rc=0 RESULT swapins=0 count
feat_uk6 rc=0 RESULT swapins=0 count
fmod_uk rc=0 RESULT swapins=0 count
fmod_uk2 rc=0 RESULT swapins=0 count
solar_alignment_uk rc=0 RESULT swapins=0 count
debug_collect_uk rc=0 RESULT swapins=0 count
d3_m1_census rc=0 RESULT swapins=0 count
d3_m5_resources rc=0 RESULT swapins=0 count
```

## NOT RUN

- Remaining `1745` undecided `D3-s1` mutation sites (`621` deferred + `1124` never attempted).
- Quiet-window `GATE_SCOPE=full GOLDEN_MODE=drift` gate for the 9 ranked candidate survivors.
- `tests/env_drift.py --all` per mutant for `s1_1020`, `s1_1933`, `s1_2144`, and newly killed sites.
- Subprocess verification for `80` `needs_subprocess` non-code-swap sites and remaining deferred sites (`slow_only=373`, `null_failed=63`, `not_hit=64`, `timeout_only=41`).
- `tests/stress.py`, `tests/edge.py`, `tests/backtest.py`, and full 3,270-site kill-overlap matrix.

