Closes #4497
Closes #4569
Closes #4703
Closes #4711
Closes #4712
Closes #4767

Routes persisted/external instant decoding, naive-to-aware timestamp comparison, and zoned-clock elapsed/shift/bisect arithmetic through `custom_components/heatpump_optimizer/drift.py` (ADR-R12-001), bounds `OverflowError` on representable-but-huge inputs, registers `stored_instant_decode` and `elapsed_seconds_owner` in `tests/entities.py` P2 owners block, lowers `P1` in `dev/audit/config/class_ratchet.json` (`51 -> 39`), and records improved structure budgets (`tests/structure_budgets.json`).

Round 4 (`9ebdf05108`) repairs the `cycle_lane.py` red: `loop_calls` was over its limit in all five scenarios because instants were converted once per row inside per-step lookups. No limit, record or check changed.
- `plan_step.covering_index`: bisects with `key=utc_instant`, so a lookup converts only the entries it touches. It converted the whole series on each call, and `_known_prices_for` calls it once per plan step (5540 of the added calls per cycle).
- `drift.stored_instant`: the range check compares against the UTC bounds instead of converting and catching `OverflowError` (636 calls).

`coordinator.py` is byte-identical to the prior head. Alternatives not taken: subtracting a UTC clock inline in `_current_humidity` saves 576 calls but is an elapsed reading outside `utc_elapsed_seconds`, which `tests/entities.py`'s `elapsed_seconds_owner` refuses; epoch seconds in `_known_prices_for` alone leaves every other datetime caller converting whole series; parsing in `comparable_ts` again would drop the remaining 636 calls but reopen the second parser #4712 closes.

Round 3 (`eacd060f7d`) merges `origin/main` (`c6dc0116ea`) to absorb the main test-gate/freeze/census fixes (`#4817`, `#4820`, `#4821`, `#4833`) and fixes the two `#4808`-caused regressions in `tests/features.py`:
- `custom_components/heatpump_optimizer/coordinator.py:467` (`_stored_isoformat`): pass `naive_zone=None` to `drift.stored_instant(raw, naive_zone=None)` so naive stored ISO timestamps (`last_heavy_snow`, `snow_accum_last`) stay naive as before (`datetime.fromisoformat`), fixing the three thermal-learning payload checks in `tests/features.py` (`53081`, `53115`, `53120`).
- `custom_components/heatpump_optimizer/drift.py:153-157` (`stored_instant`): avoid calling `when.replace(tzinfo=None)` when `when.tzinfo is not None or naive_zone is None`, preserving object identity for already-naive datetimes with `naive_zone=None` and fixing `manual_plan._coerce_awareness(naive_ref, naive_ref) is naive_ref` (`tests/features.py:60963`).
- `tests/dst_checks.py`: extend the non-DST null control check to assert `_stored_isoformat` preserves naive ISO strings (while keeping aware ISO aware) and `stored_instant(naive_dt, naive_zone=None) is naive_dt` (while `naive_zone=UTC` attaches UTC).

Round 2 (`63d094e35e`) repaired all five `class-open` DST wall-clock arithmetic findings (`#4711`, `#4767`) plus remaining bare wall-clock comparisons/shifts in `wood_fuel.py`, `plan_step.py`, and `debugger.py`. 21 stale mutation ledger pins went with it. Round 1 (`399b9f3600`) routed instant decoding, comparison, and DST arithmetic across the 24 seam modules through `drift.py`.

## Head

`9ebdf051082e30b99d598a249aa0d0d711052fc3` descends from the prior PR head `00390b6dae559d86c272ce0455fce7ca3bcee0be`; base `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`.

`00390b6dae559d86c272ce0455fce7ca3bcee0be` merges the authored code head `eacd060f7ddbb27fe0f207354427d4b124908cd0` and then adds one commit containing only this PR's own row, `dev/programme/delivery/4808.md`.

`d32e447c2c7c500d17d973175c5dd0f7237dbc85` merges the authored code head `eacd060f7ddbb27fe0f207354427d4b124908cd0` and then adds one commit containing only this PR's own row, `dev/programme/delivery/4808.md`.

