Closes #4497
Closes #4569
Closes #4703
Closes #4711
Closes #4712
Closes #4767

Routes persisted/external instant decoding, naive-to-aware timestamp comparison, and zoned-clock elapsed/shift/bisect arithmetic through `custom_components/heatpump_optimizer/drift.py` (ADR-R12-001), bounds `OverflowError` on representable-but-huge inputs, registers `stored_instant_decode` and `elapsed_seconds_owner` in `tests/entities.py` P2 owners block, lowers `P1` in `dev/audit/config/class_ratchet.json` (`51 -> 39`), and records improved structure budgets (`tests/structure_budgets.json`).

Round 3 repairs the two Round 2 blocking regressions (4 `tests/features.py` checks) and removes the per-call list allocation in `plan_step.covering_index`:
- `custom_components/heatpump_optimizer/coordinator.py` (`_stored_isoformat`): pass `naive_zone=None` to `stored_instant(raw, naive_zone=None)` so naive ISO strings remain naive datetimes (matching pre-Round-1 `datetime.fromisoformat(raw)`) while keeping UTC `OverflowError` rejection. Fixes the 3 thermal-learning loader checks in `tests/features.py` (`a well-formed thermal-learning payload loads every key (null control)`, `a non-numeric snow accumulation is reset to zero, not left standing`, `an unparseable accumulator clock is cleared, not left standing`).
- `custom_components/heatpump_optimizer/drift.py` (`stored_instant`): return `when` directly when `when.tzinfo is not None or naive_zone is None`, avoiding `when.replace(tzinfo=None)` allocating a new `datetime` object on naive-into-naive calls through `manual_plan._coerce_awareness`. Fixes `a slot's awareness is matched to the reference before anything compares them` in `tests/features.py`.
- `custom_components/heatpump_optimizer/plan_step.py` (`covering_index`): replace `[utc_instant(s) for s in starts]` with `bisect_right(starts, point, key=utc_instant if is_dt else None) - 1`, converting only the tail endpoints (`starts[i]` and, when `last_span is None` and `i > 0`, `starts[i - 1]`) for span/expiry checks. Keeps numeric inputs untouched, keeps mixed naive/aware sequences working, and keeps the single `bisect_right(...) - 1` AST site expected by `tests/entities.py`.

