**The card reads a schedule draft and makes a service call in one place each.** R12-MOVE-M5-CARD-SPLIT, part 3 of 4, plan ADR-R12-044, design `d7b6d60b4246` (approved at `f68d5f0d5721`). A user sees no change.

Seven owners: `dayWord`, `quietSpecs`, `windowProblemText`, `windowRows`, `canCall` and `failedCall` at the top level of the card file, and `WhatIfPanel.removeRow`. The What-if panel's Simulate and Save now ask one function whether a draft can be sent.

Stacked on part 2 at `c9ce21c9a874`; this part is the one commit on top. If the valve work is taken out, this part's card patch applies to the card without it with no hunk refused.

**One input reads differently**, accepted by the design's review: pinning or clearing a plan with a `callService` that is set but is not a function returned a thrown TypeError and now returns quietly, as the other callers do. Home Assistant never hands the card one.

Release note: none, nothing a user sees changes.

## Head

`cbadac2fc5996efdd3164457599e8bbb5400b5a4`. To read this part alone: `git diff c9ce21c9a874 cbadac2fc599`.

## Mutation proof

The checks were written after the code and shown red on the card before it: under this head's `tests/card.mjs`, the card of part 2 fails 12 checks of the new block. One wrong owner at a time under the block, run alone: 11 of 11 refused, and the unchanged card passes. They are the design's own list for this part.

The counter is red first too: with this head's `tests/ci_budgets.json`, part 2's card measures 71 and 32 against 63 and 22.

## Null control

- `node tests/card_drift.mjs c9ce21c9a874`: identical in all 50 states. Both claim files are byte-identical to part 2's.
- The gesture check and the setup matrix were read over parts 3 and 4 together, on part 4's head: the gesture check of part 2, 1118 gestures over every page, part 2's card against part 4's: 0 ruled, 0 different, none thrown. The setup matrix (D12), 2095 cells, 769 distinct outputs: 0 different, no axis vacuous.

## Combination matrix (D12)

Every install of `tests/plant_cells.py`, 992 of them: what the D12 enumerator generates, every selectable layout crossed with zones, wood, each hot-water kind, each buffer and the valve, and every optional part (emitter kinds, cooling, hybrid source, PV, room heat, masonry heater, tank sizes, valve modes, the two-tank plumbing answers). The setup and the process view drawn with every sensor slot assigned, live, metered, cooling and silent, the card before part 1 against part 4's: 4960 cells, 773 distinct outputs, 0 different but for the mark part 2 adds, none thrown. No row changes, so each stays as today.

`git diff --name-only c9ce21c9a874 cbadac2fc599 -- '*.py'` lists nothing: no solver, learner or actuator line changes, so hours under the minimum, overshoot, cost, starts and hot water are the base's in every row. The service calls the card makes are what the gesture check compares.

## Figures

- `python3 tools/audit/archscore/score.py --diff c9ce21c9a874`: dS +0.1699, card_clone_copies 71 -> 63, card_rule_copies 32 -> 22, no other metric listed.
- `tests/ci_budgets.json` records 71 -> 63 and 32 -> 22, both lower. No budget is raised.
- `node tests/card.mjs`: 2344 ok, 0 fail. `tests/card_browser.mjs` was not run on this head alone; it passes on part 4's card, 165 ok, 0 fail.
- The probes and the score were read before part 1's last commit, two lines of `processOn` with the same answers, joined the base.
- The design's rule search: no open copy for this part's owners. Left with a reason: `BoostStrip.press` shows the bare reason of a failed call, with no line around it; three readers of one quiet row's action, which is not the split of a draft.
- The scoped gate, `python3 tests/closure.py select --diff c9ce21c9a874`, names ten scripts. All ten were run. Eight pass, `tests/features.py` among them; `tests/entities.py` and `tests/harness_headers.py` fail as they do on the base (Red checks). `tests/layout.py` passes beside them and `tests/structure.py` fails as on the base. They were read on this card and these budgets, before part 2's test of the ruling was widened to every install; `tests/card.mjs` was run again after.

## Red checks

Each of these is the base's, batch D's, and was measured on `078bc90c8d48`, the base of part 2 without part 1's last commit, which changes the card and its test alone:

- `tests/entities.py`: "the unpinned total may only fall", 1431 unpinned sites against the recorded 779; and "P10: the fuse advisor's what-if prices its reference days in the process worker, never on the loop".
- `tests/structure.py`: `module_excess_loc` 19939 against 19930.
- `tests/harness_headers.py`, 3 of 119: the harness pin and the two printed results part 2's body names.

`budget-raise-gate` is red for the stack until tvofi approves at its head: batch D raises a cap in `tests/features_frozen_budgets.json`. This part raises none. `mutation`: `ci_predict.py` predicts one red against `main`, on the mutation ledger, for a stale pin of a Python line batch D changed; the cheaper detector is that predictor, and batch D repairs it.

The red history of the commits below this one was not read here; the pull request's own check reads it.

## Unpinned sites

None of this part: it changes no Python line. The sites the stack adds are batch D's to answer.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
