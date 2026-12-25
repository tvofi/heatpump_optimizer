# What the counter still names after part C, and why each is no repetition

40 copies in 16 blocks and 12 in 5 rules, by `proto/census.py` on the output of `proto/fewer.py`. "Guard" means: the line asks an owner and leaves when there is nothing to do; the answer has one owner already, and hiding the guard in a wrapper would hide the way out of the function.

| # | functions | shared text | why it stays |
|---|---|---|---|
| 1 | `barHtml`, `controlsHtml`, `feedbackRowHtml`, `healthPageHtml`, `pickerHtml`, `receiptHtml`, `setpointHtml` | `esc(L(..))` between pieces of markup | seven different pieces of markup; the escape and the lookup are the owners. **The counter's fault** |
| 2 | `LayoutEditor.onDown`, `onMove`, `onUp`, `onClick`, `onKeyDown` | `openEdit()`, `point(ev)`, leave when null | guard, five gestures |
| 3 | `onDown` and `onContext` of the lanes | `laneHit(svg, ev)`, leave when null | guard on the owner part C adds |
| 4 | `laneHit`, `onKeydown` of the lanes | `(ev.target \|\| {}).dataset \|\| {}` | the key handler needs the lane and has no pointer to take a time from; one expression |
| 5 | `healthPillHtml`, `healthInputsHtml` | `inputProblemAttrs(plan)`, leave when null | guard |
| 6 | `onDialogClick`, `LayoutEditor.point` | `inCard(host, sel)`, leave when null | guard |
| 7 | `saveable`, `undoable` | `openEdit()` | two questions about one edit, with different answers; they must be able to change apart |
| 8 | `onRemoveWindow`, `onRemoveQuietWindow` | `removeRow(ev, .., key)` | two calls of one owner with their own key |
| 9 | `ManualPlan.attach`, `SetupPage.attach` | runs of `onButton(..)` | calls of an owner side by side |
| 10 | `_render`, `_signature` | `(plan, config, indoor, now)` | the argument list of two functions |
| 11 | `headlineSignature`, `tilesHtml` | the same parameters and `if (!cfg.show_stats)` | one names what changed, the other draws it; they answer "off" and "" |
| 12 | `ceilingParts`, `editFloor` | `geomAt() ? geomAt().x : y` | the two ends of the window, with different answers when nothing is drawn: no upper limit, and now |
| 13 | `laneGroupInner`, `laneLabelGroupInner` | `if (showWoodLane())` after a loop | `showWoodLane` owns the rule; one draws the lane, the other its label |
| 14 | `layoutSegCross`, `layoutSegHitsRect` | eight coordinates as parameters | a signature: two segments, and a segment and a rectangle. **The counter's fault** |
| 15 | `healthWaitingWhy`, `optInProgress` | `if (id === "..") {` and a sensor read | two tables that share a shape and no entry |
| 16 | `onePrecision`, `parseWindows` | `.replace(R, S)`, then `R.exec` | two regular expressions that differ; the counter reads every one as `R`. **The counter's fault** |
| R0 | `woodRuns`, `forecastStepMs`, `typicalPower` | finite, and greater | a burn's two ends, two forecast stamps, a power over a threshold |
| R1 | `idleWhyHtml`, `pickerModel` (2) | there, and not in a set | reasons already told; entities already offered |
| R2 | `learnerPhase`, `receiptHtml` | missing or no object | a learner's record; a receipt's lines |
| R3 | `receiptHtml` (2) | a number above 0 | starts not priced; a cost worth a line. The first may one day show 0, the second not |
| R4 | `scaleFont`, `sharedSpanBands` | not finite, or not above 0 | a width in pixels; a time step |

Real repetitions left, by this reading: **0**. Number 4 is the closest call.

**Proposed to the orchestrator, for the counter and not done here.** Three readings count what is no repetition; numbers 1, 14 and 16 are their evidence, 11 of the 40 copies:

- a window made only of owner calls on literals and of the text between them (1);
- a window that lies in a parameter list for more than half its length (14);
- a regular expression read as `R` whatever it says: it should be compared by its text, as rules compare strings (16).

Each needs a planted control that a real copy of the same length is still found.