Round 2 (`63d094e35e89b26de498b77bd787c35f2e4a1e0b`) resolved all five Round 1 `class-open` DST wall-clock arithmetic findings (#4711, #4767) in `wood_fuel.py`, `plan_step.py`, and `debugger.py`, extended `tests/dst_checks.py`, and removed 21 stale mutation ledger pins. Round 1 (`399b9f36002ab060fbc98b5850939b7602af87e9`) routed instant decoding and DST math through `drift.py` across 24 modules.

## Head

`20cea834fafcce6cf4778277e9774a741d521d65` (base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, prior round `63d094e35e89b26de498b77bd787c35f2e4a1e0b`, round 1 `399b9f36002ab060fbc98b5850939b7602af87e9`, `origin/main` `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`).

## Mutation proof

Round 3 hand-reverts on a `git archive HEAD` copy at `20cea834fafcce6cf4778277e9774a741d521d65`:
- `custom_components/heatpump_optimizer/coordinator.py:464` (`return stored_instant(raw, naive_zone=None)` -> `return stored_instant(raw)`): `tools/audit/seat/features_block.py` thermal-learning block exited `1` (`3 of 8 FEATURES BLOCK FAILED`: `a well-formed thermal-learning payload loads every key (null control)`, `a non-numeric snow accumulation is reset to zero, not left standing`, `an unparseable accumulator clock is cleared, not left standing`). `mutant_run.py --probe --diff 63d094e35e...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:464 LINE_REVERT'` reported `VACUOUS ... rule A: killed by tests/features.py, none of which the diff added or changed` (the kill is real; `tests/features.py` was not edited in this round).
- `custom_components/heatpump_optimizer/drift.py:153-157` (`if when.tzinfo is not None or naive_zone is None` -> `if when.tzinfo is not None`): `tools/audit/seat/features_block.py` `manual_plan` awareness block exited `1` (`1 of 1 FEATURES BLOCK FAILED`: `a slot's awareness is matched to the reference before anything compares them`).
- `custom_components/heatpump_optimizer/plan_step.py:71` (`is_dt = isinstance(now, datetime)` -> `is_dt = False`): `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` exited `1` (`1 of 159 DST / QUARTER-GRID CHECKS FAILED`: `plan_step.covering_index: UTC bisect and span across autumn fold and spring gap [au_in=None sp_out=1]`).
- `custom_components/heatpump_optimizer/plan_step.py:73` (`key=utc_instant if is_dt else None` removed): direct mixed naive-starts/UTC-`now` call raised `TypeError: can't compare offset-naive and offset-aware datetimes`, whereas `covering_index(naive, utc_now, timedelta(minutes=15))` returned `0`. (On homogeneous `ZoneInfo` starts with UTC `point`, CPython compares aware datetimes across differing tzinfo objects in UTC, so `tests/dst_checks.py` stayed `ALL 159 DST / QUARTER-GRID CHECKS PASSED` under that single-line mutant.)

Round 2 proofs (measured at `63d094e35e89b26de498b77bd787c35f2e4a1e0b`; `wood_fuel.py` and `debugger.py` unchanged in Round 3):
- `wood_fuel.py:247 LINE_REVERT`, `wood_fuel.py:476 LINE_REVERT`: `PROOF ... killed by tests/dst_checks.py`
- Hand-reverts at `wood_fuel.py:381`, `wood_fuel.py:406`, `wood_fuel.py:286`, `debugger.py:584`, `debugger.py:735`, `debugger.py:335`, `debugger.py:337`: all exited `1` with `AssertionError` under `HASTUB_TZ=Europe/Stockholm`.

Round 1 proofs (measured at `399b9f36002ab060fbc98b5850939b7602af87e9`):
- `replay_doc.py:121`, `dhw_approach.py:148`, `dhw_approach.py:165`, `drift.py:155`, `pump_arbiter.py:1515`.

## Null control

Round 3 (`20cea834fafcce6cf4778277e9774a741d521d65`):
- `tools/audit/seat/features_block.py` thermal-learning block includes `a well-formed thermal-learning payload loads every key (null control)`: failed pre-fix (`63d094e35e`, `3 of 8 FEATURES BLOCK FAILED`), passed post-fix (`ALL 8 FEATURES BLOCK PASSED`, `T2_RC=0`).
- `tools/audit/seat/features_block.py` `manual_plan` awareness block checks all four awareness directions (`aware into aware`, `aware into naive`, `naive into aware`, `naive into naive` identity): failed pre-fix (`63d094e35e`, `1 of 1 FEATURES BLOCK FAILED`), passed post-fix (`ALL 1 FEATURES BLOCK PASSED`, `MP_RC=0`).
- `plan_step.covering_index` numeric epoch and homogeneous/DST parity check against the Round 2 list-allocating implementation: `covering_index parity OK (999 cases)`.
- `tests/dst_checks.py`: `null control: plain non-DST dhw_approach and in-range stored_instant agree` (`ok`); numeric epoch `plan_step.covering_index([0.0, 900.0], 1799.0, 3600.0) == 1` and `1800.0 -> None` (`ok`).

Round 2 finder null controls (measured at `63d094e35e89b26de498b77bd787c35f2e4a1e0b`; not re-run in Round 3 because only `coordinator.py:464`, `drift.py:153-157`, and `plan_step.py:71-87` changed):
- `away_return_overflow.py`, `instant_overflow.py`, `pv_forecast_overflow.py`, `manual_plan_overflow_restore.py`, `night_number_inf.py`, `slab_overflow.py`, `wood_nonfinite.py`, `M8-D_elapsed.py`, `M8-D_step_walk.py`, `M8-D_stored_instant.py`, `p7_approach_dst.py`.

## Figures

Round 3 measurements at `20cea834fafcce6cf4778277e9774a741d521d65`:
- Pre-fix `tools/audit/seat/features_block.py` at `63d094e35e89b26de498b77bd787c35f2e4a1e0b`:
  - Thermal-learning block (`# Every learned key, well formed.` .. `_t2_store_boom =`): `3 of 8 FEATURES BLOCK FAILED` (`T2_RC=1`).
  - `manual_plan` awareness block (`# -- manual_plan: parsing an override` .. `_g8_mp_parse =`): `1 of 1 FEATURES BLOCK FAILED` (`MP_RC=1`).
- Post-fix `tools/audit/seat/features_block.py` at `20cea834fafcce6cf4778277e9774a741d521d65`:
  - Thermal-learning block: `ALL 8 FEATURES BLOCK PASSED` (`T2_RC=0`).
  - `manual_plan` awareness block: `ALL 1 FEATURES BLOCK PASSED` (`MP_RC=0`).
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`: `ALL 159 DST / QUARTER-GRID CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`functions_cc_over_15 25 <= 25`, `functions_cc_over_25 6 <= 6`, `import_cycle_modules 0 <= 0`, `in_function_copies 10 <= 10`, `max_cc 44 <= 44`, `max_class_loc 7440 <= 7440`, `max_method_loc 361 <= 361`, `methods_over_150 13 <= 13`, `methods_over_200 6 <= 6`, `module_excess_loc 21575 <= 21575`, `name_kept_members 37 <= 37`, `seam_cut_total 412 <= 412`, `unloaded_package_imports 0 <= 0`).
- `python3 tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`: `claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok` (`ENV_DRIFT_RC=0`).
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: `ALL 159 manual plan checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: `ALL 282 BLOCK DUTY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (`CLOSURE_RC=0`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: 89 unpinned site(s) the diff adds -- a warning; the body owes each a line under ## Unpinned sites`; `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)` (`CI_PREDICT_RC=0`).
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 585 line(s) added since 8178ae9f363a judged, 0 refused` (`REF_PRIVACY_RC=0`).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519`).
- `git merge-tree --write-tree origin/main HEAD`: `e1ccae602572172fb41db8419865f86111543269` (`MERGE_TREE_RC=0`).
- AST check on `plan_step.py`: `bisect_right - 1 counts: {('plan_step.py', 'covering_index'): 1}` (matches `tests/entities.py` `_R10_COVERING_ALLOWED`).
- Microbenchmark on 96 `Europe/Stockholm` quarter-hour steps (10000 calls, `covering_index` before vs after `key=utc_instant`): `old=0.6184s new=0.0759s speedup=8.14x`. Numeric `bisect_right(starts, now)` vs `bisect_right(starts, now, key=None)` (50000 calls on 96 floats): `plain=0.0095s key_none=0.0120s`.
- Parity check over `Europe/Stockholm` autumn fold, spring gap, empty, singleton, and numeric epoch sequences: `covering_index parity OK (999 cases)`.
- Note on `tests/features.py`: full script execution timed out at 600 s on this host (recorded baseline in `mutant_run.py`: `1437s`); the two affected blocks covering all four Round 2 failing checks were verified via `tools/audit/seat/features_block.py` above, leaving full `tests/features.py` to CI.

