INCOMPLETE

# hotfix-r13-freq-split: D16-s2-01 (#5209)

Head `ba491cec00a9198dcaf08e053ddea48e93f0c973` on `handoff-wip/r13-hotfix-freq-split`, base `f7caa76e9c7d18a54eca94e51c6b543a459f64d6`. Code and tests are done: the review can start. The scoped gate and the mutation table are RUNNING.

- Production: 12 lines added, 14 removed. No decision needed, no budget raised (four go down).
- Finder's harness: 365 of 1410 wrong minutes to 0; null 0 at both ends.
- Failing test: 1 of 765 red in `tests/features_actuation.py` on the base, 765 green at the head; every other line of that script prints the same, the R13-HOTFIX-LIVE-1 rows included.
- Controls (mode late, never, turned by a person): 210 to 270 wrong minutes to 0; nothing stored moves.
- The prototype's form is not taken: with the learners on the plan's split too, stored values move in 6 of 9 arms. The learners' own fault is #5346, left open.
- Null matrix, 32 kinds of house: only houses with the fault move. By name: the 16 with hot water under Control with a mode select and a frequency entity; with the frequency on observe the same 16 change their published recommendation, no write and no stored value. `tests/scenarios.py` and diagnostics examples do not exist in the tree, so the harness builds the houses.
- Two stubs in `tests/features.py` and `features_actuation.py` gave the frequency code a replaced `_commanded_split`; they now give it the plan's action.

Release note: When the plan switches between heating and hot water, the compressor now gets the frequency planned for the new step at once; before, it could keep the previous step's frequency for up to half an hour.
