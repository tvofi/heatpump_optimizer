Fix review: blocked 399b9f36002ab060fbc98b5850939b7602af87e9 class-open: wood_fuel.py:247,254,255,257,377,472,493 plan_step.py:69,77,78 debugger.py:583,584,734

Round: 1
PR: #4808 (`fix/r12-seam-kernel-time`)
Head: `399b9f36002ab060fbc98b5850939b7602af87e9`
Merge base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Roles contract diff since merge base: empty (`dev/governance/roles/`).
Merge tree against `origin/main`: exit 0 (`af190571616a1fb75ce47ad6eeb0feb7ac873e23`).
Protected files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/`): untouched.

## Blocking findings (`class-open`, #4711 / #4767 R12-P7)

The PR routes literal `timedelta(...)` shifts and `(... - ...).total_seconds()` diffs listed by `M8-D_elapsed.py` and `M8-D_step_walk.py`, and claims `Closes #4711` and `Closes #4767` (R12-P7 roll-up, ADR-R12-029). Because `M8-D_step_walk.py --enumerate` only matches `timedelta(...)` literals and `tests/entities.py`'s `elapsed_seconds_owner` only matches `(... - ...).total_seconds()`, bare `a - b`, variable-duration `ts + step` / `ts + dt` / `ts + span` / `end - span` shifts, and `ZoneInfo` wall-clock comparisons remain unfixed and live-broken in modules touched or imported by this diff (evidence: `evidence/class_open_repro.txt`).

1. **`custom_components/heatpump_optimizer/wood_fuel.py:377` (`wood_slots_to_kw`)**
   - `simulate_wood_slots` was switched to `utc_step_starts`, which produces `fold=1` `ZoneInfo` timestamps on the autumn fold, but line 377 still executes `if ts < end and ts + step > start:` using wall-clock arithmetic on `ZoneInfo`-zoned `ts`.
   - `tests/dst_checks.py` check #6 tested a post-fold slot (`02:00Z..03:00Z`, steps `[8, 9, 10, 11]`), missing the fold hour (`[4, 5, 6, 7]`).
   - Repro (`Europe/Stockholm`, 2026-10-25 autumn fold, 15-min steps, slot `02:15+01:00..02:45+01:00` = `01:15Z..01:45Z`): returns `on_steps=[3]` (`00:45Z`, `114.00 kW`) instead of `[5, 6]` (`step5_kw=0.00`, `step6_kw=0.00`).
2. **`custom_components/heatpump_optimizer/wood_fuel.py:472,493` (`detected_wood_slots`, called by `build_wood_fuel_view:551`)**
   - `dt = timestamps[1] - timestamps[0]` and `end_ts = last + dt` use bare wall-clock subtraction/addition on `utc_step_starts` output.
   - Repro (`Europe/Stockholm`, 15-min steps):
     - Autumn `[02:45+02:00, 02:00+01:00, 02:15+01:00, 02:30+01:00]`, `[0,2,2,2]`: returns `start=2026-10-25T02:00:00+01:00`, `end=2026-10-25T01:45:00+02:00` (end is 75 min before start).
     - Autumn `[02:30+02:00, 02:45+02:00]`, `[2,2]`: returns `end=2026-10-25T03:00:00+01:00` (90 min instead of 30 min).
     - Spring `[01:45+01:00, 03:00+02:00, 03:15+02:00, 03:30+02:00]`, `[2,2,2,2]`: returns `end=2026-03-29T04:45:00+02:00` (120 min instead of 60 min).
3. **`custom_components/heatpump_optimizer/wood_fuel.py:247,254,255,257` (`cheaper_windows`, called by `build_wood_fuel_view:585`)**
   - `step = timestamps[1] - timestamps[0]`, `out[-1][1] == ts`, and `ts + step` use wall-clock arithmetic/equality on zoned `timestamps`.
   - Repro (`Europe/Stockholm`, 15-min steps, `cheaper=[True]*4`):
     - `[02:45+02:00, 02:00+01:00, 02:15+01:00, 02:30+01:00]` returns 3 inverted windows ending at `01:15+02:00`, `01:30+02:00`, `01:45+02:00`.
     - `[02:30+02:00, 02:45+02:00, 02:00+01:00, 02:15+01:00]` splits one contiguous run into `[02:30+02:00..03:00+01:00]` and `[02:00+01:00..02:30+02:00]`.
