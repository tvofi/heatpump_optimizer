# R12-OWNER-CARD-MODULES, round 3: one owner per rule, found by meaning

**Part A stays "no"** (accepted, closed): the card stays one source file; the study is at `708cb9a6`. Its K4 row was wrong: `proto/results/part-a.txt` records 36 pairs, 7 in conflict in one file and 7 on 53 modules; the run on 45 modules has no record. K4 holds on that.

**Part C** gives every repetition found by reading the whole card one owner. The counter goes 47 -> 40 blocks and 12 -> 12 rules; by meaning, **what the search found leaves one real repetition**, with its reason. That is no proof that no other exists: the second review found seven sites of three rules after the search had closed (R7 of `88c07c07`, answered here). R1 and R2 of `0d341cb4` were answered in round 2; R3 and R4 are under Notes for the fixer.

Order, 25 December: "my stretch target should be read as stop where the code truly is optimal, dont reduce further if it results in worse code". The test used at every site: *two sites are a repetition when a change to one obliges the same change to the other.*

**Read at**: card batch `465dacbe` with part 4 of R12-MOVE-M5-CARD-SPLIT as repaired, `d552bf0d`, merged in (the counter reads 47 there, 49 before the repair). Conflicts: three in the card, one in `tests/card.mjs`, two in `tests/ci_budgets.json`, one in `tests/features_surface.py`, where part 4's side was taken; one in `tests/config_flow_steps.py`, where both were kept. "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, the only owner and the only production file.

## How it was searched

Six readers each catalogued about 3000 of the 18 000 lines below the dictionary: what every function decides, and every small rule in it with its line. The catalogues were compared across the whole card by the test above, and each candidate was read in the file. `proto/once.py CARD` then prints, for every rule, each line that still spells it by hand; it found one site the reading had missed, and missed two itself: its pattern for the running threshold wanted `>` or `=` before the number, and now also takes a number passed on as an argument. Every site found that stays has its reason in `proto/stays.md`, the review's four callers and seven readers of `hass.states` among them.

## The owners

The five of round 1 stand: `statesOf`, `storedPositions`, `ManualPlan.send`, `laneHit`, `WhatIfPanel.pressedDraft` (`proto/fewer.py`). New (`proto/meaning.py`), as sites today -> written once:

**Calls and outcomes (part 1)**
```js
callOwn(hass, service, data, answer=false)   // 15 calls; `answer` replaces the bare `undefined, false, true`
SetupPage.applyTopology(data, label, onSaved) // R1a: LayoutEditor.save calls it, clears `edit` in onSaved
SetupPage.showNote()                          // 3: applyTopology, assign (2)
send(service, data, done)                     // R1b: 3 arms, inside attachAdvisorInbox beside `note`
WhatIfPanel.say(out, text, tone="")           // 12 writes of the result line
storedText(key), storeText(key, text)         // 6 guarded accesses to the browser's storage
ExpandedDialog.goTo(page)                     // 3
CONFIRM_LAPSE_MS                              // 2
```
**Reads and drawing (part 2)**
```js
statesOf also at _signature, aiTaskEntities (R1c), editorHasScenarioSavings; PlanSource.stateOf at awaySignature, indoorState, slotLive
attrsOf(st), statAttrs(plan, suffix), unread(st), optimizerMode(plan)   // a state's attributes; three rules on top of it
AWAY_ENTITIES + PlanSource._awayEntity(name)  // 3 entities, each named twice
derivedStatId(plan, states, suffix, usable), statSuffixes(suffix)       // PlanSource.statEntity, HistorySource.entityIds
isDrawn, RUNNING_KW, SlotModel.touches, pressedData, timeUnder          // 4, 8, 8, 5 and 6 sites
PLAN_STEP_MS (exists)                         // R7b: 3 sites wrote it out: forecastStepMs, runsFrom's default, idleWhyHtml
processDegrees(v)                             // R7c: 2, processTempText and the temperature tiles; one decimal, no unit
hitSize, BoostStrip._shareLeft, gradeText, dayList, pumpInlet, metered, isEntityId   // 4, 2, 3, 2, 2, 2, 3
windowFieldsHtml, removeWindowHtml, windowIn  // the rows of the two window lists, drawn and read back
owners that existed and were written out again: clampNum (19), whyClock (3), processPart (4), processMoves, parseStamp, laneStripTop, topoSlot (2)
```
`usable` keeps a difference that is there today: `statEntity` asks that the plan sensor is published, `entityIds` that it has a name. **Nothing else changes**: no text, service call, payload, attribute, markup, style or draft rule. The one order that moves: a layout save clears `edit` before the status text is set, with no render between.

**Alternatives.** *One sender for every service call*: the outcomes differ (`proto/stays.md`), so it would take a callback for each and own only the call, which `callOwn` does. *Stop at the reviewer's three*: leaves the same class open at some 30 rules. *On to 0 by the counter*: wrappers round `if (!ed) return`, code shaped for the counter.

