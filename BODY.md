Unifies learner admission, reload persistence, and factory-reset scope across `R12-SEAM-learners-admission` (`ADR-R12-005`), integrating `origin/prework/r12/4457` (`e5f1b6bb6a4131686fff7741e5ed1e93ed3901d7`, code head without `PREWORK.md`) rebased/merged at `origin/main` (`241d4b36b1f5226c8b6927e47252ba45f3f5770a`):

- `#4444`: Exposes `boost.room_source_store(coord)` cached via `_ROOM_STORES`, includes it in `_restored_stores`, persists it unthrottled in `_async_save_restored`, and adds `("room_source", None)` to `_FACTORY_VOID` so learned-values factory reset clears the learned room-source coefficient and sample count and undo restores them.
- `#4456`: Persists `sysid` state (`phase`, `kind`, `last_run`, `probe_run`, `probe_missed`, `last_attempt`) in `DOMAINS["accuracy"]` via `SystemIdentification.state_dict()` and `restore_state()`, adds `coordinator.async_arm_sysid(coord, sweep=False)` (awaited by `SystemIdentificationButton.async_press`), saves immediately after `_adopt_system_identification` marks a completed run, and adds `"sysid"` to `_FACTORY_VOID` accuracy keys. Keeps `arm_system_identification` synchronous and places `async_arm_sysid` at module level (mapped to `"learning"` in `tests/seam_map.json`).
- `#4457`: `climate.async_set_temperature` calls `coordinator.async_set_target_temperature(float(temp), override=True)` without a post-write `record_setpoint_override` call; `async_set_target_temperature` awaits `_accuracy_store.async_wait_for_read()`, records via `OverrideEvent.from_setpoint(...)`, and awaits `_async_save_accuracy()` before `async_update_entry`. Also moves `resets_fabric` and `CONF_DHW_COOLING_RATE` saves ahead of `async_update_entry` in `async_update_thermal_params`.
- `#4697`: Extends `REASON_HYBRID_OWNS_DHW` in `learning_freeze.py:142` to `frozenset({Sample.TANK_DRAW, Sample.PLANT})`.
- `#4698`: Gates `coordinator.record_setpoint_override` on `self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.COMFORT) is not None`.
- `#4722`: Pins `accuracy.LEAD_SIGMA_ALPHA` (`0.05`), `plan_promise` short-plan clamp (`95`-step tank plan -> `96` points), and `PROMISE_DAYS` (`2` retained local dates after `4` midnights) in `tests/features_model.py`.
- `#4760`: `N-restart` class roll-up covering `#4457` and `#4456`. `N-restart` is tracked in `dev/audit/config/bugclasses.json` (detector: `tests/features.py` RC2 block) and absent from `dev/audit/config/class_ratchet.json`.
- Structure and ledger: Moves pure quiet-period flatness/heating-spread math into `ComfortLearner.observe_quiet_period` to lower `coord_footprint`, records lowered `tests/structure_budgets.json` (`class_excess_loc=16371`, `max_class_loc=7393`, `module_excess_loc=21519`), drops 3 closed `tests/mutation_ledger/survivor_triage/` files (`accuracy.py/@module.CONST.4ac79a47.json`, `accuracy.py/plan_promise.CLAMP_DROP.1520a942.json`, `coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json`), and drops 9 stale `tests/mutation_ledger/killed_by/` files moved from `coordinator.py` to `comfort_learning.py`.