4. **`custom_components/heatpump_optimizer/plan_step.py:69,77,78` (`covering_index`, called by `plan_step_index`, `coordinator.py:739,7098`, `scenario_savings.py:207`)**
   - `bisect_right(starts, now)` compares `ZoneInfo`-zoned datetimes as wall clock; lines 77-78 compute `starts[i] - starts[i - 1]` and `starts[i] + span` as wall clock.
   - Repro (`Europe/Stockholm`): autumn fold `[02:45+02:00, 02:00+01:00]` at `02:05+01:00` returns `None` (expected `1`); spring `[01:45+01:00, 03:00+02:00]` with `last_span=None` at `03:30+02:00` returns `1` (expected `None`).
5. **`custom_components/heatpump_optimizer/debugger.py:583,584,734` (`replay_window`, `fit_download`)**
   - `self.started_at` is set from `dt_util.now()` (zoned) while `async_bundle` sets `now = dt_util.utcnow()`. `started_at + COLLECT_SPAN` adds 7 wall-clock days instead of 168 UTC hours (`167.0 h` across spring DST, `169.0 h` across autumn DST); `fit_download:734` computes `end - span` on `end` when zoned (`[26.0, 23.0, 5.0]` true hours across spring DST instead of `[26.0, 24.0, 6.0]`).

## Finder harness verification (baseline `8178ae9f36` -> head `399b9f3600`)

All 13 finder harness SHA-1s matched the PR body (`evidence/harnesses_base.txt`, `evidence/harnesses_head.txt`):
- `away_return_overflow.py`: `service_admits` `1 -> 0`, `overflow_cycles` `5 of 5 -> 0 of 5`, `restored_overflow_cycles` `5 of 5 -> 0 of 5`, `boost_restore_overflow` `1 of 1 -> 0 of 1`; null controls unchanged (`1`, `0`, `0`, `0`).
- `instant_overflow.py`: `escapes[snow]` `3 -> 0`, `solves_completed[snow]` `0 -> 3`, `escapes[outage]` `3 -> 0`, `escapes[manual]` `3 -> 0`, `manual_record_cleared` `0 -> 1 (3 of 3)`; null controls unchanged.
- `pv_forecast_overflow.py`: `plans_lost` `2 -> 0`; `control_lost=0`.
- `manual_plan_overflow_restore.py`: `restore_escapes` `2 -> 0`, `doc_kept` `1 -> 0`; `control_escapes=0`.
- `night_number_inf.py`: `hold_escapes_inf` `1 -> 0`, `hold_escapes_neg_inf` `1 -> 0`; `control_escapes=0`.
- `slab_overflow.py`: `failed_cycles_floor_arm` `3 -> 0`, `manual_plan_raised_edge` `2 -> 0`; null controls `0`.
- `wood_nonfinite.py`: `raised` `1 -> 0` (`start_floor` -> `error:invalid_wood_slots`); `nonfinite_answers=2` (`price_nan`/`price_inf`, outside `#4497`); `null_arm_nonfinite=0`.
- `overflow_instants.py`: `escaped_seams` `3 -> 0`; `--null` `0` at both ends.
- `p7_approach_dst.py`: `err_spring` `60.0 -> 0.0 min`, `err_autumn` `-15.0 -> 0.0 min`, `stamp_err_autumn` `60.0 -> 0.0 min`; `err_plain=0.0 min` at both ends.
- `M8-B_parse_agreement.py`: `disagreements` `40 -> 35` (`num_text` `4 -> 0`, `instant` `3 -> 2` non-`str` `datetime` probes returning `kept`, `comparable` `3 -> 3` preserving `naive_zone=reference.tzinfo` and `local_fn=utc_instant` in `manual_plan`).
- `M8-D_elapsed.py`: `disagreements` `8 -> 0`, `seams_enumerated` `26 -> 6` (UTC timestamps).
- `M8-D_step_walk.py`: `disagreements` `135 -> 0`, `seams_enumerated` `38 -> 29`.
- `M8-D_stored_instant.py`: `disagreements` `4 -> 2` (UX-6 naive/date-only rejections in `accuracy._stored_promise`), `seams_enumerated` `18 -> 5` (`price_model.py:511,610,817`, `replay_doc.py:114`, `store.py:165`).

