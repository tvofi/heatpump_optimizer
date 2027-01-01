# Round 13 D3-s2-twin Audit Report

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `D3-s2` (18 production modules: `__init__.py`, `accuracy.py`, `binary_sensor.py`, `button.py`, `climate.py`, `const.py`, `diagnostics.py`, `entity.py`, `entry_config.py`, `inputs.py`, `ledger.py`, `payload.py`, `sensor.py`, `services.py`, `snapshots.py`, `store.py`, `switch.py`, `topology.py`)
- **Exposure**: none (no earlier round reports, paired finder output, PRs, or issues read; known-open list supplied in task prompt only)
- **Provisional timing note**: All wall/CPU seconds below were measured on a shared 4-vCPU container (`load1` quoted per run, `thread_factor=1.0000`, `swapins=0`) and are **provisional** pending quiet-window re-take.

## Method & Harnesses
All harnesses live under `dev/audit/rounds/round13/D3/s2-twin/`, pin BLAS threads to `1` before imports, use `$TMPDIR`-derived scratch paths, and run from the repository root with `PYTHONPATH=tests/hastub`:
- `m1_census.py` — complete `d3-sites` census over D3-s2's 18 files, `LISTED`-only (`EXCEPT_OFF`/`WHILE_OFF`) stock, `stale_pins`, driver provenance, and `entities.py` same-line row overlaps.
- `m1_equiv_check.py` — float/truthiness verification of `equivalent` triages, `D3-s3-03` NaN check, and behavioural delta probes for all 13 `debt:D3-s2` sites.
- `m2_prescreen.py` — isolated detached-worktree mutant runner using `mutation_table.py`'s `killed()` rule with `invalidated_rows` hidden before `tests/entities.py`, cached baseline `ScriptRun`s, incremental JSON flushing, and `null-comment` control.
- `m4_listed_repro.py` — behavioural delta probes for 7 high-consequence `LISTED`-only `EXCEPT_OFF`/`WHILE_OFF` sites.
- `m5_resource_audit.py` — closure edge vs static-import reach audit, recorded-seconds disclosure check, and check/assert vs solver-entry reference counts.

## D3.M1 — Complete Census (`1383` / `1383` lines)
- `tools/audit/enumerate.py d3-sites` total: `13417` lines; D3-s2 share: **`1383`** lines:
  - `killed`: `1335` (top drivers: `features.py` 515, `entities.py` 229, `features_surface.py` 93, `guard_pins.py` 84, `finite_boundary.py` 75, `debug_collect.py` 72, `typing_ruler.py` 56, `block_duty.py` 38, `features_inputs.py` 31, `features_model.py` 24, `manual_plan.py` 19, `assistant.py` 17, `env_drift.py` 14, `features_actuation.py` 12, `features_cycle.py` 11, `structure.py` 6, `doc_claims.py` 2, others 36).
  - `triaged` (`equivalent`): `35` (float-boundary claims at `accuracy.py:1094` and `accuracy.py:1450`, plus `store.py:108`/`119` verified with `equiv_counterexamples=0`).
  - `debt:D3-s2`: `13` (10 unique anchors across `accuracy.py`, `inputs.py`, `ledger.py`, `store.py`).
  - `unrecorded`: `0`.
  - `stale_pins`: `0`.
  - `entities.py` same-line row overlaps (`invalidated_rows > 0`): `40`.
- `LISTED`-only stock (outside `RATCHETED` and invisible to `d3-sites`): **`40` `EXCEPT_OFF` + `1` `WHILE_OFF`**.
- Perturbations verified on `m1_census.py`: `--perturb drop-one-debt` moved `debt: 13 -> 12` (`unrecorded: 0 -> 1`); `--perturb add-guard` moved `universe: 1383 -> 1384`.
- Known open `D3-s3-03` check: `MonthlyLedger.add` rejects `kwh=float("nan")` at baseline (`d3_s3_03_nan_rejected=1`), and `ledger.py:596` is recorded `killed_by: tests/finite_boundary.py`.

