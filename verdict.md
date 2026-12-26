Fix review: blocked f915b047306613aa3c53de27f97dc5a089950fd7 harness: held_freeze.py and the F1 section accept a freeze rule that learns from a held write after one missed reading, and the harness crashes on the fix's present head
pending-ci: gate

Round 1. Document A, `dev/audit/rca/R12-released-heat-defects.md` and `held_freeze.py`. F2 and F3 hold and need no rework. Only the F1 section and its harness go back.

## Blocking

### 1. F1's cause, its "right" rule and its status describe a fix that was refused and rewritten
The record says the freeze should be "marks that roll" at each cycle, and that F1 is "done, by the checks in their fixes". It measures the fix at a9b977959cc3. The review of that head blocked it (`probe/pre-outside-learn-freeze-a9b97795-local`, 20:57 UTC, 39 minutes before this record was committed). Rolling marks are wrong for a learner whose sample spans more than one cycle.

Measured here with the tree's own `hold_supply`, `cycle_pass` and `freeze_reason`: 30-minute cycle, a write held at minutes 0 to 7, the reading missed at minute 30, so the sample taken at minute 60 spans both intervals.

| tree | freeze at 30 | freeze at 60 | null, no hold |
|---|---|---|---|
| main 659aa761 | supply_held | supply_held | none, none |
| a9b97795, the record's fix | supply_held | **none**: the sample with the held write is learned | none, none |

- `held_freeze.py` says "A tree is right when the two numbers of a row agree". They agree on a9b97795 in all 12 rows, so the harness passes a tree with this regression. It counts cycles, and the fact is the span of each learner's own sample.
- The fix's branch now stands at a31ceba5, which judges by where each sample opened. There the harness stops with `AttributeError: ... no attribute 'freeze_reason'`. That head is blocked too, for its lead predictions (`probe/pre-outside-learn-freeze-a31ceba5-local`), so F1 has no accepted fix.
- The defect itself is real and reproduced: main freezes 8, 32 and 24 intervals where 4, 16 and 12 were touched, exactly as the table says.

Repair: state the cause as "neither a length of time nor a count of cycles; a sample is refused when a held write falls inside its own span". Give the harness a row with a missed reading and its null, and drive an entry the fix keeps. Re-measure at the head that is accepted, and call F1 open until then. The refused first fix also belongs in the record: its checks were green on the same assumption, which is this record's own finding.
Carry: R12-OUTSIDE-REPORT-LEARN-WHY

## Notes

- Note: state-F1: (c) is right. The check that pinned the defect is at tests/features.py:91030 on main, with its null at 60 minutes on the next line.
  Carry: dismissed: confirmed, nothing to change
- Note: cost-F1-F2: the repair times are 171 and 138 minutes as stated, but both fixes went on after the measured heads (to 22:40 and 23:25 UTC). They are floors, and the record should say so. The conclusions get stronger, not weaker.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: head-F2: the fix measured, 8dd9bac60c14, was blocked for card texts. The accepted head is 9a1f74428cbc. The cause is untouched, but the head in the record should follow.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: barrier-F2: F2 is an instance of P2, a barriered class. `defect-root-cause.md` says such an instance owes a class barrier or a question to the owner, and the record refuses the registry entry without either. The reason is sound (one owner is left). It should name B's census as the class's countermeasure and say what F2's shape still escapes.
  Carry: R12-OWNER-LEARNED-EDITS
- Note: F3-known-carry: the design note's sentence on the bounded error also says the two-node store "stays dismissed until the install has top and bottom probes (carry two-node-store)". So the simplification was a recorded carry with a condition, not only an argued bound. The record leaves that out; it bears on why nobody returned to it. State (c) still stands.
  Carry: R12-OWNER-COMBI-LAYERED
- Note: induced-work: the rate of 2.9 follow-up items is quoted but not priced into any cost test, as the policy asks. F3's margin is 42 against 39 minutes on a floor, so it is the one that depends on it. As a product check for a barriered class it is owed in some form anyway.
  Carry: R12-OWNER-COMBI-LAYERED

## Checked and confirmed

- Releases: 71, 80 and 75 stamps carry the three commits, first in v7.1.15, v7.1.6 and v7.1.11; 60 stamps in 30 days. The cost arithmetic follows.
- F1's check detects: with a two-interval deadline put back in a9b97795, tests/features_actuation.py fails 6 of 383 (the record says 3; my mutant keeps the deadline outside the state object, which also breaks a restart row). Unchanged: 383 of 383.
- F2: the reported house goes from `scheduled` to `later_floor`, 0 plans moved, judgement 0.05 % of the solve. With the reason put back, 2 of 1338 fail, the reported house among them. Unchanged: 1338 of 1338.
- F3, run again at main 659aa761 with the harness on its branch: 36 hours 47.69 K·h, lowest room 18.90 °C, 38.38 kWh refused; with refused steps heating the rooms 0.00 and 22.52 °C. 12 hours, the proposed check: 15.20 as released, 0.00 for two tanks, 0.00 fully mixed. All 20 lives complete. The published four-start sums (151.95, 140.63, 2.88, 0.49) match their table.
- F3's countermeasure is sound: it is red on the defect, green on the null, and the run on the real fix is stated as owed.

Not run again: the 124 plans of F2 and the counts 80, 44 and 43 taken from them.

## The body

It passes against `handoff/audit-r12-roster` (b7e3bc2c): the carry audit reads 1 finding, 1 routed, 0 bad destinations. R12-OWNER-COMBI-LAYERED is a group there now, at stage design. Against main's roster it is still refused, so the predicted red on `pr-contract` stays until that roster is on the ref the check reads. Its sentence that the group is "in no roster on origin" is out of date.

## Across both records: is one process fault named twice?

Yes, two are.

1. **P2's registry sees only facts somebody entered.** Named in A under F2 ("why this step heats" is not among the registered facts) and in B under #4926 and #4927 ("this fact was never entered"). B should carry the countermeasure: its census takes the settings from the options pages, so a new setting needs no entry. A's F2 needs nothing more, because its fix deletes the second owner. A should point to B's record.
2. **A check that agrees with the code's own assumption, so it was green and could not go red.** Named in A for all three defects (F1's "59 minutes ago ... is frozen" pins the defect; no combi check has a plant other than the model) and in B under #4930 (a hot-water run tested at 26 °C, where the notice cannot be raised in any mode). A should carry it, since it is A's opening finding. B refuses a rule on choosing test values because there is "one instance". Read with A that count is not one, so the refusal needs its number taken again. This does not say a rule would pay.

Not the same fault, though alike: F3's error bound was argued for the tap and never for the rooms, inside the design. #4929's limit was right for floors, and a later text sent radiator houses to it.
