Design review: revise f2942c5db50f8fd42a06fb75de5b5837db387a0a: class-open, the running threshold and the planning step have an owner and are still written by hand at five sites the note does not name

Group R12-OWNER-CARD-MODULES, second round. The rest of the note is accepted: with R7 answered there is nothing else to change, and the five edits it needs were tried here and pass. "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; card lines are the prototype's (`proto/fewer.py`, then `proto/meaning.py`, on the study base, rebuilt here from `465dacbe` and `d552bf0d`).

## The first round's points

| point | state |
|---|---|
| Part A's no | closed; the K4 row is corrected (R5) |
| R1 a, b, c | done, read in the prototype's diff: `LayoutEditor.save` calls `applyTopology` and clears `edit` only on success; the three arms share `send`; `_signature` and `aiTaskEntities` use `statesOf` |
| R2, the search by meaning | done for the review's four callers and seven readers, each with a reason that holds; **not complete, see R7** |
| R3, R4 | both in the fixer's notes |
| R6 | still open, see below |

## Revise point

R7. `class-open`, design.md ("by meaning one real repetition is left"; `RUNNING_KW`, "6 sites") and proto/stays.md. Neither names these sites, so they have neither an owner nor a reason.
   a. **The running threshold.** `ManualPlan.draft` (16320) and `ManualPlan.costDelta` (16452) still pass a literal `0.05` as `runsFrom`'s threshold. It is the rule `RUNNING_KW` is made for: change the constant and the editor's own slots and its cost estimate keep the old limit while the tooltip, the shared bands and `typicalPower`, called one line above the second site, move. `proto/once.py` misses them because its pattern wants `>` or `=` before the number, so its count of 1 left is wrong. Fix: both pass `RUNNING_KW`, and the pattern finds the number wherever it stands as a threshold.
   b. **The planning step.** `PLAN_STEP_MS` (6621) exists and is written out again in `forecastStepMs` (7633, `15 * 60 * 1000`), `runsFrom`'s default (7904, `15 * 60000`) and `idleWhyHtml` (13403, `900000`). Fix: all three name the constant, with a line in `proto/once.py`.
   c. **A process-view temperature to one decimal.** `fmtTemp(Math.round(v * 10) / 10)` with °C stands in `processTempText` (20161) and in `processTilesHtml`'s `temp` (20540); the same reading is shown by both. Give it an owner, or a reason in stays.md.
   Tried here, a and b on top of the prototype: `tests/card.mjs` exit 0 with the same 2368 checks as the base, `tests/card_drift.mjs` identical in 50 states, M5's render matrix 2095 cells and 0 different. c was not tried.
   After this, state the number left as what the search found, not as a proof that none exist: a second reading found these.
   Carry: R12-OWNER-CARD-MODULES

## Is each removal better code

Yes. The whole diff was read. Every new owner names a rule or a value a reader would otherwise have to compare by eye; none is a wrapper made for the counter, and the sites left at 40 and 12 by the counter are left for good reasons. Stopping there is right under the owner's clarification.

## Measured here

| probe | result |
|---|---|
| both scripts on the rebuilt base | no miss; 24 032 -> 23 973 lines |
| `proto/once.py`, base and prototype | equal to `proto/results/once.txt` |
| `proto/census.py` | 47 -> 40 copies (42 after part 1), 12 -> 12 rules |
| `tests/card.mjs` on base, part 1 alone and both parts | exit 0; 2368 checks each, the same by name |
| M5's `gestures.mjs`, base against prototype | 731 gestures, 0 different, 0 vacuous |
| render matrix and `card_drift.mjs` | run on the prototype with a and b added, as above |

Not rerun: `tests/card_browser.mjs`, `score.py`, the 30 mutants, the `--perturb` controls.

## The order: the note survives it

Measured, not argued: `proto/fewer.py` and `proto/meaning.py` both apply without a miss to the zone groups' card as it stands (`handoff/r12-nzone-card-docs` at `82b033b4`, which already holds M5's repaired part 4), and `proto/once.py` counts the same number of sites for every rule there as on the study base. R7 a's two sites are there too. The note's own step, reading that branch's diff by meaning, stays needed: it is what R7 shows the patterns cannot do.

## Combination matrix and no setup worse

The matrix covers the supported combinations on this base, each row byte-identical. No plan, payload, service argument or text changes, so no D12 row has an input that moves, and no plant comparison is owed. Zone groups beyond two are rightly named as a row owed on the merged card (R3); the fixer's pull request is not complete without it. No view is new or reshaped, so no preview is owed.

## Notes for the fixer

N1. `proto/meaning.py` removes `WHY_RUNNING_KW` and leaves its comment ("A step is running when it draws more than this ..") standing over `whyClock` (13370), which it does not describe. Delete it.
   Carry: R12-OWNER-CARD-MODULES
N2. `windowFieldsHtml` and `removeWindowHtml` land between the `WhatIfPanel` section's comment and its class (17538). Put them above that comment, with the other markup functions.
   Carry: R12-OWNER-CARD-MODULES
N3. The picker's `assign` took the status line's element before the call and wrote to it after the render; `showNote` looks it up afterwards. That is the better order, but it is a second order that moves, and the note says there is one. Say so in the pull request.
   Carry: R12-OWNER-CARD-MODULES

## Open decision

R6. `decision: orchestrator`: the roster row still has no `after` edge to R12-NZONE-CARD-DOCS. Needed before a fixer is dispatched.
   Carry: R12-OWNER-CARD-MODULES

Seat token count: not reported by the harness.
