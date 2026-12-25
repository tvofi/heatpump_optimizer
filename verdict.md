Fix review: merge ea7c31a7c2b128e4dbf9ca697ad85f329abd8597
pending-ci: gate

Round 2 of part 1b of R12-SEAM-actuation-feedback: the delta from a038757e to ea7c31a7. The branch now stands on batch D at 4a44a6f3, which is not in main yet, so it merges after batch D.

Both blocking findings are resolved. The group's own change to `custom_components/` is the same, line for line, as at a038757e; the delta is tests, ledger rows and structure rows. The first round's plant figures therefore stand and were not taken again, but for one row below.

## The first round's blocking findings

**1. Zone groups read the mean, untested: resolved.** The mutant that survived round 1, which gives only zone-group houses the closing reading again, now fails "matrix, zone groups, an interval the learners refuse". So does the narrower one that spares the learners' own interval.
Carry: dismissed: resolved at this head

**2. Installs without a row: resolved.** Radiators, a buffer tank, hot water without a probe, an element on the pump's meter (three cases) and cooling each have a check. A mutant that gives only that install the closing reading fails its own check for radiators, the buffer tank, hot water without a probe, and the element at every read or beside its flag; the element seen only between two reads had no mutant of its own. For cooling, which round 1 did not drive, this review ran the mean against the reading on the block's rig: plan and slab are equal bit for bit in cooling, and both differ with the same house in heating.
Carry: dismissed: resolved at this head

## Mutation proof

22 mutants by this reviewer, each alone, all killed: 11 on the new rows, and the 11 sites the new ledger rows pin (four of those stop the script instead of failing a check). List and driver: `ev/mutants.txt`, `ev/mutants.py`. They ran against the new block of `tests/features_inputs.py`, cut out of the script; the whole script was run unmutated.
One further probe is no mutant of this diff and is not counted: it forced a space share in the slab reader for every house, and no check of the block fails on it.

## Also checked

- Merge of batch D: the only hand-settled conflict is a ledger row that git took for a rename. Batch D's row is kept. Correct.
- Green at this head: `features_inputs.py` (336), `features_cycle.py` (56), `features_actuation.py` (392), `guard_pins.py` (662), `boost_drift_replay.py` (46), `structure.py`.
- Structure rows against batch D: `class_excess_loc` 15445 to 15441, `max_class_loc` 6817 to 6813, `module_excess_loc` 19974 to 19970. None rises.
- The two deleted ledger rows name lines that are gone: one this diff edits, one batch D rewrote. `ci_predict.py` finds nothing in its mutation and orphan arms against 4a44a6f3.
- `features_cycle.py`: the edited stand-in passes the reading through, which is what the mean gives where no cycle was heard. It hides nothing.
- Zone groups in round 1's plant, 4 hours, one phase, 4a44a6f3 against this head: score 5.191 and 5.192, no time under the minimum. Booked 8.20 for 8.00 kWh drawn before, 8.63 for 8.67 now.
- `VERSION`, the manifest, the notes, the golden directory and the claim files are untouched. No added line publishes a local path. `git merge-tree` against main at 88b4b398 leaves no conflict.

Not run: `features.py`, `entities.py`, `stress.py`, `features_dhw.py`, `features_model.py`, `typing_ruler.py`, `doc_claims.py`, `golden.py` and the architecture score. They are left to CI. No check runs or red history were read: there is no pull request.

## Notes

- Note: stale-body: no body for this head was found. The one at `handoff-body/r12-fix-cycle-mean-draw` names a038757e and batch D's older head, says no check drives the zone groups, lacks the new rows and lists the 11 sites as unpinned.
Carry: R12-SEAM-actuation-feedback
- Note: carry-missing: still open from round 1. `_fold_measured_cop` and `cycle_elec_kwh` stay on one reading a cycle "for part 2's designer". Part 2 has moved to round 13, its roster carry names neither, and the body's forward-carry says none.
Carry: R12-SEAM-actuation-feedback
- Note: advisor-basis: still open from round 1, and not in the roster. The sensor-gap advisor subtracts the pump series' highest window, now a mean, from the house series' highest, still a reading (`topology.py`, `peak_miss_sek`). Advice only.
Carry: R12-SEAM-actuation-feedback
- Note: test-wording: the cooling check says nothing is settled. No accuracy sample is recorded, but the energy total does take the mean in cooling: 1.285 kWh where the reading gave 0.05. That is right, and the check does not look at it.
Carry: dismissed: behaviour is correct, wording only
