**The card reads a date, draws a line, finds its own markup and asks for an open edit in one place each.** R12-MOVE-M5-CARD-SPLIT, part 4 of 4, plan ADR-R12-044, design `d7b6d60b4246` (approved at `f68d5f0d5721`). A user sees no change.

Ten owners: `isSensorNamed`, `mediaMatches`, `sameDay`, `expiryText`, `untilSuffix`, `inCard`, `layoutSegments`, `straightLine` and `tankCoupling` at the top level of the card file, and `LayoutEditor.openEdit`. The last part: the four together take `card_clone_copies` from 99 to 47 and `card_rule_copies` from 67 to 12 (the design's end was 49 and 12).

Stacked on part 3 at `cbadac2fc599`; this part is the commits on top. If the valve work is taken out, this part's card patch applies to the card without it with no hunk refused.

**One input reads differently**, accepted by the design's review: `steppedLine` of no points threw and now gives a bare "M ". Every caller holds two points or more.

Release note: none, nothing a user sees changes.

**The review's block at `864e26b62036` (class-open) is cured as a class.** Five methods still held the root in a local and looked one element up by hand: `ManualPlan.updateDelta`, `ExpandedDialog.scaleFont`, `WhatIfPanel.onSaveSchedule`, `WhatIfPanel.onSlotEdit`, `LayoutEditor.refresh`, 11 lookups. All go through `inCard`, so the rule has no exception among a host's sections. The old text search is gone; the check in `tests/card.mjs` reads the axis from the source instead:

- **every place** (method or top-level function) that names a host's `shadowRoot`, 14, each listed with what it does there, and every place that builds markup, 14. A place not listed is refused, whatever it does;
- **every lookup** of one element on the root, in listed places too, following the root through locals, unpacking, loops, optional chains, bracket keys and line breaks. The count is 0 outside `inCard`.

Outside the axis, by category: an element asking its own `this.shadowRoot` (the two cards, the design's reason), and a section searching a root its caller hands it as an argument. The place that hands it over is on the list. A property name assembled at run time is not read.

Not one of the ten owners, and compared by the review: `attrOf` in `SetupPage.pickerModel` and the unpacked `place` and `edge` in `LayoutEditor.refresh`. `replayPanel` keeps its own line: it breaks at unmeasured time and writes one decimal, so it is not `straightLine`.

## Head

`d552bf0de78c71cef3f7d12fdf9dc0cf03baa7ac`. To read this part alone: `git diff cbadac2fc599 d552bf0de78c`; the repair alone: `git diff 864e26b62036 d552bf0de78c`.

## Mutation proof

- Red first: the new axis on the blocked card names 3 unlisted places and the 11 lookups in the five methods; on part 3's card the 11 and the copies this part had already closed.
- Each call put back by hand, one at a time: 8 of 8 refused (one per method, four in `LayoutEditor.refresh`).
- The check weakened one clause at a time (aliases, renamed unpacking, optional chain, bracket key, line break, split declaration, second pass, comments twice, own root twice, `getElementById`, unlisted place, call result): 14 of 14 refused, and the unchanged check passes.
- The null for a new place is in the check itself: 19 spellings of a lookup planted in the shipped card, each as a new method and inside a listed one, 6 spellings of building markup, and a place that only hands the document on: all refused. The owner's call, an element at hand, two comments and a lookup inside a found element: none refused.
- The part's other owners, from its first round, code unchanged since: part 3's card fails 17 checks of the block as it stood at `864e26b62036`, and 12 of 12 wrong owners were refused there.

## Null control

All read at this head, part 3's card against this one:

- `node tests/card_drift.mjs cbadac2fc599`: identical in all 50 states. Both claim files are byte-identical to part 3's.
- The gesture check of part 2 (`proto/gestures.mjs` on `handoff-wip/r12-fix-m5-card-split-p2-probes`), 1118 gestures over every page: 0 ruled, 0 different, none thrown, none vacuous.
- The setup matrix (D12, `proto/cells_matrix.mjs` there), 2095 cells, 769 distinct outputs: 0 different.
- From the first round and not run again: the design's `proto/equiv.mjs`, 1995 inputs through the old and new top-level functions, 0 different. The repair changes none of those functions.

## Combination matrix (D12)

Every install of `tests/plant_cells.py`, 992 of them: what the D12 enumerator generates, every selectable layout crossed with zones, wood, each hot-water kind, each buffer and the valve, and every optional part (emitter kinds, cooling, hybrid source, PV, room heat, masonry heater, tank sizes, valve modes, the two-tank plumbing answers). The setup and the process view drawn with every sensor slot assigned, live, metered, cooling and silent, part 3's card against this one: 4960 cells, 773 distinct outputs, 0 different. No row changes, so each stays as today.

`git diff --name-only cbadac2fc599 d552bf0de78c -- '*.py'` lists nothing: no solver, learner or actuator line changes, so hours under the minimum, overshoot, cost, starts and hot water are the base's in every row. The service calls the card makes are what the gesture check compares.

## Figures

- `python3 tools/audit/archscore/score.py --diff cbadac2fc599`: dS +0.4150, card_clone_copies 63 -> 47, card_rule_copies 22 -> 12, no other metric listed.
- `tests/ci_budgets.json` records 63 -> 47 and 22 -> 12, both lower. No budget is raised.
- `node tests/card.mjs`: 2368 ok, 0 fail (one text search fewer, eight axis checks more than the blocked head's 2361). `node tests/card_browser.mjs` (Chromium): 165 ok, 0 fail.
- The scoped gate, `python3 tests/closure.py select --diff cbadac2fc599`, names ten scripts. All ten were run at this head. Eight pass, `tests/features.py` among them; `tests/entities.py` and `tests/harness_headers.py` fail as they do on the base (Red checks). `tests/layout.py` passes beside them and `tests/structure.py` fails as on the base.

## Red checks

Each of these is the base's, batch D's, and was measured on `078bc90c8d48`, the base of part 2 without part 1's last commit, which changes the card and its test alone:

- `tests/entities.py`: "the unpinned total may only fall", 1431 unpinned sites against the recorded 779; and "P10: the fuse advisor's what-if prices its reference days in the process worker, never on the loop".
- `tests/structure.py`: `module_excess_loc` 19939 against 19930.
- `tests/harness_headers.py`, 3 of 119: the harness pin and the two printed results part 2's body names.

`budget-raise-gate` is red for the stack until tvofi approves at its head: batch D raises a cap in `tests/features_frozen_budgets.json`. This part raises none. `mutation`: `ci_predict.py` predicts one red against `main`, on the mutation ledger, for a stale pin of a Python line batch D changed; the cheaper detector is that predictor, and batch D repairs it.

The red history was not to be read in the box. `prepr.sh` reads it by a second path the box rule does not cover, so it was read once at this head: `prepr.sh` refuses at its step `ancestry reds`, `RED UNANSWERED`, for jobs on commits below this part (arch-score, instrument-self-tests, policy-docs, wave-script, briefs, closures, fast 1 to 4, mutation, mutation-autofix, nightly-ha floor and stable, nightly-status, replay, typing). This part's two new commits had no run then. They are not answered here, and the steps of `prepr.sh` after that one did not run. The body check run alone refuses for batch D's raised cap and reads the figures, the carries and the paths clean.

## Unpinned sites

None of this part: it changes no Python line. The sites the stack adds are batch D's to answer.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
