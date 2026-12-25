Fix review: blocked 864e26b620368160eaa3585f768915d70fc1ac4c class-open: axis finds its own markup unenumerated (e.g. ManualPlan.updateDelta)
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 4 of 4, round 1. Base cbadac2fc5996efdd3164457599e8bbb5400b5a4 (part 3, not re-reviewed). Design d7b6d60b4246. Body read at c70c10a2; it names this head.
What the part changes is sound: nothing measured below differs from part 3's card. One rule it says has one owner still has open copies.

## Blocking

1. **Two methods still find one element of the card's markup by hand.** The body says the card "finds its own markup" in one place, and that the design's search leaves no open copy.
   - `ManualPlan.updateDelta` (card line 16518): `const root = this.host.shadowRoot; const box = root && root.querySelector(".wi-delta");`. This is the same two-line form this part replaced by `inCard` in `setupWidthPx` and `LayoutEditor.point`.
   - `ExpandedDialog.scaleFont` (line 16261): the same lookup of "dialog" that `onDialogClick` and `closeQuietly` now make through `inCard`, behind a guard on the root.

   The design's `rules.py` and the new check in `tests/card.mjs` ("the card writes the rule for an element of the card's own markup once") both look for `shadowRoot.querySelector(` in one expression. Neither sees a root held in a local first, so both pass with the copies in place. No reason in the design's list or the body names them.
   Measured with `inCard` in both places: `tests/card.mjs` 2361 ok, 0 fail; `tests/card_drift.mjs` against part 3 identical in all 50 states; the architecture score does not move.
   To clear: call `inCard` in both, and let the check follow a root held in a local.
   Carry: R12-MOVE-M5-CARD-SPLIT
2. **Three methods of the same set need the owner or a stated reason.** Each holds the root once and looks up several elements in it, so leaving them may be right, but no list names them:
   - `WhatIfPanel.onSaveSchedule` (line 18252): two lookups, each in the guarded form of item 1.
   - `WhatIfPanel.onSlotEdit` (line 18137): three lookups, no guard, beside `querySelectorAll` on the same root.
   - `LayoutEditor.refresh` (line 22025): four lookups behind one guard.

   To clear: one line in the body, or the owner.
   Carry: R12-MOVE-M5-CARD-SPLIT

These five are every method that binds `host.shadowRoot` to a local and calls `querySelector` on it. The other such locals only call `querySelectorAll`, read the focus or pass the root on. The two card elements asking their own root are a different case, and the design's reason covers it for the main card.

## Notes

- Note: reason-wrong: the design's list keeps `isPlanEntityForKind` as "the domain alone, no suffix". It does test the kind's suffixes, five lines further down, after a `plan_kind` that decides first. The rule is therefore not `isSensorNamed`, and leaving it is right; the reason is not.
  Carry: dismissed: wording of a design list, the code is right
- Note: line-with-gaps: `replayPanel` (line 15570) writes its own straight line and no list names it. It breaks the line at unmeasured time and writes one decimal, so it is not `straightLine`. A word in the body would settle it.
  Carry: dismissed: a different rule, no change owed in the code
- Note: body-incomplete: two rewrites are not in the body's ten owners: `attrOf` in `SetupPage.pickerModel`, and the unpacked `place` and `edge` in `LayoutEditor.refresh`. Both were compared here and give the same answers.
  Carry: dismissed: wording of the body only
- Note: search-exit: the design's `rules.py` exits 1 at this head, for the two reasons whose copies are gone (`buildSeries`, `idleWhyHtml`), as the body says. It prints no open copy.
  Carry: dismissed: disclosed in the body, the copies were closed by part 1

## Measured by this reviewer

The harness is this reviewer's own and is not committed: part 3's card and this card in two contexts of the repository's rig, the clock frozen, the same seeded inputs.

- 39097 comparisons, 0 different. They cover:
  - the expiry texts, status pill, learner line and override banner over 409 stamps in English, Swedish and German;
  - 4000 random polylines through crossing, box hit, length, stepped and smooth line, chevron, bridge and crossings;
  - the two media questions, sensors found by name, the picker, plumbing answers, the process network and view over 8 couplings;
  - 60 random sessions of 25 steps in the layout editor (pointer, keyboard, undo, tidy, toggle, save, failed save, an inactive edit), with edit state, service calls and markup compared after every step.
- Refocus after a redraw, five cases read apart: 0 different.
- Controls: 11 wrong versions of the changed code, one at a time. Ten move the 39097-kind run. The eleventh, `place` and `edge` swapped, moves only the refocus cases, which were added because the first run did not reach them.
- Thin spots: `HistorySource.entityIds` gave only 2 distinct answers and the backdrop click 1.
- `steppedLine` of no points is the one input that reads differently, as the body says. Its one caller, `seriesPath`, returns before it on fewer than two points.
- Mutation proof: the new block on part 3's card refuses 17, as the body says. Of 12 wrong versions of the new code, the block refuses 11, one of them (`sameDay` by weekday) through its text search alone. The twelfth, the swapped refocus, is refused by an older check in the full `tests/card.mjs`.
- `tests/card.mjs`: 2361 ok, 0 fail. `tests/card_browser.mjs` (Chromium): 165 ok, 0 fail.
- `tests/card_drift.mjs cbadac2fc599`: identical in all 50 states, so no contact sheet was taken.
- `score.py --diff cbadac2fc599`: dS +0.3561, card_clone_copies 63 -> 49, card_rule_copies 22 -> 12, no other metric. `tests/ci_budgets.json` records 49 and 12, both lower.
- Base to head changes three files: the card, `tests/card.mjs`, `tests/ci_budgets.json`. No claim file, golden, `VERSION`, manifest or release note.
- `git merge-tree` of main and this head: no conflict.

## Not run here

- The gate, `tests/entities.py`, `tests/structure.py`, `tests/harness_headers.py`, and the closing `carry_audit.py check` (no review packet came with this dispatch). The reds the body gives to the base were not re-measured.
- The fixer's gesture check, setup matrix and install matrix.
- The red history of the commits below this one.
