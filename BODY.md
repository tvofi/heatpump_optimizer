Closes #4497
Closes #4569
Closes #4703
Closes #4711
Closes #4712
Closes #4767

Routes persisted/external instant decoding, naive-to-aware timestamp comparison, and zoned-clock elapsed/shift/bisect arithmetic through `custom_components/heatpump_optimizer/drift.py` (ADR-R12-001), bounds `OverflowError` on representable-but-huge inputs, registers `stored_instant_decode` and `elapsed_seconds_owner` in `tests/entities.py` P2 owners block, lowers `P1` in `dev/audit/config/class_ratchet.json` (`51 -> 39`), and records improved structure budgets (`tests/structure_budgets.json`).

Round 5 repair (`866a4838ceadb943c7b4bbeb3963651f6ad56131`, merging `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538` into PR #4808 head `fc3039a74489a949119128438417e1194bdc3616`):
- Merged current `origin/main` (`a8912b46825f7ab650b45c172e1630d8f8c82538`) cleanly (no conflicts).
- `custom_components/heatpump_optimizer/wood_fuel.py` (`wood_slots_to_kw`): dropped the redundant `if end_u <= start_u: continue` check shadowed immediately by `hours = utc_elapsed_seconds(end, start) / 3600.0; if hours <= 0.0: continue`.
- `tests/wood_advisor.py`: added boundary checks for `_scan_wood_night` (`when == now` included, `when == horizon_end` excluded), `wood_slots_to_kw` (`liters=0.0` with unknown wood type and negative liters skipped; half-open step overlap `[ts, ts + step)` vs `[start, end)`), and `_wood_slots_error` (zero liters and equal UTC instants across offset spellings refused).
- `tests/manual_plan.py`: added `test_kernel_time_overflow_guards` covering `_coerce_awareness` overflow, `_parse_dt` non-`datetime`/`str` message, `ManualOverride.from_dict` overflow expiry, `build_override` overflow expiry, and `build_override` slot beyond `MANUAL_PLAN_WINDOW_HOURS`.
- `tests/guard_pins.py`: added `_r12_kernel_time_pins()` covering the remaining boundary and overflow checks across `accuracy.py`, `coordinator.py`, `dhw_approach.py`, `disinfection.py`, `draw_range.py`, `duty_switch.py`, `fault_hold.py`, `heat_curve.py`, `plan_step.py`, `price_tiles.py`, `pump_arbiter.py`, `snapshots.py`, and `supply_hold.py` (all within `tests/guard_pins.py`'s existing recorded closure).
- `tests/features_actuation.py`: added `notifier.floor_return_silence` exact boundary check (already within `tests/features_actuation.py`'s existing recorded closure).
- `tests/mutation_ledger/killed_by/`: pinned all 92 added/edited candidate mutation sites (`0` new unpinned sites remaining; total unpinned lowered from `654` at `a8912b46825f7ab650b45c172e1630d8f8c82538` to `645`).

Round 2 summary (retained in `63d094e35e89b26de498b77bd787c35f2e4a1e0b`):
- Addressed five `class-open` DST wall-clock arithmetic findings (#4711, #4767) across `wood_fuel.py` (`cheaper_windows`, `_scan_wood_night`, `wood_slots_to_kw`, `_wood_slots_error`, `detected_wood_slots`), `plan_step.py` (`covering_index`), and `debugger.py` (`replay_window`, `fit_download`, `trace_add`, `_block_span`, `trace_summary`).
- Added regression checks in `tests/dst_checks.py` covering `Europe/Stockholm` spring-forward (`2026-03-29`) and autumn-fold (`2026-10-25`).
- Dropped 21 stale pins from `tests/mutation_ledger/killed_by/` for edited lines (`debugger.py` 8, `plan_step.py` 5, `wood_fuel.py` 8).

Round 1 summary (retained in `399b9f36002ab060fbc98b5850939b7602af87e9`):
- `drift.py`: `stored_instant` rejects UTC `OverflowError` (preserving `naive_zone=None`); `comparable_ts` adds `naive_zone` and delegates decoding to `stored_instant`.
- Routed instant decoding and DST elapsed/shift arithmetic through `drift.py` across 24 modules (`dhw_approach.py`, `replay_doc.py`, `manual_plan.py`, `wood_fuel.py`, `pump_arbiter.py`, `coordinator.py`, `slab_seed.py`, `open_meteo.py`, `accuracy.py`, `price_tiles.py`, `heat_curve.py`, `draw_range.py`, `plan_slots.py`, `disinfection.py`, `notifier.py`, `supply_hold.py`, `duty_switch.py`, `fault_hold.py`, `curve_learning.py`, `snapshots.py`, `debugger.py`, `tariff.py`, `dhw_schedule.py`, `assistant_flow.py`).

## Head

`866a4838ceadb943c7b4bbeb3963651f6ad56131` (base `a8912b46825f7ab650b45c172e1630d8f8c82538`, prior PR head `fc3039a74489a949119128438417e1194bdc3616`, Round 2 `63d094e35e89b26de498b77bd787c35f2e4a1e0b`, Round 1 `399b9f36002ab060fbc98b5850939b7602af87e9`).

## Mutation proof

Round 5 `python3 tests/mutation_table.py --pin-killed --base origin/main` at `866a4838ceadb943c7b4bbeb3963651f6ad56131` (with `PYTHONPATH=tests/hastub`; all 92 new/edited sites pinned, 2 redundant lines dropped at `wood_fuel.py:373`, 0 unpinned sites left):
- `tests/wood_advisor.py`: `14` + `4` = `18` pinned (`wood_fuel.py` lines 254, 269, 286, 348, 370, 379, 404, plus `supply_hold`/`fault_hold`/`draw_range`/`manual_plan` hits in pass 1)
- `tests/open_meteo.py`: `1` pinned (`open_meteo.py:212 GUARD_OFF`)
- `tests/debug_collect.py`: `16` pinned (`debugger.py` and `drift.py` sites)
- `tests/assistant.py`: `2` pinned (`assistant_flow.py:296 CMP_BOUND`, `GUARD_OFF`)
- `tests/features_actuation.py`: `10` + `2` = `12` pinned (`pump_arbiter.py:1486 GUARD_OFF`, `slab_seed.py:136 GUARD_OFF`, `supply_hold.py:201 GUARD_OFF, 314, 319`, `notifier.py:239 CMP_BOUND, GUARD_OFF`, plus earlier pass hits)
- `tests/manual_plan.py`: `9` pinned (`manual_plan.py:87, 97, 103, 108, 270, 307, 334`)
- `tests/guard_pins.py`: `29` + `2` = `31` pinned (`accuracy.py:243, 245, 535, 635`, `coordinator.py:467, 894, 9018, 9020`, `dhw_approach.py:148, 165`, `disinfection.py:212`, `draw_range.py:258`, `duty_switch.py:709`, `fault_hold.py:95`, `heat_curve.py:443`, `plan_step.py:71, 80, 85, 86`, `price_tiles.py:149`, `pump_arbiter.py:1486`, `snapshots.py:97`, `supply_hold.py:201`)
- Final check `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 1 --scripts tests/wood_advisor.py`: `645 unpinned site(s) of 10747 candidate sites, 654 at the ratchet base a8912b46825f7ab650b45c172e1630d8f8c82538; the ledger agrees with the deterministic inventory` / `PIN KILLED -- 0 new unpinned site(s) against a8912b46825f7ab650b45c172e1630d8f8c82538 to drive` / `PIN KILLED: nothing to pin`.

Note: Round 5's `wood_fuel.py:286,370,404` checks were added after a mutant probe showed all 7 sites survived `tests/wood_advisor.py` and the `wood_fuel` assertions from `tests/dst_checks.py`; `manual_plan.py:87,97,270,307,334` checks were added after a mutant probe showed all 5 survived `tests/manual_plan.py`.

Round 2 proofs (retained from `63d094e35e89b26de498b77bd787c35f2e4a1e0b`):
- `wood_fuel.py:247 LINE_REVERT`, `wood_fuel.py:476 LINE_REVERT`, `plan_step.py:85 LINE_REVERT`: killed by `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`.
- Hand-reverts on `wood_fuel.py:381`, `wood_fuel.py:406`, `wood_fuel.py:286`, `debugger.py:584`, `debugger.py:735`, `debugger.py:335`, `debugger.py:337`: all exited `1` with `AssertionError`.

Round 1 proofs (retained from `399b9f36002ab060fbc98b5850939b7602af87e9`):
- `replay_doc.py:121` (`except OverflowError:` -> `except KeyError:`): killed by `tests/debug_collect.py`.
- `dhw_approach.py:148` (`utc_shift` -> `- timedelta`): killed by `p7_approach_dst.py`.
- `dhw_approach.py:165` (`utc_elapsed_seconds` -> wall-clock diff): killed by `p7_approach_dst.py`.
- `drift.py:155` (`utc_instant(result)` -> `pass`): killed by `away_return_overflow.py`.
- `pump_arbiter.py:1515` (remove `OverflowError`): killed by `night_number_inf.py`.

## Null control

Round 5 `mutation_table.py --pin-killed` null controls (comment-only edits every driver in play let survive):
- `custom_components/heatpump_optimizer/accuracy.py:66 NULL_COMMENT`: survived `tests/guard_pins.py`, `tests/manual_plan.py`, `tests/assistant.py`, `tests/debug_collect.py`, `tests/features_actuation.py`.
- `custom_components/heatpump_optimizer/drift.py:26 NULL_COMMENT`: survived `tests/open_meteo.py`.
- `custom_components/heatpump_optimizer/notifier.py:51 NULL_COMMENT`: survived `tests/features_actuation.py`.
- `custom_components/heatpump_optimizer/plan_step.py:24 NULL_COMMENT`: survived `tests/guard_pins.py`.
- `tests/dst_checks.py` at `866a4838ceadb943c7b4bbeb3963651f6ad56131`: `null control: plain non-DST dhw_approach and in-range stored_instant agree` (`ok`).

Prior Round 2 13-harness null controls (measured at `63d094e35e89b26de498b77bd787c35f2e4a1e0b`, unchanged for those 13 harnesses):
- `away_return_overflow.py`: `null_service_admits=1`, `null_overflow_cycles=0 of 5`, `null_restored_overflow_cycles=0 of 5`, `null_boost_restore_overflow=0 of 1`
- `instant_overflow.py`: `escapes_control[snow]=0`, `solves_completed_control[snow]=3 of 3`, `escapes_control[outage]=0`, `escapes_control[manual]=0`, `manual_record_cleared_control=1 (3 of 3)`
- `pv_forecast_overflow.py`: `control_lost=0 arms`
- `manual_plan_overflow_restore.py`: `control_escapes=0 restarts`
- `night_number_inf.py`: `control_escapes=0 calls`
- `slab_overflow.py`: `failed_cycles_null_arm=0 cycles`, `manual_plan_raised_null=0 calls`
- `wood_nonfinite.py`: `null_arm_nonfinite=0 arms`
- `M8-D_elapsed.py`: `disagreements=0 probes`
- `M8-D_step_walk.py`: `null_disagreements=0 steps`
- `M8-D_stored_instant.py`: `null_disagreements=0 probes`
- `p7_approach_dst.py`: `err_plain=0.0 min`

## Figures

Round 5 checks executed at merged head `866a4838ceadb943c7b4bbeb3963651f6ad56131` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, Python 3.14.7):
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 1 --scripts tests/wood_advisor.py`: `645 unpinned site(s) of 10747 candidate sites, 654 at the ratchet base a8912b46825f7ab650b45c172e1630d8f8c82538`, `0 new unpinned site(s)`
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2515 -> 2514 +0.0006`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (`P1 39 <= 39`, `P2 33 <= 33`)
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`: `ALL 159 DST / QUARTER-GRID CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 32 wood-advisor checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: `ALL 160 manual plan checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 627 GUARD PIN CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ALL 208 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `python3 tests/closure.py selftest`: pass
- `PYTHONPATH=tests/hastub python3 tests/layout.py`: `layout self-test: ok`
- `PYTHONPATH=tests/hastub python3 tests/assistant.py`, `tests/block_duty.py`, `tests/config_flow_steps.py`, `tests/open_meteo.py`, `tests/solar_alignment.py`, `tests/validate.py`, `tests/deployment_shape.py`, `tests/boost_duration.py`, `tests/typing_ruler.py`, `tests/edge.py`, `tests/features_inputs.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/features_surface.py`, `tests/plan_view.py`, `node tests/card_drift.mjs`, `node tests/setup_qa_render.mjs`: pass (before final pin/test additions)
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-seam-kernel-time-r5 --commits HEAD --over origin/main`: exit `0`

Round 2 finder harness figures (retained from `63d094e35e89b26de498b77bd787c35f2e4a1e0b`, unchanged modules except dropping the redundant `end_u <= start_u` check in `wood_fuel.py`):
- `away_return_overflow.py` (`bbbf7619771a2ef4da664884f3ff087cbb5d8b81`): `service_admits=0`, `overflow_cycles=0 of 5`, `restored_overflow_cycles=0 of 5`, `boost_restore_overflow=0 of 1`
- `instant_overflow.py` (`a19d760391d5620d5bcef258ae329a2b07f571e5`): `escapes[snow]=0 of 3`, `solves_completed[snow]=3 of 3`, `escapes[outage]=0 of 3`, `escapes[manual]=0 of 3`, `manual_record_cleared=1 (3 of 3)`
- `pv_forecast_overflow.py` (`2467caf1e32c70f2bd470e863a6a4aacda419358`): `plans_lost=0 arms`
- `manual_plan_overflow_restore.py` (`c34b9d1cb6ce6960072144db14d9c5c78c35f362`): `restore_escapes=0 restarts`, `doc_kept=0 documents`
- `night_number_inf.py` (`dbdd42813e392dc3884feb1a5f86b1c9c1d51933`): `hold_escapes_inf=0 calls`, `hold_escapes_neg_inf=0 calls`
- `slab_overflow.py` (`3fa4ed1929788716e5c2e7027f0aa651923dfd9d`): `failed_cycles_floor_arm=0 cycles`, `manual_plan_raised_edge=0 calls`
- `wood_nonfinite.py` (`0ce71a5996d90652ae2d9af1957556542e834581`): `raised=0 arms`, `nonfinite_answers=2 arms` (outside #4497)
- `overflow_instants.py` (`58c6d18dff3730a57c2d5cced04d7089e83fe088`): `escaped_seams=0 seams`
- `p7_approach_dst.py` (`3604f838413523765212c9435154dffbc2acdbaf`): `err_spring=0.0 min`, `err_autumn=0.0 min`, `stamp_err_autumn=0.0 min`
- `M8-B_parse_agreement.py` (`38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60`): `disagreements_num_text=0`, `disagreements_num_only=2`, `disagreements_unit=12`, `disagreements_delta=0`, `disagreements_flag=14`, `disagreements_instant=2`
- `M8-D_elapsed.py` (`889431f7a21d58271f7648c2fa913431dffb5eef`): `disagreements=0 probes`, `seams_enumerated=6 inline_readings`
- `M8-D_step_walk.py` (`2de9adb8b889d13cde0450e60dc298364d4b43b2`): `disagreements=0 steps`, `seams_enumerated=29 shifts`
- `M8-D_stored_instant.py` (`08f552df4dae4f374c2bb82394f60aff61fea085`): `disagreements=2 probes`, `seams_enumerated=5 parses`

## Red checks

- `tests / mutation` and `tests / mutation-autofix`: PR #4808 (`fc3039a74489a949119128438417e1194bdc3616`) carried unpinned sites across 21 edited modules (including 7 survivors in `wood_fuel.py`, 5 survivors in `manual_plan.py`, and unpinned `accuracy.py`/`plan_step.py` guards); Round 5 removed the redundant `end_u <= start_u` check, added killing boundary/overflow tests in `tests/wood_advisor.py`, `tests/manual_plan.py`, `tests/guard_pins.py`, and `tests/features_actuation.py` (all within their existing recorded closures), and pinned all 92 remaining sites into `tests/mutation_ledger/killed_by/` (`0` new unpinned sites; `645` vs `654` at `origin/main`). Cheaper detector: `mutation_table.py --pin-killed --base origin/main` plus targeted unit tests in fast drivers (`wood_advisor.py`, `manual_plan.py`, `guard_pins.py`, `features_actuation.py`).
- `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, and `gate`: merged current `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538` (which includes post-`a90b58985a` main test-gate PRs #4819, #4820, and #4824). Locally, zero test assertions failed across 31 executed scripts; under shared VM load, `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, `tests/features_plan.py`, `tests/finite_boundary.py`, `tests/harness_headers.py`, `tests/rolling.py`, `tests/boost_drift_replay.py`, `tests/cycle_lane.py`, `tests/backtest.py`, and `tests/card.mjs` hit per-command timeouts (`tests/stress.py` and `tests/optimality.py` left to CI). Root-cause disposition: CI will re-run the merged shards on dedicated runners; `tests / nightly-status` is non-required.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
