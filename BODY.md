**The card reads a published value and an entity's state in one place each.** R12-MOVE-M5-CARD-SPLIT, part 1 of 4, plan ADR-R12-044, design `d7b6d60b4246` (approved at `f68d5f0d5721`). A user sees no change.

Seven owners sit at the top level of the card file, each above its first reader: `isUnset`, `readNumber`, `hasNoState`, `stateNumber`, `planState`, `setupTopology`, `inputProblemAttrs`. `finiteProbe`, `indoorValue`, the `num` of the history reader and of the health model, and the two copies in `PlanSource` go. No new module: the design measured one, and it moves no counter while a cached older sibling takes the card down.

stacked on batch D's next head `c74c9d8a3207` (`handoff-wip/r12-batch-d-next` was `de410bd70be9`), which holds R12-MOVE-M3-DUPLICATION `6f7ec1d16af4`, and on the process valve colour `dec1f2eb21c8`. This part is the one commit on top.

**The join.** `3da42180abce` (`handoff-wip/r12-card-on-d`) merges the valve colour into batch D and is a commit of its own. Conflicts resolved by hand:

- The card, seven places. A stored hot-water minimum above the slider's limit keeps M3's rule and wording: it stays stored until the slider is moved. The valve head's separate note for a minimum the user chose, `whatif.clamped_draft`, stays in all six languages. `WhatIfPanel.html` names the two cases `heldBack` and `lowered`.
- `docs/dashboard-card.md` says both; `tests/features_surface.py` keeps both tails; `tests/golden/claimed_drift.txt` has one line per coordinator capture with both reasons. Two card checks read M3's wording of the note.

**If the valve work is taken out:** this part's card patch applies to `f5155479c03e` with 2 of its 49 hunks refused, both in `HeatpumpOptimizerProcessCard`, the class that leaves with it. The two recorded counts are then measured again.

**Inputs that read differently**, accepted by the design's review and out of reach of the card today: a null history row logs a hole where it threw; an infinite reading in the Health page's model block counts as missing. The accepted `callService` and `steppedLine` cases belong to later parts.

**Against `origin/main` at `dc1c21243938`** the stack conflicts in one place of the card, and it is the base's: the 11.0.8 stamp rewrote `CARD_VERSION` beside the two process card tags the valve head's base adds. Keep both tags and main's version. This branch does not merge main, as its base is batch D and the valve head; the seat that lands the stack does.

Line numbers in the card that open text findings cite move. No gesture changes; the layout editor's fault (decision A) is part 2's.

Release note: none, nothing a user sees changes.

## Head

`66417391a7c5090f720fcab5edc86dc271ef2dcd`, merge base with `origin/main` 6f2a57ea02. To read this part alone: `git diff 3d8f8bb614fb 66417391a7c5`.

## Mutation proof

The checks were written first. The fix's own revert, the card of the base under this head's `tests/card.mjs`: 9 checks fail and 2308 pass. The nine are the five "the card writes the rule for ... once" checks and those of `isUnset`, `hasNoState`, `stateNumber` and `planState`; the check of `readNumber`, which the base already has, stays green.

One wrong owner at a time under the new block of `tests/card.mjs`, run alone: 11 of 11 refused, and the unchanged card passes. They are: undefined counts as set; "" reads 0; infinity passes; "unknown" is live; "unavailable" is live; a missing entity is live; a word passes as a number; an empty state reads null; every plan kind reads the space sensor; no layout; no input-problem attributes. The first prototype's two survivors of this part (`readNumber` of "", `stateNumber` of text) are among them.

The counter is red first too: with this head's `tests/ci_budgets.json`, the join's card measures 99 and 67 and both rows read GREW; this head measures 87 and 39 and passes.

## Null control

- `node tests/card_drift.mjs 3da42180abce`: identical in all 50 states. Both claim files are byte-identical to the base's and no golden moves.
- D12, the design's `proto/render_matrix.mjs`, the join's card against this one: 2095 cells over buffer tank, extra heat, mixing valve, hot water and diverter, zones, each optional sensor live, unavailable, unknown and empty, the plan sensors, windows, wood fuel and three languages: 769 distinct outputs, 0 different, no axis vacuous.
- The design's `proto/equiv.mjs`: 1995 inputs through old and new functions, 0 different.

## Figures

- `python3 tools/audit/archscore/score.py --diff 3da42180abce`: dS +0.1844, card_clone_copies 99 -> 87, card_rule_copies 67 -> 39, no other metric listed; the design's reading.
- `tests/ci_budgets.json` records 108 -> 87 and 72 -> 39, both lower. No budget is raised.
- `node tests/card.mjs`: 2317 ok, 0 fail; the join before this part: 2307 ok, 0 fail.
- `node tests/card_browser.mjs`: 165 ok, 0 fail.
- The design's rule search, `rules.py` in `proto/` on the design ref, not in this tree, was run on this card before the base moved, which changed no card line: no open copy for this part's seven owners, and the sites left beside them are the ones the design lists with a reason.
- The scoped gate, `python3 tests/closure.py select --diff 3d8f8bb614fb`, names ten scripts. Nine pass, `tests/features.py` with 6488 checks among them. `tests/entities.py` fails 3 of 3354, all three the base's (see Red checks). `tests/structure.py`, `tests/layout.py`, the claims check and the closure self-test pass too.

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
