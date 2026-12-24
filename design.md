# R12-MOVE-M5-CARD-SPLIT: one owner per repeated rule and block of the card, in four parts

Second round, on the verdict `8047dc423616`. Read, prototyped and measured at `dec1f2eb21c8` (R12's process valve colour, one commit on card-visual-F's handoff `ef96c477829c`), as the orchestrator directed after the first draft. That tree holds the process flow card `d6aa05d97bb9`, batch C's older head `f1745e2e` and `origin/main`; the valve commit touches no function named here and no counter reading moved with it. Batch C's `18316ac139aa` does not change the card file; merged into the base it leaves **one conflict, `tests/features_surface.py`** (content), which this group does not touch. Plan ADR-R12-044. "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; owners named below are new unless marked. Probes are in `proto/` on this ref; `proto/proto.py` is the prototype, one block per part.

| part | what gets one owner | `card_clone_copies` | `card_rule_copies` | dS, cumulative |
|---|---|---|---|---|
| base | | 99 | 67 | |
| P1 | a published value, an entity's state | 87 | 39 | +0.18 |
| P2 | a gesture and its listener; "Edit layout" alone opens the editor | 71 | 32 | +0.47 |
| P3 | a schedule draft and the call that writes it | 63 | 22 | +0.64 |
| P4 | a date, a line, the document, an open edit | 49 | 12 | **+1.00** |

Counts are of the prototype, by `proto/census.py`; dS is the score formula on them (`card_rule_copies` has weight 0 there), and `tools/audit/archscore/score.py --diff` reads +1.0000 for the four together, no other metric listed. The second round moved the end from 47 and 14 (+1.06): calls that now go through an owner stand side by side in two `attach` methods, and one hand-written rule fewer is left. The plan aimed at 99 -> 60, +0.73. The card loses 161 lines net. The parts apply alone and in any order; each is one pull request, whole if no other lands.

## Owning seam and layout

The card file is the one owner of the change. The owners are top-level functions **in the card file**, each placed above its first reader; no new module. The ADR leaves the layout to the designer, and a module was measured:

- **It moves no counter.** P1's owners in a sibling file read the same counts (`proto/census.py`).
- **It can take the card down.** `frontend.py` registers one URL with `?v=<version>`; an `import` specifier is a literal, so the sibling is fetched without a version. With an older sibling in the browser's cache the import fails to link and neither card is defined (Chromium, `proto/module_probe.cjs`). `tools/release/stamp.py` would have to rewrite specifiers too.
- **It breaks every loader.** `tests/card.mjs`, `tests/card_rig.mjs` and the script tags of `tests/card_browser.mjs` load a classic script: "Cannot use import statement outside a module".

A second fetch and a new way to fail are behaviour no finding names, so by `designer.md` they are not this group's to add.

## The owners

**P1, values and states**

```js
isUnset(v) -> bool                  // null or undefined
readNumber(raw) -> number | null    // exists; also replaces finiteProbe, the num of absorb and of healthModelHtml, PlanSource.attr's copy
hasNoState(st) -> bool              // missing, unavailable or unknown
stateNumber(st) -> number | null    // replaces indoorValue and the body of statNumber
planState(plan, kind) -> state      // plan.stateOf(plan.resolveEntity(kind))
setupTopology(plan) -> topology | null
inputProblemAttrs(plan) -> attrs | null   // healthPillHtml, healthInputsHtml
```

`stateNumber` and `readNumber` stay two rules: a state of `""` reads 0 in the first today and null in the second. P1 keeps both readings.

**P2, gestures**

```js
consume(ev)                         // no browser default, no outer handler; beside stop(ev), which exists
isPressKey(ev) -> bool              // Enter or Space
listen(root, sel, type, handler)    // every match, none is fine
onButton(root, sel, run(el, ev))    // every match; click stays inside, returns run's promise
onPress(el, run(ev, viaKeyboard))   // a drawn element acting as a button
onField(root, sel, onEdit)          // click stays inside, change is an edit
```