## Combination matrix (D12)

Taken from the code by M5's `proto/render_matrix.mjs` and `proto/gestures.mjs` (`design/r12-move-m5-card-split`, `d7b6d60b`): both cards, every cell, markup compared byte for byte, each with a `--perturb` control. Rows overlap.

| rows | cells | behaviour |
|---|---|---|
| buffer tank x wood, other or no extra heat x mixing valve x no hot water, tank, diverter/combi x one or two zones | 432 | as today |
| each optional sensor live, unavailable, unknown, not assigned | 1116 | as today |
| plan sensors present, missing, waiting | 256 | as today |
| plans, quiet and weekly windows, wood fuel | the rest | as today |
| English, Swedish, German | 291 | as today |
| zone groups beyond two | none on this base | a row owed after R12-NZONE-CARD-DOCS (R3) |
| emitter kinds, heating or cooling, actuators | in the process view's cells and `tests/card.mjs` | as today |

**Null control**: unconfigured keys are cells of these rows and byte-identical. **No setup worse**: no Python file, payload or service argument changes, so bill, comfort, starts and hot water have no input that moves; the comparison per D12 row in the independent plant has the same program on both sides and is not run.

## Evidence

Every row but the browser one was run again with R7's edits in; of the mutants, `RUNNING_KW` and the two new ones were.

| probe, base against prototype | result |
|---|---|
| `tests/card.mjs` | exit 0; the same 2368 checks pass on both, by name |
| `tests/card_browser.mjs` | exit 0 on both, in round 2; not run again |
| `tests/card_drift.mjs` against the base | identical in all 50 states |
| `proto/render_matrix.mjs` | 2095 cells, 769 distinct outputs, 0 different |
| `proto/gestures.mjs` | 731 gestures, 0 different, none vacuous |
| `tools/audit/archscore/score.py --diff` | +0.2274, IMPROVES; only `card_clone_copies` moves, 47 -> 40 |
| `proto/census.py` | 47 -> 40 copies, 12 -> 12 rules; card 24 032 -> 23 976 lines |

The probes are not idle: an earlier prototype with one broken call failed five drift states and the card suite.

- **Failing test first** (`tests/card.mjs`): one check per rule, "the card writes the rule for .. once", from the patterns in `proto/once.py`, each red on today's card at the counts printed there.
- **Files**: the card, `tests/card.mjs`, `tests/ci_budgets.json` (`archscore.card_clone_copies` down to the merged tree's figure). No budget is raised, no golden moves, both claim files stay byte-identical.

## Order

Two pull requests, each whole without the other: part 1 is `proto/fewer.py` and `proto/meaning.py --calls` (147 lines in, 216 out; `tests/card.mjs` passes the same 2368 checks on it alone), part 2 the rest (289 in, 276 out). After R12-MOVE-M5-CARD-SPLIT part 4 and behind R12-NZONE-CARD-DOCS, which waits for nothing here (`decision: orchestrator`, R6: the row's `after` edge).

**Revalidation on the merged card**: both scripts name every edit that no longer matches; then `proto/once.py` for spellings and `proto/census.py` for blocks. A new copy need not use an old spelling, so the diff of R12-NZONE-CARD-DOCS is read by the test above as well.

## Notes for the fixer

- **R3.** Rows for each supported number of zone groups, stored positions set and unset, in the render matrix; the base is the merged card.
- **R4.** **Wrong owners** (`proto/mutants_meaning.py`, one per rule, `proto/results/mutants_meaning.txt`): 19 of 32 killed by today's `tests/card.mjs`, both layout-save ones among them (editor closed on success, open on a refusal), so R4's two checks exist already. 13 survive, besides round 1's three (`send`, `laneHit`, `pressedDraft`). Each is a gap of today's suite too and needs a check in the part that brings its owner. Part 1: the inbox says it was applied; the picker's "press again" text reaches the status line; a browser that refuses to read, and one that refuses to store, does not stop the card; a tab opens at its top; a second press after 8 s asks again. Part 2: the away return time comes from its own entity; `statEntity` does not derive from a plan sensor that is not published; a flow meter in m³/h and one in l/min give the same flow; a step at or below 0.05 kW is not running, in the editor's own slots and its cost estimate too; a reading of 21.04 °C is written 21 in its vessel and in its tile; `dayList` refuses a word that is no list of days; the second window's button names the second window.
- Tests hand `HistorySource`, `advisorRows` and others a plan with a few methods only; an owner made a method of `PlanSource` breaks them. That is why `derivedStatId` and `statAttrs` are functions, as `planTwin` is.
- `.health-row` and `.fact-inbox-row`: one style rule, for the next change to the stylesheet.
