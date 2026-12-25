Fix review: merge c9ce21c9a8745225539c72ad1bcdb2ba7b359a2c
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 2 of 4, first review round. Base of the review: a301a922ab9b. The handoff ref still pointed at this head when the verdict was written.

## What was checked

- **Suite.** `tests/card.mjs`: base 2320 ok, 0 fail; head 2332 ok, 0 fail. The head's tests on the base's card: 11 fail, 2321 ok, among them the two of the ruling; the control passes. As the body says.
- **Mutation, the reviewer's own 21 mutants** under `tests/card.mjs`, unchanged card green: 19 killed, 2 survived. All 13 on the owners and on the toggle's binding are killed, including the shared class bound again, for every match and for the first. The two survivors are call sites (note 2).
- **Behaviour, the reviewer's own harness in Chromium**, written for this review and not in the tree; the fixer's probes were not read. One gesture per fresh card; default, propagation, service calls, editor, dialog, picker, focus and markup compared on five topologies, each as it is and with an empty catalog, admin and not, 13 page states. Base against base: 4440 gestures, 0 different. Base against head: 4440 gestures, 23 are the ruled change alone, 7 more are the ruled change with one consequence (note 1), 0 others, 0 errors. Two controls turn it red: `onField` deaf to a change, and `consume` letting the event out.
- **First match against every match.** Each selector that was bound with `querySelector` matches at most one element per card in that harness, so binding all of them changes nothing.
- **Drift.** `card_drift.mjs a301a922ab9b`: 48 of 50 identical; the two that move are the two claimed, by the new attribute. `env_drift.py --claims-only` ok. `env_drift.py --all` was not run: no Python line changes.
- **Figures.** `score.py --diff a301a922ab9b`: dS +0.2895, 87 -> 71 and 39 -> 32, nothing else listed. The fall comes from sites that now call an owner; no budget is raised.
- **Browser suite.** `tests/card_browser.mjs` at the head: 165 ok, 0 fail. No view is new or reshaped, so no screenshots were taken.
- **Reds the body names,** read at the head: `entities.py` 2 of 3356, `harness_headers.py` 3 of 119, `structure.py` `module_excess_loc` 19939 against 19930. The counts agree with the body. That the base reads the same is the body's measurement, not repeated in full here; this part changes no Python line.
- **Hygiene.** `VERSION`, the manifest and the notes are untouched; the head merges into `origin/main` without a conflict.

Not driven by the harness: pointer drag, wheel, context menu, two-press confirmations, and the browser's own click from a key. For those the diff was read: each replaces the same two calls by `consume` in either order.
Not checked: the red history of the range was not read here (`UNCHECKED` in a box), nor the body's 992-install and 2095-cell matrices re-run. The ruling's own test over the 992 installs did run, inside `tests/card.mjs`.

## Findings

1. Note: body-stale: the behaviour change has one more visible effect than the body states. On the base, pressing the lit tank button on a setup page without a catalog, with the sensor picker open, also closed the picker, because `LayoutEditor.toggle()` closes it. At the head the picker stays open. It follows from the ruled fix and is what the ruling asks for; 7 gestures show it. The body can name it in one clause.
Carry: dismissed: consequence of the ruled fix, wording of the body only

2. Note: test-gap: two call sites are unpinned: `.wi-quiet-frac` left unbound, and `.wi-save` bound to the Apply handler, both leave `tests/card.mjs` green. The same two mutants on the base's card with the base's tests are green too, so this part neither opens nor widens the gap; the reviewer's harness finds both bindings unchanged.
Carry: dismissed: older than this part and unchanged by it

3. Note: body-stale: the list of listeners left by hand omits the setup page's `pointerdown` on its root, which clears the row focus. It is one element in hand and another event, so the stated reason covers it.
Carry: dismissed: covered by the stated residue reason