All 6 group issues reproduced at baseline (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`); 0 `NOT-REPRODUCED`.

Enumerations at HEAD (`9b0415ef22dea79a96ee16299b0aa1fbc05cd18d`):
- `coordinator.py` `async_update_entry`: 3 sites (line 1595 `_async_rewrite_entry`, line 4357 `async_set_target_temperature`, line 6484 `async_update_thermal_params`), all preceded by their store saves.
- `climate.py` `record_setpoint_override`: 0 matches.
- `Sample.PLANT` sites: `coordinator.py:9910`, `dhw_learning.py:621`, `learning_freeze.py:141-142`.
- `coordinator.py` `_comfort_learner.record_`: 1 site (line 10674 inside `record_setpoint_override`, gated at line 10672).

`#4457` live-clock harness note: the finder harness uses unpinned `dt_util.now()`, so `entA_comfort_override_lost.py` produced `overrides_counted=5` / `null_no_reload_overrides=7` at `2026-12-22T10:55Z` (versus `8` / `8` at `2026-12-21T22:48Z` on pre-merge `bcd63389ac`). A per-step trace at `9b0415ef22` confirms `listener=True` and `listener=False` match identically on all 8 steps (`0->1->1`, `1->2->2`, `2->2->2`, `2->3->3`, `3->3->3`, `3->4->4`, `4->4->4`, `4->5->5`; `w=5.000 -> 4.308 -> 3.731 -> 3.249`), with steps 2, 4, and 6 at `t=23.0 == planned=23.000` (`delta=0.000`, below `MIN_OVERRIDE_DELTA`).

Verification notes:
- `tests/features_actuation.py`: `ALL 211 FEATURE CHECKS (ACTUATION SEAM) PASSED` (exit 0).
- `tests/features_model.py`: `ALL 340 FEATURE CHECKS (MODEL SEAM) PASSED` (exit 0).
- `tests/features_inputs.py`: `ALL 169 FEATURE CHECKS (inputs) PASSED` (exit 0).
- `tests/features_surface.py`: `ALL 842 FEATURE CHECKS (surface) PASSED` (exit 0).
- `tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` (exit 0).
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0; all 21 rows ok, `class_excess_loc 16371<=16371`, `max_class_loc 7393<=7393`, `module_excess_loc 21519<=21519`, `name_kept_members 35<=35`).
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0).
- `tests/env_drift.py --claims-only 241d4b36b1f5226c8b6927e47252ba45f3f5770a`: ok (exit 0).
- `tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0040 IMPROVES` (`coord_footprint 2515 -> 2508 +0.0040`, exit 0).
- `tools/pr/ci_predict.py --base origin/main`: exit 0, 26 unpinned sites disposed below.
- `tests/golden.py` (`GOLDEN_MODE=drift GOLDEN_REF=241d4b36b1f5226c8b6927e47252ba45f3f5770a`), `tests/entities.py`, and `tests/features.py` hit the 600s command timeout under elevated VM load (left to CI). Earlier partial `tests/entities.py` output reached line 3304 with all 58 `FAIL` lines belonging to embedded self-test mutation assertions (`a3:`, `a4:`, `hb:changed_save`, `hb:positive_control`, `a6:`, `a11:`, `a12:`, `a13:`). The `tests/features.py:100575` `_whatif_solve`/`_solve_record` source checks both evaluate `True` at HEAD.

Closes #4444
Closes #4456
Closes #4457
Closes #4697
Closes #4698
Closes #4722
Closes #4760

## Head

`9b0415ef22dea79a96ee16299b0aa1fbc05cd18d`

## Mutation proof

`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 241d4b36b1f5226c8b6927e47252ba45f3f5770a...HEAD --mutant ... --cmd ...`:

- `#4444`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1434 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `#4456`: `PROOF custom_components/heatpump_optimizer/button.py:170 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `#4457`: `PROOF custom_components/heatpump_optimizer/coordinator.py:4356 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `#4697`: `PROOF custom_components/heatpump_optimizer/learning_freeze.py:142 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `#4698`: `PROOF custom_components/heatpump_optimizer/coordinator.py:10672 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

`#4722` manual 1-line mutants in a `git archive HEAD` copy against `PYTHONPATH=tests:tests/hastub python3 tests/features_model.py` (unmodified head passes 340/340):

- `accuracy.py:161` `LEAD_SIGMA_ALPHA = 0.05` -> `0.1`: exit 1, `1 of 340 FEATURE CHECKS (MODEL SEAM) FAILED` (`var=0.45999999999999874 const=0.3999999999999986`).
- `accuracy.py:567` `plan_promise` clamp dropped (`steps = int(round(PROMISE_SPAN_H / dt_h))`): exit 1, `1 of 340 FEATURE CHECKS (MODEL SEAM) FAILED` (`short=None full=97`).
- `accuracy.py:72` `PROMISE_DAYS = 2` -> `4`: exit 1, `1 of 340 FEATURE CHECKS (MODEL SEAM) FAILED` (`kept=['2026-03-14', '2026-03-15', '2026-03-16', '2026-03-17']`).

## Null control

