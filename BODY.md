Fixes the seven `R12-SEAM-cycle` (`ADR-R12-007`) issues and class roll-up `R12-N-shared-config`:

- Closes #4454 (`D17-k3-4`): `ForecastArrays.has_min_prices()` requires at least four steps in both `prices` and `price_known`, used by `async_run_optimization` and `async_simulate` so fewer than four published quarters refuse with `no_prices` even after `extend_price_series` pads the horizon.
- Closes #4479 (`D1-k1-3`): `whatif.WhatIfSnapshot` and `whatif.build_snapshot` capture loop-side live inputs once per `async_simulate` call (including `quiet_windows.state_snapshot` and uncapped mold floors via `whatif.mold_floors_for`), pass the snapshot into every `_whatif_solve` call, and key `whatif.steady_pair` on all captured live inputs. `duty_switch.solved_fields` accepts any object exposing `solved_charge`/`solved_running` so `_whatif_solve` reuses it without duplicating the shape.
- Closes #4548 (`D14-k1-4`): in `HeatPumpOptimizerCoordinator._async_update_data`, `self._refresh_task = None` moves below the disinfection-follower `await` and directly before `solve_gate.take_trailing(...)`; `tests/entities.py` adds `_refresh_finally_windows` with positive and null controls.
- Closes #4565 (`D14-k2-B2`): `_hybrid_replayed`, `_replay_interval`, and `_recovery_off_loop` pass `copy.deepcopy` of the thermal model, and `_sysid_step_off_loop` passes `copy.deepcopy(experiment)`; `tests/entities.py` extends `_HUB_NAMES` to cover `_thermal_model` and `_sysid` with positive and null controls.
- Closes #4687 (`D7-k1-33`): `coordinator.py` drops its private import of `price_model._raw_value` and reads `finite_float(entry.get("total"))` in `_known_prices_for`.
- Closes #4688 (`D7-k1-34`): `async_shutdown` drops the trailing `self._background_tasks.clear()` so tasks still running past the wait cap remain tracked until their `_spawn` done callbacks remove them.
- Closes #4696 (`D7-k2-1`): `_update_current_state` awaits `slab_keep.async_first_seed` before reading `_ctx_of(self)` to publish, and publishes `state` before awaiting `slab_keep.async_note_cycle`.
- Refs #4761
  Stays open: D10-s2-02 is in R12-SEAM-services-repairs-F and D1-s1-73 is in R12-SEAM-cycle-lifecycle.
  Both `R12-N-shared-config` members are fixed in this PR (`#4479` and `#4565`). No `class_ratchet.json` enumerator exists for `N-shared-config`; the cited sweep is `tests/entities.py`'s extended `_hub_handoffs` check (`_HUB_NAMES` including `_thermal_model` and `_sysid`, 0 live hand-offs at head) and `tests/arch_score_head.py`'s `hub_solve_writes` check (`ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`).

Six stale mutation-ledger pins under `tests/mutation_ledger/killed_by/coordinator.py/` whose target lines were replaced (`_mold_floor_series.GUARD_OFF.ea91c15c`, `_whatif_solve.GUARD_OFF.0816b83e`, `async_run_optimization.{CMP_BOUND,GUARD_OFF}.a306f8ef`, `async_simulate.{CMP_BOUND,GUARD_OFF}.91e008d2`) are deleted so `mutation-autofix` pins the new lines cleanly.

### Alternatives considered

- `#4454`: changing `strings.json` / `docs/configuration.md` to document prior-filled 1-row runs instead of gating on `price_known`. Rejected because refusing fewer than four published quarters keeps the existing translated error messages and user promise honest without risking flat-extended 1-price plans.
- `#4479`: memoizing only `_mold_floor_series` on the coordinator. Rejected because other live inputs (`_accuracy.draw`, `_pump_signals`, `_mode`, `rooms.lift_of`, `hybrid_source`, `duty_switch`, quiet-window entity states) still drifted between the two halves and across sequential asks.
- `#4565`: refactoring `ThermalModel.simulate_step` scratch attributes into return tuples. Rejected in favor of passing `copy.deepcopy` on the off-loop hand-offs, which matches what the process worker's pickle already hands over and keeps `thermal_model.py` and `valve_store.py` untouched.
- `#4688`: swapping `self._background_tasks` for a fresh `set()`. Rejected because it worsens `coord_footprint` and `coordinator_multiassigned_attrs` while losing track of running tasks; deleting `clear()` keeps one invariant owned by `_spawn`'s done callbacks.

