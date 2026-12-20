Round 12's start evaluation (decision 0018 section 6, `dev/governance/roles/evaluator.md`). The evaluator seat drafted it before round 11 closed. It was completed after the close by `dev/audit/rounds/round12/evaluation/finalise.sh`, run with the round-11 closeout stamp and `dev/audit/yardstick/round11/OBJECTIVE.json`. It grades the 231 objects `objective.json` enumerates and carries 18 cards for the owner. No card holds a decision: the orchestrator transcribes the owner's rulings card by card after this body is written (0018 section 5). The record includes two owner rulings of 2026-12-19, quoted and dated: `finder_gating` (the six round-12 ACCEPT groups of #4344 do not gate the finders) and `finder_trim` (round 12 trims its finder scope to the delta since the r12pre intake baseline 20d2f3a9).

Evaluation review: approve 30e0286c5b3d5a0aa0d6fa96983dee9243bc9ea4 (second round; the first was revise at 693624f2ef, and every point was answered). The post-stamp finalisation commits on top of that sha and gets a delta review before this PR opens.

## Head

<fill: the finalised head sha>

## Mutation proof

n/a: a yardstick record with no executable behaviour. `check_scopes.py --round 12` is the check that reads it: at origin/main b29766d502, without this file, it exits 1 on "dev/audit/yardstick/round12/EVALUATION.json is not in the tree".

## Null control

At the unmodified tree, `python3 -I tools/audit/check_scopes.py --repo . --ref <main> --round 12` exits 1 on the missing evaluation.

## Figures

- `python3 -I dev/audit/rounds/round11/evaluation/tally.py dev/audit/yardstick/round12/EVALUATION.json` (draft at 30e0286c: TOTAL 231, keep 211, change 18, remove 2, CARDS 18, decided 0; re-run after the finalisation)
- `bash dev/audit/rounds/round12/evaluation/finalise.sh <stamp> <round11 OBJECTIVE.json>` (P01 to P19; P01 to P03 run on a cloud seat with RUN_HEAVY=1)

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