## D3.M2 & D3.M3 — Pre-Screen Table (All 13 `debt:D3-s2` + 17 `LISTED`-only + Null Control)

Note: Full `GATE_SCOPE=full GOLDEN_MODE=drift` confirmation (including `env_drift.py --all`, `features.py`, `entities.py`, `stress.py`, `edge.py`, `backtest.py`) is owed to the quiet window per `D3.md`.

| Mutant id | File:line | Kind | Ledger status | Drivers executed | Verdict | Wall s (prov.) |
|---|---|---|---|---|---|---:|
| `null-comment` | `ledger.py:1193` | `NULL_COMMENT` | control | 5 sub-13s drivers | survived (5/5) | 26.0 |
| `debt-inputs-684` | `inputs.py:684` | `CMP_BOUND` | `debt:D3-s2` (stale) | `features_inputs.py` | **killed** (`rc=1 failed=1`) | 82.3 |
| `debt-acc-667` | `accuracy.py:667` | `CMP_BOUND` | `debt:D3-s2` (stale) | `guard_pins.py` | **killed** (`rc=1 failed=1`) | 73.2 |
| `debt-ledger-1193` | `ledger.py:1193` | `CMP_BOUND` | `debt:D3-s2` (stale) | `features_surface.py` | **killed** (`rc=1 failed=1`) | 86.3 |
| `debt-ledger-1213` | `ledger.py:1213` | `CLAMP_DROP` | `debt:D3-s2` (stale) | `features_surface.py` | **killed** (`rc=1 failed=2`) | 220.9 |
| `debt-acc-235` | `accuracy.py:235` | `GUARD_OFF` | `debt:D3-s2` | `guard_pins.py` | survived -> `D3-s2-72` | 68.9 |
| `debt-acc-575a` | `accuracy.py:575` | `CMP_BOUND` | `debt:D3-s2` | `guard_pins.py` | survived -> `D3-s2-73` | 68.4 |
| `debt-acc-575b` | `accuracy.py:575` | `CMP_BOUND` | `debt:D3-s2` | `guard_pins.py` | survived -> `D3-s2-73` | 70.8 |
| `debt-acc-575g` | `accuracy.py:575` | `GUARD_OFF` | `debt:D3-s2` | `guard_pins.py` | survived -> `D3-s2-73` | 72.3 |
| `debt-acc-611a` | `accuracy.py:611` | `CMP_BOUND` | `debt:D3-s2` | `guard_pins.py` | survived -> `D3-s2-74` | 71.8 |
| `debt-acc-611b` | `accuracy.py:611` | `CMP_BOUND` | `debt:D3-s2` | `guard_pins.py` | survived -> `D3-s2-74` | 73.1 |
| `debt-ledger-1157` | `ledger.py:1157` | `CMP_BOUND` | `debt:D3-s2` | `guard_pins.py`, `features_surface.py` | survived -> `D3-s2-75` | 71.1 / 228.2 |
| `debt-ledger-1158` | `ledger.py:1158` | `CMP_BOUND` | `debt:D3-s2` | `guard_pins.py`, `features_surface.py` | survived -> `D3-s2-75` | 72.3 / 216.9 |
| `debt-store-134` | `store.py:134` | `GUARD_OFF` | `debt:D3-s2` | `assistant.py`, `finite_boundary.py` | survived -> `D3-s2-78` | 31.7 / 322.6 |
| `except-services-659` | `services.py:659` | `EXCEPT_OFF` | LISTED-only | `boost_duration.py` | **killed** (`rc=1 failed=1`) | 2.1 |
| `except-diag-377` | `diagnostics.py:377` | `EXCEPT_OFF` | LISTED-only | `debug_collect.py` | **killed** (`rc=1 failed=1`) | 2.4 |
| `except-diag-408` | `diagnostics.py:408` | `EXCEPT_OFF` | LISTED-only | `debug_collect.py` | **killed** (`rc=1 failed=1`) | 2.0 |
| `while-store-427` | `store.py:427` | `WHILE_OFF` | LISTED-only | `finite_boundary.py` | **killed** (`rc=1 failed=2`) | 330.3 |
| `except-store-300` | `store.py:300` | `EXCEPT_OFF` | LISTED-only | `features_surface.py` | **killed** (`rc=1 failed=1`) | 4.0 |
| `except-ledger-1203` | `ledger.py:1203` | `EXCEPT_OFF` | LISTED-only | 6 sub-13s + `features_surface.py` | survived -> `D3-s2-71` | 27.8 / 239.4 |
| `except-acc-664` | `accuracy.py:664` | `EXCEPT_OFF` | LISTED-only | 6 sub-13s + `guard_pins.py` | survived -> `D3-s2-76` | 27.6 / 70.0 |
| `except-init-165` | `__init__.py:165` | `EXCEPT_OFF` | LISTED-only | 5 sub-13s + `features_cycle.py` + `manual_plan.py` | survived -> `D3-s2-77` | 23.2 / 57.7 |
| `except-init-313` | `__init__.py:313` | `EXCEPT_OFF` | LISTED-only | 5 sub-13s + `assistant.py` | survived (no M4 probe) | 23.1 / 24.6 |
| `except-store-278,403,407,410,413` | `store.py` | `EXCEPT_OFF` | LISTED-only | 6 sub-13s drivers | survived fast subset (finite_boundary pending) | 25.2–38.2 |
| `except-acc-583` | `accuracy.py:583` | `EXCEPT_OFF` | LISTED-only | 6 sub-13s drivers | survived fast subset | 28.4 |
| `except-climate-258` | `climate.py:258` | `EXCEPT_OFF` | LISTED-only | `deployment_shape.py`, `plan_view.py` | survived fast subset | 16.2 |
| `except-button-248` | `button.py:248` | `EXCEPT_OFF` | LISTED-only | `debug_collect.py`, `deployment_shape.py` | survived fast subset | 13.7 |

