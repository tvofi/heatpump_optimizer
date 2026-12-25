Fix review: merge 465dacbe4cae704274de1877fcc5067626e21b25
pending-ci: gate

The card batch, delta over 0a77906484a6c2c2a39196e42933ec50d8b266b9: dbdbbb32, 77c6ed58, 465dacbe, the three commits of R12-MOVE-M5-CARD-SPLIT part 1 without batch D. Body read at the ref handoff-body/r12-card-batch, 582a32726ba7; it names this head.

## It stands without batch D

- The three commits are 66417391a7c5, 60783008d5db and 234636260883 unchanged: `git range-diff` pairs all three as equal, and every added and removed line of the card and of `tests/card.mjs` is identical. `tests/ci_budgets.json` is byte-identical to the reviewed head's.
- Batch D did not come along: 6f7ec1d1, e7394078, de410bd7, c74c9d8a and the join 3d8f8bb6 are not in this history. What the reviewed card has and this one lacks is D's what-if work (`follow`, `stored`, `changes`, `fields`, two texts in each language) and the version line. None of those names is in this card.
- Nothing calls or checks something only D has: a linter's undefined-name and redeclare rules find nothing in the card, `tests/card.mjs` passes whole, and no file outside `dev/audit` names the two deleted functions, `finiteProbe` and `indoorValue`.

## The batch's own readers, enumerated

A syntax-tree trace of the whole card, at both ends: every `.state`, by dot, bracket or unpacked, followed through locals, assignments, text calls and defaults into any number call, finite test, sign, arithmetic or ordering.

- State to number, base: `statNumber`, `absorb`, `indoorValue`, `advisorRow`, `processNumber`, `processOn`, `solarFallback`. Head: `stateNumber`, `absorb`, `advisorRow`, `processNumber`. The last three have their reason in the check. So the process card and the valve work of this batch add no reader of their own.
- A null-and-undefined test: 17 places at the base, one at the head, `isUnset`.
- The words "unavailable" and "unknown", outside `hasNoState`: `awayStripHtml` (a date's text), `healthWaiting` and `advisorRow` (they tell the two words apart), and `resolve`, `feedbackGaps`, `_savingsPageHtml` (unavailable alone). Each asks another question than the owner does. Unchanged by the delta.
- State as a date: `planAge`, `healthPlanHtml`. Unchanged.

The class is closed.

## Combination matrix

The delta is a refactor of the card: no Python production line, no plan, no actuator write. Hours under the minimum, overshoot, cost, starts and hot water cannot move, so no plant was simulated; the number per row is equal by construction. What can move is what the card draws, and that was compared per install, base against head, byte for byte.

| rows | walked | result |
|---|---|---|
| all 992 plants of `tests/plant_cells.py`: layouts, zones, wood, extra source, buffer, hot water, mixing valves, diverter, each optional sensor | Setup page and process card for every plant, five other views in rotation; each entity, plan sensor, advisor, forecast price and input age drawn from live, 0, negative, unavailable, unknown and missing | 4110 cells, 0 different, none threw |
| the design's `render_matrix.mjs`: topology, sensor slots, plan sensors, windows, wood fuel, three languages | 2095 cells, 769 distinct | 0 different |
| `tests/card_drift.mjs` against the base | 50 states | identical in all 50, so no contact sheet was taken |

- Control: `hasNoState` without "unknown" moves 56 of 514 cells, so the walk sees a fault.
- Hand-made values: with an empty text or "Infinity" among them, 301 of 514 cells differ. With those two left out and words, units, exponents and numbers kept, 0 of 514 differ. An empty or infinite price is a gap in the chart now, not a 0 or an endless axis. That is the rule `readNumber` states.
- Rows that stay as today by nature: the levels that reach no card input (price shape, structure, era, units of a source sensor). `enumerate.py d12-cells --pairs` lists 236 levels and 27477 pairs; the walk covers the published plants, not each pair.

## Mutation proof

Each alone on this head's card, `tests/card.mjs`; the unmutated control passes.

- `readNumber` without its empty test: 1 check red. Without its null test: 54.
- `hasNoState` without "unknown": 4 red. `stateNumber` without its finite test: 1.
- `planState` always reading the space sensor: 6 red.
- A copy put back in `processOn`: 1 red. In `solarFallback`: 1 red.
- `setupTopology` reading another name: 27 red. `inputProblemAttrs` without the state test: 5 red.
- 9 of 9 killed.

## Notes

- Note: stale-body: under "This head" the body says the card and `tests/card.mjs` are byte-identical to dec1f2eb but for the version line, and that no budget file changes against batch C. Both were true before these three commits. Its own part 1 section says the opposite and is right.
  Carry: dismissed: paperwork for the body's next update
- Note: check-reach: the two notes of the review at 234636260883 (spellings the text search does not see; no check that a switch reading "0" is off) hold here unchanged. The trace finds no such reader in this card.
  Carry: dismissed: ruled at the reviewed head and unchanged

## Measured at this head

- `tests/card.mjs`: 2290 ok, 0 fail. Base: 2277.
- `tests/card_browser.mjs`: 165 ok, 0 fail.
- `score.py --diff` against the base: card_clone_copies 99 -> 87 (+0.1844), card_rule_copies 67 -> 39. The recorded budgets 87 and 39 are these values.
- Three files change. `VERSION`, the manifest, the notes, claim files, goldens and closures do not.
- `git merge-tree` with `origin/main` at dc1c2124: clean.

## Harnesses

The trace, the plant walk and the mutants are this reviewer's own and are not committed. The render matrix is the design's.

## Not run here

- The gate, the mutation table, `tests/entities.py`, `carry_audit.py check` (no review packet came with this dispatch).
- The red history of the commits below this head: not read here.
- The batch below the delta, which was not this dispatch's to judge.
