# Audit Round 12 — D15-s2 Report

- **Dimension:** `D15` (debugging run from a live diagnostics bundle)
- **Seat:** `D15-s2` (`D15.M5`, `D15.M6`)
- **Baseline SHA:** `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- **Machine:** Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
- **Exposure:** none (no real bundle, no GitHub API reads, no earlier-round findings or other seat reports read)
- **Findings:** `0`

No real diagnostics bundle was named for this seat. Per `dev/governance/dimensions/D15.md` and the seat task, every assigned step (`D15.M5`, `D15.M6`) was rehearsed on the synthetic 7-day bundle from `tools/replay/dbg_bundle_gen.py` and is reported `unfinished` with `0` findings.

## Denominator and Scope

Resolved seat cells (`python3 tools/audit/check_scopes.py --repo . --ref 3b7bae2f984dbdc4b29666e326816db30af4c2ce --seat D15-s2`):

```text
M5+M6	-	(any file: no file axis)
```

Enumerator (`python3 tools/audit/enumerate.py d15-installs`):

```text
install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7
```

Note on round-12 cut file: `dev/audit/rounds/round12/finder-cut/W.txt` is not present at baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (only `W-dryrun-b29766d5.txt` is committed). Because no real bundle was supplied, zero findings are returned.

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
|---|---|---:|---:|---|---|
| `D15.M5` | `python3 tools/audit/enumerate.py d15-installs` | 1 | 0 | `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` | `C1`..`C21` all `not_reached` |
| `D15.M6` | `python3 tools/audit/enumerate.py d15-installs` | 1 | 0 | `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` | none |

All 21 redispatched items (`C1`..`C20` cycles `2026-11-15T16:07:09.030391+00:00`..`2026-11-15T20:52:09.030391+00:00`, plus `C21` unfinished summary) belong to `D15.M5` and require a real bundle; each is recorded as `not_reached` in `REPORT.json`.

## Method and Synthetic-Week Rehearsal

Synthetic bundle generation (`$TMPB` created via `mktemp -d`, deleted after the run):

```text
PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 7 --out $TMPB
RESULT bundle_schema=hpo-debug/2 unit=identifier
RESULT cycles=336 unit=count
RESULT stores=7 unit=count
RESULT raw_bytes=1681754 unit=byte
RESULT gz_bytes=140662 unit=byte
RESULT cycle_row_bytes=171853 unit=byte
RESULT mean_row_bytes=511 unit=byte
RESULT thread_factor=1.0 unit=ratio
```

### D15.M5 — Timeline Replay (rehearsal only, unfinished)

| Command | `cycles` | `finite` | `unit` | `no_default` | `agreement` | `cycle` | `smoke_verdict` |
|---|---:|---:|---:|---:|---:|---:|---|
| `debug_replay.py --bundle $TMPB/bundle.json` | 336 | 0 | 0 | 0 | 41 | 0 | `pass` |
| `debug_replay.py --bundle $TMPB/bundle.json --trace` | 336 | 0 | 0 | 0 | 41 | 0 | `pass` |
| `debug_replay.py --bundle $TMPB/bundle.json --offender` | 4 | 0 | 0 | 0 | 2 | 0 | `pass` |

- Replay-half and `--trace` counts matched identically across all 336 cycles.
- The 41 agreement lines begin at `2026-01-15T23:00:00+00:00` (`sensor.heat_pump_optimizer_heat_pump_action: power_kw 4.0 while the plan's current step draws 0.00 kW`; `2.14` kW in `--offender`), matching the documented `OFFENDER_INSTANT` in `tools/replay/debug_replay.py`.
- During seeded replay of the synthetic bundle, `slab_state` logged `stored instant 2026-01-21T22:00:00+00:00 is ahead of the clock; bounded to 2026-01-14 23:00:00+00:00` (`2026-01-15 22:00:00+00:00` under `--offender`), which is expected when end-of-week synthetic stores are seeded at the start of the replay window.

### D15.M6 — Monitor Re-run (rehearsal only, unfinished)

`debug_ingest.py` results on `$TMPB/bundle.json`:

- Clean: `stages_ok=16/16`, `unfinished=2` (`trace-arbiter`, `sweep-levels`), `planted_leak_caused_violations=2`, `accuracy_samples_loaded=192`, `store_window_samples=192`, `rows_distinct_samples=335`, `shared_samples=192`, `store_window_bias=0.065`, `rows_window_bias=0.065`, `live_deque_bias=0.025`, `accuracy_bias_delta=0.0`, `trace_minutes=10080`, `trace_missing_minutes=0`, `trace_columns=7`, `trace_redacted_cells=0`, `smoke_verdict=pass`.
- Perturbed (`--corrupt accuracy`): `accuracy_samples_loaded=0`, `stages_ok=15/16`, `bias-rederived` failed (non-vacuous), `smoke_verdict=fail`.