## Head

`cc8ba42974d37350f631664f8fba934a4fb4aa5d`: `origin/main` `352b31b694` merged into `72719b2e171ab3184e3cc68d7b398dae9b5d0a27` with the merge drivers; no conflict was resolved by hand. `tests/features_model.py` and `tests/structure.py` pass on the merged tree, and no budget row is above main's. `tests/entities.py` was not completed on the merged tree here: it is proven by the stand-in at this head, which runs it.

Before that merge: 72719b2e171ab3184e3cc68d7b398dae9b5d0a27

Measured against merge base `241d4b36b1f5226c8b6927e47252ba45f3f5770a` (`origin/main`, `v11.0.2`), `2026-12-22T10:36Z`. Merge commit `72719b2e17` merges `origin/main` into `27846be06a`, resolving three conflicts in `coordinator.py` (`_hybrid_replayed`, `_replay_interval`, `_whatif_solve`) to preserve `async_call_held` and `power_caps_reasons=_quiet.cap_reasons` alongside `copy.deepcopy(coord._thermal_model)` and `snap.*`.

## Mutation proof

Reverting each fix trips its regression check (baseline probe outputs recorded before the fixes and post-fix outputs after):

- `#4454`: `coordinator.py:10910 LINE_REVERT` (`if len(horizon.prices) < 4:`): baseline `async_run_optimization()` on 1 hourly row at `:20` (`96` padded steps, `3` known) returned `None` (solved); fixed returns `no_prices` (`svcB_run_optimization.py`: `rows1_raised=True`, `rows1_advanced=False`).
- `#4479`: `coordinator.py:10946 LINE_REVERT` (omitting live snapshot from `steady_pair` key): baseline `race_steady_pair.py` read `identity_monthly_steady_cost_delta=41.67` (`--sequential`: `held_solves=1`; race: `live_vs_sim_floor_gap_c=2.2093`); fixed reads `-0.0` (`held_solves=2`, gap `0.0000`).
- `#4548`: moving `self._refresh_task = None` back above the follower `await`: `detect.py` jumps `instances=0 -> 1`, `probe.py` drops `updates=2 -> 1` (`flag_set: False, absorbed: False`), and `tests/entities.py::_refresh_finally_windows` refuses `coordinator.py:6055`.
- `#4565`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1150 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (run at pre-merge commit `27846be06a`, parent 1 of `72719b2e17`, against `80bd02f88e8a`; `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 80bd02f88e8a...27846be06a --mutant 'custom_components/heatpump_optimizer/coordinator.py:1150 LINE_REVERT' --cmd 'python3 tests/features_model.py'`, exit 0); also `tests/entities.py::_hub_handoffs` refuses `_thermal_model` and `_sysid` hand-offs.
- `#4687`: `coordinator.py:7100 LINE_REVERT` (`_raw_value(entry)`): `_known_prices_for` returns `[1.25, 9.99]` instead of `[1.25]` and `hasattr(coordinator, "_raw_value")` is `True`.
- `#4688`: restoring `self._background_tasks.clear()`: `tests/features.py` check returns `kept_while_running=False` instead of `True`.
- `#4696`: restoring `publish(self, slab_temperature=await ...)` and `publish(self, state)` after `await async_note_cycle`: `ctx_republish.py` jumps `race_stale_values_total=0 -> 3` and `ctx_holders.py` jumps `stale_republish=0 -> 2`.

## Null control

