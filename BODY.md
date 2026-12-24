**The card reads a published value and an entity's state in one place each.** R12-MOVE-M5-CARD-SPLIT, part 1 of 4, plan ADR-R12-044, design `d7b6d60b4246` (approved at `f68d5f0d5721`). A user sees no change.

Seven owners sit at the top level of the card file, each above its first reader: `isUnset`, `readNumber`, `hasNoState`, `stateNumber`, `planState`, `setupTopology`, `inputProblemAttrs`. `finiteProbe`, `indoorValue`, the `num` of the history reader and of the health model, and the two copies in `PlanSource` go. No new module: the design measured one, and it moves no counter while a cached older sibling takes the card down.

stacked on batch D's next head `c74c9d8a3207` (`handoff-wip/r12-batch-d-next` was `de410bd70be9`), which holds R12-MOVE-M3-DUPLICATION `6f7ec1d16af4`, and on the process valve colour `dec1f2eb21c8`. This part is three commits on top: `66417391a7c5`, `60783008d5db`, which answers the review `d67b09da593a`, and `234636260883`, which answers the review of `60783008d5db`.

**The join.** `3da42180abce` (`handoff-wip/r12-card-on-d`) merges the valve colour into batch D and is a commit of its own. Conflicts resolved by hand:

- The card, seven places. A stored hot-water minimum above the slider's limit keeps M3's rule and wording: it stays stored until the slider is moved. The valve head's separate note for a minimum the user chose, `whatif.clamped_draft`, stays in all six languages. `WhatIfPanel.html` names the two cases `heldBack` and `lowered`.
- `docs/dashboard-card.md` says both; `tests/features_surface.py` keeps both tails; `tests/golden/claimed_drift.txt` has one line per coordinator capture with both reasons. Two card checks read M3's wording of the note.

**If the valve work is taken out:** this part's card patch applies to `f5155479c03e` with 2 of its 49 hunks refused, both in `HeatpumpOptimizerProcessCard`, the class that leaves with it. The two recorded counts are then measured again.

**What the review found, and the search by shape.** `SetupPage.solarFallback` wrote `stateNumber` out by hand; it calls it now. The design's rule search knew a state reader by the words "unavailable" and "unknown", so it could not see this one. The card was searched again for every `Number`, `parseFloat`, `parseInt`, `isFinite`, `isNaN` and `readNumber` on `.state` or a published attribute, whatever the result is compared with. That closed five more copies of `readNumber`: the two ages in `healthInputsHtml`, the chart's samples in `buildSeries`, `priceNow`, and the tank line of `idleWhyHtml`.

That search saw direct conversions only, and missed `processOn`, which handed the state through a local first. It takes its number from `processNumber` now. The check in `tests/card.mjs` follows a state through any number of locals and through unpacking, and was run over the whole card: it names the four functions below and no other. Two it named first, `planAge` and `healthPlanHtml`, read a state as a date, and the rule leaves `Date.parse` out. Every other place that hands a state on was listed too: signatures, a text shown or escaped, a comparison with a word.

Left, each with its reason:

- `processNumber` (`parseFloat` of a state): an empty state is a silent sensor on the process card and reads null; `stateNumber` reads it as 0. A number with text after it, "12abc", reads 12 there and null in the owner, so a state that carries its unit still draws.
- `advisorRow`: "unavailable" is an error row and "unknown" a waiting row, so it asks before it converts; its builders refuse what is not finite.
- `HistorySource.absorb`: a missing state is a hole by `hasNoState`, then `readNumber`, so an empty row is a hole and not a zero.
- `planAge`, `healthPlanHtml` and `startupPhase` parse a state or an attribute as a time.
- Coercions with a default or a sign test, which ask for no "missing": `scoreDrivers`, `machineEvidence`, `whyNowParts`, `degreeRow`, `healthModelRow`, `healthGainsRow`, `healthChecklistHtml`, `healthPlanHtml` (solve time), the AI task's feature bits.
- A finite test alone, with no test for null: `narrativeParts`, `priceTiles`, `dhwCostPerDay`, `healthVersusSettings`, `processMaxTemp`, the drift rows' `refit` figures and the input ages of `healthInputsHtml`'s fresh rows. In each a null counts as 0 today; `readNumber` would change what is shown, so they are not copies of it.

**Inputs that read differently**, none of which the integration publishes: an infinite reading in the Health page's model block counts as missing, accepted by the design's review. New with the second commit: an empty text as a price, a chart sample, a tank temperature or minimum, or an input's age or limit counts as missing where it read 0; an infinite chart sample is a hole; a tank without a reading no longer counts as 0.0 degrees in the idle tooltip, which could show only against a minimum below zero. A minimum given as text would print as a number, but `PlanSource.attr` hands the tooltip a number or nothing. The third commit changes no answer.

A null history row throws in `absorb`, at the base and at this head, for a sensor row and for an action row, on reading `last_updated` of null; at the base the action row threw one step earlier, on `state`. The design expected a hole there. A row whose state is null logs a hole at both. The card is handed no null row.

**Against `origin/main` at `dc1c21243938`** the stack conflicts in one place of the card, and it is the base's: the 11.0.8 stamp rewrote `CARD_VERSION` beside the two process card tags the valve head's base adds. Keep both tags and main's version. This branch does not merge main, as its base is batch D and the valve head; the seat that lands the stack does.

