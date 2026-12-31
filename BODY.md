Records of round 13, in three files under `dev/programme/`. `HANDOVER.md` states that round 12 is released and round 13 is open, at `112bd310b5`: finder coverage and the first Home Assistant dependency change are merged, the other two are open with a merge verdict each, and where the start evaluation, help page and card design stand. `RULINGS.md` gains the owner's rulings that bind round 13 or later, among them those of 31 December on the development framework, state, releases and the improvement ideas, and retires the spent ones. `triage/r12-roundend.md` gains the second addendum on local proposals (P883-P902).

It answers the review of 44167c084089eb77bc636c51e8358615a3cbd453 (`probe/pre-t-review-r13-records-3`):

- P883 is DEFER and P886 LOG, each with the reason and what would change it, and the verdict counts follow.
- P884 names the owner's directive for `R13-OWNER-CI-TIME` as its ground, with the measurement and the two missing facts. P885 names the cause and runs the check before the restore step.
- The path in P883 is corrected, and the table outside the tree is said to be held in the orchestrator's local register.
- The ruling on the second finder of each pair says, as the orchestrator's reading, that it does not end the D15 ruling.
- `HANDOVER.md` is brought up to `112bd310b5`. The start evaluation merged after that commit and is recorded so.

Its note 9, on a lead that is not ruled on, is left as it is.

## Head

7b9efb1e1efaad17b5d13b6e8643762a050389b1

## Mutation proof

n/a: three record files, no behaviour and no check changes.

## Null control

On `origin/main` without this branch, the handover's Round 13 section still waits for the v12.0.0 stamp, `RULINGS.md` has no Round 13 heading, and `triage/r12-roundend.md` ends before P883.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
