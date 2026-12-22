# Round 12 Intake Re-verification: `R12V-D14-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Summary counts: `STILL_OPEN=17`, `FIXED=3`, `HARNESS_BROKEN=0` (total: 20)

| Issue | Sev | Finding | Status | Key measurement | Control / Perturbation |
|---|---|---|---|---|---|
| #4546 | low | D14-k1-1 | **STILL_OPEN** | RESULT seams=15 instances=5; probe.py: RESULT approved_at_reviewed_head=1 approved_after_diff_identical_move=0 | probe.py compares H0 (1) vs moved head H1 (0): AT-HEAD True, MOVED False ('an approval covers only the commit it was given on') |
| #4547 | low | D14-k1-3 | **STILL_OPEN** | RESULT seams=34 instances=8 | not re-run in tree (verified translations/en.json:191 directly retains straight single quotes) |
| #4548 | medium | D14-k1-4 | **STILL_OPEN** | RESULT seams=21 instances=1; probe.py: RESULT updates=1 (refresh_task_set=False, rerun=False, trailing=False, end_of_timer=False) | probe.py --control (request during _async_read_inputs while _refresh_task is set): RESULT updates=2 (refresh_task_set=True, trailing=True) |
| #4549 | low | D14-k1-5 | **STILL_OPEN** | RESULT groups=3; RESULT seams=3147 instances=3 | not re-run in tree (exact same 3 copy pairs present) |
| #4550 | low | D14-k1-6 | **STILL_OPEN** | RESULT unparsable=0 files; RESULT seams=1930 instances=1 | targeted scan_py confirmed dev/archive/handoff/r9-f2-solver-4/mutation_proof.py:220 jumps_at=[224] |
| #4551 | medium | D14-k1-7 | **STILL_OPEN** | RESULT seams=3 instances=2 | not re-run in tree (both original branches still uncounted) |
| #4552 | medium | D14-k1-8 | **STILL_OPEN** | RESULT seams=3 instances=1; probe.py: cost_month_01T0015=1, cost_month_01T1200=36, cost_month_01T2345=71, cost_month_15T0015=67, first_day_swing_ratio=71.0 x, true_cost_month=72 | probe.py across month instants shows 71.0x swing on day 1 (1 to 71 vs true 72) |
| #4553 | medium | D14-k1-9 | **STILL_OPEN** | RESULT seams=7 instances=1 | not re-run in tree (remerge_main.sh still unguarded on --recarry path) |
| #4554 | low | D14-k1-11 | **FIXED** | RESULT seams=82 instances=6 (down from 16 pre-fix); Store.async_load probe: RESULT scale_after_real_store_load=1.37 (saves=[1.37]) | probe_refit.py unmodified prints RESULT scale_after=1.0 (--after: 1.37) because line 44 replaces store.async_load and bypasses QuarantiningStore.async_load's self._reading future; patching Store.async_load blocks adopt_task (done=False) until load finishes and preserves 1.37 |
| #4555 | low | D14-k1-12 | **STILL_OPEN** | RESULT seams=14 instances=4 | not re-run in tree (4 matrix cells remain rc=1 instance(refused) vs 10 guarded rc=0) |
| #4556 | low | D14-k1-13 | **FIXED** | RESULT seams=171 instances=0 | temp copy with step="0.5" re-planted on input.sp-setpoint: RESULT seams=171 instances=1 |
| #4557 | low | D14-k1-14 | **STILL_OPEN** | RESULT guarded=80 narrow_na=136; RESULT seams=270 instances=54; probe.py: RESULT calls=5 returned_none=5, warning_records=0, debug_records=5 | probe.py drives store.load_mapping with OSError: 0 WARNING+ records vs 5 DEBUG records |
| #4558 | low | D14-k1-16 | **FIXED** | RESULT kernels=15 functions=3733 roots=567 unreached=16; RESULT seams=38 instances=0 | temp copy restoring identifiability_report(rec.history) in room_record.report_of: RESULT seams=38 instances=2 (room_history.py:275 lstsq, :278 inv via extra_state_attributes@sensor.py:789) |
| #4559 | low | D14-k1-17 | **STILL_OPEN** | RESULT seams=21 instances=14; probe.py: RESULT surfaces=4, RESULT diverging_surfaces=4 | probe.py --feed-up: RESULT surfaces=4, RESULT diverging_surfaces=0 |
| #4560 | low | D14-k2-1 | **STILL_OPEN** | RESULT universe=86 open_with_detector=3 | temp ledger copy with N-dispatch-overreach.detector nulled: RESULT universe=86 open_with_detector=2; all 3 nulled: RESULT universe=86 open_with_detector=0 |
| #4561 | low | D14-k2-A2 | **STILL_OPEN** | RESULT baseline_mismatch=0 count; RESULT baseline_past_end_index=0 count; RESULT control_flagged=1 count; RESULT escaped_plants=4 count | --literal: control_flagged=1 count, escaped_plants=0 count |
| #4562 | low | D14-k2-A3 | **STILL_OPEN** | RESULT null_raw=0 count; RESULT null_quarantined=23 count; RESULT escaped_spellings=3 count | --bare: null_raw=0 count, null_quarantined=23 count, escaped_spellings=0 count |
| #4563 | low | D14-k2-A4 | **STILL_OPEN** | RESULT limit_minutes=1440 minutes; RESULT quiet_declared_stale=3 count; RESULT polled_dead_refused=3 count; RESULT fresh_kept=1 count; RESULT census_reaches_key=0 count | --onchange-limit: quiet_declared_stale=0 count, polled_dead_refused=3 count, fresh_kept=1 count, census_reaches_key=0 count |
| #4564 | medium | D14-k2-B1 | **STILL_OPEN** | RESULT cop_ratio=0.9; RESULT nights=6 nights; RESULT adopted=3 nights; RESULT adopted_outside_bar=3 nights; RESULT bar=0.1000 ratio | --cop-ratio 1.0 (null): nights=6, adopted=3, adopted_outside_bar=0 (scales 1.0028, 0.9997, 0.9991) |
| #4565 | low | D14-k2-B2 | **STILL_OPEN** | RESULT arm=live; RESULT loop_calls=2000; RESULT loop_results_moved=1087 calls; RESULT loop_worst_delta=0.0015 K; RESULT job_runs=521; RESULT job_results_moved=6 runs; RESULT job_emitter_kwh_moved=7 runs; RESULT job_emitter_kwh_worst_rel=1.000 ratio | --arm copy --n 2000: loop_results_moved=0, job_results_moved=0, job_emitter_kwh_moved=0 (job_runs=777); --arm null --n 2000: loop_results_moved=0, job_runs=0 |

