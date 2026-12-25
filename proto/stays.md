# What stays, site by site, and why

Two sites are a repetition when a change to one obliges the same change to the other. A site below is one where that is not so, or where an owner would make the code worse. It describes the card after `proto/fewer.py` and then `proto/meaning.py`, on the base `design.md` names. `proto/once.py` prints each rule's spellings, before and after.

**Real repetitions left, of those the search found: 1.** A second reading found seven sites of three rules the first had missed, so this counts what was found and proves nothing about the rest. The style rules `.health-row` and `.fact-inbox-row` in `cardStyleBlock` hold the same declarations. Joining them is one selector list, but it changes the style text, and `tests/card_drift.mjs` compares that text in every state: all 50 would move, and the proof that nothing else moved would be lost with them. It goes to the next change that touches the stylesheet.

## 1. Found by meaning: the sites that stay

### Call a service, say the outcome, say the refusal

`callOwn` owns the call at every site. What is said afterwards differs:

| site | why no common sender |
|---|---|
| `WhatIfPanel.onSaveSchedule` | the button is off during the call and on again after it, success drops the draft, and the line is coloured. It shares `say` |
| `WhatIfPanel.run` (the simulation) | the answer is markup made of the figures, and an answer without figures is a third outcome. It shares `say` |
| `SetupPage.attach`, `assign` | the picker closes on success and stays open with the focus in it on a refusal; three texts for success. It shares `showNote` |
| `BoostStrip.press` | the refusal stands in the pressed row with no sentence round it (`serviceFailureText`); success says nothing, the switch shows it |
| `PlanSource.bindAwayStrip` | says neither: the next state shows the outcome |
| `healthDebugRefresh` | a refusal means "off" and is no error to the reader |
| `attachSetupAssistant` | the outcome lives on the host through a render, and one call at a time is let through |
| `attachAdvisorInbox`, `ManualPlan`, `SetupPage.applyTopology` | each is the one sender of its page. The first writes into the page and is gone at the next render, the second colours its own line, the third keeps its text through a render |

`configEntryId`, `downloadDiagnostics` and `HistorySource.api` call Home Assistant itself, not this integration.

### The states Home Assistant has sent

| site | why not `statesOf` |
|---|---|
| `PlanSource._resolve` | before the first states it answers "the configured one, no mismatch" and must not go on to its cache |
| `PlanSource.statEntity` | before the first states it must not record a miss |
| `PlanSource.awayStripHtml` (3) | the id was found in the states just before |
| `processPlanHtml` | hands them on; the reader below it answers for none |

### A state object's attributes

`startupDeadline`, `HistorySource.absorb` (a row the line before let through), `receiptHtml` and `replayHtml` read a state they have already found; "none" cannot happen there.

### The other owners

| rule | site that stays | why |
|---|---|---|
| `pressedDraft` | `removeRow` | takes another editor's reader as an argument |
| `pressedDraft` | `onReset` | throws the draft away, so it must not read the fields into it |
| `say` | the simulation's result | markup, not text |
| `showNote` | `applyNote`; the picker's `.sp-note` | works on a tree not yet in the page; another line, inside the picker |
| `goTo` | the dialog's constructor and its close; the inbox's own redraw | back to the top without turning to a page |
| `laneHit` | the keyboard and the drag | a key has no pointer; a drag has left its lane |
| `laneStripTop` | `renderChart` | decides where the strip lies and records it; the owner reads the record |
| `laneStripTop` | the keyboard's menu | its fallback, for a chart without a record, names another height than the owner's. `renderChart` always records, so neither is drawn today; making them agree would be a change no finding names |
| `hitSize` | `portRadius`, `renderChart` | half the target, held off by the neighbours; another drawing with another scale |
| `clampNum` | `slotHitExtents`, `chartFontUnits`, `pickerLabelIds`, `SlotModel.move`, `resize`, `add`, `ViewWindow.apply`, `defaultWindow`, `promiseAt`, `processBridgePaths`, `portRadius`, the slot menu, the tooltip | the two ends can cross: a target gives way to its neighbour, a menu is wider than its window, a list is empty, a slot is longer than its bounds. The order of min and max then says who wins, and it is not the same at all of them |
| `processPart` | the pump of one host; a tank with an exchanger; `buffer_tank` by its id | a second condition, not a kind |
| `RUNNING_KW` | `PROCESS_GRID.vvcNominalKgS`, the step of the quiet-window slider | the same 0.05, as kg/s and as a share |
| `PLAN_STEP_MS` | `HISTORY_RETRY_MS` and the other spans in minutes and hours | other lengths of time, none derived from the step |
| `processDegrees` | `tempToCelsius` | rounds the number after converting its unit; the caller goes on calculating with it |
| `processDegrees` | the set point in the hot-water tile, the end of the colour scale | a set value and a scale's end, written as they are |
| `isEntityId` | `processNode` | a port's name with a dot in it |
| `derivedStatId` | `planTwin` | takes the first suffix that fits, in another domain, and knows no older name |
| confirming by a second press | `onSaveSchedule`, `assign` | they share `CONFIRM_LAPSE_MS`. One changes a button that stays in the page, the other a button the next render builds anew; the first is also called off by an edit |