Round 2 measurements retained from `63d094e35e89b26de498b77bd787c35f2e4a1e0b`:
- All 13 finder harnesses re-executed cleanly at `63d094e35e89b26de498b77bd787c35f2e4a1e0b`; `tests/debug_collect.py` (`ALL 200`), `tests/wood_advisor.py` (`ALL 28`), `tests/open_meteo.py` (`ALL`), `tests/validate.py` (`NO ISSUES`), `tests/guard_pins.py` (exit `0`), `tests/class_ratchet.py` (`failed=0`).

## Unpinned sites

All 89 added sites sit under `custom_components/heatpump_optimizer/` and are left for `mutation-autofix` to pin afresh after stale pins were deleted in Rounds 1-2:
- `custom_components/heatpump_optimizer/accuracy.py:243 GUARD_OFF: if start is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:245 RETURN_DEL: return {"day": day, **promise, "measured": measured_since(se` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:535 GUARD_OFF: if when is None or when.tzinfo is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:635 BOOLOP: if (start is None or start.tzinfo is None or not (np.isfinit` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:635 CMP_BOUND: if (start is None or start.tzinfo is None or not (np.isfinit` — `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:296 CMP_BOUND: if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.` — `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:296 GUARD_OFF: if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:464 RETURN_DEL: return stored_instant(raw, naive_zone=None)` — `mutation-autofix`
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
- `custom_components/heatpump_optimizer/drift.py:162 RETURN_DEL: return result` — `mutation-autofix`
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
- `custom_components/heatpump_optimizer/plan_step.py:76 CMP_BOUND: if i + 1 < len(starts):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:76 GUARD_OFF: if i + 1 < len(starts):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:84 CMP_BOUND: if i > 0` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:87 CMP_BOUND: return i if point < last_k + span else None` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:87 RETURN_DEL: return i if point < last_k + span else None` — `mutation-autofix`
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

- `mutation` (unpinned mutation sites): 89 added sites under `custom_components/heatpump_optimizer/` listed above for `mutation-autofix`.
- `tests / mutation` at 20cea834fafc: red by construction on the 89 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
