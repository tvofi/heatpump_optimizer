Makes the N-stale-step-actuation enumerator join a call to the definitions it reaches instead of to every function of the same bare name (#3764). PR #4843's `record_setpoint_override`, which writes no actuator, read as a new seam of the class through that join.

- `self.x` joins the class, its package bases and every override; `self._attr.x` the class each assignment of the attribute builds; a plain or module-qualified name its definition or import.
- A call the tree does not decide keeps the bare-name join. A name is undecided once anything but a plain `def`, an import or a method's `self.x = C()` binds it: a class body (field, alias, conditional or decorated def), a store from outside the class or by name (`setattr`, `__dict__`, `vars`, `globals`), a `global` or `match` rebinding, a class whose bases, metaclass, `__new__` or decorator are not decided. No function name or file is special-cased.
- A factory `C.make()` is decided from what its returns build, not from its annotation, which may name a Protocol.
- `--shapes` plants one stale write per such binding (`SHAPES`) and the gate requires every one listed. It holds the review's eight and the siblings of each cause; the head the review blocked loses 45 of the 50, main's bare-name rule loses none. The docstring states what stays unfollowed: a function reached under another name, a name assembled at run time or relayed through more than one call, a module patched through something other than its own binding, and a getter that an undecided join makes a writer.
- Holds #4839's head `992ff1e995`, merged in: any `STEP_CALLS` lookup marks a step-keyed function there, and calls resolve as above. The seam list is the same 26 before and after that merge.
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

PR #4843's head `3a00e18d32` reads 26 with this head merged in, and lists neither `record_setpoint_override` nor `async_set_target_temperature`. The latter writes the user's requested temperature to the entry options, not a value of the cut step.

## Head

`259587f715bacfc4427e8002457aea3818d05a27`

## Mutation proof

By hand, on the rule itself: the call join in `scan` put back to every function of the bare name. `--null` then reads 1 (want 0), so `--controls` fails.

By hand, each clause that leaves a name undecided removed or inverted, one at a time, 35 clauses: every one makes `--shapes` print at least one `LOST` line and exit 1. For the review's eight:

- class-body names in `attr_classes`: loses `dataclass_field`, `class_attr`, `class_attr_if`
- class-body names in `method`: loses `class_alias`, `method_if`, `method_property`
- stores by name: loses `attr_setattr`, `object_setattr`, `dict_update` and 7 more
- `ast.MatchAs` in `_bind_of`: loses `match_capture`, `match_module`
- factory returns read from the annotation again (the blocked head): loses `protocol_factory`, `factory_annotation`

`mutant_run.py --probe` on the one site its `--list` draws as `LINE_REVERT`, with `--controls` as the command:

`PROOF tools/audit/classes/n_stale_step_actuation.py:655 LINE_REVERT: killed by tools/audit/classes/n_stale_step_actuation.py, which the diff changed; green on the head and on an inert edit`

The corpus came first: at `20c966539ef7b3f970e7c05a3ab6f018fbb4719a` it lost 41 of its first 44 shapes.

## Null control

`--null` holds stale-valued calls the tree does decide, beside another class's `record` that writes: a learner through a constructor, one through a factory, and a logger. It reads 0 at the head and 1 under main's rule. Each planted seam (`direct`, `getter`, `helper` on another object, `undecided` receiver) reads 1.

The precision is kept: the tree's seam list is identical, line for line, to the one at `20c966539e`.

## Figures

- 26 seams at the head, 30 at main: `python3 tools/audit/classes/n_stale_step_actuation.py`
- 50 of 50 shapes listed: `python3 tools/audit/classes/n_stale_step_actuation.py --shapes`
- null 0, each of 4 plants 1, shapes 50: `python3 tools/audit/classes/n_stale_step_actuation.py --controls`
- 3256 entity checks, 0 failed: `PYTHONPATH=tests:tests/hastub python3 tests/entities.py`
- 18 classes, 1 failed, inherited (see Red checks): `PYTHONPATH=tests:tests/hastub python3 tests/class_ratchet.py`

## Red checks

`tests/class_ratchet.py`: `N-swallowed-failure` reads 56 against its record of 54. Inherited: main `7669b3f807` and the merge base `c696b9e580` read the same 56 (`python3 tools/audit/classes/ratchet.py N-swallowed-failure`), and this diff touches no production file. The check itself is the cheap detector; the count belongs to #3784, not to this class. Every other class is at its record.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

