# R12-MOVE-M5-CARD-SPLIT: one owner per repeated rule and block of the card, in four parts

Read, prototyped and measured at `dec1f2eb21c8` (R12's process valve colour, one commit on card-visual-F's handoff `ef96c477829c`), as the orchestrator directed after the first draft. That tree holds the process flow card `d6aa05d97bb9`, batch C's older head `f1745e2e` and `origin/main`; the valve commit touches no function named here and no counter reading moved with it. Batch C's `18316ac139aa` does not change the card file; merged into the base it leaves **one conflict, `tests/features_surface.py`** (content), which this group does not touch. Plan ADR-R12-044. "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; owners named below are new unless marked. Probes are in `proto/` on this ref; `proto/proto.py` is the prototype, one block per part.

| part | what gets one owner | `card_clone_copies` | `card_rule_copies` | dS, cumulative |
|---|---|---|---|---|
| base | | 99 | 67 | |
| P1 | a published value, an entity's state | 87 | 41 | +0.18 |
| P2 | a gesture and its listener | 69 | 34 | +0.51 |
| P3 | a schedule draft and the call that writes it | 61 | 24 | +0.69 |
| P4 | a date, a line, the document, an open edit | 47 | 14 | **+1.06** |

Readings are of the prototype, by `tools/audit/archscore/score.py --diff`; no other scored metric or tripwire moves. The plan aimed at 99 -> 60, +0.73. The card loses 128 lines net. The parts apply alone and in any order; each is one pull request, whole if no other lands.

## Owning seam and layout

The card file is the one owner of the change. The owners are top-level functions **in the card file**, each placed above its first reader; no new module. The ADR leaves the layout to the designer, and a module was measured:

- **It moves no counter.** P1's owners in a sibling file read the same 47 and 14 (`proto/census.py`).
- **It can take the card down.** `frontend.py` registers one URL with `?v=<version>`; an `import` specifier is a literal, so the sibling is fetched without a version. With an older sibling in the browser's cache the import fails to link and neither card is defined (Chromium, `proto/module_probe.cjs`). `tools/release/stamp.py` would have to rewrite specifiers too.
- **It breaks every loader.** `tests/card.mjs`, `tests/card_rig.mjs` and the script tags of `tests/card_browser.mjs` load a classic script: "Cannot use import statement outside a module".

A second fetch and a new way to fail are behaviour no finding names, so by `designer.md` they are not this group's to add.

## The owners

**P1, values and states**

```js
isUnset(v) -> bool                  // null or undefined
readNumber(raw) -> number | null    // exists; also replaces finiteProbe, absorb's num and PlanSource.attr's copy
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
onButton(root, sel, run)            // click stays inside, returns run()'s promise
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
failedCall(hass, key, err) -> string
```

**P4, the rest**

```js
mediaMatches(query) -> bool         sameDay(a, b) -> bool
untilSuffix(stamp) -> string        inCard(host, sel) -> element | null
straightLine(pts) -> path data      layoutSegments(pts) -> [[a, b]]
isSensorNamed(id, suffix) -> bool   LayoutEditor.openEdit() -> edit | null
```

All are pure or act only on what they are handed; none keeps state. The data flow does not change: `hass` -> `PlanSource` -> panels -> markup, listeners bound in each panel's `attach`.

## Behaviour

No finding is carried, so nothing visible may change. Three inputs that cannot reach the card today read differently, and each is accepted here for the reviewer to rule on:

1. A pin or a clear with a `callService` that is set but not a function returned a thrown TypeError; it now returns quietly, as the other callers do.
2. `steppedLine([])` threw; `straightLine` gives a bare "M ". Every caller holds two points or more.
3. A null history row threw in `absorb`; it now logs a hole.

**Carried text** (ADR-R12-049): no part changes what D5-s4-11, -12, -16, -18, -20, D6-s4-01, D6-s5-14, #4532, #4525, #4387, #4393 or #4527 describe, so all stay with their text groups. Line numbers those findings cite move; the fixer names that in the body.

## Copies that stay, and why

`proto/remaining.txt` lists all 19 clone and 6 rule classes left. None is a rule with two owners: they are markup runs of `esc(L(..))` (7 functions; joining them would change whitespace in the markup), eight-coordinate signatures, guard lines that already call an owner (`openEdit`, `removeRow`, `inCard`), and three-token tests of unrelated values. Going lower would shape code for the counter.

