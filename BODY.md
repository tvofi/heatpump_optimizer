A number from outside is now read in one way, so a damaged value no longer means one thing in one place and something else in the next. Until now more than a hundred places each decided by hand what counts as a number, and they differed on true and false, on text, on "not a number", on infinity and on integers too large for a decimal number. Some raised, some took `true` for 1.

`const.finite_float` stays the owner. `typed_number` now also refuses what is not finite. Three small readers stand on them: `typed_int`, `finite_floats` (it was `drift._finite_floats`) and `stored_count`, which holds the rule `thermal_learning` had for a sample count. What a number is, is decided there; what its absence means stays each place's own: refused, the value in force kept, or the default. `_r13_number_places_pins` in `tests/guard_pins.py` states that answer for 39 places.

`tests/finite_boundary.py` now finds a hand-written read in any spelling: a conversion whose error is caught, a type test against a numeric type, or a conversion straight off an entity's state or a stored value. A new one fails the check. 29 reads stay, each listed with its count and its reason; 11 of them are in `replay_doc.py`, which the export loads on its own. The setup assistants keep theirs: R13-ASSISTANT-REMOVAL deletes those files, and the check names the sites it leaves to it.

What changes in behaviour, all of it on damaged input:

- A learned value whose sample count is unreadable is not applied (#5271). The tank's cooling rate had the same order and has the same repair.
- One unreadable power or outdoor reading no longer spoils a defrost bucket for good (#5117). An unreadable humidity reads as an absent one.
- `true` in a stored peak, draw, matrix or count is not 1 (#5268, #5403).
- `store._poisoned` sees a numpy scalar as the number it holds; its text says why it is stricter than `entity._finite` (#5405).
- The heat curve's stored figures are read through the door too. Text in one of them stopped its writes for good.
- A position for the plant diagram that is not a finite number is refused when a service call sends it.
- A direction of the learned switch-price pair that is text reads zero alone, as one that is not finite already did. `tests/features.py` pinned the old answer, zero for both, and its expectation is changed.
- A trace cell of a select whose state is the word `nan` shows the word instead of a gap.

The four class fields that hold the config entry are typed, and `tests/doc_claims.py` reads class fields as well as parameters (#5151).

Two other shapes were weighed. Adding `OverflowError` to the 16 handlers the findings list would have left the other differences and no check. A list of forbidden places would have to be kept by hand; the check reads the code.

Closes #5117
Closes #5151
Closes #5268
Closes #5269
Closes #5270
Closes #5271
Closes #5402
Closes #5403
Closes #5405

Refs #3757

## Head

9986782d2111aa33ce0067bbc3bf82b259caead0

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/emitter_learning.py:620 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/arbiter_record.py:405 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

`python3 tests/mutation_table.py --scope changed --pin-killed` leaves no added line unpinned, and `--max 0` passes. The diff deletes the pins of the lines that are gone.

## Null control

On main the check finds 171 hand-written reads and fails; here it finds 45, each an owner, a listed site or one of the assistants' own. It also reads 34 planted spellings, and finds none in 12 clean ones.

`dev/audit/harnesses/r13_number_door_null.py` runs 128 houses through two cycles, a restart that loads a healthy history, and one cycle more, here and on main: one and two floors, floor heating and radiators, the four valve modes, with and without a buffer tank and hot water. None differs in its payload, plan, service calls or stores. With one stored count made unreadable, the four houses that hold it do differ, so the comparison sees.

`dev/audit/harnesses/r13_number_door_spoiled.py` puts 13 damaged values into every leaf of 23 stored documents, here and on main. No healthy document loads differently. Every difference is `true`, text in a list of numbers, a count no learner could have written, a value whose count is unreadable, or one that is not finite and came past the store's own scrub.

## Figures

- Finders' harnesses, main and here: sites that raise on a huge integer 14 and 0, and 7 and 0; defects of the scalar loader 4 and 0; matrices of `true` taken 1 and 0; numeric disagreements with the owner 6 and 0; `true` taken as 1 in 5 places and 1, the assistant's; untyped entry fields 4 and 0. They are on the finders' refs, not in the tree.
- #5117's harness stops at the head on its own assertion, because `delivered_ratio` now gives None. Driven directly, one unreadable ratio leaves 1 spoiled cell on main after 500 good samples and 0 here.
- The two leaf scrubs still differ on 4 of 9 probes, by design; the fifth, the numpy scalar, was the hole.
- Houses that moved, of 128: 0. `python3 dev/audit/harnesses/r13_number_door_null.py --before <main>`
- Damaged documents, 3718 cases: 13 raise on main and 0 here. `python3 dev/audit/harnesses/r13_number_door_spoiled.py --before <main>`
- Python calls on the event loop in a cycle rise by about 110, to 13562 of 13606 allowed in the tightest case; main stands at 13450. `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`
- Architecture score against the merge base: dS +0.0007. `python3 tools/audit/archscore/score.py --diff origin/main`
- Structure: class excess 13936 to 13851, module excess 16625 to 16617, functions over complexity 15 from 23 to 22. `python3 tests/structure.py`
- Seams the class census still lists: P1 from 70 to 35, P2 from 33 to 31, both recorded. `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py P1 P2`
- The package loses about 220 lines net.

## Review points answered

- The class record was twice the measured count: fixed, P1 is recorded at 35 and P2 at 31.
- `apply_topology` let a position through that is not a number: fixed, the call is refused.
- `zone_learning.stored_splits` had its own copy of the count rule: fixed, it uses `stored_count`.
- Ten places a reviewer had left unexamined were read. Nine take a value already checked: in `zone_flow.py` by the form, in `coordinator.py`, `topology.py` and `price_model.py` by an earlier reader, in `issued_forecasts.py` and `draw_range.py` by a test beside the read.
- The tenth is not closed. `scenario_offer.py` converts the recorder's hourly statistics with `float()`, as main does. It drops what is not finite, but text would raise, and the check does not see a read of a statistics row. The recorder stores these as numbers, so no case at a home is known.
- In a damaged heat curve record, an unreadable `previous` now reads as none. If the write it belongs to was lost too, the curve's own setting can pass as a change made by hand. A record whose `previous` is empty does the same on main, and text there used to stop the writes for good.

## Red checks

none

## Forward-carry

- Both R13-LEARNER-LAWS and this group write `_stored_leads` and `_stored_pending` in `accuracy.py`; one owner has to be named, and these bodies pass the check. Its `drift.DriftDays.from_dict` is a hand-written read. Carry: R13-LEARNER-LAWS
- The check refuses `notifier.Told.load` as it stands on that group's branch. Carry: R13-MESSAGE-PATH
- It refuses a read in the help check that branch adds. Carry: R13-HELP-PAGE
- It refuses `config_flow._widget` and a read in the ranges module that branch adds. Carry: R13-SETTINGS-TABLE
- The solar reading has no upper limit: one of 65535 W/m2 moves the modelled slab by up to 0.16 K. Carry: R13-SEAM-READINGS
- The event loop's budget of calls is 1.5 times a record main already reads at 1.48. The next group that adds a call in every cycle meets it. Carry: R13-SEAM-SPEED

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