`705c9d785c32f2433d4cc06d0667a369a4442804` merges the authored code head `eacd060f7ddbb27fe0f207354427d4b124908cd0` and then adds one commit containing only this PR's own row, `dev/programme/delivery/4808.md`.

`eacd060f7ddbb27fe0f207354427d4b124908cd0` (base `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`, prior PR head `fc3039a74489a949119128438417e1194bdc3616`, Round 2 `63d094e35e89b26de498b77bd787c35f2e4a1e0b`, Round 1 `399b9f36002ab060fbc98b5850939b7602af87e9`).

## Mutation proof

Round 4, `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` as the check:
- `mutant_run.py --probe --diff 00390b6dae559d86c272ce0455fce7ca3bcee0be...HEAD --spec` with two hand mutants: `eager-series-conversion` (`covering_index` converts the whole series again, this round's fix reverted) and `range-check-max-exclusive` (`<= _UTC_MAX` to `<`):
  - `PROOF eager-series-conversion: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF range-check-max-exclusive: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit`

Round 3 targeted mutation proofs (all three mutants killed by the new assertions):
- `coordinator._stored_isoformat` reverted to `stored_instant(raw)` (default UTC): killed (`AssertionError: naive not preserved: datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)`).
- `drift.stored_instant` reverted to always calling `when.replace(tzinfo=naive_zone)`: killed (`AssertionError: identity broken for naive + naive_zone=None`).
- `manual_plan._coerce_awareness(nref, nref) is nref` under reverted `stored_instant`: killed (`AssertionError`).

Round 2 `mutant_run.py --probe --diff 399b9f3600...63d094e35e --cmd 'env HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py'`:
- `wood_fuel.py:247 LINE_REVERT`: killed by `tests/dst_checks.py`.
- `wood_fuel.py:476 LINE_REVERT`: killed by `tests/dst_checks.py`.
- `plan_step.py:85 LINE_REVERT`: killed by `tests/dst_checks.py`.
- Hand-reverts on `wood_fuel.py:381`, `wood_fuel.py:406`, `wood_fuel.py:286`, `debugger.py:584`, `debugger.py:735`: all exited `1` with `AssertionError` under `HASTUB_TZ=Europe/Stockholm`.

## Null control

- Round 4: `tests/cycle_lane.py` with only this round's production change absent (the prior PR head) fails the same five `loop_calls` checks and no other; at the merge base and at this head all 25 pass. Readings under `## Figures`.
- Round 4 behaviour parity, prior head against this head on a generated corpus: `stored_instant` and `comparable_ts` 65664 comparisons (nine zones, both folds, both ends of datetime's range, string and datetime input; 2920 rejected by both), 0 mismatches; `covering_index` 120000 lookups (autumn and spring nights, naive, mixed and zoned, epoch seconds), 0 mismatches.
- Round 3:
  - `_stored_isoformat("2026-01-02T03:04:05", None)` returns naive `datetime(2026, 1, 2, 3, 4, 5)` (`tzinfo is None`), while aware `_stored_isoformat("2026-01-02T03:04:05+00:00", None)` keeps `tzinfo is timezone.utc`, `None` returns `kept`, `"not-a-date"` and `"0001-01-01T00:00:00+05:00"` return `None`.
  - `drift.stored_instant(nref, naive_zone=None) is nref`, while `drift.stored_instant(nref, timezone.utc).tzinfo is timezone.utc` and default `drift.stored_instant(nref).tzinfo is timezone.utc`.
  - `manual_plan._coerce_awareness`: all four directions (`aware into naive`, `naive into aware`, `aware into aware is ref`, `naive into naive is nref`) pass.
- Round 3 targeted local verification:
  - `tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED` (resolves `coordinator.py:5993 room_record.identifiability_report` after merging `origin/main`).
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (every metric at or below budget).
  - Direct checks for `tests/features.py:53081/53115/53120` and `tests/features.py:60963`: PASS.
  - `tests/dst_checks.py` on Linux CI `fast (3.14, 3/4)` at `fc3039a744`: `ALL 159 DST / QUARTER-GRID CHECKS PASSED`. (Locally on macOS under heavy host load, 8 of 159 failed; the final 10 kernel-time checks including the new Round 3 null control all printed `ok`.)
- Round 1/2: plain non-DST `dhw_approach` interval and in-range `stored_instant` agree.

## Figures

Round 4, `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`, `loop_calls` per cycle (solves and yields equal at all three, payload within one byte):

| scenario | merge base `c6dc0116ea` | prior head `00390b6dae` | this head | limit |
|---|---|---|---|---|
| winter/1z/space | 8625 | 16020 | 10565 | 12932 |
| winter/1z/dhw | 8720 | 16115 | 10660 | 13074 |
| winter/2z/dhw | 9076 | 16616 | 11071 | 13606 |
| heavy_old/shoulder | 8713 | 16107 | 10652 | 13064 |
| winter/cycle | 9076 | 16616 | 11071 | 13606 |

What remains above the merge base in `winter/1z/space` (per-function counts of the lane's own profile hook): 721 bisection conversions in `covering_index`, 636 `comparable_ts` to `stored_instant` calls (the one shared parser of #4712), 576 in `_current_humidity` through `utc_elapsed_seconds` (the owner #4711 registers), 7 others.
- `python3 tools/audit/archscore/score.py --diff 00390b6d`: `Architecture score: dS +0.0000 NULL`
- `python3 tests/mutation_table.py --pin-killed --base 00390b6d --scripts tests/debug_collect.py,tests/guard_pins.py`: `PIN KILLED: 9 pinned, 0 left unpinned` (run at `19ec285915`; no pinned line changed since)
- Every script `tests/closure.py select` names for this diff, plus `tests/dst_checks.py` (`HASTUB_TZ=Europe/Stockholm`): exit 0 at this head, `GOLDEN_MODE=drift` against `c6dc0116ea`; `tests/dst_checks.py` `ALL 161 DST / QUARTER-GRID CHECKS PASSED`. Run script by script, not as one `tests/run.sh`.

Earlier rounds:

Finder harnesses re-executed at baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and head `399b9f36002ab060fbc98b5850939b7602af87e9` (sources exported from `refs/heads/r12pre/find/D1-k3`, `refs/heads/r12pre/find/D7-k3`, `refs/heads/r12pre/find/D14-k2` into `$EXPORT`):
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/pa0/away_return_overflow.py`, sha1 `bbbf7619771a2ef4da664884f3ff087cbb5d8b81`): `service_admits` `1 -> 0`, `overflow_cycles` `5 of 5 -> 0 of 5`, `restored_overflow_cycles` `5 of 5 -> 0 of 5`, `boost_restore_overflow` `1 of 1 -> 0 of 1`
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/ex1/instant_overflow.py`, sha1 `a19d760391d5620d5bcef258ae329a2b07f571e5`): `escapes[snow]` `3 of 3 -> 0 of 3`, `solves_completed[snow]` `0 of 3 -> 3 of 3`, `escapes[outage]` `3 of 3 -> 0 of 3`, `escapes[manual]` `3 of 3 -> 0 of 3`, `manual_record_cleared` `0 (0 of 3) -> 1 (3 of 3)`
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/ex3/pv_forecast_overflow.py`, sha1 `2467caf1e32c70f2bd470e863a6a4aacda419358`): `plans_lost` `2 arms -> 0 arms`
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/ex3/manual_plan_overflow_restore.py`, sha1 `c34b9d1cb6ce6960072144db14d9c5c78c35f362`): `restore_escapes` `2 restarts -> 0 restarts`, `doc_kept` `1 documents -> 0 documents`
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/ex3/night_number_inf.py`, sha1 `dbdd42813e392dc3884feb1a5f86b1c9c1d51933`): `hold_escapes_inf` `1 calls -> 0 calls`, `hold_escapes_neg_inf` `1 calls -> 0 calls`
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/ex4/slab_overflow.py`, sha1 `3fa4ed1929788716e5c2e7027f0aa651923dfd9d`): `failed_cycles_floor_arm` `3 cycles -> 0 cycles`, `manual_plan_raised_edge` `2 calls -> 0 calls`
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/ex4/wood_nonfinite.py`, sha1 `0ce71a5996d90652ae2d9af1957556542e834581`): `raised` `1 arms -> 0 arms` (`start_floor` now returns `error:invalid_wood_slots`); `nonfinite_answers=2 arms` (`price_nan`/`price_inf`) is outside #4497's parser overflow seam
- #4497 (`$EXPORT/d1/dev/audit/rounds/round12pre/D1/k3/pa1/overflow_instants.py`, sha1 `58c6d18dff3730a57c2d5cced04d7089e83fe088`): `escaped_seams` `3 seams -> 0 seams`
- #4569 (`$EXPORT/d14/p7_approach_dst.py`, sha1 `3604f838413523765212c9435154dffbc2acdbaf`): `err_spring` `60.0 -> 0.0 min`, `err_autumn` `-15.0 -> 0.0 min`, `stamp_err_autumn` `60.0 -> 0.0 min`
- #4703 / #4712 / #4497 (`$EXPORT/d7/harness/M8-B_parse_agreement.py`, sha1 `38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60`): `disagreements` `40 -> 35 cells`; `num_text` (`pump_arbiter._observed[night]`) `4 -> 0`; `instant` (`coordinator._stored_isoformat`) `3 -> 2` (the 2 remaining are non-`str` `datetime` probes where `_stored_isoformat(raw, kept)` returns `kept` by contract); `comparable` `3 -> 3` (`manual_plan._parse_dt` and `wood_fuel._as_dt` now delegate to `drift.comparable_ts` passing `naive_zone=reference.tzinfo`, and `manual_plan` passes `local_fn=utc_instant`, preserving tested local wall-clock input handling in `tests/manual_plan.py` and `tests/dst_checks.py`)
- #4711 (`$EXPORT/d7/harness/M8-D_elapsed.py`, sha1 `889431f7a21d58271f7648c2fa913431dffb5eef`): `disagreements` `8 -> 0 probes`, `seams_enumerated` `26 -> 6 inline_readings`; remaining 6 (`dhw_schedule.py:668,669`, `ledger.py:204`, `open_meteo.py:155,230,232`) operate on UTC timestamps
- #4711 (`$EXPORT/d7/harness/M8-D_step_walk.py`, sha1 `2de9adb8b889d13cde0450e60dc298364d4b43b2`): `disagreements` `135 -> 0 steps`, `seams_enumerated` `38 -> 29 shifts`; remaining 29 are calendar `date` math, already-UTC shifts (`dt_util.utcnow` / `dt_util.as_utc` / `tariff.py:686`), `store.py:170` (`R12-SEAM-store`), intentional local wall-clock slot/hour calculations (`tariff.py:98`, `sysid.py:1567`, `optimizer.py:6443`, `coordinator.py:4442,8770`), and `timedelta + timedelta` (`boost.py:228`)
- #4712 (`$EXPORT/d7/harness/M8-D_stored_instant.py`, sha1 `08f552df4dae4f374c2bb82394f60aff61fea085`): `disagreements` `4 -> 2 probes` (`replay_doc._pv_time` `0`, `coordinator._stored_isoformat` `0`, `accuracy._stored_promise` `3 -> 2` — the 2 remaining are naive and date-only leaves intentionally refused by UX-6 in `tests/features.py`); `seams_enumerated` `18 -> 5 parses` (`price_model.py:511,610,817`, `replay_doc.py:114`, `store.py:165` owned by `R12-SEAM-store` #4481)
- #4767 (R12-P7 roll-up, ADR-R12-029): no P7 enumerator exists in `tools/audit/classes/`; closes on member fixes (#4711, #4569) and the `M8-D_elapsed.py` / `M8-D_step_walk.py` / AST sweep (`elapsed_seconds_owner` in `tests/entities.py`: 8 hits, 1 owner, 7 UTC-only dispositions, 0 unexpected)

Verification & ratchets:
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py --record`: `class_excess_loc 16437 -> 16436`, `max_class_loc 7443 -> 7440`, `module_excess_loc 21584 -> 21575`, `seam_cut_total 416 -> 412`
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `PYTHONPATH=tests/hastub python3 tests/validate.py`: `NO ISSUES`
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (`P1` lowered `51 -> 39`, `P2` `33`)
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`: `ALL 153 DST / QUARTER-GRID CHECKS PASSED` (baseline failing-first: 9/9 new checks failed before the fix)
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED` (baseline failing-first: `OverflowError: date value out of range`)
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 28 wood-advisor checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/open_meteo.py`: `ALL OPEN-METEO CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: `ALL 159 manual plan checks PASSED`
- `tests/entities.py` P2 rule check (new entries): `stored_instant_decode: hits=6 unexpected=[] stale=[] missing_owner=[]`; `elapsed_seconds_owner: hits=8 unexpected=[] stale=[] missing_owner=[]`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-seam-kernel-time --commits HEAD --over 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `REF_PRIVACY_OK`

