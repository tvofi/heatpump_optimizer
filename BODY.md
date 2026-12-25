The root cause of three released defects, one state and one cost test each. No product change; beside the fixes, never inside them. The analysis is `dev/audit/rca/R12-released-heat-defects.md`.

| defect | cause | state | cheapest check that would have caught it | countermeasure |
|---|---|---|---|---|
| F1 learning frozen too long after a held switch write | the freeze was a length of time, two plan intervals from the hold, where the rule it copied is two marks that roll at each cycle | (c) | the hold replayed to the second replan after it, 0.007 s | the fix's own rows, on `handoff/r12-outside-learn-freeze` |
| F2 "why now" left out a later minimum | the reason came from five formulas on the present step, not from the objective that decides over the horizon | (c) | one house whose run serves only a later minimum, one solve of 3.6 s | the fix's own checks, on `handoff/r12-outside-why-now` |
| F3 the combi option left rooms cold on a layered tank | the plan holds the tank as one temperature, so heat charged as hot water counts as heat for the rooms | (c) | 12 hours of a layered store under the option's plans, about 39 CPU s | proposed: that life as a standing check, landing with the redesign |

In all three a check existed, ran and was green, and took its expected value from the assumption that was wrong.

F3's measurement was published when it was needed (`ciproxy/job-d12-layered-e404079a`, 90 of 90 lives); its deciding arms were run again at main.

## Head

f915b047306613aa3c53de27f97dc5a089950fd7

## Mutation proof

No production line changes. Each named check was run with its defect put back:

- `tests/features_actuation.py` on F1's fix: 383 of 383 pass; with the deadline put back 3 fail, all `freeze_reason` rows.
- `tests/features_surface.py` on F2's fix: 1338 of 1338 pass; with the reason put back to `scheduled` 2 fail.
- The layered store at main, 12 hours: 15.20 K·h under the minimum with the option as released. The fix does not exist yet; two tanks entered by hand stand in for it and read 0.00.

## Null control

- F1: a day with no held write freezes 0 intervals, at main and on the fix.
- F2: 0 of 124 plans move between main and the fix, so only the explanation changes.
- F3: the same option on a fully mixed store reads 0.00 K·h under the minimum.

## Figures

- F1's table: `python3 dev/audit/rca/R12-released-heat-defects/held_freeze.py`, from the root of the tree to be read.
- The others are in the analysis with the harness that printed them, under "Reproduce"; those harnesses are on the fixes' and the measurement's own branches.

## Red checks

- `pr-contract / pr-contract`: predicted red, for the one carry line under `## Forward-carry` alone. The cheaper detector is the prediction that named it (`tools/pr/ci_predict.py`, run by `prepr.sh`). It clears when R12-OWNER-COMBI-LAYERED is in the round's roster.

No check run was read: the branch has no pull request yet, and the red history was not read in this box.

## Forward-carry

- F3's standing check: the layered store as a fixture, 12 hours of the option in the slow nightly lane, rooms at most 1 K·h under their minimum, its fully mixed null beside it. The redesign names no permanent layered check. The brief text, its control and the command that measures it again are in `dev/audit/rca/R12-released-heat-defects.md`. That group is in design and in no roster on origin, so the carry audit refuses this line until the group is appended; the seat that appends it takes this text into its brief. Carry: R12-OWNER-COMBI-LAYERED

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