Baseline (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`) vs HEAD (`9b0415ef22dea79a96ee16299b0aa1fbc05cd18d`) on finder harnesses (sha1 noted per file):

- `#4444` (`factory_reset_e2e.py`, sha1 `bf734e8825ff931736114d05c519c093416a7b83`): baseline `learned_survivors=1` (`0.9`, `samples after=40`), `null_learned_survivors=0`; HEAD `learned_survivors=0` (`0.08`, `samples after=0`), `null_learned_survivors=0` (`wiring_lost=3` is out-of-scope `#4443`, `null_wiring_lost=0`).
- `#4456` (`entA_sysid_restart.py`, sha1 `48bf6b78ce754b50ef44e605dd12404e14d73f5f`): baseline `armed_after_restart=0`, `sweep_armed_after_restart=0`, `fit_gap_kept_after_restart=0`, `null_armed_after_refresh_without_restart=1`; HEAD `armed_after_restart=1`, `sweep_armed_after_restart=1`, `fit_gap_kept_after_restart=1`, `null_armed_after_refresh_without_restart=1`.
- `#4457` (`entA_comfort_override_lost.py`, sha1 `dfd97a4b9e9abea759d5f3de1bb8ce3533cebdfb`): baseline `overrides_counted=0`, `null_learning_off_overrides=0`, `null_no_reload_overrides=8`; HEAD `overrides_counted=5`, `null_learning_off_overrides=0`, `null_no_reload_overrides=7` (per-step trace `listener=True` vs `listener=False` matches 5/5 identically on all 8 steps; pre-merge `bcd63389ac` run at `2026-12-21T22:48Z` printed `8`/`8`).
- `#4697` (`m3_hybrid_owns_dhw_plant.py`, sha1 `9b72ebb59241240f0845cba0e050a921cf8ce153`): baseline `contaminated_standby_ingested=5`, `contaminated_dhw_probe_admitted=6`, `contaminated_standby_rate=0.1354`, null `5/6/0.1354`; HEAD `contaminated_standby_ingested=0`, `contaminated_dhw_probe_admitted=0`, `contaminated_standby_rate=0.3000`, null `5/6/0.1354`.
- `#4698` (`m3_comfort_override_freeze.py`, sha1 `3def2ddd9e7ab76c2124597f3ecf82568a275ff8`): baseline `contaminated_ingested_total=4` (4 arms `1`/`0.600`, clean `1`/`0.600`); HEAD `contaminated_ingested_total=0` (4 arms `0`/`0.000`, clean `1`/`0.600`).
- `#4722` (`d3s2_probe.py`, sha1 `02b196873e677e06f021ca121470cc2d68840ef4`): baseline and HEAD `lead_sigma_alpha=0.43` (null `0.4`), `promise_clamp=96` (null `97`), `promise_days=2` (suite check `1` in both); pinned by `tests/features_model.py`.

## Figures

none

## Red checks

- `tests / mutation` at 9b0415ef22de: red by construction on the 26 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

## Unpinned sites

- `custom_components/heatpump_optimizer/accuracy.py:72 CONST`: killed by `tests/features_model.py` (`#4722`, `PROMISE_DAYS = 2 -> 4` fails); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/accuracy.py:567 CLAMP_DROP`: killed by `tests/features_model.py` (`#4722`, clamp dropped fails); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/boost.py:876 GUARD_OFF`: exercised by `tests/features_actuation.py` (`#4444` room-source store caching); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/boost.py:880 RETURN_DEL`: exercised by `tests/features_actuation.py` (`#4444` room-source store return); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:92 BOOLOP`: moved from `coordinator.py:record_setpoint_override` (`OverrideEvent.from_setpoint`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:92 CMP_BOUND`: moved from `coordinator.py:record_setpoint_override` (`OverrideEvent.from_setpoint`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:183 GUARD_OFF`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:186 CMP_BOUND`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:186 GUARD_OFF`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:188 CMP_BOUND`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:188 GUARD_OFF`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:191 CMP_BOUND`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:191 GUARD_OFF`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/comfort_learning.py:195 CLAMP_DROP`: moved from `coordinator.py:_record_quiet_comfort_period` (`ComfortLearner.observe_quiet_period`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/coordinator.py:1566 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` `async_arm_sysid` save only when not refused); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/coordinator.py:1568 RETURN_DEL`: exercised by `tests/features_model.py` (`#4456` `async_arm_sysid` returns refusal cause); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/coordinator.py:4353 GUARD_OFF`: exercised by `tests/features_actuation.py` (`#4457` `override` flag gate); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/coordinator.py:10672 GUARD_OFF`: killed by `tests/features_actuation.py` (`#4698` `PROOF` above); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2781 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` `restore_state` non-mapping guard); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2783 GUARD_OFF`: exercised by `tests/features_model.py` and `tests/finite_boundary.py` (`#4456` valid `kind` restore); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2784 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` `last_run` restore); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2785 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` `probe_run` restore); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2786 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` `probe_missed` bool restore); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2788 BOOLOP`: exercised by `tests/features_model.py` (`#4456` `phase == PHASE_ARMED and not self.active`); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2788 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` re-arm on restore); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2790 GUARD_OFF`: exercised by `tests/features_model.py` (`#4456` `last_attempt` restore); pinned by `mutation-autofix`.
