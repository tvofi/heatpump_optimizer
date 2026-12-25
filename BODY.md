**The card reads a date, draws a line, finds its own markup and asks for an open edit in one place each.** R12-MOVE-M5-CARD-SPLIT, part 4 of 4, plan ADR-R12-044, design `d7b6d60b4246` (approved at `f68d5f0d5721`). A user sees no change.

Ten owners: `isSensorNamed`, `mediaMatches`, `sameDay`, `expiryText`, `untilSuffix`, `inCard`, `layoutSegments`, `straightLine` and `tankCoupling` at the top level of the card file, and `LayoutEditor.openEdit`. The last part: the four together take `card_clone_copies` from 99 to 49 and `card_rule_copies` from 67 to 12, the design's end.

Stacked on part 3 at `cbadac2fc599`; this part is the one commit on top. If the valve work is taken out, this part's card patch applies to the card without it with no hunk refused.

**One input reads differently**, accepted by the design's review: `steppedLine` of no points threw and now gives a bare "M ". Every caller holds two points or more.

Release note: none, nothing a user sees changes.

## Head

`864e26b620368160eaa3585f768915d70fc1ac4c`. To read this part alone: `git diff cbadac2fc599 864e26b62036`.

## Mutation proof

The checks were written after the code and shown red on the card before it: under this head's `tests/card.mjs`, the card of part 3 fails 17 checks of the new block. One wrong owner at a time under the block, run alone: 12 of 12 refused, and the unchanged card passes. They are the design's own list for this part, the rows its first run did not reach among them.

The counter is red first too: with this head's `tests/ci_budgets.json`, part 3's card measures 63 and 22 against 49 and 12.

## Null control

- `node tests/card_drift.mjs cbadac2fc599`: identical in all 50 states. Both claim files are byte-identical to part 3's.
- The gesture check of part 2, 1118 gestures over every page, part 2's card against part 4's: 0 ruled, 0 different, none thrown. Read against part 2's card, so it covers part 3 too.
- The setup matrix (D12), 2095 cells, 769 distinct outputs: 0 different, no axis vacuous. Read against part 2's card as well.
- The design's `proto/equiv.mjs`, the card before part 1 against this one: 1995 inputs through old and new functions, 0 different.

## Combination matrix (D12)

Every install of `tests/plant_cells.py`, 992 of them: what the D12 enumerator generates, every selectable layout crossed with zones, wood, each hot-water kind, each buffer and the valve, and every optional part (emitter kinds, cooling, hybrid source, PV, room heat, masonry heater, tank sizes, valve modes, the two-tank plumbing answers). The setup and the process view drawn with every sensor slot assigned, live, metered, cooling and silent, the card before part 1 against part 4's: 4960 cells, 773 distinct outputs, 0 different but for the mark part 2 adds, none thrown. No row changes, so each stays as today.

`git diff --name-only cbadac2fc599 864e26b62036 -- '*.py'` lists nothing: no solver, learner or actuator line changes, so hours under the minimum, overshoot, cost, starts and hot water are the base's in every row. The service calls the card makes are what the gesture check compares.

## Figures

- `python3 tools/audit/archscore/score.py --diff cbadac2fc599`: dS +0.3561, card_clone_copies 63 -> 49, card_rule_copies 22 -> 12, no other metric listed.
- `tests/ci_budgets.json` records 63 -> 49 and 22 -> 12, both lower. No budget is raised.
- `node tests/card.mjs`: 2361 ok, 0 fail. `node tests/card_browser.mjs` (Chromium): 165 ok, 0 fail.
- The probes and the score were read before part 1's last commit, two lines of `processOn` with the same answers, joined the base.
- The design's rule search over all 24 rules: no open copy. It names two rows of its own list as gone, `buildSeries` and `idleWhyHtml`: the copies part 1's second commit closed.
- The scoped gate, `python3 tests/closure.py select --diff cbadac2fc599`, names ten scripts. All ten were run. Eight pass, `tests/features.py` among them; `tests/entities.py` and `tests/harness_headers.py` fail as they do on the base (Red checks). `tests/layout.py` passes beside them and `tests/structure.py` fails as on the base. They were read on this card and these budgets, before part 2's test of the ruling was widened to every install; `tests/card.mjs` was run again after.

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
