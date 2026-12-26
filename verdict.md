Fix review: merge 72f45c779084bccc1449997c74662148807feb07
pending-ci: gate

Delta review from a31ceba5 (blocked: a hold on the power switch emptied the long lead buckets of lead sigma). Two commits. It builds the coordinator's ruling: lead sigma records how far the house lands from the plan, recurring holds included, so it is scored as on main; every learner of a plant parameter still freezes. The head merges with origin/main without a conflict.

## The open block: resolved

`ev/frost_leads.py`, unchanged, on this head: all five rows read as on 381da76e, in room and tank counts, 24 h sigma (0.70) and margin (0.35 K). With the plan off 10 h a day the buckets are 839, 839, 839, 828, 812 again; at a31ceba5 the last two were 0.

- `accuracy.py` is identical to the merge base's, so the `departures` argument and the restart rule are gone.
- The two `score_lead_predictions` calls and the two `from_dict` calls are main's again. The one difference left is round 2's own: the room's ask states the start of the settled interval.

## Nothing else moved, and nothing is left over

- `frost_hold.departures` and `drift.departed` are used by `_tail_freeze`, which every learner asks. `held_at`, `interval_from`, `cut_end`, `ran_at` and `end_hold` each have a writer and a reader.
- The removed test helpers have no user left. The entity registry entry for the restart rule is gone with it.
- `_dhw_probe_temperature` keeps round 2's joined condition: no configured entity, no value or a frozen sensor each still give none, as on main.
- The four ledger pins that came back are for main's lines, which stand here again. The three removed ones are for the split form of the tank probe.
- Structure budgets: every row is at or under both the merge base's and main's. tests/structure.py passes.

## The new check

"one held write a day leaves the room's/tank's 24 h lead bucket what it is with none" requires a count above zero and equal to the null. Both pass here. The body reports both red at a31ceba5 (0 against 96), which agrees with the harness rows above.

## The body

The body at 3a1151fbea60 names this head. All four places of the block are corrected: the look-back row, the restart rule, the "one cost to know" sentence and the point on lead predictions.

## Notes

- Note: clock: a system clock set back leaves the stored instant ahead, and the learners frozen until it is passed. Main does the same.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY

## Generality and simplicity

The repair removes code and a rule. No constant, threshold, setting or special case is added.

## Run here

- `ev/frost_leads.py` on this head; tests/features_model.py: exit 0, 701 checks; tests/structure.py: exit 0.

## Not run

- tests/features_model.py on round 2's code: not finished when this was written; the red result is the body's.
- tests/entities.py, tests/features.py, tests/env_drift.py, the mutants and the rest of the gate. No pull request exists for this head, so there were no red checks to read.
- The batch join at f0fca11d was not reviewed here.
