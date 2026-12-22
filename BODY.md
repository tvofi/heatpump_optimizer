Closes #4497
Closes #4569
Closes #4703
Closes #4711
Closes #4712
Closes #4767

Routes persisted/external instant decoding, naive-to-aware timestamp comparison, and zoned-clock elapsed/shift/bisect arithmetic through `custom_components/heatpump_optimizer/drift.py` (ADR-R12-001), bounds `OverflowError` on representable-but-huge inputs, registers `stored_instant_decode` and `elapsed_seconds_owner` in `tests/entities.py` P2 owners block, lowers `P1` in `dev/audit/config/class_ratchet.json` (`51 -> 39`), and records improved structure budgets (`tests/structure_budgets.json`).

## Re-cut

Round 4 merges `origin/main` (`321b384aaaa8dd2936f530dabf43afe4ca633abe`) onto PR #4808 (`fc3039a74489a949119128438417e1194bdc3616`), repairs the blocking failures from `tests / fast (3.14, 3/4)` and `tests / fast (3.14, 4/4)`, removes a redundant guard in `wood_fuel.py`, and extends `tests/dst_checks.py`:
- `custom_components/heatpump_optimizer/coordinator.py` (`_stored_isoformat`): pass `naive_zone=None` to `stored_instant(raw, naive_zone=None)` so naive ISO strings remain naive datetimes (preserving existing thermal-learning loader behavior) while keeping whitespace stripping and UTC `OverflowError` rejection.
- `custom_components/heatpump_optimizer/drift.py` (`stored_instant`): return `when` directly when `when.tzinfo is not None or naive_zone is None` (preserving naive-into-naive object identity for `manual_plan._coerce_awareness`), and probe `utc_instant(result)` for `OverflowError` only when `result.tzinfo not in (None, timezone.utc)` (avoiding no-op calls on naive/UTC stamps and avoiding an unkillable `BOOLOP` mutant).
- `custom_components/heatpump_optimizer/plan_step.py` (`covering_index`): replace `[utc_instant(s) for s in starts]` with `bisect_right(starts, point, key=utc_instant) - 1` and convert only the tail endpoints when computing last-step span, cutting `loop_calls` in `tests/cycle_lane.py` by ~5,455-5,545 calls/cycle and eliminating per-call list allocations.
- `custom_components/heatpump_optimizer/wood_fuel.py` (`wood_slots_to_kw`): remove the duplicate `if end_u <= start_u: continue` check already enforced by `if hours <= 0.0: continue`, deferring `utc_instant(start)`/`utc_instant(end)` until after the `hours <= 0.0` guard (removing two equivalent unpinned mutation sites).
- `tests/dst_checks.py`: pin `drift.stored_instant(naive, None) is naive`, `drift.comparable_ts(naive, naive) is naive`, `_stored_isoformat("2026-01-02T03:04:05", None)` staying naive, `_scan_wood_night` boundaries (`when == now` accepted, `when == horizon_end` skipped), and `_wood_slots_error` equal-instant cross-offset / reversed-fold rejections.

## Head

`3a047e1078cb39796cfa8a4d1c5147e36efe7a8b` (merge base `321b384aaaa8dd2936f530dabf43afe4ca633abe`).

## Mutation proof

- `PROOF custom_components/heatpump_optimizer/coordinator.py:467 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe --diff fc3039a744...69e0b79cc8` with `features_block.py` thermal-learning block).
- `PROOF custom_components/heatpump_optimizer/drift.py:153 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe --diff fc3039a744...69e0b79cc8` with `features_block.py` `manual_plan` awareness block).
- `PROOF custom_components/heatpump_optimizer/wood_fuel.py:375 STMT_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe --diff fc3039a744...69e0b79cc8` with `features_block.py` `wood_slots_to_kw` block).
- `drift.py:154 GUARD_OFF` (`if result.tzinfo not in (None, timezone.utc):` -> `if False:`): `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` exited `1` (`2 of 159 DST / QUARTER-GRID CHECKS FAILED`).
- `wood_fuel.py:286` (`<` -> `<=` on `when < now`): `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` exited `1` (`1 of 159 DST / QUARTER-GRID CHECKS FAILED`).
- `wood_fuel.py:286` (`>=` -> `>` on `when >= horizon_end`): `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` exited `1` (`1 of 159 DST / QUARTER-GRID CHECKS FAILED`).
- `wood_fuel.py:404` (`<=` -> `<` on `utc_instant(end) <= utc_instant(start)`): `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` exited `1` (`1 of 159 DST / QUARTER-GRID CHECKS FAILED`).
- `wood_fuel.py:370` (`liters <= 0.0` -> `liters < 0.0`): stayed `rc=0` against `tests/dst_checks.py` (only diverges if `liters == 0.0` is paired with an invalid `wood_type`).