**P3, schedule drafts and service calls**

```js
dayWord(selector) -> string         // "daily" and "weekend" spellings folded; daySelector, daysNamed
quietSpecs(draft) -> {silent, off}
windowProblemText(draft) -> string  // "" when it can be sent; What-if's run and onSaveSchedule
windowRows(spec) -> [{days, start, end}]
WhatIfPanel.removeRow(ev, edited, key)
canCall(hass) -> bool
failedCall(hass, key, err) -> string    // fills {err} and the advisor's {error}
```

**P4, the rest**

```js
mediaMatches(query) -> bool         sameDay(a, b) -> bool
expiryText(stamp) -> string         tankCoupling(plant) -> coupling | undefined
untilSuffix(stamp) -> string        inCard(host, sel) -> element | null
straightLine(pts) -> path data      layoutSegments(pts) -> [[a, b]]
isSensorNamed(id, suffix) -> bool   LayoutEditor.openEdit() -> edit | null
```

**How many elements a moved selector can match.** The old code bound the first match where it used `querySelector`; an owner binds all. `proto/gestures.mjs` counts what each selector found under the root it was handed, over every page and topology:

| moved from `querySelector`, bound first only | matches |
|---|---|
| `.wi-pin`, `.wi-auto`, `.wi-revert`, `.wi-viewreset`, `.wi-add`, `.wi-add-quiet`, `.wi-add-wood`, `.wi-apply`, `.wi-save`, `.wi-reset`, `.wi-quiet-frac` | 1 each |
| `.layout-save`, `.layout-undo`, `.layout-tidy`, `.sp-save`, `.sp-cancel`, `.asst-export`, `.asst-validate` | 1 each |
| `.asst-ask`, `.asst-apply`, `[data-scenario-toggle]` | not drawn in the probe; each template writes it once |
| `.layout-edit-toggle` | **up to 3: the lit tank and plumbing buttons wear it.** Not moved as it is |

Selectors that already bound every match (`.vc-in`, `.chip`, `.fact-act`, `.dlg-tab`, `[data-tank]`, `[data-plumbing]` and the rest) keep their set. `LayoutEditor.attach` binds `[data-layout-edit]`, a new attribute that `LayoutEditor.barHtml` writes on "Edit layout" and nothing else writes. The bar cannot serve as the scope: the tank and plumbing bars are `.layout-bar` too.

All are pure or act only on what they are handed; none keeps state. The data flow does not change: `hass` -> `PlanSource` -> panels -> markup, listeners bound in each panel's `attach`.

## Behaviour

**One behaviour change, in P2, by the orchestrator's ruling on decision A:** "The layout editor opens only from the 'Edit layout' button. That the first lit plumbing button in the process view opens it today is a fault; the group's selector fix cures it in the same part, with a test that fails on today's card, and the body names it as a behaviour change." The same fault shows on the setup page when the backend publishes no layout catalog: "Edit layout" is not drawn, and the first lit tank button opens the editor. The same line cures it. P2's body names both.

Nothing else visible may change. Four inputs that cannot reach the card today read differently, and each is accepted here for the reviewer to rule on:

1. A pin or a clear with a `callService` that is set but not a function returned a thrown TypeError; it now returns quietly, as the other callers do.
2. `steppedLine([])` threw; `straightLine` gives a bare "M ". Every caller holds two points or more.
3. A null history row threw in `absorb`; it now logs a hole.
4. An infinite reading on the Health page's model block passed as a number; it now reads as missing. JSON carries no infinity.

**Carried text** (ADR-R12-049): no part changes what D5-s4-11, -12, -16, -18, -20, D6-s4-01, D6-s5-14, #4532, #4525, #4387, #4393 or #4527 describe, so all stay with their text groups. Line numbers those findings cite move; the fixer names that in the body.

## Copies that stay, and why

