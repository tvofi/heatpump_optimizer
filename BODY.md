Unifies learner admission, reload persistence, and factory-reset scope across `R12-SEAM-learners-admission` (`ADR-R12-005`), integrating `origin/prework/r12/4457` (`e5f1b6bb6a4131686fff7741e5ed1e93ed3901d7`, code head without `PREWORK.md`) rebased/merged at `origin/main` (`241d4b36b1f5226c8b6927e47252ba45f3f5770a`):

- `#4444`: Exposes `boost.room_source_store(coord)` cached via `_ROOM_STORES`, includes it in `_restored_stores`, persists it unthrottled in `_async_save_restored`, and adds `("room_source", None)` to `_FACTORY_VOID` so learned-values factory reset clears the learned room-source coefficient and sample count and undo restores them.
- `#4456`: Persists `sysid` state (`phase`, `kind`, `last_run`, `probe_run`, `probe_missed`, `last_attempt`) in `DOMAINS["accuracy"]` via `SystemIdentification.state_dict()` and `restore_state()`, adds `coordinator.async_arm_sysid(coord, sweep=False)` (awaited by `SystemIdentificationButton.async_press`), saves immediately after `_adopt_system_identification` marks a completed run, and adds `"sysid"` to `_FACTORY_VOID` accuracy keys. Keeps `arm_system_identification` synchronous and places `async_arm_sysid` at module level (mapped to `"learning"` in `tests/seam_map.json`).
- `#4457`: `climate.async_set_temperature` calls `coordinator.async_set_target_temperature(float(temp), override=True)` without a post-write `record_setpoint_override` call; `async_set_target_temperature` awaits `_accuracy_store.async_wait_for_read()`, records via `OverrideEvent.from_setpoint(...)`, and awaits `_async_save_accuracy()` before `async_update_entry`. Also moves `resets_fabric` and `CONF_DHW_COOLING_RATE` saves ahead of `async_update_entry` in `async_update_thermal_params`.
- `#4697`: Extends `REASON_HYBRID_OWNS_DHW` in `learning_freeze.py:142` to `frozenset({Sample.TANK_DRAW, Sample.PLANT})`.
- `#4698`: Gates `coordinator.record_setpoint_override` on `self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.COMFORT) is not None`.
- `#4722`: Pins `accuracy.LEAD_SIGMA_ALPHA` (`0.05`), `plan_promise` short-plan clamp (`95`-step tank plan -> `96` points), and `PROMISE_DAYS` (`2` retained local dates after `4` midnights) in `tests/features_model.py`.
- `#4760`: `N-restart` class roll-up covering `#4457` and `#4456`, both fixed here; the roll-up itself is not closed. `N-restart` is tracked in `dev/audit/config/bugclasses.json` (detector: `tests/features.py` RC2 block) and absent from `dev/audit/config/class_ratchet.json`.
- Structure and ledger: Moves pure quiet-period flatness/heating-spread math into `ComfortLearner.observe_quiet_period` to lower `coord_footprint`, records lowered `tests/structure_budgets.json` (`class_excess_loc=16371`, `max_class_loc=7393`, `module_excess_loc=21519`), drops 3 closed `tests/mutation_ledger/survivor_triage/` files (`accuracy.py/@module.CONST.4ac79a47.json`, `accuracy.py/plan_promise.CLAMP_DROP.1520a942.json`, `coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json`), and drops 9 stale `tests/mutation_ledger/killed_by/` files moved from `coordinator.py` to `comfort_learning.py`.