`dev/audit/rounds/round12/D15/s2/m6_monitor_rehearsal.py` per-UTC-day window metrics (`--perturb none`, `load1=3.57` provisional, `thread_factor=1.0`, `swapins=0`, `max_rss_kb=64248`):

| UTC day | Samples | Bias (°C) | MAE (°C) |
|---|---:|---:|---:|
| `2026-01-14` | 1 | -0.134 | 0.134 |
| `2026-01-15` | 48 | -0.185 | 0.185 |
| `2026-01-16` | 48 | 0.03 | 0.24 |
| `2026-01-17` | 48 | 0.065 | 0.227 |
| `2026-01-18` | 48 | 0.065 | 0.227 |
| `2026-01-19` | 48 | 0.065 | 0.227 |
| `2026-01-20` | 48 | 0.065 | 0.227 |
| `2026-01-21` | 46 | 0.075 | 0.229 |

Window comparison and perturbations:

| Arm | `store_window_bias` | `rows_all_bias` | `store_window_mae` | `ring_bias_days_rerun` | `ring_alarmed_rerun` | `vent_cusum_transitions_rerun` | `cop_cusum_probe_stat` | `cop_cusum_probe_tripped` | `load1` | `thread_factor` | `swapins` |
|---|---:|---:|---:|---:|---|---:|---:|---|---:|---:|---:|
| `none` | 0.065 | 0.025 | 0.227 | 0 | `False` | 12 | 0.0 | `False` | 3.57 | 1.0 | 0 |
| `bias_shift` | 1.065 | 1.025 | 1.065 | 8 | `True` | 12 | 0.0 | `False` | 3.17 | 1.0 | 0 |
| `cusum_spike` | 0.065 | 0.025 | 0.227 | 0 | `False` | 8 | 1.2 | `True` | 3.57 | 1.0 | 0 |

- `store_vs_rows_bias_delta=0.0` and `store_vs_rows_mae_delta=0.0` over the 192 shared samples; `live_deque_bias=0.025` and `live_deque_mae=0.223` match `rows_all_bias=0.025` and `rows_all_mae=0.223` across all 335 distinct samples, while the persisted accuracy store keeps only the newest 192 samples.
- Recorded synthetic store latches: `ring_snapshots_recorded=0`, `ring_bias_days_recorded=0`, `ring_alarmed_recorded=False`, `vent_cusum_stat_recorded=0.0`, `vent_cusum_tripped_recorded=False`, `cop_cusum_stat_recorded=0.0`, `cop_cusum_tripped_recorded=False`.
- Slim `cycle_rows` carry no `solar_radiation`, `previous_power`, or per-cycle `observed_cop` baseline history; `vent_cusum` replay uses `regressors=()` (which triggers periodic transitions on the repeating synthetic day, `vent_cusum_stat_peak=1.8`, `vent_cusum_transitions_rerun=12` -> `8` under `cusum_spike`) and `cop_health_cusum_measured` is exercised via store load plus a constant-shortfall probe (`0.0` -> `1.2`, tripped `False` -> `True`).
- All `load1`, `max_rss_kb`, and timing numbers are provisional (`provisional: true`).

## Findings

None (no real diagnostics bundle supplied).

## Non-findings

Recorded in `REPORT.json` (`non_findings`, 9 entries) covering synthetic 7-day generation, `debug_replay.py` (replay half, `--trace`, `--offender`), `debug_ingest.py` (clean and `--corrupt accuracy`), and `m6_monitor_rehearsal.py` (`none`, `bias_shift`, `cusum_spike`).

## Harnesses

- `dev/audit/rounds/round12/D15/s2/m6_monitor_rehearsal.py`

## Unfinished

- `D15.M5`: real-bundle timeline replay and judges, redispatched cycles `C1`..`C21` (`2026-11-15T16:07:09.030391+00:00`..`2026-11-15T20:52:09.030391+00:00`), 4-hour real zone arms, and real-bundle `--null`/`--perturb` fixed arms.
- `D15.M6`: real-bundle per-window bias and MAE re-derivation, `Cusum` replay with real `solar_radiation` / power regressors and per-cycle `observed_cop` baseline history, and `SnapshotRing.observe_bias` against the real recorded `accuracy_drift` latch.

## Leads

None.
