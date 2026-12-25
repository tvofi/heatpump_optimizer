# R12-OWNER-CARD-MODULES: the card stays one source file; five last repetitions get one owner

**Part A's verdict: no.** Joining the card from modules works, but it is not shown to be more maintainable: two of the seven criteria fixed beforehand failed. Part B is therefore not designed. **Part C is one small pull request** that ends the stretch target: the counter goes 49 -> 40 blocks and 12 -> 12 rules, and no real repetition is left by the list in `proto/stays.md`.

The owner's order asked for a study, and a build "if feasible and truly more maintainable". Criteria: `criteria.md`, pushed as `b79fd714` before the first measurement and unchanged since. "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.

**Read at**: the card batch `465dacbe4cae` with parts 2 to 4 of R12-MOVE-M5-CARD-SPLIT merged in. The three parts are one line of commits, so merging part 4 (`864e26b62036`) brought all three. Five files conflicted: the card (2 places), `tests/card.mjs` (1), `tests/ci_budgets.json` (2), `tests/features_surface.py` (1), where the parts' side was taken, and `tests/config_flow_steps.py` (1), where both sides were kept. Part 4 has since been blocked and will change; see Revalidation.

## Part A: the study

Prototype: `proto/join.py`, standard library alone. Each module is an ES module with import and export lines; the joiner drops those and sets the modules end to end. Two cuts were tried along the card's own order: 53 modules by function, 45 by subject (`proto/seams/`).

| | criterion | measured | null control | |
|---|---|---|---|---|
| K1 | faithful build | byte-identical to the card with **no line added**, both cuts; no import cycle; the modules also load unjoined in Node and define the same four elements | an edited module shows; a planted cycle is refused | holds |
| K2 | no difference to the browser | `tests/card.mjs` 2361 ok, `tests/card_browser.mjs` 165 ok, both exit 0 on the joined file; drift is nil by identity | one module left out: all three suites fail | holds |
| K3 | stale file refused | refused: module not built, card edited by hand, stray module, missing module, each of 589 imports dropped alone (`proto/results/join_test.txt`) | the unchanged tree passes | holds |
| K4 | no new conflicts | 37 pairs of this round's branches both change the card: 9 conflict in one file, 7 in 53 modules; 7 and 7 on 45 modules. No pair conflicts only when split | the nine are found | holds, **and gains next to nothing** |
| K5 | names held in: at most 40 % public, reach halved | reach of a median function 517 -> 28 names. Public: **61 %** and 53 % as cut; **48.7 %** and **40.2 %** after 82 constants move to their only reader | one file: every name reaches everything | **fails** |
| K6 | a fix opens at most 25 % of the lines, 3 modules | five newest card fixes on main: median 2 modules, **25.6 %** of the lines | boundaries shuffled: median 32.3 %, 90 % of draws 15.1 to 42.7 %. **The seams do no better than chance** | **fails** |
| K7 | bounded cost | check 0.3 s; `score.py --diff` +0.0000; doc claims and the frontend script pass; `tests/entities.py` refuses the new files until they are classified, as it must | | holds |

**How firm the no is.** Both misses are narrow against their limits (40.2 to 40, 25.6 to 25), and those limits were a judgement. The null control of K6 is what decides: the dictionary of texts is a quarter of the card, most fixes with a new text open it, and it cannot be cut usefully, since a new text goes into every language. With the dictionary set aside (read after the fact, so no criterion) the median fix opens 776 lines against 870 for shuffled boundaries, and 26 % of the shuffles do as well. Five fixes are a small sample; it can fail to show a gain, and the order asks for one that is shown.

**The costs beside it.** Every change to the card is reviewed twice, module and joined file. Two places need work for the sources: they must be classified for `tests/closure.py`, and `tools/release/stamp.py` writes the version into the joined file and would have to write the module. Every other reader keys on the card's path and text, which stay. Reading which name belongs to which module without a parser needs a rule that no local may wear another module's public name (four do today); a first, looser reading missed 41 of 589 dropped imports.

**Where the joined file would live**, for a later study: committed. `hacs.json` sets `zip_release`, so HACS takes the release's zip and not the repository; but `.github/workflows/release.yml` builds that zip with `git archive` of the tagged tree, and every card suite reads the file at its path. Building at release would leave main without a card. The joined file did not conflict on every line: its hunks are the modules' hunks. `join.py where` turns a line of a user's stack trace into module and line; `join.py back` puts a branch's edit of the card into its module.