## Alternatives

- **Sibling modules**: above.
- **One pull request**: 343 lines added and 471 removed; a wrong owner would be sought among 28 owners instead of 6 to 8.
- **A listener base class for the panels**: the panels share gestures, which P2's functions carry without state; a base class would tie five unrelated classes to one constructor.

## Evidence

Read on the prototype; the fixer repeats each on the built part.

| probe | base | prototype |
|---|---|---|
| `tests/card.mjs` | 2277 ok, exit 0 | the same 2277 lines, exit 0; also at P1, P1+P2 and P1 to P3 |
| `tests/card_browser.mjs` (Chromium) | 165 ok, exit 0 | 165 ok, exit 0 |
| `tests/card_drift.mjs` against the base commit | | 50 of 50 states identical |
| `proto/equiv.mjs`, old and new functions on the same inputs, UTC and Europe/Stockholm | | 1515 compared, 0 differ; a wrong `stateNumber` differs in 27 |

- **Read drift against the merge base, not `origin/main`.** An early prototype whose `consume` called itself passed `card_drift.mjs origin/main`, exit 0: four states threw, and claims already open for them hid it. Against the base commit the four showed.
- **Failing test first.** With no finding there is no red behaviour test. The red-first check is the counter: `tests/ci_ratchet.py` with the part's lower rows refuses the base and passes the part.
- **Pins the fixer owes.** `proto/mutants.py` puts one wrong owner at a time under `tests/card.mjs`. It was run on the first base, whose owners are the same text, and stopped at 32 of 40, enough to plan with: 19 killed, 13 survived (`proto/mutants.txt`). The survivors each need a check in `tests/card.mjs`, in the part that adds the owner:
  - P1: `readNumber` of "" is null; `stateNumber` of text is null.
  - P2: `consume`, `onButton`, `onPress` and `onField` stop the event; `isPressKey` takes Space; `onField` hears a change.
  - P3: `dayWord` folds "all" and "weekends"; `removeRow` reads the open fields first; `canCall` is false without a connection.
  - P4: `mediaMatches` is false when the browser throws. The eight rows not read are `sameDay` (no day), `untilSuffix`, `inCard`, `straightLine`, `layoutSegments`, `openEdit` and `isSensorNamed`; the fixer's own mutation proof reads them.

## Setup matrix (D12)

`proto/render_matrix.mjs` renders the base and the prototype in each cell and compares the markup: **2095 cells, 769 distinct outputs, 0 different**. With `hasNoState` made blind to "unknown" (`--perturb`, read on the first base), 191 differ. No axis is vacuous.

| axis, present and absent | cells | behaviour on every part |
|---|---|---|
| buffer tank, extra heat, mixing valve, hot water and diverter, zones (full cross) | 432 | as before |
| each optional sensor: live, unavailable, unknown, empty | 1116 | as before; owners `hasNoState`, `stateNumber` |
| plan sensors: live, unavailable, unknown, missing | 256 | as before; `planState`, `readNumber` |
| manual plan expiry, quiet and weekly windows, wood fuel | 210 | as before; `untilSuffix`, `windowRows` |
| en, sv, de on chosen cells | 291 | as before |

The rows overlap. An unconfigured key renders exactly as before, which is the null control tvofi asks for. The matrix compares markup, not gestures: drag, the slot menu, history pan and the card editor are covered by the two suites and by the pins below, not here.

## Files, order, hazards

- Edited: the card, `tests/card.mjs` (pins). No golden moves, so both claim files stay byte-identical. No budget is raised; P4 records the lower `archscore.card_clone_copies` and `archscore.card_rule_copies` in `tests/ci_budgets.json`, so the copies cannot return.
- `tests/dom_stub.mjs` matches no comma lists: `onField` is called once per selector where the old code queried one.
- Serial position: after R12-SEAM-card-visual-F and the process valve colour, before R12-NZONE-CARD-DOCS, and the four parts one after another, since each edits the card. The fixer re-reads the census at the merge base; a new copy that landed meanwhile joins its owner's part.
- Revalidation: P1 to P4 rely only on the functions named here. If the merged card differs from `dec1f2eb21c8` in one of them, that part is re-read.
