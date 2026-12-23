Makes the N-stale-step-actuation enumerator join a call to the definitions it reaches instead of to every function of the same bare name (#3764). PR #4843's `record_setpoint_override`, which writes no actuator, read as a new seam of the class through that join.

- `self.x` joins the class, its package bases and every override; `self._attr.x` the class each assignment of the attribute builds; a plain or module-qualified name its definition or import.
- A call the tree does not decide keeps the bare-name join. The module docstring states what leaves a name undecided and, by category, the residue no clause follows. No function name or file is special-cased.
- `--shapes` plants one stale write per such binding (`SHAPES`), and the gate requires every one listed. It holds the shapes both review rounds named and the siblings of each cause; main's bare-name rule loses none of them.
- The seven writes the round-2 review names are undecided now, each cause closed as a rule:
  - `lazy_import_rel_name`, `lazy_import_rel_kw`: an outside call decides nothing but `logging.getLogger(...)`, so no import call, relative or through `__name__`, reads as an outside object.
  - `dict_handed`, `dunder_dict_handed`: a store by name opens the strings of the function it is in, of the statement that calls it, of a function its `__dict__` is handed to or returned to, and of the constants any of those reads.
  - `getattribute`: a class that defines or is given `__getattribute__`, `__setattr__`, `__new__` or `__class_getitem__`, or that has a metaclass or a replacing decorator, is not decided.
  - `own_callback_used`, `own_dataclass`: a decorator name the package binds anywhere is not a plain one.
- The review's unpinned guard is planted as `heir_attr`.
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

`906abf5d391d4b96ff899309f6d0cc76fe320d39`

## Mutation proof

By hand, on the rule itself: the call join in `scan` put back to every function of the bare name. `--null` then reads 1 (want 0), so `--controls` fails.

By hand, 40 further mutants, one per clause this round adds or changes: every one makes `--shapes` lose at least one shape. For the review's items:

- the outside-call allow-list removed: loses `lazy_import_relative`, `lazy_import_package`, `lazy_import_self`, `outside_object`
- the functions a `__dict__` is handed to not read: loses `dict_handed`, `dunder_dict_handed` and 5 more
- `HOOKS` not looked for in a class: loses `getattribute`, `getattribute_self`, `getattribute_heir`, `getattribute_alias`, `setattr_dunder`
- decorators matched by bare name again: loses `own_callback` and 3 more; for classes, `own_dataclass`
- `attr_classes` reading a class and its bases only: loses `heir_attr`

`mutant_run.py --probe` on a site its `--list` draws as `LINE_REVERT`, with `--controls` as the command:

`PROOF tools/audit/classes/n_stale_step_actuation.py:820 LINE_REVERT: killed by tools/audit/classes/n_stale_step_actuation.py, which the diff changed; green on the head and on an inert edit`

The rule at `f6db76ab76` loses 43 of the 96 shapes.

## Null control

`--null` holds stale-valued calls the tree does decide, beside another class's `record` that writes: a learner through a constructor, one through a factory, and a logger. It reads 0 at the head and 1 under main's rule. Each planted seam (`direct`, `getter`, `helper` on another object, `undecided` receiver) reads 1.

The precision is kept: the tree's seam list is identical, line for line, to the one at `f6db76ab76`. A draft that opened every string of a calling function moved that list to 28 seams, so the comparison can fail.

## Figures

- 26 seams at the head, 30 at main: `python3 tools/audit/classes/n_stale_step_actuation.py`
- 96 of 96 shapes listed: `python3 tools/audit/classes/n_stale_step_actuation.py --shapes`
- null 0, each of 4 plants 1, shapes 96: `python3 tools/audit/classes/n_stale_step_actuation.py --controls`
- 3256 entity checks, 0 failed: `PYTHONPATH=tests:tests/hastub python3 tests/entities.py`
- 18 classes, 1 failed, inherited (see Red checks): `PYTHONPATH=tests:tests/hastub python3 tests/class_ratchet.py`

## Red checks

`gate`, through `tests/class_ratchet.py`: `N-swallowed-failure` reads 56 against its record of 54. Inherited: this diff touches no production file. Main `ed93672c04` holds #4874, which clears it: this head merged with that main reads 18 classes, 0 failed. The branch does not merge main, as the two do not conflict. The check itself is the cheap detector; the count belongs to #3784. Every other class is at its record.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