`proto/rules.py <card>` searches for each owner's **rule**, not for the counter's clones: one pattern per rule, every function that hits outside the owner listed with its lines and its reason in `proto/rules.txt`. It exits 1 on a function with no reason, on another number of sites than the reason covers, and on a reason whose sites are gone. On this prototype: **24 rules, 124 sites left with a stated reason, 0 unexplained**; the first prototype had open copies in 36 functions, the base in 158 (each counted once per rule). The verdict's seven items:

| rule | now | stays, with the reason |
|---|---|---|
| `canCall`, `failedCall`, `openEdit`, `readNumber` | all sites | `BoostStrip.press` shows the bare reason, with no line around it |
| `stop`, `consume` | all sites | `ViewWindow.onPanDown` prevents the default and lets the press travel on |
| `listen`, `onButton` | `ViewWindow`, `Legend`, both advisor functions, the assistant, the boost strip, the page tabs, the process switch, tank, plumbing, picker | `bindAwayStrip`: one element from one of two selectors. The headline folds: they need their index. The dialog, the canvas, the drawings, the window during a drag: one element in hand, or another event |
| coupling | new `tankCoupling`, six readers | `plumbingDrawn` writes the copy it draws |

The search also closed copies the verdict does not name: `expiryText` in `statusPill` and `learnerPhase`, `layoutSegments` in `processCrossings`, `processBridgePaths` and `processChevron`, `inCard` in three places. The largest group that stays is a test for "unavailable" alone, where "unknown" is a live answer. `proto/remaining.txt` still lists the counter's 20 clone and 5 rule classes: markup runs of `esc(L(..))`, eight-coordinate signatures, and lines that already call an owner. Going lower would shape code for the counter.

## Alternatives

- **Sibling modules**: above.
- **One pull request**: 529 lines added and 690 removed; a wrong owner would be sought among 30 owners instead of 6 to 8.
- **A listener base class for the panels**: the panels share gestures, which P2's functions carry without state; a base class would tie five unrelated classes to one constructor.

## Evidence

Read on the prototype; the fixer repeats each on the built part.

| probe | base | prototype |
|---|---|---|
| `proto/gestures.mjs`: each bound control used once on a fresh card, the event bubbling; service calls, editor state, page, what was stopped and the markup compared | | 731 gestures, 48 ruled, 0 different; with `--perturb`, the first design's binding, 86 of 357 differ |
| `tests/card.mjs` with `proto/card_test.patch` | 2277 ok, exit 0 | 2277 ok, exit 0; also at P1, P1+P2 and P1 to P3 |
| `tests/card_browser.mjs` (Chromium) | 165 ok, exit 0 | 165 ok, exit 0 |
| `tests/card_drift.mjs` against the base commit | | 48 of 50 states identical; `layout_editing_dragged` and `layout_editing_tidy` differ by the new attribute alone |
| `proto/equiv.mjs`, old and new functions on the same inputs, UTC and Europe/Stockholm | | 1995 compared, 0 differ |