**What the order wanted and can have without a build.** The card has no dependency cycle between its 528 top-level statements, and one mutable shared name, `ACTIVE_LANG`, which only `setLanguage` writes. Finding an owner is slow because headings are missing: the way up to a heading is 388 lines in the median, 6417 at the ninetieth percentile. With one heading per cut it is 101 and 603. That is a comment-only change; the orchestrator may give it to R12-NZONE-CARD-DOCS, and it is not part of this group.

**What would turn the verdict**: the dictionary moving out of the card for a reason of its own, or a second card file with code of its own to share.

## Part C: five owners

Owner's clarification, 25 December: "my stretch target should be read as stop where the code truly is optimal, dont reduce further if it results in worse code".

Seam: the card file, the only owner. Each rule below is written out today at the sites named and nowhere else; `proto/fewer.py` is the prototype (104 lines changed, 14 fewer in all).

```js
statesOf(hass) -> {id: state}          // 4 sites: PlanSource, HistorySource.entityIds, SetupPage.pickerModel, the config editor
storedPositions(topo) -> {place: at}   // 2: setupSvgHtml, LayoutEditor.toggle
ManualPlan.send(service, args, failKey, done)   // 2: apply, clear
laneHit(svg, ev) -> {data, at}         // 2: onDown, onContext; inside LaneEditor's attach, beside its readers
WhatIfPanel.pressedDraft(ev) -> draft  // 4: onAddWindow, onAddQuietWindow, onApplySlots, onSaveSchedule
```

No interface, payload key, attribute or text changes, and no behaviour. `pressedDraft` keeps one rule that loses typed values when forgotten: the open fields are read before the draft is used. **Sibling sites**: five more readers of `hass.states` leave when it is missing, where these four go on with none; they stay. `removeRow` takes another editor's reader as an argument and stays.

**What stays**, 16 blocks and 5 rules, each with its reason: `proto/stays.md`. It also proposes three corrections to the counter; the score is not changed here.

**Alternatives.** *Go on to 0 by the counter*: it would mean wrapping guards such as `if (!ed) return` and seven unlike pieces of markup, which is code shaped for the counter. *A module per owner*: part A.

### Evidence

| probe, base against prototype | result |
|---|---|
| `tests/card.mjs`; `tests/card_browser.mjs` | exit 0; exit 0 |
| `tests/card_drift.mjs` against the base commit | identical in all 50 states |
| M5's `proto/gestures.mjs` | 731 gestures, 0 different |
| M5's `proto/render_matrix.mjs` | 2095 cells, 769 distinct outputs, 0 different |
| `tools/audit/archscore/score.py --diff` | +0.2863, IMPROVES; no other metric moves |

Both M5 probes are on `design/r12-move-m5-card-split` at `d7b6d60b`, each with its own `--perturb` control.

- **Failing test first**, in `tests/card.mjs`: one check per rule, "the card writes the rule for .. once", as M5's part 2 does. Red on today's card at 4, 2, 2, 2 and 4 places.
- **Wrong owners** under today's `tests/card.mjs` (`proto/results/mutants.txt`): 3 of 6 killed. Three survive, and each needs a check in the same pull request: `send` shows a refusal on the slot line; `laneHit` gives no time off the lanes, so no menu opens there; `pressedDraft` keeps the press inside the panel. They are gaps of today's suite too, since the code they stand for is there now.
- **Setup matrix (D12)**: the 2095 cells cross buffer tank, extra heat, mixing valve, hot water and diverter and zones (432), each optional sensor live, unavailable, unknown and empty (1116), plan sensors (256), plans and windows (210) and en, sv and de (291); the rows overlap. Every cell as before, unconfigured keys included. Themes and screen widths: the browser suite and the drift states.
- **Files**: the card, `tests/card.mjs`, `tests/ci_budgets.json` (its row for blocks down to what the merged tree measures). No budget is raised, no golden moves, both claim files stay byte-identical.

### Order

- After R12-MOVE-M5-CARD-SPLIT part 4, and behind R12-NZONE-CARD-DOCS, which is on the critical path and **waits for nothing here**. A "no" in part A removes the build from the round; part C is off the critical path and moves no closing date.
- **Revalidation.** Part A's figures rest on the card's top-level layout and are not re-run for part 4's repair. Part C rests on it: the fixer runs `proto/fewer.py` on the merged card, which stops at the first text that no longer matches once, and then `proto/census.py`; a block the list does not name is judged by the same rule. Both numbers are reported again at the end, the counter's and the real ones.

**Not read here**: `tests/entities.py` had not finished on the unsplit tree for comparison; its refusal of unclassified files is the only line of it used. The history in `pr-contract` is untouched, since this ref opens no pull request.
