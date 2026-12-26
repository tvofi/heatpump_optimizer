The root cause of three released defects, one state and one cost test each. No product change; beside the fixes, never inside them. The analysis is `dev/audit/rca/R12-released-heat-defects.md`.

| defect | cause | state | cheapest check that would have caught it | countermeasure |
|---|---|---|---|---|
| F1 learning frozen too long after a held switch write | the freeze asked how long ago a write was held, not whether it falls inside the learner's sample | (c) | a day of holds through a real learner, each sample judged by its own span, 0.5 s | the rows of the accepted fix, 72f45c77 on `handoff/r12-outside-learn-freeze` |
| F2 "why now" left out a later minimum | the reason came from five formulas on the present step, not from the objective that decides over the horizon | (c) | one house whose run serves only a later minimum, one solve of 3.6 s | the fix's own checks, on `handoff/r12-outside-why-now` |
| F3 the combi option left rooms cold on a layered tank | the plan holds the tank as one temperature, so heat charged as hot water counts as heat for the rooms | (c) | 12 hours of a layered store under the option's plans, about 39 CPU s | proposed: that life as a standing check, landing with the redesign |

In all three a check existed, ran and was green, and took its expected value from the assumption that was wrong. The record counts that fault across this file and `R12-learned-setting-faults.md` (four released cases) and refuses a rule for it with the number.

**Repair of the block on f915b047** (`probe/pre-rca-released-heat-f915b047-local` d8c3131a). F1's section and `held_freeze.py` are rewritten: the harness drives a real learner, has rows with a missed reading and their null, and reads the refused first fix (a9b97795) as wrong, which the old one passed. Both refused heads are in the record. F1 and F2 are measured at the heads their reviews accepted; neither is on main, F1's gate is still to run. The six notes are answered in the text, or confirm it.

F3's measurement was published when it was needed (`ciproxy/job-d12-layered-e404079a`, 90 of 90 lives); its deciding arms were run again at main.

## Head

81e323646da7044b3ddbe31da8c9d7089cf4f69c

## Mutation proof

No production line changes. Each named check was run with its defect put back:

- F1's accepted fix: `tests/features_actuation.py` 387 of 387 and `tests/features_model.py` 701 of 701 pass. With two intervals of time put back, 5 and 9 fail. With the tank learner's sample taken as one cycle long, the first fix's defect, 1 of 701 fails.
- F2's accepted fix: `tests/features_surface.py` 1340 of 1340 pass; with the reason put back to `scheduled` 2 fail.
- `held_freeze.py --perturb` empties the freeze: every touched sample is learned.
- The layered store at main, 12 hours: 15.20 K·h under the minimum with the option as released. The fix does not exist yet; two tanks entered by hand stand in for it and read 0.00.

## Null control

- F1: with no held write every sample is learned, with and without missed readings, at main and on all three heads of the fix.
- F2: 0 of 124 plans move between main and the first measured head, 8dd9bac6, and the reported house's plan is the same bits at the accepted one.
- F3: the same option on a fully mixed store reads 0.00 K·h under the minimum.

## Figures

- F1's table: `python3 dev/audit/rca/R12-released-heat-defects/held_freeze.py`, from the root of the tree to be read.
- The others are in the analysis with the harness that printed them, under "Reproduce"; those harnesses are on the fixes' and the measurement's own branches.

## Red checks

- `pr-contract / pr-contract`: predicted red while main's roster lacks R12-OWNER-COMBI-LAYERED, for the one line under `## Forward-carry` alone. The group is on `handoff/audit-r12-roster`. The cheaper detector is the lint in `body_push.sh`, which names it.

No check run was read: the branch has no pull request yet, and the red history was not read in this box.

## Forward-carry

- F3's standing check: the layered store as a fixture, 12 hours of the option in the slow nightly lane, rooms at most 1 K·h under their minimum, its fully mixed null beside it. The redesign names no permanent layered check. The brief text, its control and the command that measures it again are in `dev/audit/rca/R12-released-heat-defects.md`. That group is on `handoff/audit-r12-roster`, at stage design, and not yet on main's roster. Carry: R12-OWNER-COMBI-LAYERED

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