## Key Notes
- **#4554 (`D14-k1-11`, `FIXED`)**: `coordinator.py:1509-1512` awaits `store.async_wait_for_read()` across `_restored_stores(coord)` (`#4554`). `detect.py` dropped from 16 to 6 instances (the 6 remaining are unrelated). The original `probe_refit.py` bypasses `QuarantiningStore.async_load` by monkey-patching `store.async_load`; patching `Store.async_load` instead confirms `async_adopt_heat_loss_refit` blocks until load completion and preserves `scale=1.37`.
- **#4556 (`D14-k1-13`, `FIXED`)**: `www/heatpump-optimizer-card.js:19165-19166` (`input.sp-setpoint`) now uses `step="any"`. Re-planting `step="0.5"` in a temp copy flips `instances=0` to `instances=1`.
- **#4558 (`D14-k1-16`, `FIXED`)**: `room_record.py:97-124` and `coordinator.py:5998-5999` (`#4558`) compute the identifiability report off-loop via `_await_off_loop` and `report_of` returns only the cached value. Restoring the direct call in a temp copy flips `instances=0` to `instances=2`.
- **#4564 (`D14-k2-B1`, `STILL_OPEN`)**: `typical_slab` single-zone no longer admits, reducing adopted/over-bar nights from 4/4 at intake to 3/3 at this baseline (null `--cop-ratio 1.0`: 3 adopted, 0 over-bar).
