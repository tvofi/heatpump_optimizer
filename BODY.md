**The card binds a gesture in one place, and only "Edit layout" opens the layout editor.** R12-MOVE-M5-CARD-SPLIT, part 2 of 4, plan ADR-R12-044, design `d7b6d60b4246` (approved at `f68d5f0d5721`, notes N2 to N4 answered below).

## Behaviour change

By the ruling on decision A: "The layout editor opens only from the 'Edit layout' button. That the first lit plumbing button in the process view opens it today is a fault; the group's selector fix cures it in the same part, with a test that fails on today's card, and the body names it as a behaviour change."

- In the process view, pressing the first lit plumbing button also opened the layout editor. It no longer does; the press itself answers as before.
- On the setup page of an install whose backend publishes no layout catalog, "Edit layout" is not drawn and the first lit tank button opened the editor. It no longer does.

The three kinds of button wear one class for their look. "Edit layout" now carries a mark of its own, `data-layout-edit`, and `LayoutEditor.attach` binds that. A filter on the shared class was the other way; the next button that borrows the look would open the editor again.

Nothing else a user sees changes.

## What moved

Six owners at the top level of the card file: `consume`, `isPressKey`, `listen`, `onButton`, `onPress`, `onField`, beside `stop`, which existed. The panels' `attach` methods call them.

Stacked on part 1 at `234636260883`, batch D's head `b8c48db9ecbb` (`handoff-wip/r12-batch-d-solver`, which has since moved to `875ce0a3c9b1`, a change of the nightly driver alone), and `main` at v11.0.8 (`dc1c21243938`). Four merges make the base:

- `547de7c2e552`, batch D at `3db5c27dde33`: `tests/features_surface.py` conflicted at its end and keeps both sections.
- `d9c8933c24b3`, `main`: `CARD_VERSION` conflicted; the card keeps both process card tags and main's version line.
- `078bc90c8d48`, batch D at `b8c48db9ecbb`: no conflict, and no line of the card or its tests.
- `a301a922ab9b`, part 1's last commit `234636260883`: no conflict.

**If the valve work is taken out:** the card patches of parts 2, 3 and 4 apply to the card without it (`f5155479c03e`) with no hunk refused; of part 1's 52 hunks, 2 are refused, both in `HeatpumpOptimizerProcessCard`, the class that leaves with it. The recorded counts are then measured again.

Release note: The layout editor opens only from "Edit layout". A lit plumbing button in the process view, or a lit tank button on an install without a layout catalog, no longer opens it.

## Head

`c9ce21c9a8745225539c72ad1bcdb2ba7b359a2c`. To read this part alone: `git diff a301a922ab9b c9ce21c9a874`.

## Mutation proof

N4: the test was written first and shown red. `tests/card.mjs` of this head on the base's card: 11 checks fail and 2321 pass. Two are the ruling's, "the layout editor stays closed when a lit plumbing button in the process view is pressed, on every install, with a layout catalog and without" (22 of 50 presses open it on the base) and the same for the tank buttons on the setup page (14 of 46); the control, "Edit layout" opens the editor, passes on both cards. The other nine are the owners' own.

One wrong owner at a time under the new block, run alone: 16 of 16 refused, and the unchanged card passes. Among them: the default kept, the event let out, Space unread, the first match only, the promise dropped, a click that says keyboard, a field that does not hear its change.

The counter is red first too: with this head's `tests/ci_budgets.json` the base's card measures 87 and 39 against 71 and 32.

## Null control

- `node tests/card_drift.mjs a301a922ab9b`: 48 of 50 states identical; `layout_editing_dragged` and `layout_editing_tidy` differ by the new attribute alone, and are claimed in `tests/golden/card_claimed_drift.txt` with that reason.
- The gesture check, every bound control used once on a fresh card, the event bubbling; service calls, editor state, page, draft, what was stopped and the markup compared: 1118 gestures, 48 ruled, 0 different, none thrown. The ruled rows are the behaviour change: the base opens the editor there and this card does not, with the same calls.
- N2: the check's search now answers a selector list and an unquoted attribute, so the What-if fields are found and driven: `input[type=time]` 4, the quiet selects 2, the wood fields 3. With their bindings removed, 48, 24 and 18 gestures differ.
- N3: the boost strip, the assistant's Ask and Apply and the savings page's scenario toggle are drawn and used. With the strip's binding removed 15 gestures differ, with the two boost buttons' 45. The assistant's and the toggle's bindings have no such control.
- The check and the matrix below are on `handoff-wip/r12-fix-m5-card-split-p2-probes` (`55da53404ed9`), not in the tree. The five controls and the counts per selector were read on the design's own base, `dec1f2eb21c8`, and its part 2.

## Combination matrix (D12)

