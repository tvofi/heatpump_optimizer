Fix review: merge cbadac2fc5996efdd3164457599e8bbb5400b5a4
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 3 of 4, round 1. Base c9ce21c9a8745225539c72ad1bcdb2ba7b359a2c (part 2, not re-reviewed here). Design d7b6d60b4246. Body read at 9af79a15; it names this head. Three files change: the card, `tests/card.mjs`, `tests/ci_budgets.json`.

## Does a user see a change

No, but for the one input the body names. Shown by this reviewer's own old-against-new run, base card against this head's card, over every call site the diff touches: 7832 cases, 12 differ. All 12 are pinning or clearing a plan with a `callService` that is set but is not a function (two actions, six languages): the base throws after writing "Applying…" or "Clearing…", the head returns quietly. That is the body's named difference, and the design's.

| touched | cases | distinct answers | differ |
|---|---|---|---|
| `daySelector`, `daysNamed`: 29 selectors each | 58 | 9 and 8 | 0 |
| `quietServiceFields`: random drafts | 1500 | 615 | 0 |
| What-if Save and Simulate: random drafts, valid and not, overlapping or not | 3612 | over 800 | 0 |
| the three remove buttons: 11 row indexes, list there or not, list replaced by the field read | 132 | 30 | 0 |
| stored hot-water and quiet windows read into the editor | 1000 | 343 | 0 |
| pin and clear | 204 | 73 each | 12, as above |
| topology, layout save, assistant, advisor actions, boost, away | 1326 | over 500 | 0 |

The connection was varied over: none, null, without a service, a service that is a text, one that answers, one that throws, and ten kinds of rejection (a translated one, an empty one, a text, none, a message holding `{err}` and `{error}`). Messages, classes, buttons, order of steps and the calls sent were compared.
The harness can see a fault: each of 27 wrong versions of the owners and call sites changed its count.

The design's probes, run on this head alone, which the body read only over parts 3 and 4 together:
- gestures: 731 used, 0 different, 0 ruled, none threw.
- setup matrix (D12): 2095 cells, 769 distinct, 0 different, none threw. It says itself that it did not reach ten picker cells and the process view without a switch (4 cells).

`tests/card_drift.mjs` against the base: identical in all 50 states, so no picture was taken. No solver, learner or actuator line changes, so hours under the minimum, overshoot, cost, starts and hot water cannot move.

## The class

The design's rule search on this head finds no open copy of this part's owners; its open copies are all part 4's. Read by this reviewer over every `callService`, `serviceFailureText`, `formatWindows`, `parseWindows`, `endOfDayAsMidnight` and `splice` in the card: the one site left that shows a failed call without the owner is `BoostStrip.press`, with the body's reason. Service calls without a `canCall` in front (the advisor's, the assistant's, the picker's, the debug collection) had no such test before either. The class is closed.

## Mutants

- The new block of `tests/card.mjs`, alone, on the base card: all 12 checks fail. On this head: 12 pass.
- 27 wrong versions of this reviewer's making. The block refuses 16. Of the other 11, the whole suite refuses 6: `site-save`, `site-run`, `site-layoutkey`, `failedCall-raw`, `site-action`, and `site-quietkey`, which left the suite standing after an existing quiet-window check until it was stopped at 20 minutes. Five pass everything; they are the notes below.

## Numbers

- `tests/card.mjs`: 2344 ok, 0 fail; base 2332. `tests/card_browser.mjs`, on this head alone: 165 ok, 0 fail.
- `score.py --diff c9ce21c9`: dS +0.1699, card_clone_copies 71 -> 63, card_rule_copies 32 -> 22, nothing else listed. The budget file records 63 and 22, both lower, no other row.
- The drop is earned: with the window check written out twice again in Save and Simulate, the score reads 64 and 29 and an unused owner.
- `tests/structure.py`: `module_excess_loc` 19939 against 19930, the same at the base.
- Claim files, goldens, `VERSION`, the manifest and the release notes are unchanged from the base. The head merges into `origin/main` as fetched without a conflict.

## Notes

- Note: check-reach: a remove button on a wood row that reads the window fields and not the wood fields (`onRemoveWood` with `onSlotEdit`) passes all of `tests/card.mjs`: typed but unread wood fields would be lost. The head reads the right ones, and the base had no check for it either.
  Carry: dismissed: a gap older than this part and behaviour unchanged
- Note: check-reach: a failed clear that shows the line of a failed pin passes the suite. The head shows the right line; the base had no check for it either.
  Carry: dismissed: a gap older than this part and behaviour unchanged
- Note: check-reach: `windowRows` that leaves a start of 24:00 as it is passes the suite; the new check has 24:00 as an end only.
  Carry: dismissed: a window starting at 24:00 is no real setting
- Note: check-reach: `windowProblemText` that names the quiet row before the hot-water row, when both lack a time, passes the suite. Only which of two faulty rows is named first would change.
  Carry: dismissed: either answer is a true refusal
- Note: check-reach: `quietSpecs` that drops a row without an action passes the suite. Both places that make quiet rows always write one.
  Carry: dismissed: no such row can reach it

## Harnesses

The old-against-new run, the wrong versions and the block runner are this reviewer's own and are not committed. The gesture check, the setup matrix and the rule search are the design's; in the first two only the Python path was changed.

## Not run or not shown here

- The gate and the mutation table. `tests/features.py` and `tests/entities.py` were not run. `tests/doc_claims.py`, `tests/class_ratchet.py` and `tests/arch_score_head.py` were stopped at 200 s without an end, with no failure read. `tests/harness_headers.py` was stopped the same way at both ends, showing the one same failure, the harness pin.
- The body's 992 installs and its 1118 gestures, which it read on part 4's head; and its sentence that the patch applies to a card without the valve work.
- The red history of the commits below this one, and the closing `carry_audit.py check` (no review packet came with this dispatch).
