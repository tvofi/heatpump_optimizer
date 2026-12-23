Fixes the seven `R12-SEAM-cycle` (`ADR-R12-007`) issues and class roll-up `R12-N-shared-config`:

- Closes #4454 (`D17-k3-4`): `ForecastArrays.has_min_prices()` requires at least four published steps, used by `async_run_optimization` and `async_simulate` so fewer than four published quarters refuse with `no_prices` even after `extend_price_series` pads the horizon.
- Closes #4479 (`D1-k1-3`): `whatif.WhatIfSnapshot` and `whatif.build_snapshot` capture loop-side live inputs once per `async_simulate` call (including `quiet_windows.state_snapshot` and uncapped mold floors via `whatif.mold_floors_for`), pass the snapshot into every `_whatif_solve` call, and key the kept live half of `whatif.steady_pair` on `whatif.job_key`, a digest of the very solve it is built from (optimizer and inputs). No input is listed by hand, so none can be left out; a job that cannot be digested is solved each time and never kept. `duty_switch.solved_fields` accepts any object exposing `solved_charge`/`solved_running` so `_whatif_solve` reuses it without duplicating the shape.
- Closes #4548 (`D14-k1-4`): in `HeatPumpOptimizerCoordinator._async_update_data`, `self._refresh_task = None` moves below the disinfection-follower `await` and directly before `solve_gate.take_trailing(...)`; `tests/entities.py` adds `_refresh_finally_windows` with positive and null controls.
- Closes #4565 (`D14-k2-B2`): `_hybrid_replayed`, `_replay_interval`, and `_recovery_off_loop` pass `copy.deepcopy` of the thermal model, and `_sysid_step_off_loop` passes `copy.deepcopy(experiment)`; `tests/entities.py` extends `_HUB_NAMES` to cover `_thermal_model` and `_sysid` with positive and null controls.
- Closes #4687 (`D7-k1-33`): `coordinator.py` drops its private import of `price_model._raw_value` and reads `finite_float(entry.get("total"))` in `_known_prices_for`.
- Closes #4688 (`D7-k1-34`): `async_shutdown` drops the trailing `self._background_tasks.clear()` so tasks still running past the wait cap remain tracked until their `_spawn` done callbacks remove them.
- Closes #4696 (`D7-k2-1`): `_update_current_state` awaits `slab_keep.async_first_seed` before reading `_ctx_of(self)` to publish, and publishes `state` before awaiting `slab_keep.async_note_cycle`.
- Refs #4761
  Stays open: D10-s2-02 is in R12-SEAM-services-repairs-F and D1-s1-73 is in R12-SEAM-cycle-lifecycle.
  Both `R12-N-shared-config` members are fixed in this PR (`#4479` and `#4565`). No `class_ratchet.json` enumerator exists for `N-shared-config`; the cited sweep is `tests/entities.py`'s extended `_hub_handoffs` check (`_HUB_NAMES` including `_thermal_model` and `_sysid`, 0 live hand-offs at head) and `tests/arch_score_head.py`'s `hub_solve_writes` check (`ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`).

Six stale mutation-ledger pins under `tests/mutation_ledger/killed_by/coordinator.py/` whose target lines were replaced (`_mold_floor_series.GUARD_OFF.ea91c15c`, `_whatif_solve.GUARD_OFF.0816b83e`, `async_run_optimization.{CMP_BOUND,GUARD_OFF}.a306f8ef`, `async_simulate.{CMP_BOUND,GUARD_OFF}.91e008d2`) are deleted; the lines that replaced them are pinned (`## Unpinned sites`).

### Alternatives considered

