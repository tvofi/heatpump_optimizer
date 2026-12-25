Design review: approve 5845efefc4489e1da302326ac7082fa69fdedb37

Group R12-OWNER-CARD-MODULES, third round, delta only: R7 a, b and c of `88c07c07` and what changed since `f2942c5d`. Everything else was accepted there and was not judged again. Card lines are the prototype's (`proto/fewer.py`, then `proto/meaning.py`), rebuilt here on `465dacbe` with `d552bf0d` merged in.

## R7

| point | state | checked how |
|---|---|---|
| a. the running threshold | done | `ManualPlan.draft` (16320) and `costDelta` (16452) pass `RUNNING_KW`. `0.05` is left as code at the constant (7881), the quiet-window slider's step (18018) and `vvcNominalKgS` (18517); the last two have their reason in `proto/stays.md` |
| b. the planning step | done | `forecastStepMs` (7633), `runsFrom`'s default (7904) and `idleWhyHtml` (13403) name `PLAN_STEP_MS`; no other written-out quarter of an hour in milliseconds is left |
| c. a process-view temperature | done | `processDegrees` (20160), called by `processTempText` (20164) and by `temp` in `processTilesHtml` (20543); the set point, the scale's end and `tempToCelsius` stay, each with a reason that holds |
| the patterns in `proto/once.py` | done | they find both sites the first one missed, and the two new rules |
| the claim | done | the note and `proto/stays.md` now say the number left is what the search found and no proof about the rest |

Each of the three is better code: one threshold, one step length and one way to write a reading, where a change to one site obliged the same change to the others. The delta touches seven files, none of them the card's, and nothing outside R7 moved.

## Measured here

| probe | result |
|---|---|
| both scripts on the rebuilt base | no miss; 24 032 -> 23 976 lines; part 1 is 147 in, 216 out, part 2 is 289 in, 276 out, as the note says |
| `proto/once.py`, base and prototype | equal to `proto/results/once.txt` |
| `tests/card.mjs` on base, part 1 alone and both parts | exit 0; 2368 checks each, the same by name |
| `tests/card_drift.mjs`, prototype against base | identical in all 50 states |
| M5's `render_matrix.mjs` | 2095 cells, 769 distinct, 0 different |
| M5's `gestures.mjs` | 731 gestures, 0 different, 0 vacuous |
| the mutants of R7's three owners | `PLAN_STEP_MS` killed; `RUNNING_KW` and `processDegrees` survive, as recorded; the note gives the fixer a check for each |

Not rerun: `tests/card_browser.mjs` (nor by the designer in this round, which the note says), `score.py`, `proto/census.py`, the other 29 mutants, the `--perturb` controls. The fixer's pull request owes the browser suite on the merged card.

## The order

Both scripts apply without a miss to the zone groups' card at `handoff/r12-nzone-card-docs` `c621c322`, and `proto/once.py` counts the same number of sites for every rule there, before and after. The roster row now has its `after` edge to R12-NZONE-CARD-DOCS, so R6 is settled and no decision is open; the note's Order section still words it as open.

## Combination matrix and no setup worse

As accepted: every row on this base is byte-identical, R7's edits included, and no plan, payload, service argument or text moves, so no plant comparison is owed. The rows for more than two zone groups are owed on the merged card (R3 in the note).

## Notes for the fixer

N1. `proto/meaning.py` still leaves the comment of the removed `WHY_RUNNING_KW` ("A step is running when it draws more than this ..", 13369) standing over `whyClock`. Delete it.
   Carry: R12-OWNER-CARD-MODULES
N2. `windowFieldsHtml` and `removeWindowHtml` land between the `WhatIfPanel` section's comment and its class. Put them above that comment.
   Carry: R12-OWNER-CARD-MODULES
N3. In the picker's `assign`, the status line is now looked up after the render, not before the call. It is the better order, and a second one that moves: say so in the pull request.
   Carry: R12-OWNER-CARD-MODULES

Seat token count: not reported by the harness.
