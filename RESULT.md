Fix done: e48c4505efe2e2c88e7d4ac713ec2c8d7e41aa00

# R13-COP-LEARNER, the two blocking findings (ready for the delta review)
Branch `handoff-wip/r13-cop-learner-d`, from 3facc7a1c2a6, `origin/main` 463533c559bf merged in (conflicts: tests/closures.json, tests/features_model.py). BODY.md and TITLE.txt beside this file. No pull request.
1. One watch for heating, one for hot water, by the plan's split (`CopInterval.hot`; a held row keeps its own duty). Check in features_model.py, red at 3facc7a1c2a6 ([0.887, 1.0, 1.0]). Carry: R13-COP-LEARNER
2. Check for the `echo.last` line after a fold: red with the line deleted (watch restarts). Carry: R13-COP-LEARNER

## Judged, main 463533c559bf then this head
- home13 (12 seeds) 0.015, 0.002; t50023 0.055, 0.032; p24: 4 of 4 homes end at 0.80 as main; 60 homes 0.083, 0.040. None worse than main by more than 0.02. Carry: dismissed: figures, no action
- 200 homes 50000-50199: one worse by more than 0.02, home 50123 (0.228 against 0.125), the review's non-blocking note. Carry: R13-LEARNER-LAWS
- Price where both duties draw what they are asked: 0.101 here (review: 0.106; main 0.356); said in the body. Carry: dismissed: accepted by the brief
- Null: 18 of 18 right-scale homes equal but for the watch records; 96 of 96 plans equal; 48-house harness 0 moved in the five arms that may not move. Carry: dismissed: figures, no action
- Stored data: v12.0.0 loads a store of this head, scale and samples unchanged; the one-watch record reads byte for byte into the heating watch. Carry: dismissed: figures, no action

## Whole at this head
- features_model, structure, doc_claims (493), entities (3527) pass; mutation table `--scope changed --max 0` passes; no budget raised, three recorded lower; dS +0.0035; prepr rc 0 (code steps and closures skipped, red history not read here). Carry: dismissed: figures, no action
- Not run: the rest of the scoped gate after the merge; the finders' harnesses of #5116 #5133 #5256 #5257 #5274 (their figures in the body are marked as 3facc7a1c2a6). Carry: R13-COP-LEARNER
- A one-watch record that holds a finding made on hot water stays on the heating watch until the share leaves it; only unreleased heads wrote such a record. Carry: dismissed: never in a release
- Starting the learned loss over with the scale is not in this branch (review: peak 22.3 to 21.3 C, same cost). Carry: R13-SEAM-LEARN-EVIDENCE
