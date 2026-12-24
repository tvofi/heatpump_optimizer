Fix review: merge e586a2f4d44a44230c9330d79f0d7f6b22e9503f

R12-SEAM-inputs-freshness-F, first full reading. Base 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742 (the stack: main b3809bfe1a, #4908, the actuation step, #4909); the group's own diff is two commits. Read whole: production, strings in English and six languages, docs, tests and body. Finding texts read from design-input/r12-finding-texts. Nothing blocks.

pending-ci: gate

## What I ran

- An own probe (ev/own_probe.py) on base and head:
  - The next night window against a walk over the calendar, 16 window sets at 192 instants each: base 208 of 3072 wrong, head 0. A whole day alone answers no window and does not fit the pump.
  - The early cut-off's defrost flag: at the base an "on" 45 minutes old and one stamped a minute ahead exempt the pump; at the head neither does. A fresh "on" does at both.
  - Outside heat, a fire confirmed on the meter and the meter then unread: a tank that keeps rising holds it at both ends; one that rises and falls in turn releases it at the head within 3 of 72 passes, at the base it never did.
  - The six secondary sensors silent for three days: all six are named once the source has repeated a value. See note 1 for the case where it has not.
- `tests/features_inputs.py` at the head: 241 of 241.

Not run: `tests/features.py`, `entities.py`, `manual_plan.py`, `config_flow_steps.py`, `structure.py`, the goldens, the stress lane, mutation, the finders' own harnesses. The body's figures for them are the author's.

## The points asked for

- **A reading that arrives late or goes back in time.** Every reading passes the one age gate, which refuses a stamp ahead of the clock. The plan's own stamp is brought back to the clock at each cycle's read, so the age limit runs from there. The peak guard's meter event now passes the same gate.
- **The first pass after a restart.** No value from before the restart is used: the floor return starts empty, the detector needs three samples, and an unread meter is unknown and not "off". A plan handed over with a stamp ahead of the clock reads as age 0 until the first cycle's read corrects it.
- **Two ways to measure age?** No. This group uses `inputs.state_stamp` for the time and `inputs.source_polls` with `age_limit_for` for the limit, as the rest of the code does. R12-SEAM-actuation-feedback asks something else, how often a source reports, and must take that from the time between reports. It should keep taking the stamp itself from `state_stamp` and the readings from `InputReader`. This group should not take over the pace rule: a still sensor is slow and healthy.

## Notes

1. A polled source counts as reporting on change until it has been seen repeating a value (ADR-R12-002). If it falls silent before that, it is not named after three days: solar production, humidity and the buffer room are then quiet and unused, and cold-water inlet, compressor frequency and export price stay in use. It is the approved rule and not new here, and the new record makes it rarer, because every cycle now looks at these sensors. The body names it for the fee and export price, not for the health list.
   Carry: dismissed: the approved rule of ADR-R12-002, and the case ends at the first repeated value or restart
2. A solar inverter that goes `unavailable` at night turns the Input Problem sensor on every night. The body says so. No repair notice or plan depends on it.
   Carry: dismissed: stated in the body, and the same rule every other input has
3. The module text of `quiet_windows.py` now puts the new condition, that the pump runs with its capacity-limited entity on, inside the sentence credited to tvofi's ruling of 2026-10-04. That ruling is the preference for a measured figure; the condition is this group's repair of D6-s11-07. Move it to a sentence of its own.
   Carry: R12-TEXT-comments-production
4. The rewritten check in `tests/features.py` is named and explained in the body. It keeps the protective half: whatever the switch reads, the window's cap stays.
   Carry: dismissed: explained in the body, and the new check asserts more than the old one
5. The body does not say how #3774 ends. The quiet rule for sensors that rest on one value answers part of it. One line is owed before the pull request opens: closed, or open and why.
   Carry: #3774
6. The event's reader is built anew for each meter event, so its memory of which sources poll and its one-time warning start empty each time. A fresh event carries its own stamps, so no reading is judged wrongly by it.
   Carry: dismissed: no effect on a reading
7. `tests/doc_claims.py` is red at the base for a comment in `tests/features_plan.py` this group does not touch, by the body's account.
   Carry: #4909

## Joining it

The conflicts are the same four files with batch C (4cc3d7f1), M2 P4's first head (f0719d51) and the solver join (7d56e142): `coordinator.py` in two places, the end of `tests/features_inputs.py` where both sides add checks, and the two budget files.

- **Imports:** keep `adopted_currency` and add `not_ahead`.
- **`_fold_away`:** batch C's version must win. It asks `away.setback_floor_c`, the floor the solve holds, and it keeps the setback through the recovery hours before the return. This group's version would drop both. Its checks here pass a payload dict and must be rewritten to batch C's signature. The boolean target of D7-s3-05 then belongs where `AwayState` takes its temperatures, because `setback_floor_c` would turn it into 1.0 °C for the plan too.
- The rest of `coordinator.py`, and all other production files, merge without a conflict. In the merged trees every name this group adds or removes is accounted for by search. I did not run a merged tree.
  Carry: dismissed: advice for the join of this head itself; the seat that joins it reads this verdict