Line numbers in the card that open text findings cite move. No gesture changes; the layout editor's fault (decision A) is part 2's.

Release note: none, nothing a user sees changes.

## Head

`234636260883dc03469743ed51e9451873fd8252`, merge base with `origin/main` 6f2a57ea02. To read this part alone: `git diff 3d8f8bb614fb 234636260883`; the answer to the last review alone: `git diff 60783008d5db 234636260883`.

## Mutation proof

The checks were written first. The fix's own revert, the card of the base under this head's `tests/card.mjs`: 9 checks fail and 2308 pass. The nine are the five "the card writes the rule for ... once" checks and those of `isUnset`, `hasNoState`, `stateNumber` and `planState`; the check of `readNumber`, which the base already has, stays green.

One wrong owner at a time under the new block of `tests/card.mjs`, run alone: 11 of 11 refused, and the unchanged card passes. They are: undefined counts as set; "" reads 0; infinity passes; "unknown" is live; "unavailable" is live; a missing entity is live; a word passes as a number; an empty state reads null; every plan kind reads the space sensor; no layout; no input-problem attributes. The first prototype's two survivors of this part (`readNumber` of "", `stateNumber` of text) are among them.

The later checks, written first: the two of the second commit refuse the card of `66417391a7c5`, and the wider one refuses the card of `60783008d5db` and names `processOn`. One copy put back at a time under the block, run alone: 10 of 10 refused (`processOn` with its own `parseFloat`; `solarFallback` with `Number`, with `parseFloat(String(..))` and as `raw = st.state, v = Number(raw)`; a date read with `Number` in `planAge`; the age, the limit, the chart sample, the price now, the tank line), and the unchanged card passes. The check carries its own controls: six planted spellings are seen, and a state compared with a word or read as a date is not.

The counter is red first too: with this head's `tests/ci_budgets.json`, the join's card measures 99 and 67 and both rows read GREW; this head measures 87 and 39 and passes.

## Null control

- `node tests/card_drift.mjs 3d8f8bb614fb`, at this head: identical in all 50 states. Both claim files are byte-identical to the base's and no golden moves.
- Read at `66417391a7c5`: D12, the design's `proto/render_matrix.mjs`, the join's card against this one: 2095 cells over buffer tank, extra heat, mixing valve, hot water and diverter, zones, each optional sensor live, unavailable, unknown and empty, the plan sensors, windows, wood fuel and three languages: 769 distinct outputs, 0 different, no axis vacuous.
- The design's `proto/equiv.mjs`: 1995 inputs through old and new functions, 0 different (read at `66417391a7c5`).
- The five functions of the second commit, old card against new, 750 calls over 15 values (missing, empty, texts, words, infinities, a boolean): the only differences are the inputs named above, and a minimum of `true`, which printed as "true" and prints as 1.
- `processOn`, old against new: 26 states, 0 different.

## Figures

- `python3 tools/audit/archscore/score.py --diff 3d8f8bb614fb`: dS +0.1844, card_clone_copies 99 -> 87, card_rule_copies 67 -> 39, no other metric listed; the design's reading.
- `tests/ci_budgets.json` records 108 -> 87 and 72 -> 39, both lower. No budget is raised.
- `node tests/card.mjs`: 2320 ok, 0 fail; the join before this part: 2307 ok, 0 fail.
- `node tests/card_browser.mjs`: 165 ok, 0 fail, read on the second commit's card before its last edit, which joined two lines of `solarFallback`.
- The design's rule search, `rules.py` in `proto/` on the design ref, not in this tree, was run on this card before the base moved, which changed no card line: no open copy for this part's seven owners, and the sites left beside them are the ones the design lists with a reason.
- The scoped gate, `python3 tests/closure.py select --diff 3d8f8bb614fb`, names ten scripts. At `60783008d5db` nine pass, `tests/features.py` with 6488 checks among them; the third commit changes two lines of the card and the test, for which `tests/card.mjs` and `tests/card_drift.mjs` were run again. `tests/entities.py` fails 3 of 3354, all three the base's (see Red checks). `tests/structure.py`, `tests/layout.py`, the claims check and the closure self-test pass too.

## Red checks

`tests/entities.py` fails three checks here. Each reads the same on the base `3d8f8bb614fb` without this part, measured there with the function the check calls, so batch D owes them before the stack lands:

- "the unpinned total may only fall": 1203 unpinned sites against the recorded 779, on both trees.
- "every mark still names a mutant this tree generates": the triage key of `optimizer.py`, `_relaxed_plans CLAMP_DROP b076955e`, is generated on neither tree.
- "main() passes the committed table at its own recorded count": `archscore.coordinator_private_reach` measures 6 against 2 on both trees. The other archscore rows pass, the two this part lowers included.

`tools/pr/prepr.sh`, scoped, refuses one step, "merged tree": the `CARD_VERSION` conflict named above. The red history of the commits below this one was not read here; the pull request's own check reads it.

`python3 tools/pr/ci_predict.py --base 3d8f8bb614fb` predicts no red for this part. Against `origin/main` it predicts 11 for the stack, none of this part: the merge conflict above, and ten stale mutation pins in `climate.py`, `entity.py`, `optimizer.py` and `switch.py`, whose lines batch D changed.

## Unpinned sites

None of this part: it changes no Python line. The sites the stack adds are batch D's to answer.

## Forward-carry

none; the three reds above are named to batch D's seat in this seat's progress log.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