- **P2's gesture check** (`proto/gestures.txt`). The 48 ruled rows are the behaviour change and nothing else: 45 lit plumbing buttons in the process view and 3 lit tank buttons on a card without a layout catalog, where the base opens the editor and the part does not, with the same service calls. All 72 topologies of the D12 cross are used for the tank and plumbing buttons, every other kind of control once per page on three. It takes about 45 s.
- **P2's failing test**, in `tests/card.mjs`: click the first lit plumbing button in the process view, and the first lit tank button with an empty catalog; the editor stays closed. Both open it on today's card. A third check: "Edit layout" still opens it.
- **`tests/card.mjs` has three places P2 must change** (`proto/card_test.patch`, green on today's card too). "The layout editor's hint is unchanged" enters the editor through the fault: its fixture has no catalog, so the button it clicks is a lit tank button; the census fixture `setup+layout` does the same. And the listener census tells listeners apart by the line that calls `addEventListener`; behind an owner all buttons share one line, so the census counts them as one site and drives only the first of a page. It must name the line that calls the owner. The first prototype passed with the weaker census.
- **Read drift against the merge base, not `origin/main`.** An early prototype whose `consume` called itself passed `card_drift.mjs origin/main`, exit 0: four states threw, and claims already open for them hid it. Against the base commit the four showed.
- **Failing test first, the other parts.** With no finding there is no red behaviour test. The red-first check is the counter: `tests/ci_ratchet.py` with the part's lower rows refuses the base and passes the part.
- **Pins the fixer owes.** `proto/mutants.py` puts one wrong owner at a time under `tests/card.mjs`. It was run on the first base, whose owners were the first round's text, and stopped at 32 of 40, enough to plan with: 19 killed, 13 survived (`proto/mutants.txt`). The survivors each need a check in `tests/card.mjs`, in the part that adds the owner:
  - P1: `readNumber` of "" is null; `stateNumber` of text is null.
  - P2: `consume`, `onButton`, `onPress` and `onField` stop the event; `isPressKey` takes Space; `onField` hears a change.
  - P3: `dayWord` folds "all" and "weekends"; `removeRow` reads the open fields first; `canCall` is false without a connection.
  - P4: `mediaMatches` is false when the browser throws. The eight rows not read are `sameDay` (no day), `untilSuffix`, `inCard`, `straightLine`, `layoutSegments`, `openEdit` and `isSensorNamed`; the fixer's own mutation proof reads them, with the two rows added here: the toggle bound by the shared class, and `tankCoupling`.
- **One payload for both trees.** `tests/card.mjs` and `tests/card_drift.mjs` read what `tests/plan_view.py` writes; point `HPO_PLANDATA` at one file for both, or each looks for its own and stops before its first check.

## Setup matrix (D12)

`proto/render_matrix.mjs` renders the base and the prototype in each cell and compares the markup: **2095 cells, 769 distinct outputs, 0 different**. With `hasNoState` made blind to "unknown" (`--perturb`, read on the first base), 191 differ. No axis is vacuous.

| axis, present and absent | cells | behaviour on every part |
|---|---|---|
| buffer tank, extra heat, mixing valve, hot water and diverter, zones (full cross) | 432 | as before |
| each optional sensor: live, unavailable, unknown, empty | 1116 | as before; owners `hasNoState`, `stateNumber` |
| plan sensors: live, unavailable, unknown, missing | 256 | as before; `planState`, `readNumber` |
| manual plan expiry, quiet and weekly windows, wood fuel | 210 | as before; `untilSuffix`, `windowRows` |
| en, sv, de on chosen cells | 291 | as before |

The rows overlap. An unconfigured key renders exactly as before, which is the null control tvofi asks for. The matrix compares markup, with the attribute `data-layout-edit` left out; `proto/gestures.mjs` compares the clicks, changes and keys. Drag, the slot menu, history pan and the card editor stay with the two suites and the pins above.

## Files, order, hazards

- Edited: the card, `tests/card.mjs` (pins; the three changes above) and `tests/ci_budgets.json`. **Each part** records its own lower `archscore.card_clone_copies` and `archscore.card_rule_copies` there: `tests/ci_ratchet.py` refuses growth only, so a gain left for P4 would stand unguarded until then. No budget is raised. P2 claims `layout_editing_dragged` and `layout_editing_tidy` in `tests/golden/card_claimed_drift.txt`, with the new attribute as the reason; P1, P3 and P4 leave both claim files byte-identical.
- A mark in the markup was chosen over a filter on `.layout-edit-toggle` ("not a tank, not a plumbing button"): the filter claims nothing, but the next button that borrows the class for its look opens the editor again.
- `tests/dom_stub.mjs` matches no comma lists: `onField` is called once per selector where the old code queried one.
- Serial position: after R12-SEAM-card-visual-F and the process valve colour, before R12-NZONE-CARD-DOCS, and the four parts one after another, since each edits the card. The fixer re-reads the census at the merge base; a new copy that landed meanwhile joins its owner's part.
- Revalidation: P1 to P4 rely only on the functions named here. If the merged card differs from `dec1f2eb21c8` in one of them, that part is re-read.
