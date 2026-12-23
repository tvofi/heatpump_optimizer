Makes the N-stale-step-actuation enumerator join a call to the definitions it reaches instead of to every function of the same bare name (#3764). PR #4843's `record_setpoint_override`, which writes no actuator, read as a new seam of the class through that join.

- `self.x` joins the class, its package bases and every override; `self._attr.x` the class each assignment of the attribute builds; a plain or module-qualified name its definition or import.
- A call the tree does not decide keeps the bare-name join. An attribute stored from outside its class, a rebound name and an unannotated factory are all undecided. No function name or file is special-cased.
- Calls made through a callback passed as a value are not followed, as before; the docstring now says so.
- The record goes down from 30 to 26 in `dev/audit/config/class_ratchet.json`, and `bugclasses.json` states the new reading.

Seams at main `c2f41ca8ac`: 30 before, 26 after; 11 stay, 19 leave, 15 join.

Seams that leave, each with the call on its old path to a write that the bare-name rule joined wrongly:

- `_async_learn_buffer_cooling`, `_async_learn_heat_span`, `_async_learn_house_heat_loss`, `_async_learn_lower_floor_loss`, `_closed_carrying_lower_zone`, `_propagated_slab`, `_update_external_heat_detection`: `_LOGGER.error` is the logging module's, not a package function named `error`.
- `_build_data_dict`: `refusal` is `hybrid_source.refusal`, not its 2 namesakes.
- `_cut_action`: `boost.apply` is that module's function, not its 2 namesakes; it adopts the action and writes nothing.
- `_cycle_on`, `arbiter_inputs`: `self.read` is `InputReader.read`, not its 2 namesakes.
- `_detect_immersion`: `self._immersion_log.note` is `EvidenceNotes.note`, not its 5 namesakes.
- `_fold_cop_evidence`: `self._measured_cop.record` is `MeasuredCop.record`, not its 6 namesakes.
- `_observe_frequency`: `self._freq_watchdog.reset` is `FrequencyWatchdog.reset`, not its 3 namesakes.
- `_observe_hybrid_interval`: `offered` is `hybrid_source.offered`, not its namesake.
- `_power_headroom`, `_run_system_identification`, `_solve_record`, `_track_realised_peak`: `self._release` is `UnflaggedCharge._release`, not its namesake.

Seams that join: `arbiter_inputs`, `_build_data_dict`, `_learning_frozen`, `_cut_action` and others no longer count as writers, so they are getters of the cut, and a writer that calls one is listed. They are `async_step_factory_reset`, `_async_first_refresh_light`, `_async_learn_interval`, `_async_update_data`, `_async_watch_learning_drift`, `_fold_flow_lift`, `_write_supply`, `async_apply_held`, `async_run_optimization`, and in `pump_arbiter.py` `_arbitrate`, `_lead_mode`, `_listen`, `_release_row`, `apply`, `write_supply`. The old rule missed them; none is new code. This pull request lists them and does not judge whether each is a late write.

PR #4843's code head `c0fd21b7eb` reads 26 with neither `record_setpoint_override` nor `async_set_target_temperature` listed. The latter writes the user's requested temperature to the entry options, not a value of the cut step.

## Head

`799bb3888efaa485e798818580129b38f04c0a2f`

## Mutation proof

By hand, on the rule itself: the call join in `scan` put back to every function of the bare name. `python3 tools/audit/classes/n_stale_step_actuation.py --controls` then fails: the null reads 1 (want 0) and all four plants read 2. The tree count is not a control. At the head all five hold.

## Null control

`--null` holds a learner calling `self._log.record` beside another class's `record` that writes: 0 at the head, 1 under main's rule on the same fixture. Each planted shape (`direct`, `getter`, `helper` on another object, `undecided` receiver) reads 1 at the head.

## Figures

- 26 seams at the head, 30 at main: `python3 tools/audit/classes/n_stale_step_actuation.py`
- null 0, each of 4 plants 1: `python3 tools/audit/classes/n_stale_step_actuation.py --controls`
- 3254 entity checks, 0 failed: `PYTHONPATH=tests:tests/hastub python3 tests/entities.py`
- 14 classes, 0 failed: `PYTHONPATH=tests:tests/hastub python3 tests/class_ratchet.py`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