- `#4454`: changing `strings.json` / `docs/configuration.md` to document prior-filled 1-row runs instead of gating on `price_known`. Rejected because refusing fewer than four published quarters keeps the existing translated error messages and user promise honest without risking flat-extended 1-price plans.
- `#4479`: memoizing only `_mold_floor_series` on the coordinator. Rejected because other live inputs (`_accuracy.draw`, `_pump_signals`, `_mode`, `rooms.lift_of`, `hybrid_source`, `duty_switch`, quiet-window entity states) still drifted between the two halves and across sequential asks.
- `#4479`: adding the horizon, the parameters and the config to the hand-kept `steady_key`. Rejected because the next input a solve gains would be missing again: the class the review blocked on. The digest covers what the solve is handed, and `steady_key`, `_array_key`, `_source_key`, `_approach_key` and the quiet-window key are deleted.
- `#4565`: refactoring `ThermalModel.simulate_step` scratch attributes into return tuples. Rejected in favor of passing `copy.deepcopy` on the off-loop hand-offs, which matches what the process worker's pickle already hands over and keeps `thermal_model.py` and `valve_store.py` untouched.
- `#4688`: swapping `self._background_tasks` for a fresh `set()`. Rejected because it worsens `coord_footprint` and `coordinator_multiassigned_attrs` while losing track of running tasks; deleting `clear()` keeps one invariant owned by `_spawn`'s done callbacks.

## Head

`84d758181f660e157d983181df6d8ce2400ad6d0`, measured against `origin/main` `957fc661c1dac3969162e424fc1157738c600bd5`, 2026-12-23. It merges that tip into the reviewed head `1cf7c1bace89f04fc23e852344581f3f336e73a2`. Resolved by hand, both in `coordinator.py`: the inline `hybrid_source.forecast` line in `_whatif_solve` stays removed, and the forecast call this pull request moved to `_capture_whatif` reads through main's `_live_reader(coord)`. `tests/structure_budgets.json` was resolved by the ledger merge driver and re-measured by `tests/structure.py`. Against main, this pull request's diff changed only in that reader call and in the three budget rows. A figure below that names no head and is not marked re-taken at this merge was taken at the reviewed head. There, "this head" and "here" mean that reviewed head.

`1cf7c1bace89f04fc23e852344581f3f336e73a2`, measured against `origin/main` `d92805c868dc0cd558f0b95c643a9781fc9f41a7`, 2026-12-23. It merges that tip into the pins on top of the previous pull request head `0a82d6fb549f08e8f73ffaff2716d3cfe9b20441`. The one file both sides changed in conflict, `tests/structure_budgets.json`, was resolved by the ledger merge driver and re-measured by `tests/structure.py`; no row is above main's. This pull request's added and removed production lines are identical to those at `54a2b1c93e`. A figure below that names another head was taken at that head and not re-taken.

`54a2b1c93ec0c07d728f17ce95d09977e65ad891`, measured against `origin/main` `6502411cdb458605dea7a4404789603bb46815ff`, 2026-12-23.

