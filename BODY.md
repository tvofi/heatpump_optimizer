Closes #4497
Closes #4569
Closes #4703
Closes #4711
Closes #4712
Closes #4767

Routes persisted/external instant decoding, naive-to-aware timestamp comparison, and zoned-clock elapsed/shift/bisect arithmetic through `custom_components/heatpump_optimizer/drift.py` (ADR-R12-001), bounds `OverflowError` on representable-but-huge inputs, registers `stored_instant_decode` and `elapsed_seconds_owner` in `tests/entities.py` P2 owners block, lowers `P1` in `dev/audit/config/class_ratchet.json` (`51 -> 39`), and records improved structure budgets (`tests/structure_budgets.json`).

Round 2 repairs all five `class-open` DST wall-clock arithmetic findings (#4711, #4767) from review of `399b9f36002ab060fbc98b5850939b7602af87e9` plus the remaining bare wall-clock comparisons/shifts surfaced by an AST scan of the same three modules:
- `wood_fuel.py` (`cheaper_windows`): `step` via `timedelta(seconds=utc_elapsed_seconds(timestamps[1], timestamps[0]))`; contiguity check via `utc_instant(out[-1][1]) == utc_instant(ts)`; endpoints via `utc_shift(ts, step)`.
- `wood_fuel.py` (`_scan_wood_night`): instant ordering via `utc_instant(when)` against `utc_instant(now)` and `utc_instant(horizon_end)`.
- `wood_fuel.py` (`wood_slots_to_kw`, `_wood_slots_error`): instant ordering via `utc_instant(start)` / `utc_instant(end)` and step overlap via `utc_instant(ts)` with UTC `+ step` (no `ZoneInfo` wall-clock addition).
- `wood_fuel.py` (`detected_wood_slots`): `dt` via `timedelta(seconds=utc_elapsed_seconds(timestamps[1], timestamps[0]))` and `end_ts` via `utc_shift(last, dt)`.
- `plan_step.py` (`covering_index`): when `isinstance(now, datetime)`, converts `starts` and `now` with `utc_instant` before `bisect_right(keys, point) - 1`, `keys[i] - keys[i - 1]`, and `point < keys[i] + span`, keeping numeric epoch inputs unchanged and preserving the single `bisect_right(...) - 1` AST site expected by `tests/entities.py`.
- `debugger.py` (`replay_window`, `fit_download`, `trace_add`, `_block_span`, `trace_summary`): routes shifts through `utc_shift`, elapsed spans through `utc_elapsed_seconds`, and ordering through `utc_instant` / `key=utc_instant`.
- `tests/dst_checks.py`: failing-first regression checks covering both `Europe/Stockholm` spring-forward (`2026-03-29`) and autumn-fold (`2026-10-25`) for all five verdict sites (including the autumn fold hour `[4, 5, 6, 7]` in `wood_slots_to_kw`), cross-fold `ZoneInfo` wood slots, `_scan_wood_night`, and `debugger` trace gap math.
- `tests/mutation_ledger/killed_by/`: removed 21 stale pins for edited lines in `debugger.py` (8), `plan_step.py` (5), and `wood_fuel.py` (8).

Round 1 summary (retained in parent commit `399b9f36002ab060fbc98b5850939b7602af87e9`):
- `drift.py`: `stored_instant` rejects UTC `OverflowError` (preserving `naive_zone=None`); `comparable_ts` adds `naive_zone` and delegates decoding to `stored_instant`.
- `dhw_approach.py`, `replay_doc.py`, `manual_plan.py`, `wood_fuel.py`, `pump_arbiter.py`, `coordinator.py`, `slab_seed.py`, `open_meteo.py`, `accuracy.py`, `price_tiles.py`, `heat_curve.py`, `draw_range.py`, `plan_slots.py`, `disinfection.py`, `notifier.py`, `supply_hold.py`, `duty_switch.py`, `fault_hold.py`, `curve_learning.py`, `snapshots.py`, `debugger.py`, `tariff.py`, `dhw_schedule.py`, `assistant_flow.py`.

## Head

`63d094e35e89b26de498b77bd787c35f2e4a1e0b` (base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, prior round `399b9f36002ab060fbc98b5850939b7602af87e9`).

## Mutation proof

Round 2 `mutant_run.py --probe --diff 399b9f3600...HEAD --cmd 'env HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py'`:
```
PROOF custom_components/heatpump_optimizer/wood_fuel.py:247 LINE_REVERT: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/wood_fuel.py:476 LINE_REVERT: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/plan_step.py:85 LINE_REVERT: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit
```

Additional Round 2 hand-reverts on a `git archive HEAD` copy (all exited `1` with `AssertionError` under `HASTUB_TZ=Europe/Stockholm`):
- `wood_fuel.py:381` (`ts_u < end_u and ts_u + step > start_u` -> `ts < end and ts + step > start`): `rc=1 AssertionError`
- `wood_fuel.py:406` (`utc_instant(end) <= utc_instant(start)` -> `end <= start`): `rc=1 AssertionError`
- `wood_fuel.py:286` (`utc_instant(when) < utc_instant(now) or utc_instant(when) >= utc_instant(horizon_end)` -> `when < now or when >= horizon_end`): `rc=1 AssertionError`
- `debugger.py:584` (`min(now, utc_shift(started_at, COLLECT_SPAN), key=utc_instant)` -> `min(now, started_at + COLLECT_SPAN)`): `rc=1 AssertionError`
- `debugger.py:735` (`max(start, utc_shift(end, -span), key=utc_instant)` -> `max(start, end - span)`): `rc=1 AssertionError`
- `debugger.py:335` (`utc_instant(minute) <= utc_instant(at)` -> `minute <= at`): `rc=1 AssertionError`
- `debugger.py:337` (`utc_elapsed_seconds(minute, at) / TRACE_EVERY.total_seconds()` -> `(minute - at) / TRACE_EVERY`): `rc=1 AssertionError`

Round 1 proofs (unchanged files in Round 2):
- `replay_doc.py:121` (`except OverflowError:` -> `except KeyError:`): killed by `tests/debug_collect.py` (`OverflowError: date value out of range`)
- `dhw_approach.py:148` (`utc_shift` -> `when - timedelta(minutes=age_minutes)`): killed by `p7_approach_dst.py` (`stamp_err_autumn=60.0 min`)
- `dhw_approach.py:165` (`utc_elapsed_seconds` -> wall-clock diff): killed by `p7_approach_dst.py` (`err_spring=60.0 min`)
- `drift.py:155` (`utc_instant(result)` -> `pass`): killed by `away_return_overflow.py` (`overflow_cycles=5 of 5`)
- `pump_arbiter.py:1515` (remove `OverflowError`): killed by `night_number_inf.py` (`hold_escapes_inf=1 calls`)

## Null control

All 13 finder null controls stayed clean at `63d094e35e89b26de498b77bd787c35f2e4a1e0b` (matching baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`):
- `away_return_overflow.py`: `null_service_admits=1`, `null_overflow_cycles=0 of 5`, `null_restored_overflow_cycles=0 of 5`, `null_boost_restore_overflow=0 of 1`
- `instant_overflow.py`: `escapes_control[snow]=0`, `solves_completed_control[snow]=3 of 3`, `escapes_control[outage]=0`, `escapes_control[manual]=0`, `manual_record_cleared_control=1 (3 of 3)`
- `pv_forecast_overflow.py`: `control_lost=0 arms`
- `manual_plan_overflow_restore.py`: `control_escapes=0 restarts`
- `night_number_inf.py`: `control_escapes=0 calls`
- `slab_overflow.py`: `failed_cycles_null_arm=0 cycles`, `manual_plan_raised_null=0 calls`
- `wood_nonfinite.py`: `null_arm_nonfinite=0 arms`
- `M8-D_elapsed.py`: `disagreements=0 probes` (`implementations_driven=9 implementations`; no `null_disagreements` key printed)
- `M8-D_step_walk.py`: `null_disagreements=0 steps`
- `M8-D_stored_instant.py`: `null_disagreements=0 probes`
- `p7_approach_dst.py`: `err_plain=0.0 min`
- `tests/dst_checks.py`: `null control: plain non-DST dhw_approach and in-range stored_instant agree` (`ok`); numeric epoch `plan_step.covering_index([0.0, 900.0], 1799.0, 3600.0) == 1` and `1800.0 -> None` (`ok`)

## Figures

All 13 finder harnesses re-executed at `63d094e35e89b26de498b77bd787c35f2e4a1e0b` (sources from `refs/heads/r12pre/find/D1-k3`, `refs/heads/r12pre/find/D7-k3`, `refs/heads/r12pre/find/D14-k2:findings.jsonl`):
- `away_return_overflow.py` (sha1 `bbbf7619771a2ef4da664884f3ff087cbb5d8b81`): `rc=0`, `service_admits=0`, `overflow_cycles=0 of 5`, `restored_overflow_cycles=0 of 5`, `boost_restore_overflow=0 of 1`
- `instant_overflow.py` (sha1 `a19d760391d5620d5bcef258ae329a2b07f571e5`): `rc=0`, `escapes[snow]=0 of 3`, `solves_completed[snow]=3 of 3`, `escapes[outage]=0 of 3`, `escapes[manual]=0 of 3`, `manual_record_cleared=1 (3 of 3)`
- `pv_forecast_overflow.py` (sha1 `2467caf1e32c70f2bd470e863a6a4aacda419358`): `rc=0`, `plans_lost=0 arms`
- `manual_plan_overflow_restore.py` (sha1 `c34b9d1cb6ce6960072144db14d9c5c78c35f362`): `rc=0`, `restore_escapes=0 restarts`, `doc_kept=0 documents`
- `night_number_inf.py` (sha1 `dbdd42813e392dc3884feb1a5f86b1c9c1d51933`): `rc=0`, `hold_escapes_inf=0 calls`, `hold_escapes_neg_inf=0 calls`
- `slab_overflow.py` (sha1 `3fa4ed1929788716e5c2e7027f0aa651923dfd9d`): `rc=0`, `failed_cycles_floor_arm=0 cycles`, `manual_plan_raised_edge=0 calls`
- `wood_nonfinite.py` (sha1 `0ce71a5996d90652ae2d9af1957556542e834581`): `rc=0`, `raised=0 arms`, `nonfinite_answers=2 arms` (outside #4497)
- `overflow_instants.py` (sha1 `58c6d18dff3730a57c2d5cced04d7089e83fe088`): `rc=0`, `escaped_seams=0 seams`
- `p7_approach_dst.py` (sha1 `3604f838413523765212c9435154dffbc2acdbaf`): `rc=0`, `err_spring=0.0 min`, `err_autumn=0.0 min`, `stamp_err_autumn=0.0 min`
- `M8-B_parse_agreement.py` (sha1 `38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60`): `rc=0`, `disagreements_num_text=0`, `disagreements_num_only=2`, `disagreements_unit=12`, `disagreements_delta=0`, `disagreements_flag=14`, `disagreements_instant=2`
- `M8-D_elapsed.py` (sha1 `889431f7a21d58271f7648c2fa913431dffb5eef`): `rc=0`, `disagreements=0 probes`, `seams_enumerated=6 inline_readings`
- `M8-D_step_walk.py` (sha1 `2de9adb8b889d13cde0450e60dc298364d4b43b2`): `rc=0`, `disagreements=0 steps`, `seams_enumerated=29 shifts`
- `M8-D_stored_instant.py` (sha1 `08f552df4dae4f374c2bb82394f60aff61fea085`): `rc=0`, `disagreements=2 probes`, `seams_enumerated=5 parses`

Round 2 repro checks and AST scan (`wood_fuel.py`, `plan_step.py`, `debugger.py`):
- Failing-first `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` (before production edits): `7 of 159 DST / QUARTER-GRID CHECKS FAILED`
- Post-fix `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`: `ALL 159 DST / QUARTER-GRID CHECKS PASSED`
- Verdict repro check (5 sites): `wood_slots_to_kw on_steps: [5, 6] err: None step3: 0.0`; `detected_wood_slots` autumn `[0,2,2,2]` -> `02:00+01..02:45+01`, autumn `[2,2]` -> `02:30+02..02:00+01`, spring `[2,2,2,2]` -> `01:45+01..03:45+02`; `cheaper_windows` g1 -> `[02:45+02..02:45+01]`, g2 -> `[02:30+02..02:30+01]`; `covering_index` autumn fold -> `1`, spring `last_span=None` -> `None`; `replay_window` spring/autumn -> `168.0 168.0`, `fit_download` -> `[26.0, 24.0, 6.0]`
- AST scan of remaining bare datetime arithmetic/comparisons: `wood_fuel.py` has only calendar next-day `L330: now + timedelta(days=1)`; `plan_step.py` converts datetimes to UTC instants (numeric inputs pass through) and uses `.timestamp()` in `hold_current_hour`; `debugger.py` routes all arithmetic/comparisons through `drift` except HA recorder UTC `last_updated`/`last_reported` and `self.started_at == started_at`.
- R10 covering barrier AST check: `bisect_right - 1: {("plan_step.py", "covering_index"): 1, ("coordinator.py", "_weather_series"): 1}` (matches `tests/entities.py` `_R10_COVERING_ALLOWED`).

Verification & ratchets:
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 21 metrics at or below Round 1 recorded budgets, `import_cycle_modules 0 <= 0`)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `PYTHONPATH=tests/hastub python3 tests/validate.py`: `NO ISSUES`
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: exit `0`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 28 wood-advisor checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: `ALL 159 manual plan checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/open_meteo.py`: `ALL OPEN-METEO CHECKS PASSED`
- `git merge-tree --write-tree origin/main HEAD`: exit `0` (`a535a13bd0bd430118c5c788be4c51655cb54075`)
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/fix/r12-seam-kernel-time --commits HEAD --over origin/main`: exit `0`

## Unpinned sites

All 90 added sites sit under `custom_components/heatpump_optimizer/` and are left for `mutation-autofix` to pin afresh after the stale pins (64 in Round 1, 21 in Round 2) were deleted:
- `custom_components/heatpump_optimizer/accuracy.py:243 GUARD_OFF: if start is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:245 RETURN_DEL: return {"day": day, **promise, "measured": measured_since(se` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:535 GUARD_OFF: if when is None or when.tzinfo is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:635 BOOLOP: if (start is None or start.tzinfo is None or not (np.isfinit` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:635 CMP_BOUND: if (start is None or start.tzinfo is None or not (np.isfinit` — `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:296 CMP_BOUND: if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.` — `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:296 GUARD_OFF: if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:464 RETURN_DEL: return stored_instant(raw)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:891 GUARD_OFF: if last is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9038 GUARD_OFF: if when is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9040 CMP_BOUND: if utc_elapsed_seconds(when, cutoff) >= 0.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9040 GUARD_OFF: if utc_elapsed_seconds(when, cutoff) >= 0.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 BOOLOP: if at is not None and utc_instant(minute) <= utc_instant(at)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 CMP_BOUND: if at is not None and utc_instant(minute) <= utc_instant(at)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 GUARD_OFF: if at is not None and utc_instant(minute) <= utc_instant(at)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:365 RETURN_DEL: return start, utc_shift(start, TRACE_EVERY * (block["n"] - 1` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:584 CLAMP_DROP: end = now if started_at is None else min(now, utc_shift(star` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:586 CLAMP_DROP: return (start if started_at is None else max(start, started_` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:586 RETURN_DEL: return (start if started_at is None else max(start, started_` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:735 CLAMP_DROP: max(start, utc_shift(end, -span), key=utc_instant) for span ` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:818 CMP_BOUND: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:818 GUARD_OFF: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:856 CMP_BOUND: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:856 GUARD_OFF: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:860 CMP_BOUND: if last is None or utc_elapsed_seconds(now, last) >= SNAPSHO` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:860 GUARD_OFF: if last is None or utc_elapsed_seconds(now, last) >= SNAPSHO` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:864 CMP_BOUND: if self._saved_at is None or utc_elapsed_seconds(now, self._` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:864 GUARD_OFF: if self._saved_at is None or utc_elapsed_seconds(now, self._` — `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_approach.py:148 RETURN_DEL: return utc_shift(when, -timedelta(minutes=age_minutes))` — `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_approach.py:165 CLAMP_DROP: minutes = utc_elapsed_seconds(max(supply_at, tank_at, key=ut` — `mutation-autofix`
- `custom_components/heatpump_optimizer/disinfection.py:212 CMP_BOUND: if utc_elapsed_seconds(now, since) < DHW_DISINFECTION_LOST_M` — `mutation-autofix`
- `custom_components/heatpump_optimizer/disinfection.py:212 GUARD_OFF: if utc_elapsed_seconds(now, since) < DHW_DISINFECTION_LOST_M` — `mutation-autofix`
- `custom_components/heatpump_optimizer/draw_range.py:200 CMP_BOUND: steady = [p for p in passes if utc_elapsed_seconds(p.at, fir` — `mutation-autofix`
- `custom_components/heatpump_optimizer/draw_range.py:258 CMP_BOUND: utc_elapsed_seconds(rec.at, first.at) >= SEGMENT_MAX_MIN * 6` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:68 GUARD_OFF: if ts is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:76 RETURN_DEL: return res` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:158 RETURN_DEL: return result` — `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:709 CMP_BOUND: duty = legs[i][0][0] if utc_elapsed_seconds(now, start) < le` — `mutation-autofix`
- `custom_components/heatpump_optimizer/fault_hold.py:95 BOOLOP: return _move(latch, hass, latch.since is not None and utc_el` — `mutation-autofix`
- `custom_components/heatpump_optimizer/fault_hold.py:95 CMP_BOUND: return _move(latch, hass, latch.since is not None and utc_el` — `mutation-autofix`
- `custom_components/heatpump_optimizer/fault_hold.py:95 RETURN_DEL: return _move(latch, hass, latch.since is not None and utc_el` — `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:443 RETURN_DEL: return math.inf if stamp is None else utc_elapsed_seconds(no` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:87 GUARD_OFF: if res is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:92 RETURN_DEL: return res` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:97 GUARD_OFF: if not isinstance(value, (datetime, str)):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:103 GUARD_OFF: if parsed is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:108 RETURN_DEL: return parsed` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:270 GUARD_OFF: if expires_at is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:307 GUARD_OFF: if expires_ref is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:334 BOOLOP: if _slots and _instant(_slots[-1][0]) > _instant(cap):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:334 CMP_BOUND: if _slots and _instant(_slots[-1][0]) > _instant(cap):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/manual_plan.py:334 GUARD_OFF: if _slots and _instant(_slots[-1][0]) > _instant(cap):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/notifier.py:239 CMP_BOUND: if utc_elapsed_seconds(now, since) < FLOOR_RETURN_SILENT_MIN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/notifier.py:239 GUARD_OFF: if utc_elapsed_seconds(now, since) < FLOOR_RETURN_SILENT_MIN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/open_meteo.py:212 GUARD_OFF: if parsed is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:71 GUARD_OFF: if isinstance(now, datetime):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:80 CMP_BOUND: if i + 1 < len(keys):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:80 GUARD_OFF: if i + 1 < len(keys):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:85 CMP_BOUND: span = keys[i] - keys[i - 1] if i > 0 else lone_span` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:86 CMP_BOUND: return i if point < keys[i] + span else None` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:86 RETURN_DEL: return i if point < keys[i] + span else None` — `mutation-autofix`
- `custom_components/heatpump_optimizer/price_tiles.py:149 CMP_BOUND*2: if 0.0 <= utc_elapsed_seconds(now, turn.steady_taken) < STEA` — `mutation-autofix`
- `custom_components/heatpump_optimizer/price_tiles.py:149 GUARD_OFF: if 0.0 <= utc_elapsed_seconds(now, turn.steady_taken) < STEA` — `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1486 CMP_BOUND: if utc_elapsed_seconds(now, held.dhw_since) <= cap * 60.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1486 GUARD_OFF: if utc_elapsed_seconds(now, held.dhw_since) <= cap * 60.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/slab_seed.py:136 GUARD_OFF: if not isinstance(raw_at, str) or (at := stored_instant(raw_` — `mutation-autofix`
- `custom_components/heatpump_optimizer/snapshots.py:97 CMP_BOUND: return utc_elapsed_seconds(now, last) >= SNAPSHOT_INTERVAL_D` — `mutation-autofix`
- `custom_components/heatpump_optimizer/snapshots.py:97 RETURN_DEL: return utc_elapsed_seconds(now, last) >= SNAPSHOT_INTERVAL_D` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:201 CMP_BOUND: if utc_elapsed_seconds(nxt, now) >= MIN_RUN.total_seconds() ` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:201 GUARD_OFF: if utc_elapsed_seconds(nxt, now) >= MIN_RUN.total_seconds() ` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:314 CMP_BOUND: if last is not None and not held.return_unheld and utc_elaps` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:314 GUARD_OFF: if last is not None and not held.return_unheld and utc_elaps` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:319 BOOLOP: or (last is not None and utc_elapsed_seconds(now, last) < RE` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:319 CMP_BOUND: or (last is not None and utc_elapsed_seconds(now, last) < RE` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:254 BOOLOP: if out and utc_instant(out[-1][1]) == utc_instant(ts):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:254 GUARD_OFF: if out and utc_instant(out[-1][1]) == utc_instant(ts):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:269 CLAMP_DROP: return max(utc_shift(first_start, -timedelta(minutes=lead_mi` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:269 RETURN_DEL: return max(utc_shift(first_start, -timedelta(minutes=lead_mi` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:286 CMP_BOUND*2: if utc_instant(when) < utc_instant(now) or utc_instant(when)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:286 GUARD_OFF: if utc_instant(when) < utc_instant(now) or utc_instant(when)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:348 RETURN_DEL: return comparable_ts(raw, ref, naive_zone=ref.tzinfo)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:370 CMP_BOUND: if liters <= 0.0 or start is None or end is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:370 GUARD_OFF: if liters <= 0.0 or start is None or end is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:373 CMP_BOUND: if end_u <= start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:373 GUARD_OFF: if end_u <= start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:381 BOOLOP: if ts_u < end_u and ts_u + step > start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:381 CMP_BOUND*2: if ts_u < end_u and ts_u + step > start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:381 GUARD_OFF: if ts_u < end_u and ts_u + step > start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:406 CMP_BOUND*2: if liters <= 0.0 or start is None or end is None or utc_inst` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:406 GUARD_OFF: if liters <= 0.0 or start is None or end is None or utc_inst` — `mutation-autofix`

## Red checks

- `ci_predict.py` (`governance / wave-script AGREEMENT`): `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing (the base's copy, over tests/entities.py)`; local clone fetched with `--no-tags`, so `agreement_py.py` exited on missing tag `v6.5.0`. Ledger stale pins: `0` remaining (`21` removed in Round 2).
- `mutation` (unpinned mutation sites): 90 added sites under `custom_components/heatpump_optimizer/` listed above for `mutation-autofix` (finding that none exists for unpinned sites within standing cost bounds).
- `tests / mutation` at 63d094e35e89: red by construction on the 90 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
