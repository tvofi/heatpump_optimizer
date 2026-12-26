Fix review: merge 81e323646da7044b3ddbe31da8c9d7089cf4f69c
pending-ci: gate

Round 2, a delta review of f915b047..81e32364: the F1 section, `held_freeze.py`, the cost tests and the new closing section. The block is resolved. Nothing new blocks. Two files, both under `dev/audit/rca/`; the head merges with origin/main 959b258f without a conflict.

## The block of round 1: resolved

- **Cause.** It now says that what matters is whether a held write falls inside the learner's sample, and that neither a length of time nor a count of cycles can stand for it.
- **Harness.** It drives a real learner through an entry all four trees keep. Run here at main 659aa761, a9b97795, a31ceba5 and 72f45c77: exit 0 on each, about 0.55 s, and all eight rows of the table reproduce. The refused first fix, which the old harness passed, now reads wrong in every row with a hold and a missed reading. Both null rows are 0 / 0 on every tree. With `--perturb` every touched sample is learned, the same on all four trees.
- **Status.** F1 is measured at 72f45c77 and F2 at 9a1f7442. Both are the present tips of their branches, both have a `merge` verdict, and the record says that neither is on main and that F1's gate is still to run. Both refused heads of F1 are in it, with the first one's reason.

## The six notes of round 1

| note | now |
|---|---|
| state-F1 | confirmed then; the line number is added and right |
| cost-F1-F2 | resolved: 483 and 383 minutes, both re-derived from the commits, called floors |
| head-F2 | resolved: 9a1f7442, and the counts still taken from 8dd9bac6 are named |
| barrier-F2 | resolved: names the census of R12-OWNER-LEARNED-EDITS and what F2's shape still escapes |
| F3-known-carry | resolved; the quotation matches the archived design note |
| induced-work | resolved: priced for F3, with the month it does not clearly pay |

The question round 1 raised across both records is taken up too: four cases are counted and the rule is refused with numbers.

## Findings

- Note: main-learns-nothing-wrong: the record says of main's deadline "it learned nothing wrong". That holds for no or one missed reading, the only cases the harness has. With two readings missed in a row after a hold the sample outlasts the deadline and main learns it: 4 of 4 touched samples learned at 30 and at 60 minutes. 72f45c77 learns 0 of 4 there, and with no hold no tree refuses a sample. So the released defect had both directions, and its cost is understated. The cause as stated covers it; one sentence and one harness row would complete it.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: F2-second-refusal: the record names one refused head of F2, 8dd9bac6. A second, 79ddea0d, was refused as well, for the sensor's label text. The cause is untouched, and its time is inside the 383 minutes.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: rule-share: the refusal of the rule rests on a share of 0.2 taken from five cases and on an assumed 2 minutes a merge. The record says both. At a share above 0.43 the answer turns, so a later count should be held against that number.
  Carry: dismissed: the record states the weakness, and the threshold follows from its own figures
- Note: cross-reference: the record cites `R12-learned-setting-faults.md` on its branch. That head, 06b41ffb, has a `merge` verdict but is not on main, so the reference points to nothing on main until it lands.
  Carry: dismissed: the record names the branch, and the file is accepted

## Mutation proof, run again here

The mutants are the reviewer's own, one at a time, on the accepted fixes' trees.

| production code | result here | the record |
|---|---|---|
| 72f45c77 unchanged | features_actuation 387 of 387, features_model 701 of 701 | the same |
| frozen for 60 minutes after a hold | 5 and 7 fail | 5 and 9 |
| the tank learner's sample taken as one cycle long | 1 of 701 fails, the buffer sensor unreadable for one cycle | the same |
| 9a1f7442 unchanged | features_surface 1340 of 1340 | the same |
| the reason left at `scheduled` | 2 of 1340 fail, the reported house among them | the same |

The 7 against 9 comes from how the deadline is put back: mine is a fixed 60 minutes in the arbiter's record. The conclusion is the same.

## Figures re-derived

- 71, 80 and 75 releases carry the three commits. 174 merges touched `custom_components/` in 30 days.
- 555 to 559 merges in 30 days by the end of the window, against 556 stated; 59 stamps against 60. Neither moves a result.
- F3's 167 minutes follow from the two claims' times, and #3640's 313 from its pull request. The sums of the cost tests, the average of 337 and the 809, 348 and 162 minutes follow from their inputs.
- The loop study's rates of 2.9 and of 0.3 to 0.5 are quoted as other records in the tree quote them.

## Generality and simplicity

No product code, setting, threshold or rule is added, so the combination matrix and the plant comparison have no row to compare. The head's own diff touches no budget, claim file, `VERSION` or release note.

## The body

It names this head. The body lint reports 0 errors in this box. The red history was not read here: UNCHECKED. The body predicts a red `pr-contract` while main's roster lacks R12-OWNER-COMBI-LAYERED; the group is still absent there and present on `handoff/audit-r12-roster`, at stage design. The forward-carry states its control as a precondition.

## Not run

- F3's lives and F2's 124 plans; neither moved in this delta, and round 1 ran F3 again.
- tests/entities.py, which holds the file classification, and the rest of the gate: left to CI. No pull request exists for this head, so there were no red checks to read.
