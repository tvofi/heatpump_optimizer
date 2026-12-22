# Audit Round 12 — D15-s3 (`D15.M7`, `D15.M8`, `D15.M9`)

- **Baseline SHA:** `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- **Seat scope:** `D15-s3` (`M7`, `M8`, `M9`, no file axis)
- **Enumerator:** `python3 tools/audit/enumerate.py d15-installs` (`universe=1`, `examined=0`)
- **Real diagnostics bundle:** none named for round 12 D15-s3
- **Findings:** `0` (per `D15.md` and task instructions: no real bundle reports 0 installs examined, every step unfinished, and no finding)
- **Round-12 cut note:** `dev/audit/rounds/round12/finder-cut/W.txt` is absent at baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (only `W-dryrun-b29766d5.txt` is present). Over `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674..3b7bae2f984dbdc4b29666e326816db30af4c2ce`, 467 non-deleted files changed; `coordinator.py`, `store.py`, `off_restore.py`, and `valve_store.py` are in that diff, while `snapshots.py`, `accuracy.py`, and `debugger.py` are not.
- **Exposure:** empty (no earlier-round reports, verdicts, or GitHub records read).
- **Machine:** Linux x86_64, Python 3.14.7, single-thread BLAS pin (`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=VECLIB_MAXIMUM_THREADS=1`). Wall/timing numbers below are provisional.

## Method and Synthetic-Week Rehearsal

Generated a 7-day synthetic `hpo-debug/2` bundle via:

```sh
PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 7 --out <tmp>/bundle
```

Result: `cycles=336`, `stores=7`, `raw_bytes=1681764`, `gz_bytes=140631`, `cycle_row_bytes=171862`, `mean_row_bytes=511`, `thread_factor=1.0`.

Committed standalone rehearsal harness: `dev/audit/rounds/round12/D15/s3/d15_s3_rehearsal.py`.

```sh
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D15/s3/d15_s3_rehearsal.py
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D15/s3/d15_s3_rehearsal.py --bundle <synthetic-7d-bundle.json> --plant-solve-outlier
```

### Key Executed Results (Unplanted Standalone vs Planted Perturbation)

| Metric | Unplanted (standalone) | Planted (`--plant-solve-outlier`) | Note |
|---|---:|---:|---|
| `m7_rows` | `336` | `336` | 7 days at 30 min cadence |
| `m7_solve_failures_gt0` | `0` | `0` | |
| `m7_solve_wall_med_ms` | `82.7` | `82.3` | provisional |
| `m7_solve_wall_max_ms` | `1233.6` | `300000.0` | provisional |
| `m7_solve_wall_outliers` | `0` | `1` | threshold `max(10000.0, 5 * median)` ms |
| `m7_payload_solve_med_ms` | `430.0` | `445.4` | provisional |
| `m7_payload_solve_max_ms` | `1098.3` | `986.5` | provisional |
| `m7_prices_empty` | `0` | `0` | `prices_rows` values in `{24, 48}` |
| `m7_weather_stale` | `0` | `0` | all `None` |
| `m7_learners_frozen` | `0` | `0` | all `False` |
| `m7_input_unhealthy` | `0` | `0` | all `"ok"` |
| `m7_accuracy_sample_present` | `335` | `335` | `accuracy_sample_with_t=0` |
| `m7_payload_snapshots` | `7` | `7` | cycles `[0, 48, 96, 144, 192, 240, 288]` |
| `m7_action_snapshot_mismatches` | `0` | `0` | mode, action_mode, action_kw match |
| `m7_stores` / `undeclared` / `quarantined` | `7 / 0 / 0` | `7 / 0 / 0` | `has_snapshots_store=0` |
| `m7_ingest_passed` / `failed` / `unfinished` | `16 / 0 / 2` | `16 / 0 / 2` | `smoke_verdict=pass` |
| `m8_seam_map_entries` | `284` | `284` | 6 seam groups |
| `m8_clean_window_cycles` / `agreement` | `4 / 0` | `4 / 0` | `2026-01-15T10:00Z..12:00Z` |
| `m8_offender_window_cycles` / `agreement` | `4 / 2` | `4 / 2` | `2026-01-15T22:00Z..2026-01-16T00:00Z` |
| `m9_installs_universe` / `examined` / `value` | `1 / 0 / NO-READ` | `1 / 0 / NO-READ` | no `--bundle` for `install-1` |
| `m9_synth_c_real` / `m9_synth_metered` | `5.049702 / 23.857985` | `5.049702 / 23.857985` | `energy` store `dhw_cost=5.049702`, `space_cost=0.0` |
| `m9_synth_c_model` / `m9_synth_c_same` | `NO-READ / NO-READ` | `NO-READ / NO-READ` | promises only for `2026-01-15` |
| `thread_factor` / `load1` / `swapins` | `1.0001 / 3.42 / 0` | `1.0013 / 3.25 / 0` | |

### Additional Rehearsal Commands Executed

- `debug_ingest.py --bundle <synthetic-7d-bundle.json>`: `stages_ok=16/16`, `unfinished=2` (`trace-arbiter`, `sweep-levels`), `planted_leak_caused_violations=2`, `store_window_samples=192`, `rows_distinct_samples=335`, `shared_samples=192`, `store_window_bias=0.065`, `rows_window_bias=0.065`, `live_deque_bias=0.025`, `accuracy_bias_delta=0.0`, `trace_minutes=10080`, `trace_missing_minutes=0`, `trace_redacted_cells=0`.
- `debug_ingest.py --bundle <synthetic-7d-bundle.json> --corrupt accuracy`: `accuracy_samples_loaded=0`, `ok: corruption-refused`, `FAIL: bias-rederived -- no accuracy samples to re-derive`, `stages_ok=15/16`, `smoke_verdict=fail`.
- `debug_replay.py --bundle <synthetic-7d-bundle.json> --offender`: `cycles=4`, `agreement=2` (`power_kw 2.14 while the plan's current step draws 0.00 kW` at 23:00Z and 23:30Z), `smoke_verdict=pass`. Note: end-of-week `slab_state` timestamp (`2026-01-21T22:00:00+00:00`) is bounded to the trimmed window clock (`2026-01-15 22:00:00+00:00`). Full-week manifest replay reported `counts.agreement=42` (`power_kw 4.0 while the plan's current step draws 0.00 kW`; 13 lines kept before `... 30 more`).
- `debug_replay.py --bundle <synthetic-7d-bundle.json> --trace --start 2026-01-15T22:00:00+00:00 --end 2026-01-16T00:00:00+00:00`: matched `--offender` (`cycles=4`, `agreement=2`, `power_kw 2.14`).
- `debug_replay.py --bundle <synthetic-7d-bundle.json> --start 2026-01-15T10:00:00+00:00 --end 2026-01-15T12:00:00+00:00`: `cycles=4`, `agreement=0`, `smoke_verdict=pass`.
- `d15_restart_gaps.py --bundle <synthetic-7d-bundle.json>`: unplanted `restart_gaps=0`; `--plant 5400` gave `restart_gaps=1` (`GAP from=2026-01-18T11:00:00+00:00 seconds=5400`).
- `d15_bundle_reads.py` (controls only): `control_all_reporting_unhealthy_input=None`, `control_one_silent_unhealthy_input=stale:outdoor_temp_entity`, `age_on_change_flagged=False`, `age_polling_reporting_flagged=False`, `age_polling_silent_flagged=True`.
- `r10_scores_envelope.py` (controls only): `split_cells=10`, `split_max_abs_gap=0.0`.
- `python3 -I tools/audit/regret_oracle.py installs`: `RESULT read=regret-installs universe=1 examined=0 value=NO-READ`.

## Coverage and Redispatched Items

| Step | Universe | Examined | Not reached | Redispatched |
|---|---:|---:|---|---|
| `D15.M7` | 1 | 0 | `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` | `C1`, `C2`, `C18`: `not_reached` |
| `D15.M8` | 1 | 0 | `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` | `C3`–`C9`, `C19`: `not_reached` |
| `D15.M9` | 1 | 0 | `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` | `C10`–`C17`, `C20`: `not_reached` |

## Findings

None (`findings: []`).

## Non-findings

Recorded in `REPORT.json` under `non_findings` (synthetic-week rehearsal checks and built-in instrument controls).

## Leads

- `tools/replay/dbg_bundle_gen.py:build_bundle` (`owner_seat: unknown`): synthetic bundle `cycle_rows[].accuracy_sample` omits `"t"` and rows omit `"freeze_reason"` (unlike `custom_components/heatpump_optimizer/debugger.py` lines 176–181 and 217–220), and the synthetic bundle omits a `*_snapshots` store. As a result, `dev/audit/harnesses/d15_bundle_reads.py --bundle <synthetic>` cannot run `arm_samples` or `arm_health` directly; `debug_ingest.py` falls back to `row.get("t")`.

## Unfinished

- `D15.M7`: no real bundle named; `C1`, `C2`, and `C18` (round-10 v6.7.17 solve-time outliers) remain `not_reached`.
- `D15.M8`: no real bundle named; `C3`–`C9` and `C19` remain `not_reached`.
- `D15.M9`: no real bundle named; `C10`–`C17` and `C20` remain `not_reached`, and `regret_oracle.py installs` emits `C_same=NO-READ` (`no code identifies the measured house from a window`).

## Harnesses

- `dev/audit/rounds/round12/D15/s3/d15_s3_rehearsal.py`