All 6 group issues reproduced at baseline (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`); 0 `NOT-REPRODUCED`.

Enumerations at `ff06048a55`:
- `coordinator.py` `async_update_entry`: 3 sites (line 1595 `_async_rewrite_entry`, line 4357 `async_set_target_temperature`, line 6484 `async_update_thermal_params`), all preceded by their store saves.
- `climate.py` `record_setpoint_override`: 0 matches.
- `Sample.PLANT` sites: `coordinator.py:9910`, `dhw_learning.py:621`, `learning_freeze.py:141-142`.
- `coordinator.py` `_comfort_learner.record_`: 1 site (line 10674 inside `record_setpoint_override`, gated at line 10671).

`#4457` live-clock harness note: the finder harness uses unpinned `dt_util.now()`, so `entA_comfort_override_lost.py` produced `overrides_counted=5` / `null_no_reload_overrides=7` at `2026-12-22T10:55Z` (versus `8` / `8` at `2026-12-21T22:48Z` on pre-merge `bcd63389ac`). A per-step trace at `9b0415ef22` confirms `listener=True` and `listener=False` match identically on all 8 steps (`0->1->1`, `1->2->2`, `2->2->2`, `2->3->3`, `3->3->3`, `3->4->4`, `4->4->4`, `4->5->5`; `w=5.000 -> 4.308 -> 3.731 -> 3.249`), with steps 2, 4, and 6 at `t=23.0 == planned=23.000` (`delta=0.000`, below `MIN_OVERRIDE_DELTA`).

Verification, by the head each was run at. The deltas between them are four new checks and 26 pins (`c0fd21b7eb` to `d938b63e1b`), one test comment (`d938b63e1b` to `dc93d20d63`) and one census token (`dc93d20d63` to `ff06048a55`):
- `ff06048a55`: `tests/entities.py` 3254 checks, exit 0.
- `dc93d20d63`: `tests/features_model.py` 344 checks, `tests/doc_claims.py` 476 checks, `dev/audit/harnesses/features_freeze.py --check` HOLDS, `tests/comment_ratchet.py` OK; all exit 0. `Architecture score: dS +0.0034 IMPROVES` (`coord_footprint` 2515 to 2509).
- `d938b63e1b`: `tests/golden.py` in drift mode against main, `tests/structure.py`, `tests/arch_score.py`, `tests/optimality.py`, `tests/backtest.py`, `tests/plan_view.py`, `tests/solar_alignment.py`, `tests/typing_ruler.py`, `tests/wood_advisor.py`, `tests/card_drift.mjs`, `tests/card.mjs`; all exit 0.
- `c0fd21b7eb`: `tests/features.py` 6488 checks, `tests/features_actuation.py` 211, `tests/features_inputs.py` 169, `tests/features_surface.py` 845, `tests/features_plan.py` 364, `tests/finite_boundary.py` 138, `tests/guard_pins.py` 614, `tests/block_duty.py` 282, and the other scoped scripts; all exit 0.
- `tests/class_ratchet.py`: 1 class red, named under `## Red checks`.
- Left to CI: `tests/stress.py`, `tests/harness_headers.py`.

Repair round 1 (code at `6acc8043fc`; the commits after it touch only mutation pins), answering the block on `SystemIdentification.restore_state`:

- The stored kind is armed as stored (`arm(resume=...)`, `_resumable`). `restore_state` no longer takes the house learner's sample count: another store loads it, so the kind followed the load order. A probe or sweep the install can no longer run, or an unreadable kind, stays idle; it is not turned into a fit.
- A second order-dependent value in the same path: a restored fit was seeded from the declared heat loss when the accuracy store loaded before the thermal one. Round 1 seeded it again from the accuracy load; round 2 below replaces that with one owner. Waiting for the thermal read before restoring was not taken: a save in the gap would write an idle record and a press would not see the stored fit gap.
- A restart no longer reads the clocks that gated the press, so a probe interrupted in its step restarts as a probe.
- Paid without a budget raise: one refusal path in `arm`, and the plant seeding as one method. `class_excess_loc` and `module_excess_loc` are recorded down. `python3 tools/audit/archscore/score.py --diff f6b680b606` prints `Architecture score: dS -0.0012 WORSENS` (`coord_footprint` 2507 to 2509: the accuracy load now reads the thermal store). It stays under the `ci_budgets.json` row, and the alternative without it leaves the fit's prior on load order.
- At `6acc8043fc`, exit 0: `tests/features.py`, `tests/features_model.py`, `tests/features_actuation.py`, `tests/features_inputs.py`, `tests/features_surface.py`, `tests/features_plan.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/finite_boundary.py`, `tests/doc_claims.py`, `tests/golden.py` in drift mode against `ed93672c04`, `tests/typing_ruler.py`. `tests/class_ratchet.py` is red on `N-stale-step-actuation` alone, as below. At the head: `tests/entities.py` (3278 checks) and `tests/structure.py` exit 0. `tests/stress.py` and `tests/harness_headers.py` are left to CI.
- `tests/golden/claimed_drift.txt` differs from main by what `batch/r12-w1b` carries; this repair touches neither claim file.
- Not re-run: the `#4456` finder harness `entA_sysid_restart.py`, which is not in the tree and was not found on the round's `handoff/audit-r12-*` refs. Its figures below are from `9b0415ef22`.

Closes #4444
Closes #4456
Closes #4457
Closes #4697
Closes #4698
Closes #4722

Refs #4760, which stays open: its class has one more production member, D14-s2-82, placed in `R12-SEAM-learners-admission-F` by the round-12 plan (`db1021c4`) and not fixed yet.

Repair round 2 (code at `71cea6a581`; the commits after it record budgets down and pin mutants), answering the block on the restored fit's seed:

- Cause: the learned free heat reached the plant only through `_refresh_model_corrections`, at the end of a cycle. The thermal store's read published its scalars and left the profile, so any seed taken before a cycle read the configured constant.
- `_async_load_thermal_learning` now publishes the corrections at the read. `_refresh_model_corrections` hands each published plant to `SystemIdentification.follow_plant`, which seeds a waiting experiment again. The accuracy load no longer waits on another store.
- The class is a seed older than the learned house. `git grep -n "seed_from_plant(" -- custom_components` returns two callers, `arm` and `follow_plant`. The routes that reach them, each closed here and checked in `tests/features_model.py`:
  - restart, either load order: seeded at the read;
  - a press before the thermal store is read: seeded at the read;
  - a rollback or reset of the learners while a fit waits: seeded at the next cycle's publish, which precedes the experiment's step;
  - a started experiment keeps its seed.
- The press had the same fault one step earlier. `async_arm_sysid` waited for the accuracy read only, so during startup it judged a converged house on no samples and armed a fit. It now waits for the thermal read too.
- A waiting fit whose plant loses its slab pair stands down with the arm's own reason. Before, the second seeding's answer was dropped.
- Not taken: the reviewer's sketch, corrections applied to a copy at the accuracy load. It clears the restart and leaves the press and the rollback.
- `arm`'s docstring said its gate refuses a slow slab mode; since #1329 it refuses only a missing slab pair. Corrected.
- No budget is raised: `class_excess_loc`, `max_class_loc` and `module_excess_loc` are recorded one lower each. `python3 tools/audit/archscore/score.py --diff 6f76527902` prints `Architecture score: dS -0.0006 WORSENS` (`coord_footprint` 2509 to 2510: the publish now reaches the experiment).
- Suites. At `ee57e0473d`, exit 0: `tests/entities.py` (3278 checks), `tests/features.py` (6487), `tests/doc_claims.py`, `tests/structure.py`, `tests/typing_ruler.py`. At `a7d74cedd5`, exit 0: `tests/features_model.py` (367), `tests/features_actuation.py` (212), `tests/finite_boundary.py`, `tests/guard_pins.py`, `tests/optimality.py`, `tests/backtest.py`, `tests/golden.py` in drift mode against the merge base `ab2570b5d1`, `tests/env_drift.py`, `tests/card.mjs`, and every other script the scoped gate names except those listed next. The later commits add two mutant pins and shorten one test fake in `tests/features.py`.
- Red then: `tests/class_ratchet.py`, on `N-stale-step-actuation` alone; it passes at this head. Left to CI: `tests/stress.py`, `tests/harness_headers.py`.
- `tests/arch_score.py`: 280 checks pass at `ee57e0473d` with the calibration pool forced to `fork` by a driver outside the tree. As written, its `spawn` pool in `tools/audit/archscore/calibrate.py` never returns in this container, at `6f76527902` as at this head, so it is not this change's; proposed for the round end, not built here.

Merge of `origin/main` `9e8d9ab5f8` (code at the head):

- One conflict, `tests/features_actuation.py`: both sides appended a section at the end. Both are kept, this group's three (#4457, #4698, #4444) before main's (#4481).
- `tests/structure_budgets.json`: `class_excess_loc` is 16307 (parents 16308 and 16325), `max_class_loc` 7374 (7374 and 7410), `module_excess_loc` 21463 (21463 and 21469). No budget is above both parents.
- `async_factory_reset` takes main's `async_read_landed` refusal over every restored store. This group adds the room-source store to that list, so an unreadable room-source file now refuses the reset too. A store never read, because no room source is configured, does not.
- One conflict git does not show, repaired in `3fd246fc14`: main declares in `store.DOMAINS["snapshots"]` the documents an undo point may hold, and this group adds the room-source store to the reset. Without the declaration the undo point's room-source document would skip the domain checks. `"room_source"` is added to that list.
- `tests/golden/` is byte-identical to main's: this branch claims no drift.
- Suites at the head `3fd246fc14`, exit 0: `tests/features.py` (6487 checks), `tests/features_actuation.py` (214), `tests/features_model.py` (373), `tests/features_inputs.py` (186), `tests/features_surface.py` (868), `tests/finite_boundary.py` (153), `tests/entities.py` (3291), `tests/structure.py`, `tests/class_ratchet.py`, `tests/env_drift.py --all` against `9e8d9ab5f8` (57 scenarios, no unclaimed drift), and `tests/arch_score.py` with its calibration pool forced to `fork` by a driver outside the tree.
- Suites at the merge `1ea6a4901c`, one line of `store.py` earlier, exit 0: the other scripts the scoped gate names, among them `tests/doc_claims.py` (478), `tests/guard_pins.py` (636), `tests/features_plan.py` (364), `tests/optimality.py` (97), `tests/config_flow_steps.py` (1041) and `tests/card.mjs`. Left to CI: `tests/stress.py`, `tests/harness_headers.py`.
- Main moved to `d46b45d398` during the runs. It merges without a conflict, so it is not merged here; on a local trial merge `tests/structure.py`, `tests/class_ratchet.py` and `tests/finite_boundary.py` exit 0.

## Head

`197f4dc99ba65d067d8679bf2585fd6625947284`

It merges the reviewed head of #4859, `c8e0dd05b9a12eacacb8aad1ebead141e3328554`, into `69b4891c5a569e4a2a6a4a7856c1bfb83877217b`, so #4859 merges first; that head holds main `c9c5b96f4f`. One conflict, in the
imports of `custom_components/heatpump_optimizer/sysid.py`: each side added a name (`Mapping` here, `field` there), and both stay. Everything else is git's and the ledger
driver's merge. `sysid`, `button`, `coordinator`, `accuracy` and `climate` import at this head, and no function #4859 removed is still called. D5 units at this head: `s2` 4375,
`s10` 3999, `s7` 4462.

`69b4891c5a569e4a2a6a4a7856c1bfb83877217b`, below this merge, is two commits on this pull request's live head `c0d43e053a743f378a5a7bd462e6b10e8fffa54a`: the merge of origin/main `7e94959af0a127d22db05755fe12af788637afbf`, without a
conflict and with no hand resolution, and one commit that changes `dev/audit/config/scopes.json` alone. No production line of this pull request changed. Figures elsewhere in
this body belong to the head they name.

Why the scopes change: main `7e94959a` alone holds 4501 text units in D5 seat `s2`, one over the cap of 4500, and this diff adds 17, so `tools/audit/check_scopes.py` refused it. Seat `s10` takes
`tools/release/**` from `s2`. The lines are the ones the rebuild of #4854 carries (`060eeb51`), so the later merge is clean. No cap is raised and no file leaves the audit.
Text units per D5 seat, cap 4500, counted by `check_scopes.py`'s own rule:

| tree | s2 | s10 | s7, the next to fill |
|---|---|---|---|
| main `7e94959a` | 4501 | 3827 | 4459 |
| main `7e94959a` with the move alone | 4329 | 3999 | 4459 |
| `69b4891c5a` | 4346 | 3999 | 4460 |

`check_scopes.py --repo . --ref HEAD` exits 0 at `69b4891c5a`. Its `--self-test` did not finish here (stopped after about 20 minutes without output on a loaded machine), so it is not
run there; it runs in the cloud and in `governance / instrument-self-tests`. This change does not touch the script.

`tests/class_ratchet.py`, `tests/entities.py`, `tests/harness_headers.py`, `tests/structure.py` and the feature suites were not run to an end at this head and are left to CI.

`c0d43e053a743f378a5a7bd462e6b10e8fffa54a` merges the authored code head `3fd246fc14627ede8b3a34258e12caf61a5e0e81` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`3fd246fc14627ede8b3a34258e12caf61a5e0e81`

It is one commit on `1ea6a4901cf403776d7b7bcc90ebfe3511e2be70`, which merges `origin/main` `9e8d9ab5f87b0ee0675a2e0323313b6158453bba` (v11.0.6) into `ee57e0473de1bc1a87ea4b2bfc3dc1c20ada3341`, which starts from the reviewed head `6f7652790259840bcea3311f67a7bfd1f61112f3`, whose repair started from `f6b680b606923372ff3dbed150c3043be2e49305`, which merges the earlier reviewed head `3a00e18d32d81381aae3db0eb2f99f2d76431ab5` onto `batch/r12-w1b`.

## Mutation proof

`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 241d4b36b1f5226c8b6927e47252ba45f3f5770a...HEAD --mutant ... --cmd ...`:

- `#4444`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1434 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `#4456`: `PROOF custom_components/heatpump_optimizer/button.py:170 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `#4456`, repair round 1, `--diff f6b680b606...6acc8043fc --cmd 'python3 tests/features_model.py'`, the stored kind and the second seeding:
  - `PROOF custom_components/heatpump_optimizer/sysid.py:2806 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:8176 CALL_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `#4457`: `PROOF custom_components/heatpump_optimizer/coordinator.py:4356 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `#4697`: `PROOF custom_components/heatpump_optimizer/learning_freeze.py:142 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `#4698`: `PROOF custom_components/heatpump_optimizer/coordinator.py:10671 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

- `#4456`, repair round 2, each mutant alone in a `git archive` copy of the head against `PYTHONPATH=tests:tests/hastub python3 tests/features_model.py` (367 checks, all pass on the head and on a docstring-only edit):
  - the publish at the thermal read dropped: 2 checks fail, both on a restored fit's seed;
  - `follow_plant` not called: 3 fail, the restart, the rollback and the load order;
  - the press waiting for the accuracy read only: 1 fails, the press during startup;
  - `follow_plant` seeding a started experiment too: 1 fails;
  - the stand-down dropped: 1 fails.
- `python3 tests/mutation_table.py --pin-killed --base 6f76527902` over `tests/features_model.py` and `tests/features_actuation.py`: 2 pinned, 0 left.

- The undo point's room-source declaration: at `1ea6a4901c`, without it, `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` exits 1, `1 of 153 FINITE BOUNDARY CHECKS FAILED` (every store a reset keeps is declared). At `3fd246fc14`, 153 of 153 pass.

`#4722` manual 1-line mutants in a `git archive HEAD` copy against `PYTHONPATH=tests:tests/hastub python3 tests/features_model.py` (unmodified head passes 340/340):

- `accuracy.py:161` `LEAD_SIGMA_ALPHA = 0.05` -> `0.1`: exit 1, `1 of 340 FEATURE CHECKS (MODEL SEAM) FAILED` (`var=0.45999999999999874 const=0.3999999999999986`).
- `accuracy.py:567` `plan_promise` clamp dropped (`steps = int(round(PROMISE_SPAN_H / dt_h))`): exit 1, `1 of 340 FEATURE CHECKS (MODEL SEAM) FAILED` (`short=None full=97`).
- `accuracy.py:72` `PROMISE_DAYS = 2` -> `4`: exit 1, `1 of 340 FEATURE CHECKS (MODEL SEAM) FAILED` (`kept=['2026-03-14', '2026-03-15', '2026-03-16', '2026-03-17']`).

## Null control

Baseline (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`) vs HEAD (`9b0415ef22dea79a96ee16299b0aa1fbc05cd18d`) on finder harnesses (sha1 noted per file):

- `#4444` (`factory_reset_e2e.py`, sha1 `bf734e8825ff931736114d05c519c093416a7b83`): baseline `learned_survivors=1` (`0.9`, `samples after=40`), `null_learned_survivors=0`; HEAD `learned_survivors=0` (`0.08`, `samples after=0`), `null_learned_survivors=0` (`wiring_lost=3` is out-of-scope `#4443`, `null_wiring_lost=0`).
- `#4456` (`entA_sysid_restart.py`, sha1 `48bf6b78ce754b50ef44e605dd12404e14d73f5f`): baseline `armed_after_restart=0`, `sweep_armed_after_restart=0`, `fit_gap_kept_after_restart=0`, `null_armed_after_refresh_without_restart=1`; HEAD `armed_after_restart=1`, `sweep_armed_after_restart=1`, `fit_gap_kept_after_restart=1`, `null_armed_after_refresh_without_restart=1`.
- `#4456`, repair round 2, the reviewer's `ev/gains_seed.py` from `probe/pre-4843-6f765279` (learned profile 0.9 kW, configured 0.3 kW), unchanged at both ends, loads together and one after the other alike. At `6f76527902` the prior is 0.900 at the press and 0.300 after the restart. At the repair it is 0.900 and 0.900. Null, learner off: 0.300 and 0.300 at both ends.
- `#4456`, repair round 2, the new checks on the unfixed production code: the restart, the early press, and the rollback and reset fail; the started experiment and the learner-off arms read the same at both ends. A press during startup on a converged house armed; at the repair it is refused, as it is after startup. Null: an unconverged house is armed either way.
- `#4456`, repair round 1, `PYTHONPATH=tests:tests/hastub python3 tests/features_model.py`: the new checks run both stores' real loaders with one read held back, in each order. With the production files of `f6b680b606` (the test passing that signature's `learner_samples=0`), 3 of 362 checks fail: a stored probe restarts as `fit` when the thermal store loads last, a stored fit restarts as `ceiling_probe` when the accuracy store loads last. At the repair, 362 of 362 pass. Null: an empty record arms nothing in either order, at both ends.
- `#4457` (`entA_comfort_override_lost.py`, sha1 `dfd97a4b9e9abea759d5f3de1bb8ce3533cebdfb`): baseline `overrides_counted=0`, `null_learning_off_overrides=0`, `null_no_reload_overrides=8`; HEAD `overrides_counted=5`, `null_learning_off_overrides=0`, `null_no_reload_overrides=7` (per-step trace `listener=True` vs `listener=False` matches 5/5 identically on all 8 steps; pre-merge `bcd63389ac` run at `2026-12-21T22:48Z` printed `8`/`8`).
- `#4697` (`m3_hybrid_owns_dhw_plant.py`, sha1 `9b72ebb59241240f0845cba0e050a921cf8ce153`): baseline `contaminated_standby_ingested=5`, `contaminated_dhw_probe_admitted=6`, `contaminated_standby_rate=0.1354`, null `5/6/0.1354`; HEAD `contaminated_standby_ingested=0`, `contaminated_dhw_probe_admitted=0`, `contaminated_standby_rate=0.3000`, null `5/6/0.1354`.
- `#4698` (`m3_comfort_override_freeze.py`, sha1 `3def2ddd9e7ab76c2124597f3ecf82568a275ff8`): baseline `contaminated_ingested_total=4` (4 arms `1`/`0.600`, clean `1`/`0.600`); HEAD `contaminated_ingested_total=0` (4 arms `0`/`0.000`, clean `1`/`0.600`).
- `#4722` (`d3s2_probe.py`, sha1 `02b196873e677e06f021ca121470cc2d68840ef4`): baseline and HEAD `lead_sigma_alpha=0.43` (null `0.4`), `promise_clamp=96` (null `97`), `promise_days=2` (suite check `1` in both); pinned by `tests/features_model.py`.

## Figures

none

## Red checks

- `governance / wave-script` at `c0d43e053a` (job 159140921162): `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904
  repaired it. This head holds #4904, and the same check is green on main `7e94959a` (job 159154055304). The cheaper detector is the script itself, run locally.
- `gate` at `c0d43e053a` (job 159146400444): it aggregates that red and runs that were cancelled before a verdict, `governance / env-matrix` among them.
- `check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): refused this diff merged with main `7e94959a`; repaired as described under `## Head`. That command is
  the cheaper detector; it exists.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
Repair round 1: `tests/entities.py` caught `archscore.shared_inplace_writes` above its `ci_budgets.json` row on a draft of this repair, before any push. The seeding became a method of the class that owns the fields. No CI run exists at the new head.

- `tests / typing`: red on a commit of the batch below this head, not on this group's. Of the 11 commits in `origin/main..3a00e18d32`, the check ran on three and none failed: `3a00e18d32` and `8f4b36f271` success, `74a9878f59` cancelled. `tests/typing_ruler.py` exits 0 at `6acc8043fc`. The cheaper detector is that script, 23 s here, already in the scoped gate.

- `governance / policy-docs` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / closures` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: `tests/class_ratchet.py` read N-stale-step-actuation 31 above its record of 30 before this merge. The cause was the enumerator, fixed by #4873, which this head now holds: the script exits 0 here with every count at its record.
- Repaired here, both red at `8f4b36f271` (run 51210915602) and green at main `c2f41ca8ac`:
  - `tests / fast (3.14, 2/4)`: `tests/entities.py` had 3 failures because `ComfortLearner.observe_quiet_period` was not in the N-confounded-learner census. It is registered as guarded.
  - `tests / fast (3.14, 3/4)`: N-silent-zero read 53 above 52. A setpoint override refused by a freeze now logs the reason instead of returning silently.
  - `tests / mutation`: 26 unpinned sites. All 26 are pinned here by `tests/mutation_table.py --pin-killed`, 0 left.
- Cheaper detector: `tests/class_ratchet.py` takes under a minute, and the fixer's scoped gate already names it. The first handoff did not list it.

## Forward-carry

none

## Friction

none

## Approval

None recorded here. The diff against `origin/main` `9e8d9ab5f8` touches no policy file: `git diff --stat origin/main HEAD -- .claude .cursor dev/governance CLAUDE.md` prints nothing.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

## Unpinned sites

Repair round 1: `python3 tests/mutation_table.py --pin-killed --base f6b680b606` left none; every new site is pinned, and the pins of the lines it rewrote are dropped.

The 23 sites named here before came with `batch/r12-w1b`; main now holds those lines, so they are not in this diff.

None. All 26 sites this diff adds are pinned under `tests/mutation_ledger/killed_by/`, each by a driver measured to kill it. Eight of them had survived every driver tried; four new checks in `tests/features_model.py` kill them.