Note on `accuracy.py:583`: its inline comment says `# a None step`, yet `np.asarray([None], dtype=float)` yields `[nan]` (caught by line 585, not line 583); a non-numeric string (`["bad"]`) triggers `ValueError` at line 583 (`m4_listed_repro.py`: `crashed=False -> True`).

Note on `C20`: checked line neighborhoods (`±15` lines) for `accuracy.py:261`, `inputs.py:590`, `ledger.py:739`, `store.py:123`, `sensor.py:2879`, `accuracy.py:555` at baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`; all nearby `d3-sites` carry `killed_by` pins except `store.py:134` (`D3-s2-78`).

## D3.M4 — Verifier's Question Answered per Survivor
- **`D3-s2-71` (`ledger.py:1203`, `roll_receipts`)**: `except Exception:` -> `except ():`. A check in `tests/features_surface.py` calling `roll_receipts` with a raising `freeze` callback should fail; verified crash (`m4_listed_repro.py`: `delta=0 -> 1`).
- **`D3-s2-72` (`accuracy.py:235`, `AccuracyTracker.note_promise`)**: `if promise is None:` -> `if False:`. A check in `tests/guard_pins.py` calling `note_promise` with an invalid then valid solve in `PROMISE_HOUR` should fail; verified wedged day key (`m1_equiv_check.py`: `stored=True -> False`).
- **`D3-s2-73` (`accuracy.py:575`, `plan_promise`)**: `steps <= 1`, `len(dhw) <= steps`, and `if False:`. Boundary checks in `tests/guard_pins.py` for 1-step, exact-DHW-length, and 0-step inputs should fail (`m1_equiv_check.py`: `debt_deltas` +3).
- **`D3-s2-74` (`accuracy.py:611`, `measured_since`)**: `start <= s.when <= end` and `start < s.when < end`. Exact-start and exact-end sample checks in `tests/guard_pins.py` should fail (`m1_equiv_check.py`: `debt_deltas` +2).
- **`D3-s2-75` (`ledger.py:1157`, `ledger.py:1158`, `freeze_month_report`)**: `<= 0.05` -> `< 0.05` (kWh & SEK). Exact-0.05 discrepancy assertions in `tests/features_surface.py` should fail (`m1_equiv_check.py`: `debt_deltas` +2).
- **`D3-s2-76` (`accuracy.py:664`, `_stored_promise`)**: `except (TypeError, ValueError, KeyError, OverflowError):` -> `except ():`. A missing-key dict check in `tests/guard_pins.py` should fail (`m4_listed_repro.py`: `delta=0 -> 1`).
- **`D3-s2-77` (`__init__.py:165`, `_take_fresh_handover`)**: `except (AttributeError, TypeError):` -> `except ():`. A non-datetime `stamped_at` check in `tests/manual_plan.py` should fail (`m4_listed_repro.py`: `delta=0 -> 1`).
- **`D3-s2-78` (`store.py:134`, `_sanitize`)**: `if isinstance(value, tuple):` -> `if False:`. A tuple-leaf NaN check in `tests/finite_boundary.py` should fail (`m1_equiv_check.py`: `leaked=False -> True`).

## D3.M5 — Resource Use & Closure Over-Approximation (Provisional)
Static audit (`m5_resource_audit.py`): `42` scripts reach D3-s2 (`572` closure edges vs `359` static-import edges, `232` closure-minus-static edges, `12` scripts with zero static imports of D3-s2, `2` recorded `rc=1` scripts: `tests/harness_headers.py` 399.2s and `tests/stress.py` 2826.0s, `2` stub-timed guards: `tests/env_drift.py` 1.2s and `tests/golden.py` 0.8s, max fast-closure recorded serial sum `13819.0s`).

Measured clean-baseline wall times (non-strace, provisional) vs `tests/closures_recorded/tests/*.json`:

| Script | Recorded s | Measured s (prov.) | Ratio | `closures.json` D3-s2 | Static-import D3-s2 |
|---|---:|---:|---:|---:|---:|
| `tests/assistant.py` | 16.4 | 36.2 | 2.21x | 13/18 | 12 |
| `tests/block_duty.py` | 18.0 | 55.0 | 3.06x | 18/18 | 12 |
| `tests/boost_duration.py` | 1.7 | 3.1 | 1.82x | 14/18 | 13 |
| `tests/debug_collect.py` | 3.0 | 8.6 | 2.87x | 14/18 | 13 |
| `tests/deployment_shape.py` | 3.3 | 12.6 | 3.82x | 18/18 | 0 |
| `tests/features_cycle.py` | 9.5 | 23.6 | 2.48x | 18/18 | 10 |
| `tests/features_inputs.py` | 114.0 | 85.5 | 0.75x | 13/18 | 11 |
| `tests/features_surface.py` | 151.2 | 231.4 | 1.53x | 18/18 | 14 |
| `tests/finite_boundary.py` | 142.9 | 346.9 | 2.43x | 18/18 | 12 |
| `tests/guard_pins.py` | 65.5 | 70.4 | 1.07x | 13/18 | 12 |
| `tests/manual_plan.py` | 25.9 | 62.2 | 2.40x | 14/18 | 13 |
| `tests/plan_view.py` | 6.2 | 9.8 | 1.58x | 13/18 | 12 |
| `tests/solar_alignment.py` | 1.7 | 2.3 | 1.35x | 11/18 | 10 |
| `tests/wood_advisor.py` | 0.8 | 5.5 | 6.88x | 13/18 | 12 |

No-early-stop kill-overlap sample (`m2_prescreen.py --no-early-stop`, `load1=6.27`, `thread_factor=1.0000`):
- `except-services-659`: killed by `tests/boost_duration.py` only (1/3 applicable scripts).
- `except-diag-377`: killed by `tests/debug_collect.py` only (1/3 applicable scripts).
- `except-diag-408`: killed by `tests/debug_collect.py` only (1/3 applicable scripts).
- Duplicate kills in sample: `0`. Full `1383 x 32` kill-overlap matrix not run (owed to quiet window, `C22`/`C23`).

## Non-Findings (4 Stale `debt:D3-s2` Entries Cleared + 5 `LISTED`-Only Kills)
- `inputs.py:684` (`debt-inputs-684`): killed by `tests/features_inputs.py` (`rc=1 failed=1`, 82.3s).
- `accuracy.py:667` (`debt-acc-667`): killed by `tests/guard_pins.py` (`rc=1 failed=1`, 73.2s).
- `ledger.py:1193` (`debt-ledger-1193`): killed by `tests/features_surface.py` (`rc=1 failed=1`, 86.3s).
- `ledger.py:1213` (`debt-ledger-1213`): killed by `tests/features_surface.py` (`rc=1 failed=2`, 220.9s).
- `services.py:659` (`except-services-659`): killed by `tests/boost_duration.py` (`rc=1 failed=1`, 2.1s).
- `diagnostics.py:377` (`except-diag-377`): killed by `tests/debug_collect.py` (`rc=1 failed=1`, 2.4s).
- `diagnostics.py:408` (`except-diag-408`): killed by `tests/debug_collect.py` (`rc=1 failed=1`, 2.0s).
- `store.py:427` (`while-store-427`): killed by `tests/finite_boundary.py` (`rc=1 failed=2`, 330.3s).
- `store.py:300` (`except-store-300`): killed by `tests/features_surface.py` (`rc=1 failed=1`, 4.0s).

## Leads (Routed to `D3-s3`)
- `tests/mutation_table.py:RATCHETED`: `EXCEPT_OFF` (40 sites in D3-s2) and `WHILE_OFF` (1 site in D3-s2) remain `LISTED`-only outside `d3-sites`.
- `tests/mutation_table.py:clone_tree`: includes stripped/deleted files from `git ls-files`, causing `tar` exit 2 in stripped audit worktrees.
- `tests/mutation_table.py:survivor_triage`: 4 `debt:D3-s2` rows (`inputs.py:684`, `accuracy.py:667`, `ledger.py:1193`, `ledger.py:1213`) are already killed by existing fast closure scripts and should be re-pinned.
- `tests/closures_recorded/tests/harness_headers.py.json`: records `rc=1` for `harness_headers.py` (399.2s) and `stress.py` (2826.0s), plus stub timings for `env_drift.py` (1.2s) and `golden.py` (0.8s).

## Unfinished
- **D3.M2**: `env_drift.py --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` timed out (>600s cold baseline+branch capture under shared 4-core load); slower closure scripts (`features.py`, `entities.py`, `features_model.py`, `features_plan.py`, etc.) and `1335` ledger-killed sites were not re-driven.
- **D3.M3**: Full `GATE_SCOPE=full GOLDEN_MODE=drift` gate for the top six survivors (`C18`/`C20`) is owed to the quiet window; `C19` is round 10's orchestrator artifact.
- **D3.M5**: Full `1383 x 32` kill-overlap matrix (`C22`/`C23`) and `tests/stress.py` (`C21`) deferred to the quiet window; `28` of `42` closure scripts lack fresh solo wall timings on this box.

## Resume status (blocked)
The pinned baseline 0c1f6438 is a report-only orphan tree (MODEL.txt plus dev/audit artifacts); no repository source, tests or governance files exist, so the remaining killed_by sites and M3-M5 cannot be executed. No new coverage claimed; existing findings and IDs unchanged. Needs a baseline containing the real source tree.
