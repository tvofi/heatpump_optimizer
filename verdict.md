Design review: approve d7b6d60b4246fd89c2d7c624c55c4aab7b457e75

Group R12-MOVE-M5-CARD-SPLIT, delta review against the verdict `8047dc423616` on `8884ad75`. Measured on the note's own base `dec1f2eb21c85b3a0a2b6d2068c3b9f2385d73b4` with `proto/proto.py` parts 1234 (0 misses). "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; card lines are the prototype's.

## The three points of the first round

1. **Tank and plumbing buttons open the layout editor: answered.** `LayoutEditor.attach` (21784) binds `[data-layout-edit]`, which `LayoutEditor.barHtml` (21737) alone writes; the plumbing buttons (20754) and the tank buttons (21151, 21153) keep the class and carry no mark. In the replay "Edit layout" opens the editor in base and prototype, a lit tank or plumbing button only in the base. The matches per moved selector are stated in the note and agree with the probe's print.
2. **A gesture check was missing: answered.** `proto/gestures.mjs` rerun here: 731 gestures, 48 ruled, 0 different, the same last line as `proto/gestures.txt`. Planted here, not the note's own perturbation: a lit plumbing button that also toggles the editor. The check fails: 2 of 34 process-view gestures differ, exit 1. The 48 ruled rows are 45 lit plumbing buttons and 3 lit tank buttons without a catalog, as the note says.
3. **Class-open owner sites: answered.** `proto/rules.py` on the prototype: 24 rules, 124 sites left with a reason, 0 unexplained. Read by hand against it: `canCall`, `stopPropagation`, the coupling, every `addEventListener` and every `.layout-edit-toggle`. No open site found.

## Decision A

Ruled by the orchestrator, as the note quotes it: "The layout editor opens only from the 'Edit layout' button. That the first lit plumbing button in the process view opens it today is a fault; the group's selector fix cures it in the same part, with a test that fails on today's card, and the body names it as a behaviour change." The note places the cure, its test and the body line in P2. It adds the same fault on the setup page without a layout catalog; the same line cures it, inside the ruling.

## Order against the other two changes of the card

- The process valve colour `dec1f2eb` is the note's base.
- R12-MOVE-M3-DUPLICATION at `6f7ec1d16af4f2e2b886cc91462fdfe4459bc0a8` is **not** in that base, and the note does not name it. Tried here: M3 merged into the base (its side of their conflict, with the leftover of N1 repaired by hand), then the prototype. 0 misses, the rule search again 124 and 0 unexplained, and 118 gestures over the process view, the dialog and the savings page: 2 ruled, 0 different. The design holds after M3 as well as before it. M3 changes the texts and `WhatIfPanel`; the parts' anchors there survive.
- M3 and the valve head conflict with **each other** in the card: seven places, the clamp text in six languages and the minimum's clamp in `WhatIfPanel.html`. That is for whichever of the two lands second, not for this group. See N1.

## Checked and accepted

- The four input differences under "Behaviour": the three accepted before, and an infinite reading that now counts as missing.
- Cost: four serial parts still fit size L. The lower score (+1.00 for +1.06) is explained in the note and above the plan's +0.73.
- The claims P2 makes in `tests/golden/card_claimed_drift.txt` are two states and one attribute.

Not rerun: `score.py`, `tests/card.mjs` in full, `tests/card_browser.mjs`, `tests/card_drift.mjs`, `proto/equiv.mjs`, `proto/render_matrix.mjs`, `proto/mutants.py`. Their figures are the note's.

## Notes for the fixer

N1. Start from a base that holds both the valve colour and M3. If their conflict is still open there, taking one side of each hunk is not enough: with M3's side everywhere the card throws "saved is not defined" in `WhatIfPanel.html`, because the valve head's `saved` is used further down.
   Carry: R12-MOVE-M5-CARD-SPLIT

N2. The gesture check does not see the What-if fields bound through a selector list or an unquoted attribute: `input[type=time]`, `.wi-quiet-days, .wi-quiet-action` and the three wood fields read 0 matches in `proto/gestures.txt`, because the stub answers neither spelling. With those bindings removed from the prototype it still reports 0 different. `tests/card.mjs` widens the stub's search for its listener census; the same few lines in `gestures.mjs` close the gap. Done here on the dialog: 105 gestures, 0 different, so the prototype's bindings are right; with them removed, 36 differ. Take the wider search into P2's check. The note's sentence that `onField` is called once per selector does not match the prototype, which passes lists.
   Carry: R12-MOVE-M5-CARD-SPLIT

N3. The boost strip, `.asst-ask`, `.asst-apply` and `[data-scenario-toggle]` are never drawn in the gesture check, though P2 moves their bindings. Draw the boost strip there, or pin its two bindings in `tests/card.mjs`.
   Carry: R12-MOVE-M5-CARD-SPLIT

N4. A ruled row passes whether or not the fault is gone: "same" counts as good. The cure therefore rests on P2's failing test, so write that first and show it red on the base.
   Carry: R12-MOVE-M5-CARD-SPLIT

Seat token count: not reported by the harness.