## Null control

- At `fc3039a74489a949119128438417e1194bdc3616` merged with `321b384aaaa8dd2936f530dabf43afe4ca633abe` before the Round 4 code edits: `drift.stored_instant(naive, naive_zone=None) is naive` printed `False`, `manual_plan._coerce_awareness(naive, naive) is naive` printed `False`, `drift.comparable_ts(naive, naive) is naive` printed `False`, and `_stored_isoformat("2026-01-02T03:04:05", None)` returned `datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)`.
- At `69e0b79cc8` before the `plan_step.covering_index` fix: `tests/cycle_lane.py` exited `1` (`FAILED 5 of 25 checks`: `winter/1z/space loop_calls=16020`, `winter/1z/dhw loop_calls=16115`, `winter/2z/dhw loop_calls=16616`, `heavy_old/shoulder loop_calls=16107`, `winter/cycle loop_calls=16616`).
- `tests/dst_checks.py` includes `null control: plain non-DST dhw_approach and in-range stored_instant agree` (`ok`).

## Figures

- `tests/cycle_lane.py` (`419654201f`, `drift.py:154` guard simplified at `3a047e1078cb39796cfa8a4d1c5147e36efe7a8b` without changing `covering_index`): `ALL 25 checks PASSED` (`winter/1z/space loop_calls=10565`, limit `12932`; `winter/1z/dhw loop_calls=10660`, limit `13074`; `winter/2z/dhw loop_calls=11071`, limit `13606`; `heavy_old/shoulder loop_calls=10652`, limit `13064`; `winter/cycle loop_calls=11071`, limit `13606`).
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`: `ALL 159 DST / QUARTER-GRID CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16374`, `const_modules_over_50=4`, `coordinator_attrs=132`, `coordinator_multiassigned_attrs=99`, `coordinator_private_reach=0`, `dead_methods=0`, `dead_top_level_symbols=0`, `duplication_copies=3`, `functions_cc_over_15=25`, `functions_cc_over_25=6`, `import_cycle_modules=0`, `in_function_copies=10`, `max_cc=44`, `max_class_loc=7425`, `max_method_loc=361`, `methods_over_150=13`, `methods_over_200=6`, `module_excess_loc=21510`, `name_kept_members=35`, `seam_cut_total=412`, `unloaded_package_imports=0`).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 321b384aaaa8dd2936f530dabf43afe4ca633abe`: `claims hygiene: 321b384aaaa8dd2936f530dabf43afe4ca633abe ok`.
- `node tests/card_drift.mjs 321b384aaaa8dd2936f530dabf43afe4ca633abe`: `card_drift: identical in all 50 states`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `34 file(s) with a push site, 13 guarded, 599 line(s) added since 321b384aaaa8 judged, 0 refused`.
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py` (`69e0b79cc8`): thermal-learning block `ALL 8 FEATURES BLOCK PASSED`; `manual_plan` awareness block `ALL 1 FEATURES BLOCK PASSED`; `wood_slots_to_kw` block `ALL 2 FEATURES BLOCK PASSED`.
- Scoped scripts run at `69e0b79cc8` (unchanged logic at `3a047e1078cb39796cfa8a4d1c5147e36efe7a8b`): `tests/assistant.py` (174), `tests/backtest.py` (25), `tests/block_duty.py` (282), `tests/boost_duration.py` (72), `tests/card.mjs` (all), `tests/closure.py selftest` (137), `tests/config_flow_steps.py` (1041), `tests/debug_collect.py` (200), `tests/deployment_shape.py` (all), `tests/doc_claims.py` (476), `tests/edge.py` (all), `tests/features_actuation.py` (207), `tests/features_cycle.py` (3), `tests/features_dhw.py` (29), `tests/features_inputs.py` (169), `tests/features_model.py` (332), `tests/features_surface.py` (842), `tests/finite_boundary.py` (138), `tests/guard_pins.py` (614), `tests/manual_plan.py` (159), `tests/open_meteo.py` (all), `tests/plan_view.py` (all), `tests/solar_alignment.py` (all), `tests/typing_ruler.py` (12), `tests/validate.py` (NO ISSUES), `tests/wood_advisor.py` (28), `tests/arch_score_head.py` (18), `tests/case_select.py --self-test` (89).
- Unpinned sites at `3a047e1078cb39796cfa8a4d1c5147e36efe7a8b` (`tests/mutation_table.py` vs `321b384aaaa8dd2936f530dabf43afe4ca633abe`): `HEAD=738`, `BASE=654`, `ADDED=93`, `max_unpinned_sites=779` (`tools/pr/ci_predict.py --only mutation --base 321b384aaaa8dd2936f530dabf43afe4ca633abe` prints `89` line-grouped entries).

## Architecture score

`python3 tools/audit/archscore/score.py --diff 321b384aaaa8dd2936f530dabf43afe4ca633abe`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2515 -> 2514 +0.0006`).

