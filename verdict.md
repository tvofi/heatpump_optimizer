Fix review: merge d552bf0de78c71cef3f7d12fdf9dc0cf03baa7ac
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 4 of 4, round 2, delta review. Read: `git diff 864e26b62036 d552bf0de78c` and the earlier block (b6684ca9), no wider. Body read at 7ea2462f; it names this head.

**The block is cured as a class.** The five methods it named (`ManualPlan.updateDelta`, `ExpandedDialog.scaleFont`, `WhatIfPanel.onSaveSchedule`, `WhatIfPanel.onSlotEdit`, `LayoutEditor.refresh`) look their elements up through `inCard`. The check in `tests/card.mjs` now reads the places from the source, and it refuses a new unlisted one.

## Prior findings

- Item 1 (two lookups by hand) and item 2 (three methods without a stated reason): resolved, by the code and not by a reason in the body.
- The list is complete at this head. Reading every line of the card that names `host.shadowRoot` or writes markup by hand gave no place the check's two lists miss.
- What stays outside is stated in the body by category: a card element asking its own root, a root handed in as an argument, and a property name assembled at run time.

## Measured by this reviewer

The planting script is this reviewer's own and is not committed. It runs the check's own code from `tests/card.mjs` over a changed copy of the card.

- Two plants through the whole of `tests/card.mjs`, each as a new method `ManualPlan.paintBadge`:
  - a markup builder (`wrap.innerHTML = ...`): refused by "every place that builds markup is listed";
  - a lookup through a root held in a local: refused by "every place that reads a host's document is listed" and "looked up through inCard alone".
- The same lookup as a top-level function, arrow function, exported function, object method, prototype assignment and new class, a builder in a new class, and seven kinds of class member at two positions: 21 of 21 refused.
- The repair undone by hand, one lookup at a time: 11 of 11 refused, over all five methods. `updateDelta` was undone in two spellings, and the `.wi-save` lookup was not undone by itself.
- Red first: this head's test on the blocked card fails 5 checks, the list of places and the lookup check among them.
- `node tests/card.mjs`: 2368 ok, 0 fail. `node tests/card_browser.mjs` (Chromium): 165 ok, 0 fail.
- `node tests/card_drift.mjs`: identical in all 50 states, against the blocked head and against part 3. So no contact sheet was taken.
- `score.py --diff 864e26b62036`: dS +0.0589, card_clone_copies 49 -> 47, no other metric. The recorded budget moves by the same two, down.
- The delta changes three files: the card, `tests/card.mjs`, `tests/ci_budgets.json`. No claim file, golden, `VERSION`, manifest or release note.

Combination matrix (D12): no row can read differently through this delta. `inCard` returns what the replaced guarded lookups returned, and the drift run agrees. The delta changes no Python line, so the plant's bill, comfort, starts and hot water are not touched. The body's 4960 drawn cells were not run again here.

## Notes

- Note: check-reach: some spellings pass the check. None of the building calls below is in the card today, so no place is missed at this head.
  - Building markup: `DOMParser`, `replaceChildren`, `cloneNode`, `setHTML`, `document.write`, `new Image`, and a method that only returns a markup string.
  - Reaching the document without its name: `getRootNode()`, `closest(...)`, a `renderRoot` property.
  - One element taken as `querySelectorAll(...)[0]` inside a place already listed. In a new place it is refused.

  The body's "refused, whatever it does" holds for a place that names `shadowRoot` or uses one of the listed building calls.
  Carry: dismissed: no such building call exists in the card, and the lists hold every place there is
- Note: conflict-with-main: `git merge-tree` of `origin/main` at 0e6d4a5b and this head conflicts in the card, in one hunk at its line 14. Main's stamp of v11.0.9 changed `CARD_VERSION` beside the two process-card tag lines of the stack. Part 3 and the blocked head conflict in the same hunk, so this delta does not cause it. The resolution keeps both tag lines and main's version. It is not a block here because the hunk belongs to the stack below and is resolved once, when the card batch takes main.
  Carry: R12-MOVE-M5-CARD-SPLIT

## Not run here

- The gate, `tests/entities.py`, `tests/structure.py`, `tests/harness_headers.py`, and the closing `carry_audit.py check` (no review packet came with this dispatch). The reds the body gives to the base were not measured again.
- The fixer's gesture check, setup matrix and install matrix.
- The red history of the commits below this one: not read in this box. The body says `prepr.sh` stops on it, unanswered, for commits below this part.
