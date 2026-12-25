Design review: revise 708cb9a61ab0a32b6208b2892da1e0c33688f3ee: class-open, part C leaves three real repetitions the note calls none

Group R12-OWNER-CARD-MODULES, first round. Part A's "no" is accepted and needs no further work. Part C's five owners are accepted as they stand; its claim that nothing real is left is not. "The card" is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`; card lines are the study base's. That base was rebuilt here from `465dacbe` and `864e26b6`: two conflicts in the card, as the note says, and the result is part 4's card byte for byte.

## Part A: the no is carried

- **Criteria before measuring: yes, as far as the refs show.** `b79fd714` adds `criteria.md` alone, at 00:36:49 UTC; the designer's log records the first measurements at 00:42:06; the file is unchanged at the head.
- **K6 rerun here**: every figure of `proto/results/part-a.txt` comes back (25.6 % and 2 modules; shuffled 32.3 %, 15.1 to 42.7 %). The null control counts only the new side of a fix where the real count takes both; with both sides it reads 32.5 %, same range. The no does not hang on that.
- **K5 and K6 both miss, on both cuts.** Either alone is a no under the rule fixed beforehand. The note says openly that the misses are narrow and that the dictionary decides K6. K5 was read from the recorded output, not rerun.

## Part C: the five owners

Judged one by one on the prototype's diff: each is better code, not only fewer repeats. `statesOf`, `storedPositions`: one expression, one name. `ManualPlan.send`: one owner of the refusal line. `laneHit`: the guard and the time are one answer. `pressedDraft`: keeps the rule that loses typed values when forgotten. In `onSaveSchedule` the draft is now taken before the two early returns; nothing between replaces it, so it is the same object. `proto/fewer.py` applies with no miss and `proto/census.py` gives 49 -> 40 blocks and 12 -> 12 rules, as stated.

## Revise points

R1. `class-open`, design.md, "Part C" ("written out today at the sites named and nowhere else") and proto/stays.md ("Real repetitions left ... 0"). The list was made from the counter's output, and the counter does not see these. The order asks for both numbers, the counter's and the real one.
   a. **`LayoutEditor.save` (22334-22355) is a second copy of `SetupPage.applyTopology` (21245-21258)**, whose comment calls it "the tab's one write": same service, same success and refusal texts, same render, same status line. Fix: `save` calls it and clears `edit` in `onSaved`; the owner takes the label's text instead of its key.
   b. **Three arms of the `.fact-act` handler** (15996, 16040, 16050: `apply_dhw`, `apply_valve`, `adopt_refit`/`restore_snapshot`) each write out the same call, note, and `advisor.apply_failed` refusal. Fix: one local sender beside `note`. This is the rule `ManualPlan.send` is given an owner for.
   c. **`statesOf` misses two sites with its own rule**: `_signature` (23699, `this._hass.states || {}`) and `aiTaskEntities` (15733, `hass.states || {}`). Both go on with none, so the note's reason for the other readers does not cover them.
   Tried here on top of `proto/fewer.py`: a, b and c together take 27 more lines out, and the counter stays at 40 and 12. So they are invisible to it, not cured by it. `tests/card.mjs` on all three together: exit 0, the same 2361 checks as the base, none different.
   Carry: R12-OWNER-CARD-MODULES

R2. `class-open`, design.md, "Sibling sites". Search the card by meaning and not from the counter's list, at least for the five rules and for "call a service, say the outcome, say the refusal", and give every site left a reason, as M5's `proto/rules.txt` does. The other callers to answer: `onSaveSchedule` (18304), the simulation (18383), the picker's `assign` (21450), `BoostStrip.press` (14144). They may well stay; the note must say why. The count "five more readers" of `hass.states` does not match the card either: 10774, 10881, 10931, 11158, 13718, 15969 and 21110 leave when it is missing, seven.
   Carry: R12-OWNER-CARD-MODULES

Stopping at 40 by the counter is right under the owner's clarification. The 16 blocks and 5 rules of proto/stays.md were read there and none is asked for.

## The order: does the note survive it

Yes, with R3 below.
- **Part A survives part 4's repair and R12-NZONE-CARD-DOCS.** The zone work adds texts in every language, so the dictionary that decides K6 grows, and neither change takes names out of public use on purpose. Nothing in the roster row waits for a build.
- **Part C survives as a design, not as a patch.** `proto/fewer.py` stops at the first text that no longer matches, and the census runs again. That catches a moved site; it does not catch a **new** copy, since the counter missed three today. R2's search is what must be run again on the merged card.

## Notes for the fixer

R3. The setup matrix was run on a card without zone groups. After R12-NZONE-CARD-DOCS, `setupSvgHtml` (where `storedPositions` lands) also draws zone boxes: add rows for each supported number of zone groups to the render matrix, stored positions set and unset, and take the comparison base from the merged card.
   Carry: R12-OWNER-CARD-MODULES

R4. The three surviving wrong owners (`send`, `laneHit`, `pressedDraft`) need their checks in the same pull request, as the note says. A layout save that is refused, and one that succeeds, need the same once `save` calls `applyTopology`: `edit` stays open on a refusal.
   Carry: R12-OWNER-CARD-MODULES

R5. The K4 row states 37 pairs with 9 in conflict, and 7 and 7 on 45 modules. `proto/results/part-a.txt` records 36 pairs, 7 and 7 on 53 modules, and no result for 45. K4 holds on either; correct the row or record the run.
   Carry: R12-OWNER-CARD-MODULES

R6. `decision: orchestrator`. The roster row has no `after` edge to R12-NZONE-CARD-DOCS while the note and the review order put part C behind it: add the edge. One heading per subject in the card is a comment-only change the note offers to that group; take it or drop it.
   Carry: R12-NZONE-CARD-DOCS

## No setup worse

Part C changes no plan, actuator write, payload or text, and R1's additions change none either, so the plant comparison per D12 row has nothing to move. The note's 2095 render cells and 731 gestures at 0 different are its own figures and were not rerun here.

Not rerun: `tests/card_browser.mjs`, `tests/card_drift.mjs`, `score.py`, the joiner's tests, K4, both M5 probes. The notes of the newest open design refs were searched for the card's file name only: M5's, card-visual-f's and r12-nzone-physics-reconcile's name it.

Seat token count: not reported by the harness.