### Looks alike and is not

| sites | why |
|---|---|
| `hourOf`, `hhmmToHour` | what a person typed (24:00 is refused) and what the integration stored (24:00 ends the day) |
| `wrapText`, `wrapExtra` | one stops at a number of lines and adds an ellipsis; the other never cuts |
| `textWidth`, `setupTextW` | the file says why they are kept apart |
| `fmtTemp`, `fmtTick`, `onePrecision` | a sentence, an axis, a reading in its own unit |
| `significantlyDifferent`, `CHART_WIDTH_EPS_PX` | two measures with different limits |
| `runsFrom`, `quietRunsFromActions` | power over a limit; a code per step |
| `String(n).padStart(2, "0")` | one library call; an owner would only rename it |
| `Date.parse` and a finite test | what a missing time means differs: skip, stop, none |
| `Array.isArray(x) ? x : []`, `(topo \|\| {})` | language idiom, no rule of this card |
| `isAdmin` before a control | the question has one owner; what is hidden differs |
| the markup of a row with a label and a value, and of a button | different elements and classes; a common builder would take as many arguments as it has lines |
| the comfort and the hot-water slider | the limits, the ceiling and the hint differ; what is left in common is an `<input>` |
| `ManualPlan` and `WhatIfPanel.follow` on a new plan | one follows as a whole, the other field by field |
| the tab names in `activePage` and in `html` | the drawn tabs name their text by its key, written out so that a search for the key finds it |

## 2. Found by the counter: 40 copies in 16 blocks, 12 in 5 rules

"Guard" means: the line asks an owner and leaves when there is nothing to do. The answer has one owner already, and a wrapper would hide the way out of the function.

| # | functions | shared text | why it stays |
|---|---|---|---|
| 1 | `barHtml`, `controlsHtml`, `feedbackRowHtml`, `healthPageHtml`, `pickerHtml`, `receiptHtml`, `setpointHtml` | `esc(L(..))` between pieces of markup | seven different pieces of markup. **The counter's fault** |
| 2 | `LayoutEditor.onDown`, `onMove`, `onUp`, `onClick`, `onKeyDown` | `openEdit()`, `point(ev)`, leave when null | guard, five gestures |
| 3 | `onDown` and `onContext` of the lanes | `laneHit(svg, ev)`, leave when null | guard |
| 4 | `healthPillHtml`, `healthInputsHtml` | `inputProblemAttrs(plan)`, leave when null | guard |
| 5 | `onDialogClick`, `LayoutEditor.point` | `inCard(host, sel)`, leave when null | guard |
| 6 | `showNote`, `updateDelta` | `inCard(host, sel)`, write when there | guard; one writes text, the other markup |
| 7 | `saveable`, `undoable` | `openEdit()` | two questions about one edit, with different answers |
| 8 | `onRemoveWindow`, `onRemoveQuietWindow` | `removeRow(ev, .., key)` | two calls of one owner |
| 9 | `ManualPlan.attach`, `SetupPage.attach` | runs of `onButton(..)` | calls of an owner side by side |
| 10 | `_render`, `_signature` | `(plan, config, indoor, now)` | the argument list of two functions |
| 11 | `headlineSignature`, `tilesHtml` | the parameters and `if (!cfg.show_stats)` | one names what changed, the other draws it |
| 12 | `ceilingParts`, `editFloor` | `geomAt() ? geomAt().x : y` | the two ends of the window, with different answers when nothing is drawn |
| 13 | `laneGroupInner`, `laneLabelGroupInner` | `if (showWoodLane())` after a loop | one draws the lane, the other its label |
| 14 | `layoutSegCross`, `layoutSegHitsRect` | eight coordinates as parameters | a signature. **The counter's fault** |
| 15 | `healthWaitingWhy`, `optInProgress` | `if (id === "..") {` and a sensor read | two tables that share a shape and no entry |
| 16 | `onePrecision`, `parseWindows` | `.replace(R, S)`, then `R.exec` | two different regular expressions. **The counter's fault** |
| R0 | `woodRuns`, `forecastStepMs`, `typicalPower` | finite, and greater | a burn's two ends, two forecast stamps, a power over a limit |
| R1 | `idleWhyHtml`, `pickerModel` (2) | there, and not in a set | reasons already told; entities already offered |
| R2 | `learnerPhase`, `receiptHtml` | missing or no object | a learner's record; a receipt's lines |
| R3 | `receiptHtml` (2) | a number above 0 | starts not priced; a cost worth a line |
| R4 | `scaleFont`, `sharedSpanBands` | not finite, or not above 0 | a width in pixels; a time step |

**Proposed for the counter, not done here** (1, 14 and 16 are the evidence, 11 of the 40 copies): leave out a window made only of owner calls on literals and the text between them; leave out a window that lies in a parameter list for more than half its length; compare a regular expression by its text. Each needs a planted control that a real copy of the same length is still found. The counter's other limit is that it reads blocks of 20 tokens and joined conditions; almost every rule in `proto/meaning.py` is shorter than that.