## Mutation proofs (`evidence/mutation_proof.txt`)

- `replay_doc.py:121` (`except OverflowError:` -> `except KeyError:`): killed by `tests/debug_collect.py` (`OverflowError: date value out of range`, rc=1).
- `dhw_approach.py:148` (`utc_shift` -> `- timedelta`): killed by `p7_approach_dst.py` (`stamp_err_autumn=60.0 min`).
- `dhw_approach.py:165` (`utc_elapsed_seconds` -> wall-clock diff): killed by `p7_approach_dst.py` (`err_spring=60.0 min`, `err_autumn=-15.0 min`).
- `drift.py:155` (`utc_instant(result)` -> `pass`): killed by `away_return_overflow.py` (`overflow_cycles=5 of 5`, `restored_overflow_cycles=5 of 5`, `boost_restore_overflow=1 of 1`).
- `pump_arbiter.py:1515` (remove `OverflowError`): killed by `night_number_inf.py` (`hold_escapes_inf=1 calls`, `hold_escapes_neg_inf=1 calls`).

## Notes

Note: red-check: `tests / fast (3.14, 3/4)` completed `failure` (`evidence/checks_final.tsv`; run 50876510813 still in progress, logs unavailable); `tests / claims-autofix` is queued.
Note: red-check: `tests / mutation` completed `failure` (`tests / mutation-pins (1..12)` in_progress/queued; PR lists 63 unpinned added sites for `mutation-autofix`).
Note: red-check: `tests / nightly-status` completed `failure` (run 50876510813 still in progress, logs unavailable).
Note: env-drift-unverified: local `tests/env_drift.py --all` timed out at 600s with no output; golden and claim files are byte-untouched in the PR diff.
Note: body-disposition: `M8-D_step_walk` remaining list omits `coordinator.py:7017` (`dt_util.utcnow`), `open_meteo.py:324,478` (UTC), and `wood_fuel.py:330` (calendar next day); none are DST bugs.
Note: narrow-handler-audit: `tools/audit/enumerate.py d1-excepts` restricted to `fromisoformat|astimezone|as_utc|int(round(` returned 6 handlers without `OverflowError` (`evidence/d1_excepts_narrow_hits.txt`); `store.py:165-166` did not raise `OverflowError` on `0001-01-01T00:00:00+05:00` or `9999-12-31T23:00:00-05:00` when probed and is dispositioned to `R12-SEAM-store`.
Note: instrument-gap: `tests/entities.py` `stored_instant_decode` matches `datetime.fromisoformat(...)` only (misses `dt_util.parse_datetime` in `binary_sensor.py:217-218` and `services.py:1417`, though `services.py:1417` feeds `build_override` which guards overflow); `elapsed_seconds_owner` matches `(... - ...).total_seconds()` only (misses bare `Sub`/`Add` and `ZoneInfo` comparisons above).
Note: local-checks: `HASTUB_TZ=Europe/Stockholm tests/dst_checks.py` passed 153/153; `tests/debug_collect.py` passed 200/200; `tests/class_ratchet.py` passed (`classes=14 controls_run=11 void=2 failed=0`, P1 `51 -> 39`, P2 `33`, `evidence/class_ratchet_summary.txt`); under `HASTUB_TZ=America/New_York` all 11 new `R12-SEAM-kernel-time` checks passed (6 older Stockholm-pinned checks failed).
Note: archscore-ci: `arch-score / arch-score` passed in CI (local `score.py --diff` cancelled to avoid duplicate load).

RESULT blocking_seams=13 lines
RESULT repro_functions=5 functions
RESULT mutation_proofs_killed=5 of 5
RESULT harnesses_compared=13 harnesses