The rows are the 992 installs of `tests/plant_cells.py`: every install the D12 enumerator generates, every selectable layout crossed with zones, wood, each hot-water kind, each buffer and the valve, then two bases crossed with every optional part (emitter kinds, cooling, hybrid source, PV, room heat, masonry heater, tank sizes, valve modes, circulation pump, the two-tank plumbing answers).

| what | rows | result |
|---|---|---|
| the ruling, as a test in `tests/card.mjs`: each lit plumbing and tank button pressed, with a layout catalog and without; one card per distinct set of buttons | 992 installs, 30 sets, 96 presses | the editor stays closed in every one |
| the setup and the process view drawn, with every sensor slot assigned: live, metered, cooling and silent; the card before part 1 against part 4's, `data-layout-edit` left out | 4960 cells, 773 distinct outputs | 0 different, none thrown |
| the design's matrix: each optional sensor live, unavailable, unknown and empty, the plan sensors, windows, wood fuel, three languages | 2095 cells, 769 distinct outputs | 0 different, no axis vacuous |

**What the plant does cannot move.** `git diff --name-only a301a922ab9b c9ce21c9a874 -- '*.py'` lists nothing: no solver, learner or actuator line changes, so hours under the minimum, overshoot, cost, starts and hot water are the base's in every row. The card's own effect on a house is the service calls it makes, and the gesture check compares them. An install that sets none of these keys draws what it drew: that is the null control.

## Figures

- `python3 tools/audit/archscore/score.py --diff a301a922ab9b`: dS +0.2895, card_clone_copies 87 -> 71, card_rule_copies 39 -> 32, no other metric listed.
- `tests/ci_budgets.json` records 87 -> 71 and 39 -> 32, both lower. No budget is raised.
- `node tests/card.mjs`: 2332 ok, 0 fail. `node tests/card_browser.mjs` (Chromium): 165 ok, 0 fail.
- The browser suite, the gesture check, the setup matrix and `score.py` were read before part 1's last commit joined the base. It changes two lines of `processOn`, which answers the same for 26 of 26 states.
- The design's rule search, `rules.py`: no open copy for this part's owners. Searched again by shape, every `addEventListener`, `preventDefault`, `stopPropagation` and key test in the card. Left by hand, each one element already in hand or another event: the away strip (one element from one of two selectors), the plot's wheel, pan, pointer and touch handlers, the dialog's own click, close and cancel, the slot menu, the lane editor's drawing, the picker and its filter and select, the layout canvas, the headline folds (they need their index), the expand button and the card itself, the assistant's text field, the card editor's form. `ViewWindow.onPanDown` prevents the default and lets the press travel on; Enter alone assigns in the picker's select, where Space opens the list.
- The scoped gate, `python3 tests/closure.py select --diff a301a922ab9b`, names twelve scripts. All twelve were run. Ten pass, `tests/features.py`, `tests/golden.py` in drift mode and `tests/env_drift.py --claims-only` among them; `tests/entities.py` and `tests/harness_headers.py` fail as they do on the base (Red checks). `tests/layout.py` passes beside them and `tests/structure.py` fails as on the base. They were read on this diff before its test of the ruling was widened to every install; `tests/card.mjs` was run again after.

`tests/card.mjs` changes in three places beside its new checks, as the design says: the editor's hint and the census fixture `setup+layout` open the editor through `LayoutEditor.toggle` instead of a lit tank button, and the listener census names the line that calls an owner, not the owner's own line.

## Red checks

Each of these reads the same on `078bc90c8d48`, the base of part 2 without part 1's last commit, which changes the card and its test alone, measured there, and is batch D's:

- `tests/entities.py`, 2 of 3356: "the unpinned total may only fall", 1431 unpinned sites against the recorded 779; and "P10: the fuse advisor's what-if prices its reference days in the process worker, never on the loop".
- `tests/structure.py`: `module_excess_loc` 19939 against 19930.
- `tests/harness_headers.py`, 3 of 119: `dev/audit/harnesses/duty_switch_seeded_descent.py`, one pin of its environment is not exempted; and two printed results of `dev/audit/rounds/round4/D9/h9_batch_cost_loop.py` that no longer match its header.

`budget-raise-gate` is red for the stack until tvofi approves at its head: batch D raises a cap in `tests/features_frozen_budgets.json`. This part raises none and does not touch that file.

`mutation`: `ci_predict.py` predicts one red against `main`, on the mutation ledger, for a stale pin of a Python line batch D changed; the cheaper detector is that predictor, and it named it before the push. Batch D repairs it.

`tools/pr/prepr.sh`, scoped, code steps skipped, refuses five steps of the stack against `main`, each for batch D: "inline walks" (the harness pin), "merged structure" (the line count), "ci predict" (the ledger pin), "unpinned sites" (905 of batch D's Python lines) and "pr-body", which asks a justification for the cap batch D raises. This part changes no Python line.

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