At branch baseline `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (unmodified tree before merging `241d4b36b1f5`):

- `#4454` (`$EXPORT/svcB_run_optimization.py`, sha1 `0689344bd4a9ec33bbfeddc84463121561898da3`): `rows48` (`known=96`), `rows3` (`known=11`), `rows2` (`known=7`) read `raised=False advanced=True`; `rows1` (`known=3`) read `raised=False advanced=True` (defect); `solve_failed` read `raised=True advanced=False`.
- `#4479` (`$EXPORT/harnesses/m4/race_steady_pair.py`, sha1 `2cf1de9fc396116002ab5c5ad19f66f581b72a15`): `--no-writer` read `live_vs_sim_floor_gap_c=0.0000`, `identity_monthly_steady_cost_delta=-0.0`; `--sequential` read `held_solves=1`, `41.67` (defect); race read `2.2093`, `41.67` (defect).
- `#4548` (`$EXPORT/harnesses/N-dropped-refresh/detect.py`, sha1 `d8be6efb7d72aefcbbf962a12bc07452a8d7bfa4`; `probe.py`, sha1 `2a40a92f973acb11beb4f2d1d0985ba3ec21ce0e`): `detect.py` read `RESULT seams=21 instances=1`; `probe.py` read `RESULT updates=1` (defect); `probe.py --control` read `RESULT updates=2`.
- `#4565` (`$EXPORT/sc_live_model.py`, sha1 `6bedf2fc7bc7d8f37a01b9d9e5159e2b2fb0aee0`): `--arm live` read `loop_results_moved=1488`, `--arm copy` `0`, `--arm null` `0` (direct `_replay_step` driver; reads flat after fix because the fix copies at `_replay_interval`, `_hybrid_replayed`, `_recovery_off_loop`, and `_sysid_step_off_loop`, verified by the companion test in `tests/features.py` which went `bad=['_replay_step', '_hybrid_replay', 'estimate_recovery_hours', 'step_detached'] -> []`).
- `#4687` (`$EXPORT/harnesses/a5/m7_patch_metric.py`, sha1 `59c985ad38093d6c8871803c27b0e0f`): baseline `private_cross_module=7`, patched `6`.
- `#4688` (`$EXPORT/harnesses/a5/m7_patch_metric.py`, sha1 `59c985ad38093d6c8871803c27b0e0f`): baseline `shared_inplace_writes=1`, patched `0`.
- `#4696` (`$EXPORT/harnesses/M4/ctx_republish.py`, sha1 `a1cd80a74f7e0d7ca9f633bbae174b6279171a61`; `ctx_holders.py`, sha1 `ede214794628d2bb50e753453331a2d068f7bec1`): `race_stale_values_total=3`, all `null_*_stale_values=0`, `stale_republish=2`, `stale_across_await=17`.

## Figures

- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +5.6355 IMPROVES` (`shared_inplace_writes 1 -> 0 +5.4429`, `private_cross_module 7 -> 6 +0.1926`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`) at `72719b2e17` (`class_excess_loc=16356`, `max_class_loc=7399`, `module_excess_loc=21502`, `name_kept_members=35`, 0 violations, 0 raises; pre-merge branch deltas vs `80bd02f88e8a`: `-19`, `-29`, `-17`).
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/ratchet.py N-dropped-refresh`: `RESULT N-dropped-refresh open=0 recorded=0`
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/ratchet.py --controls N-dropped-refresh`: `RESULT controls_classes=1 failed=0`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: `ALL 282 BLOCK DUTY CHECKS PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 323 FEATURE CHECKS (MODEL SEAM) PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 842 FEATURE CHECKS (surface) PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ALL 207 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 166 FEATURE CHECKS (inputs) PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/solar_alignment.py`: `ALL SOLAR ALIGNMENT CHECKS PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`: `ALL 159 manual plan checks PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 241d4b36b1f5226c8b6927e47252ba45f3f5770a`: `claims hygiene: 241d4b36b1f5226c8b6927e47252ba45f3f5770a ok` (`rc=0`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CP_RC=0` (0 predicted reds, 0 stale pins, 17 added unpinned sites)
- Finder harnesses at head:
  - `$EXPORT/svcB_run_optimization.py` (sha1 `0689344bd4a9ec33bbfeddc84463121561898da3`): `rows1_price_known_steps=3`, `rows1_raised=True`, `rows1_advanced=False`; `rows48/3/2` unchanged; `solve_failed_raised=True`, `solve_failed_advanced=False`.
  - `$EXPORT/harnesses/m4/race_steady_pair.py` (sha1 `2cf1de9fc396116002ab5c5ad19f66f581b72a15`): `--sequential` `held_solves=2`, `live_vs_sim_floor_gap_c=0.0000`, `identity_monthly_steady_cost_delta=-0.0`; race `held_solves=2`, `0.0000`, `-0.0`; `--no-writer` `held_solves=2`, `0.0000`, `-0.0`.
  - `$EXPORT/harnesses/N-dropped-refresh/detect.py` (sha1 `d8be6efb7d72aefcbbf962a12bc07452a8d7bfa4`): `RESULT seams=21 instances=0`.
  - `$EXPORT/harnesses/N-dropped-refresh/probe.py` (sha1 `2a40a92f973acb11beb4f2d1d0985ba3ec21ce0e`): `RESULT updates=2` (`refresh_task_set: True, trailing: True`); `--control` `RESULT updates=2`.
  - `$EXPORT/harnesses/M4/ctx_republish.py` (sha1 `a1cd80a74f7e0d7ca9f633bbae174b6279171a61`): `RESULT race_stale_values_total=0 count` (all 6 arms 0).
  - `$EXPORT/harnesses/M4/ctx_holders.py` (sha1 `ede214794628d2bb50e753453331a2d068f7bec1`): `RESULT stale_republish=0 count`, `RESULT stale_across_await=15 count`, `RESULT attr_holders=1 count`.
- `tests/features.py` `R12-SEAM-cycle` section (7 checks): all 7 `ok` when executed standalone. Full `tests/features.py`, `tests/entities.py`, and `tests/features_plan.py` exceeded the remote VM's 10-minute per-command limit (partial runs showed 0 unexpected failures after fixing `whatif.py` `EntryConfig` attribute reads, `tests/features_model.py:5094`, and deleting the 6 stale ledger pins); CI runs the full scoped suite of 33 scripts.

## Unpinned sites

17 added unpinned sites reported by `tools/pr/ci_predict.py --base origin/main` (all under `custom_components/`, within `mutation-autofix`'s lane):

- `custom_components/heatpump_optimizer/coordinator.py:1700 BOOLOP`: `has_min_prices` — value check in `tests/features.py` (`#4454`); `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/coordinator.py:1700 CMP_BOUND*2`: `has_min_prices` — boundary `3` vs `4` pinned in `tests/entities.py` and `tests/features.py`; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/coordinator.py:1700 RETURN_DEL`: `has_min_prices` — value check in `tests/features.py` (`#4454`); `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/coordinator.py:6282 GUARD_OFF`: `if not horizon.has_min_prices():` — value check in `tests/features.py` (`#4454`); `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/coordinator.py:8943 GUARD_OFF`: `if floors is None:` — existing `_mold_floor_series` None checks in `tests/features.py`; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/coordinator.py:10891 GUARD_OFF`: `if not horizon.has_min_prices():` — value check in `tests/features.py` (`#4454`); `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/quiet_windows.py:638 GUARD_OFF`: `if get_state is None:` — `state_snapshot` None guard; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/quiet_windows.py:642 BOOLOP`: `isinstance(eid := config.get(key), str) and eid` — entity-id filter; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/quiet_windows.py:645 GUARD_OFF`: `if prefix:` — package prefix guard; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/quiet_windows.py:660 RETURN_DEL`: `return states, key` — exercised by `race_steady_pair.py` and `tests/features.py` (`#4479`); `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:250 GUARD_OFF`: `if rh is None or room is None or not np.isfinite(room):` — exercised by `_mold_floor_series` checks in `tests/features.py`; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:259 GUARD_OFF`: `if arr is None:` — `_array_key` None guard; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:262 RETURN_DEL`: `return (a.shape, str(a.dtype), a.tobytes())` — exercised by `steady_key` in `tests/features.py` (`#4479`); `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:266 GUARD_OFF`: `if not source:` — `_source_key` guard; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:276 GUARD_OFF`: `if approach is None:` — `_approach_key` guard; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:278 RETURN_DEL`: `return (_array_key(approach.entry), ...)` — `_approach_key` return; `mutation-autofix` pins.
- `custom_components/heatpump_optimizer/whatif.py:303 CLAMP_DROP`: `capped_mold_floors` — exercised by `tests/features.py` mold-cap and `#4479` checks; `mutation-autofix` pins.

## Red checks

- `tests / mutation` at 27846be06a29: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
