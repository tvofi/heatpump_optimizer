Makes the N-stale-step-actuation enumerator join a call to the definitions it reaches instead of to every function of the same bare name (#3764). PR #4843's `record_setpoint_override`, which writes no actuator, read as a new seam of the class through that join.

- `self.x` joins the class, its package bases and every override; `self._attr.x` the class each assignment of the attribute builds; a plain or module-qualified name its definition or import.
- A call the tree does not decide keeps the bare-name join. An attribute stored from outside its class, a rebound name and an unannotated factory are all undecided. No function name or file is special-cased.
- Holds #4839's head `992ff1e995`, merged in: any `STEP_CALLS` lookup marks a step-keyed function there, and calls resolve as above. The seam list is the same 26 before and after that merge. This pull request opens only after #4839 merges.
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

Seams that join. The function each one reads the cut through no longer counts as a writer, so it is a getter of the cut and a writer that calls it is listed. The old rule missed them; none is new code, and this pull request does not judge whether each is a late write.

- Through `arbiter_inputs`: `_write_supply`, and in `pump_arbiter.py` `_lead_mode`, `_listen`, `_release_row`, `apply`, `write_supply`.
- `_arbitrate`: through `pump_arbiter.hold`.
- `_async_first_refresh_light`: through `_build_data_dict`.
- `_async_update_data`: through `_build_data_dict` and `_publish_uncycled`.
- `async_apply_held`: through `_publish_uncycled`.
- `async_run_optimization`: through `_cut_action`, `_file_lead_predictions`, `_run_system_identification` and `_solve_record`.
- `_async_learn_interval`: through the house, lower-floor and heat-span learners, `_observe_hybrid_interval`, `_closed_carrying_lower_zone` and `_propagated_slab`.
- `_async_watch_learning_drift`: through `_inputs_unhealthy`.
- `_fold_flow_lift`: through `_learning_frozen`.
- `async_step_factory_reset` (`config_flow.py`): through `async_factory_reset`.

PR #4843's code head `d938b63e1b` reads 26 with this branch merged in, every other class count at its record, and lists neither `record_setpoint_override` nor `async_set_target_temperature`. The latter writes the user's requested temperature to the entry options, not a value of the cut step.

## Head

`e782516aba75061ef6473583eacf3c020d77663a`

## Mutation proof

By hand, on the rule itself: the call join in `scan` put back to every function of the bare name. `python3 tools/audit/classes/n_stale_step_actuation.py --controls` then fails: the null reads 1 (want 0) and all four plants read 2. The tree count is not a control. At the head all five hold.

## Null control

`--null` holds a learner calling `self._log.record` beside another class's `record` that writes: 0 at the head, 1 under main's rule on the same fixture. Each planted shape (`direct`, `getter`, `helper` on another object, `undecided` receiver) reads 1 at the head.

## Figures

- 26 seams at the head, 30 at main: `python3 tools/audit/classes/n_stale_step_actuation.py`
- null 0, each of 4 plants 1: `python3 tools/audit/classes/n_stale_step_actuation.py --controls`
- 3254 entity checks, 0 failed: `PYTHONPATH=tests:tests/hastub python3 tests/entities.py`
- 18 classes, 0 failed, every count at its record: `PYTHONPATH=tests:tests/hastub python3 tests/class_ratchet.py`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