Repair round 1, answering the block on `95b3f25cce2d03d8950d61829a4cbf16334974bd` (`class-open`, #4479). Since that head:

- the kept what-if half is keyed on the solve it is built from (`whatif.job_key`);
- `origin/main` is merged: the old head conflicted in `tests/structure_budgets.json`, resolved by the ledger merge driver and checked by `tests/structure.py`; no budget row is above main's;
- the `R12-SEAM-cycle` test section moved from `tests/features.py` to `tests/features_plan.py`. `features.py` is frozen and never bound `_FakeState`, so at the old head the section raised a `NameError` and the checks after it did not run. The old body's "all 7 `ok` when executed standalone" came from a slicer that supplied the missing name.

## Mutation proof

Reverting each fix trips its regression check (baseline probe outputs recorded before the fixes and post-fix outputs after):

- `#4454`: `coordinator.py:10910 LINE_REVERT` (`if len(horizon.prices) < 4:`): baseline `async_run_optimization()` on 1 hourly row at `:20` (`96` padded steps, `3` known) returned `None` (solved); fixed returns `no_prices` (`svcB_run_optimization.py`: `rows1_raised=True`, `rows1_advanced=False`).
- `#4479`, the repair: `PROOF custom_components/heatpump_optimizer/whatif.py:262 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`. Command: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/whatif.py:262 LINE_REVERT' --cmd 'python3 tests/features_plan.py'`. Re-run at this head.
- `#4479`, by hand, each in its own copy of the tree, run against the section's #4479 checks; the unmutated copy passes. Digesting a constant, the optimizer alone, or the inputs alone, or dropping the key comparison: "every live input the kept what-if half is built from re-solves it when it moves" goes red. Dropping the plan-identity guard: "a new plan object solves its own live half" goes red. Keeping a half that has no digest, or letting the digest's error through: "a live half that cannot be digested still prices the ask and is never kept" goes red.
- `#4479`, failing first: the new checks against production at `95b3f25cce` read 3 of 5 red, `seq_prices` 261.03 and `seq_ua` 192.36 where the answer is 0, one held solve each.
- `#4479`, the first round: baseline `race_steady_pair.py` read `identity_monthly_steady_cost_delta=41.67` (`--sequential`: `held_solves=1`; race: `live_vs_sim_floor_gap_c=2.2093`); fixed reads `-0.0` (`held_solves=2`).
- `#4548`: moving `self._refresh_task = None` back above the follower `await`: `detect.py` jumps `instances=0 -> 1`, `probe.py` drops `updates=2 -> 1` (`flag_set: False, absorbed: False`), and `tests/entities.py::_refresh_finally_windows` refuses `coordinator.py:6055`.
- `#4565`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1150 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (run at pre-merge commit `27846be06a`, parent 1 of `72719b2e17`, against `80bd02f88e8a`; `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 80bd02f88e8a...27846be06a --mutant 'custom_components/heatpump_optimizer/coordinator.py:1150 LINE_REVERT' --cmd 'python3 tests/features_model.py'`, exit 0); also `tests/entities.py::_hub_handoffs` refuses `_thermal_model` and `_sysid` hand-offs.
- `#4687`: `coordinator.py:7100 LINE_REVERT` (`_raw_value(entry)`): `_known_prices_for` returns `[1.25, 9.99]` instead of `[1.25]` and `hasattr(coordinator, "_raw_value")` is `True`.
- `#4688`: restoring `self._background_tasks.clear()`: `tests/features.py` check returns `kept_while_running=False` instead of `True`.
- `#4696`: restoring `publish(self, slab_temperature=await ...)` and `publish(self, state)` after `await async_note_cycle`: `ctx_republish.py` jumps `race_stale_values_total=0 -> 3` and `ctx_holders.py` jumps `stale_republish=0 -> 2`.

## Null control

At branch baseline `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (unmodified tree before merging `241d4b36b1f5`):

- `#4454` (`$EXPORT/svcB_run_optimization.py`, sha1 `0689344bd4a9ec33bbfeddc84463121561898da3`): `rows48` (`known=96`), `rows3` (`known=11`), `rows2` (`known=7`) read `raised=False advanced=True`; `rows1` (`known=3`) read `raised=False advanced=True` (defect); `solve_failed` read `raised=True advanced=False`.
- `#4479` (`$EXPORT/harnesses/m4/race_steady_pair.py`, sha1 `2cf1de9fc396116002ab5c5ad19f66f581b72a15`): `--no-writer` read `live_vs_sim_floor_gap_c=0.0000`, `identity_monthly_steady_cost_delta=-0.0`; `--sequential` read `held_solves=1`, `41.67` (defect); race read `2.2093`, `41.67` (defect).
- `#4479`, the repair, at `95b3f25cce` and at this head, reviewer's `rv_key.py --sequential` (sha1 `ebd6457dfb2aa9ed6e0a0967696b29807efc395a`) and `rv_reach.py` (sha1 `f7697408f598f1fc86ad259e0d8039da7888ce83`), both under `evidence/harness/` of `refs/heads/verdict/4872`. Nothing moved: 1 held solve and 0 at both ends, so the half is still reused. Prices x1.5: 354.31, now 0. Heat loss x1.3: 217.09, now 0. Target +1: 0.01, now 0. The real refresh path with new prices (`WIN=fetch`): 124.94, now 0; with unchanged prices 0.0 at both ends.
- `#4479`, the census: a move of an input the half does not read (`dt_hours` and `horizon_hours` of the snapshot, the snowfall series, the live charge flag) must keep the half, and does.
- `#4548` (`$EXPORT/harnesses/N-dropped-refresh/detect.py`, sha1 `d8be6efb7d72aefcbbf962a12bc07452a8d7bfa4`; `probe.py`, sha1 `2a40a92f973acb11beb4f2d1d0985ba3ec21ce0e`): `detect.py` read `RESULT seams=21 instances=1`; `probe.py` read `RESULT updates=1` (defect); `probe.py --control` read `RESULT updates=2`.
- `#4565` (`$EXPORT/sc_live_model.py`, sha1 `6bedf2fc7bc7d8f37a01b9d9e5159e2b2fb0aee0`): `--arm live` read `loop_results_moved=1488`, `--arm copy` `0`, `--arm null` `0` (direct `_replay_step` driver; reads flat after fix because the fix copies at `_replay_interval`, `_hybrid_replayed`, `_recovery_off_loop`, and `_sysid_step_off_loop`, verified by the companion test in `tests/features.py` which went `bad=['_replay_step', '_hybrid_replay', 'estimate_recovery_hours', 'step_detached'] -> []`).
- `#4687` (`$EXPORT/harnesses/a5/m7_patch_metric.py`, sha1 `59c985ad38093d6c8871803c27b0e0f`): baseline `private_cross_module=7`, patched `6`.
- `#4688` (`$EXPORT/harnesses/a5/m7_patch_metric.py`, sha1 `59c985ad38093d6c8871803c27b0e0f`): baseline `shared_inplace_writes=1`, patched `0`.
- `#4696` (`$EXPORT/harnesses/M4/ctx_republish.py`, sha1 `a1cd80a74f7e0d7ca9f633bbae174b6279171a61`; `ctx_holders.py`, sha1 `ede214794628d2bb50e753453331a2d068f7bec1`): `race_stale_values_total=3`, all `null_*_stale_values=0`, `stale_republish=2`, `stale_across_await=17`.

## Figures

- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +5.6361 IMPROVES` (`shared_inplace_writes 1 -> 0 +5.4429`, `private_cross_module 7 -> 6 +0.1926`, `coord_footprint 2513 -> 2512 +0.0006`); re-taken at this merge
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16307`, `max_class_loc=7381`, `module_excess_loc=21452`; main's budgets 16326, 7410, 21469); re-taken at this merge
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `tests/features.py` has main's 106224 lines.
- Scope at this merge, `python3 tests/closure.py select --diff 957fc661c1`: `MODE: SCOPED -- 34 script(s) run, 10 scoped out.` The scripts it names were run directly, not through `tests/run.sh`, up to four at a time with `GOLDEN_MODE=drift` and `GOLDEN_REF=957fc661c1`, `tests/harness_headers.py` alone at the end; each exits 0. `tests/golden.py` is not run in drift mode, which checks the fixtures through `env_drift.py --all`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked`. `tests/plan_view.py` and `tests/card_drift.mjs` first exited 1 because the driver put the plan payload outside the temp root; with a valid path both pass, `card_drift: identical in all 50 states`.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6487 FEATURE CHECKS PASSED` (`rc=0`), re-taken at this merge; at `95b3f25cce` it raised a `NameError`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3293 ENTITY CHECKS PASSED` (`rc=0`), re-taken at this merge.
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/ratchet.py N-swallowed-failure`: `seams_not_carried_not_narrow_parse=54 recorded=54`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 957fc661c1da`, re-taken at this merge.
- Finder harnesses, the `#4479` one at this head, the others at `95b3f25cce` (this round's diff does not touch what they drive):
  - `$EXPORT/svcB_run_optimization.py` (sha1 `0689344bd4a9ec33bbfeddc84463121561898da3`): `rows1_price_known_steps=3`, `rows1_raised=True`, `rows1_advanced=False`; `rows48/3/2` unchanged; `solve_failed_raised=True`, `solve_failed_advanced=False`.
  - `$EXPORT/harnesses/m4/race_steady_pair.py` (sha1 `2cf1de9fc396116002ab5c5ad19f66f581b72a15`): `--sequential` `held_solves=2`, `live_vs_sim_floor_gap_c=0.0000`, `identity_monthly_steady_cost_delta=-0.0`; race `held_solves=2`, `0.0000`, `-0.0`; `--no-writer` `held_solves=2`, `0.0000`, `-0.0`.
  - `$EXPORT/harnesses/N-dropped-refresh/detect.py` (sha1 `d8be6efb7d72aefcbbf962a12bc07452a8d7bfa4`): `RESULT seams=21 instances=0`.
  - `$EXPORT/harnesses/N-dropped-refresh/probe.py` (sha1 `2a40a92f973acb11beb4f2d1d0985ba3ec21ce0e`): `RESULT updates=2` (`refresh_task_set: True, trailing: True`); `--control` `RESULT updates=2`.
  - `$EXPORT/harnesses/M4/ctx_republish.py` (sha1 `a1cd80a74f7e0d7ca9f633bbae174b6279171a61`): `RESULT race_stale_values_total=0 count` (all 6 arms 0).
  - `$EXPORT/harnesses/M4/ctx_holders.py` (sha1 `ede214794628d2bb50e753453331a2d068f7bec1`): `RESULT stale_republish=0 count`, `RESULT stale_across_await=15 count`, `RESULT attr_holders=1 count`.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: the census drives every field of `WhatIfSnapshot`, `ForecastArrays`, `OptimizationConfig`, `ThermalParameters` (its caches apart) and `ThermalState`, read from the classes themselves: 350 asks, each field moved and moved back, all as expected.

## Unpinned sites

None. `python3 tests/mutation_table.py` counts the same unpinned sites here as at the ratchet base `957fc661c1` (559 of 10787 candidates), re-taken at this merge. The 11 sites this diff adds, each with the driver its ledger row names:

- `coordinator.py`, `has_min_prices` CMP_BOUND: `tests/features.py`.
- `coordinator.py`, `has_min_prices` RETURN_DEL: `tests/typing_ruler.py`. The one row the bot's run left open, added from the second pin shard. Re-driven on this tree by `--anchor`: `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified`, and the comment-only null control survived.
- `coordinator.py`, `_mold_floor_series` GUARD_OFF: `tests/features.py`.
- `coordinator.py`, `async_run_optimization` GUARD_OFF: `tests/features.py`.
- `coordinator.py`, `async_simulate` GUARD_OFF: `tests/features.py`.
- `quiet_windows.py`, `state_snapshot` GUARD_OFF: `tests/features_plan.py`.
- `quiet_windows.py`, `state_snapshot` RETURN_DEL: `tests/features.py`.
- `whatif.py`, `job_key` RETURN_DEL (`return None`): `tests/features_plan.py`.
- `whatif.py`, `job_key` RETURN_DEL (the digest): `tests/features.py`.
- `whatif.py`, `mold_floors_for` GUARD_OFF: `tests/features.py`. Each pin shard stopped on its time budget with one site not started, this one and the next; the bot's run had measured both.
- `whatif.py`, `capped_mold_floors` CLAMP_DROP: `tests/features_plan.py`.

## Red checks

- `tests / fast`, `tests / mutation` at `95b3f25cce`: `tests/features.py` raised `NameError: _FakeState` and `tests/entities.py` refused the new span and the line count of the frozen script. Repaired by moving the section. The cheaper detector exists and costs about a second: `python3 dev/audit/harnesses/features_freeze.py --check` named both refusals at that head and reads `HOLDS` here.
- `tests/class_ratchet.py` (`tests / fast`) at the earlier heads: `N-swallowed-failure` read 56 above its recorded 54, inherited from `origin/main` at `6502411cdb`, which read the same. With main merged it reads 54 and the script passes.
- `tests / mutation` at the earlier heads: red on the unpinned sites this diff added; every one now carries a ledger row (`## Unpinned sites`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