## Unpinned sites

Round 4 sites (`mutation_table.py --pin-killed --base 00390b6dae559d86c272ce0455fce7ca3bcee0be`): all nine added sites are pinned at this head, killed by `tests/guard_pins.py` or `tests/debug_collect.py`; `PIN KILLED: 9 pinned, 0 left unpinned`.

Sites this round removes, for merging shard results measured at `00390b6dae` (drop these; every other site keeps its anchor): `plan_step.py:covering_index` `RETURN_DEL 380ff848`, `CMP_BOUND 380ff848`, `CMP_BOUND 88d7ebaf`, `GUARD_OFF 88d7ebaf`, `CMP_BOUND b52c468c`, `GUARD_OFF 6908e8e2`. Their six rows are gone from the list below, whose line numbers are those of earlier heads.

`drift.py` rows below carry this head's line numbers.

All 63 added sites sit under `custom_components/heatpump_optimizer/` and are left for `mutation-autofix` to pin afresh after the 64 stale pins were deleted:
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
- `custom_components/heatpump_optimizer/debugger.py:817 CMP_BOUND: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:817 GUARD_OFF: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:855 CMP_BOUND: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:855 GUARD_OFF: if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:859 CMP_BOUND: if last is None or utc_elapsed_seconds(now, last) >= SNAPSHO` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:859 GUARD_OFF: if last is None or utc_elapsed_seconds(now, last) >= SNAPSHO` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:863 CMP_BOUND: if self._saved_at is None or utc_elapsed_seconds(now, self._` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:863 GUARD_OFF: if self._saved_at is None or utc_elapsed_seconds(now, self._` — `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_approach.py:148 RETURN_DEL: return utc_shift(when, -timedelta(minutes=age_minutes))` — `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_approach.py:165 CLAMP_DROP: minutes = utc_elapsed_seconds(max(supply_at, tank_at, key=ut` — `mutation-autofix`
- `custom_components/heatpump_optimizer/disinfection.py:212 CMP_BOUND: if utc_elapsed_seconds(now, since) < DHW_DISINFECTION_LOST_M` — `mutation-autofix`
- `custom_components/heatpump_optimizer/disinfection.py:212 GUARD_OFF: if utc_elapsed_seconds(now, since) < DHW_DISINFECTION_LOST_M` — `mutation-autofix`
- `custom_components/heatpump_optimizer/draw_range.py:200 CMP_BOUND: steady = [p for p in passes if utc_elapsed_seconds(p.at, fir` — `mutation-autofix`
- `custom_components/heatpump_optimizer/draw_range.py:258 CMP_BOUND: utc_elapsed_seconds(rec.at, first.at) >= SEGMENT_MAX_MIN * 6` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:74 GUARD_OFF: if ts is None:` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:82 RETURN_DEL: return res` — `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:166 RETURN_DEL: return result` — `mutation-autofix`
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
- `custom_components/heatpump_optimizer/wood_fuel.py:269 CLAMP_DROP: return max(utc_shift(first_start, -timedelta(minutes=lead_mi` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:269 RETURN_DEL: return max(utc_shift(first_start, -timedelta(minutes=lead_mi` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:348 RETURN_DEL: return comparable_ts(raw, ref, naive_zone=ref.tzinfo)` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:467 RETURN_DEL: return stored_instant(raw, naive_zone=None)` — `mutation-autofix` (Round 3 edit)
- `custom_components/heatpump_optimizer/drift.py:155 BOOLOP: if when.tzinfo is not None or naive_zone is None` — `mutation-autofix` (Round 3 edit)
- `custom_components/heatpump_optimizer/coordinator.py:894 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9018 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9020 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9020 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 BOOLOP` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:335 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:365 RETURN_DEL` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:584 CLAMP_DROP` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:586 CLAMP_DROP` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:586 RETURN_DEL` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:735 CLAMP_DROP` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:818 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:818 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:856 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:856 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:860 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:860 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:864 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/debugger.py:864 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:254 BOOLOP` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:254 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:286 CMP_BOUND*2` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:286 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:370 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:370 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:373 CMP_BOUND` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:373 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:381 BOOLOP` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:381 CMP_BOUND*2` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:381 GUARD_OFF` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:406 CMP_BOUND*2` — `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:406 GUARD_OFF` — `mutation-autofix`

## Red checks

- `tests / fast (3.14, 4/4)` at `00390b6dae`: `tests/cycle_lane.py` 5 of 25, all `loop_calls`. Cause: rounds 1 and 2 moved the UTC conversion inside lookups that run per plan step and per forecast row, and no round ran the lane. The cheaper detector is `tests/cycle_lane.py` itself, which `GATE_SCOPE=auto` selects for this diff, run before the handoff. Countermeasure in the tree: `tests/dst_checks.py` now bounds the conversions one `covering_index` lookup may make. Fixed at this head.

Answers to every failing check on `fc3039a744` (run `50981663627`):
- `tests / fast (3.14, 1/4)`:
  - `tests/features_plan.py` (1/363, `#4167` two zones COP) and `tests/entities.py` (10/3250: `tests/features.py` freeze `R12-SEAM-learners-sysid` + R11 learner barrier `fabric_learning.py::fold_joint_heat_loss_and_gains`/`fold_house_heat_loss_step`): pre-existing reds from `#4807`/`#4812` on old base `a90b58985a`, resolved on `origin/main` by `6ae26353b0` (`#4807` `_hp_sim_cops`), `63bc85679a` (`#4820` freeze + R11 barrier), and `#4817` (`321b384aaa`); absorbed by merging `origin/main` (`c6dc0116ea`).
- `tests / fast (3.14, 3/4)`:
  - 4 of 6 `tests/features.py` failures were caused by `#4808`: 3 thermal-learning payload checks (`53081`, `53115`, `53120`) fixed by `coordinator.py:467` (`stored_instant(raw, naive_zone=None)`), and `manual_plan._coerce_awareness` identity check (`60963`) fixed by `drift.py:153-157`.
  - The other 2 (`caps_extra` envelope composition and `R9-P3` `fabric_learning.fold_joint_heat_loss_and_gains`) were pre-existing on `a90b58985a` and resolved by merging `origin/main` (`6149025f81` / `6ae26353b0` / `#4820`).
- `tests / fast (3.14, 4/4)`:
  - `tests/features_model.py` (2/323: `sysid._held_equilibrium` / `_held_state` / `thermal_model.combi_space_net_kw` census) and `tests/deployment_shape.py` (`coordinator.py:5993: fn does not resolve`): pre-existing on `a90b58985a`, resolved by merging `origin/main` (`6ae26353b0` and `coordinator.py:5999` naming `history`). Verified locally: `tests/deployment_shape.py` passes (`ALL DEPLOYMENT SHAPE CHECKS PASSED`).
- `tests / mutation` and `tests / mutation-autofix`:
  - `mutation` reported 750 unpinned sites vs 665 at `a90b58985a` (90 added sites listed under `## Unpinned sites`). `mutation-pins (1..12)` aborted with `skip-measure-failed` (`MUTATION TABLE INCONCLUSIVE`) because the baseline `tests/features_model.py` was already red on `a90b58985a`. With `origin/main` merged and the `#4808` `features.py` regressions fixed, `mutation-autofix` can measure and pin killed sites on CI (no manual pinning performed, per `ci-autofix.md`).
- `tests / nightly-status` (non-required):
  - Scheduled run `50938466784` (`2026-12-22T00:47:42+00:00`, head `c884bfa`) failed on `mutation-ledger (1..4)`, `mutation-ledger-plan`, `mutation-nightly`, and `slow`. Unrelated to `#4808`; owned by the main nightly lane.
- `gate`:
  - Aggregated the required reds above (`fast 1/4`, `fast 3/4`, `fast 4/4`, `mutation`).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