## Unpinned sites

- `custom_components/heatpump_optimizer/accuracy.py:243 GUARD_OFF: if start is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:245 RETURN_DEL: return {"day": day, **promise, "measured": measured_since(se` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:535 GUARD_OFF: if when is None or when.tzinfo is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:635 BOOLOP: if (start is None or start.tzinfo is None or not (np.isfinit` — `mutation-autofix`
- `custom_components/heatpump_optimizer/accuracy.py:635 CMP_BOUND: if (start is None or start.tzinfo is None or not (np.isfinit` — `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:296 CMP_BOUND: if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.` — `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:296 GUARD_OFF: if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:467 RETURN_DEL: return stored_instant(raw, naive_zone=None)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:894 GUARD_OFF: if last is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9018 GUARD_OFF: if when is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9020 CMP_BOUND: if utc_elapsed_seconds(when, cutoff) >= 0.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9020 GUARD_OFF: if utc_elapsed_seconds(when, cutoff) >= 0.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 BOOLOP: if at is not None and utc_instant(minute) <= utc_instant(at)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 CMP_BOUND: if at is not None and utc_instant(minute) <= utc_instant(at)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 GUARD_OFF: if at is not None and utc_instant(minute) <= utc_instant(at)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:365 RETURN_DEL: return start, utc_shift(start, TRACE_EVERY * (block["n"] - 1` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:584 CLAMP_DROP: end = now if started_at is None else min(now, utc_shift(star` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:586 CLAMP_DROP: return (start if started_at is None else max(start, started_` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:586 RETURN_DEL: return (start if started_at is None else max(start, started_` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:735 CLAMP_DROP: max(start, utc_shift(end, -span), key=utc_instant) for span` — `mutation-autofix`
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
- `custom_components/heatpump_optimizer/drift.py:154 GUARD_OFF: if result.tzinfo not in (None, timezone.utc):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:159 RETURN_DEL: return result` — `mutation-autofix`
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
- `custom_components/heatpump_optimizer/plan_step.py:72 GUARD_OFF: if is_dt:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:80 CMP_BOUND: if i + 1 < len(starts):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:80 GUARD_OFF: if i + 1 < len(starts):` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:86 CMP_BOUND: span = (last_k - (utc_instant(starts[i - 1]) if is_dt else s` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:87 CMP_BOUND: return i if point < last_k + span else None` — `mutation-autofix`
- `custom_components/heatpump_optimizer/plan_step.py:87 RETURN_DEL: return i if point < last_k + span else None` — `mutation-autofix`
- `custom_components/heatpump_optimizer/price_tiles.py:149 CMP_BOUND*2: if 0.0 <= utc_elapsed_seconds(now, turn.steady_taken) < STEA` — `mutation-autofix`
- `custom_components/heatpump_optimizer/price_tiles.py:149 GUARD_OFF: if 0.0 <= utc_elapsed_seconds(now, turn.steady_taken) < STEA` — `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1486 CMP_BOUND: if utc_elapsed_seconds(now, held.dhw_since) <= cap * 60.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1486 GUARD_OFF: if utc_elapsed_seconds(now, held.dhw_since) <= cap * 60.0:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/slab_seed.py:136 GUARD_OFF: if not isinstance(raw_at, str) or (at := stored_instant(raw_` — `mutation-autofix`
- `custom_components/heatpump_optimizer/snapshots.py:97 CMP_BOUND: return utc_elapsed_seconds(now, last) >= SNAPSHOT_INTERVAL_D` — `mutation-autofix`
- `custom_components/heatpump_optimizer/snapshots.py:97 RETURN_DEL: return utc_elapsed_seconds(now, last) >= SNAPSHOT_INTERVAL_D` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:201 CMP_BOUND: if utc_elapsed_seconds(nxt, now) >= MIN_RUN.total_seconds()` — `mutation-autofix`
- `custom_components/heatpump_optimizer/supply_hold.py:201 GUARD_OFF: if utc_elapsed_seconds(nxt, now) >= MIN_RUN.total_seconds()` — `mutation-autofix`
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
- `custom_components/heatpump_optimizer/wood_fuel.py:379 BOOLOP: if ts_u < end_u and ts_u + step > start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:379 CMP_BOUND*2: if ts_u < end_u and ts_u + step > start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:379 GUARD_OFF: if ts_u < end_u and ts_u + step > start_u:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:404 CMP_BOUND*2: if liters <= 0.0 or start is None or end is None or utc_inst` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:404 GUARD_OFF: if liters <= 0.0 or start is None or end is None or utc_inst` — `mutation-autofix`

## Red checks

- `tests / fast (3.14, 3/4)` (at `fc3039a744`): failed 4 `tests/features.py` checks (`_stored_isoformat` returning UTC-aware instead of naive, and `drift.stored_instant` breaking naive-into-naive object identity). Fixed in `coordinator.py:467` and `drift.py:153`. Cheaper detector: `tools/audit/seat/features_block.py` runs both blocks in seconds (0 s standing CI cost). Note: local `tests/features.py` full run hit the 10-minute command cap at line 33,080 (0 `FAIL` lines) and `tests/harness_headers.py` failed 1 of 112 checks on local CPU headroom (`sysid_estimator_frontier.py cpu=279.7s against 240s`, untouched by this diff); CI shard `3/4` re-verifies the full script.
- `tests / fast (3.14, 4/4)` (at `fc3039a744`): `tests/cycle_lane.py` failed 5/25 checks (`loop_calls` `16020-16616` vs limit `12932-13606`) because `plan_step.covering_index` called `utc_instant` in an O(N) list comprehension (`5540.0/cyc`) and `drift.stored_instant` called `utc_instant` on naive/UTC datetimes (`636.0/cyc`). Fixed in `plan_step.py:71-87` and `drift.py:154-158`; `tests/cycle_lane.py` now passes `ALL 25 checks PASSED` (`10565-11071`). Cheaper detector: `tests/cycle_lane.py` itself (~4 min, already in Shard `4/4`).
- `tests / fast (3.14, 1/4)` (at `fc3039a744`): Shard `1/4` runs `tests/stress.py`, which was not run in full locally per the scoped-gate rule (`origin/main` updated `tests/stress.py` B4 retention checks; `tests/cycle_lane.py` reads `retained_b_per_cycle=19-57 B/cycle` against limit `512`). No cheaper detector replaces CI `tests/stress.py`; re-verified by CI Shard `1/4` on push.
- `tests / mutation` and `tests / mutation-autofix` (at `fc3039a744`): `tests/mutation_table.py` reports `HEAD=738 BASE=654 ADDED=93 max_unpinned_sites=779` (`89` line-grouped entries under `## Unpinned sites`). Round 4 keeps the single `hours <= 0.0` guard in `wood_slots_to_kw`, uses `result.tzinfo not in (None, timezone.utc)` in `drift.stored_instant`, and adds boundary assertions in `tests/dst_checks.py` killing `wood_fuel.py:286` (`<`/`>=`) and `wood_fuel.py:404` (`<=`). Once `tests / fast (3.14, 3/4)` (`tests/features.py`) is green, `mutation-autofix` pins all killed sites in CI; no cheaper local detector pins `tests/features.py`-killed sites without running the full suite.
- `tests / nightly-status`: non-required check outside `REPORTER_INPUTS`; not owed.
- `governance / wave-script` (local `ci_predict.py` only): `tools/policy/agreement_py.py` raised `git describe --tags --abbrev=0 --match v6.5.0` locally because the clone fetches with `--no-tags`. CI runs with full tags; `node tools/policy/agreement.mjs` reported `divergent=0 unregistered=0 dead=0`.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
