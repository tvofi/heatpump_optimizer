Plan review: revise 225764e36d439a7ffe68c00be366e1d7a5f4094e

Delta review of e7c7330a4d..225764e36d against origin/main c2f41ca8ac, 2026-12-23. Group names drop the `R12-` prefix. What the last review passed and this delta does not touch was not reviewed again.

One item blocks: the brief of INSTR-UNTRACKED-TASK, the group placed ahead of the round's critical fix, has a stop condition that rests on two unreadable findings and does not say so. It is a text change to one group. No group, edge, number or date has to change to clear it, and nothing in point 6 needs to wait for it. This is past the second `revise`, so by `plan-review.md` the plan goes to tvofi with this open point.

## The previous blocking items

- **Item 1, finding text: labelled as an open condition, with one gap.** 173 unread ids sit in 33 groups. Each id is listed in the brief of the group that holds it, and of no other. The 87 ids that also name a round-11 file match the round-11 tree, with no list wrong. No held round-12 id is missing from both the unread and the readable lists. All 33 briefs carry the open-carry rule. The gap is INSTR-UNTRACKED-TASK, which holds no finding but depends on two (blocking item 1).
- **Item 2, two `resume` entries: answered** (point 1).

## The six points

1. **`resume` entries: pass.** NZONE-PHYSICS names `design/r12-nzone-physics-r2` b41ce49608; origin holds that SHA, and the verdict at a1f56321c9 reads `Design review: approve b41ce49608`. Its next step is the fixer after its `after` groups. FINDERS-LATE is in progress, waits on no group and accounts for all 20 seats; its seven done refs match origin. It is already behind: D11 s3, D6 s6, D6 s8, D5 s4 and D5 s10 are listed as running and have handoff refs now.
2. **Follow-ons: pass.**
   - All 28 ids are placed once (6 + 5 + 5 + 7 + 5), and the 883 held ids still have one group each.
   - Each parent is the group that held the ids at e7c7330a4d, and each parent's pull request body lists the same ids as unbuilt.
   - No parent has its follow-on as an ancestor. The follow-ons are ancestors of text and class-closure groups only. No cycle, no unknown name.
   - #4853, #4854, #4855, #4858 and #4860 close no issue whose finding moved. #4854 has `Refs #4765, #3749` and says why. #4855 closes #4764 (N-staleness) and #4754 (N12-fabricated-fallback); the five moved ids are P2 and N-no-expiry, whose roll-ups close in CLASS-CLOSE-PRODUCT.
   - One roll-up outside those five closes too early (note 2).
3. **INSTR-STALE-STEP-PRECISION: pass.** The order is right on both sides. Measured: main reads 30 with the old join and 26 with the new one; #4843's head reads 31 and 26. The one extra row is `record_setpoint_override`, so #4843 would fail the ratchet before this group and passes after it. The null and all four planted controls hold. #4839's own version of the enumerator also reads 30 and 31. The branch conflicts with #4839 (note 1).
4. **Closure, critical path, chain: pass.** `replan.py` at cap 3 gives closure 2027-01-04T05:19Z, critical path 291.34 h, wall 293.32 h, 72 batches, 24 stamps and the stated nine-group chain; every start and finish equals the committed `PROJECTION-r11.json`. `objective-check`: `OBJECTIVE PASS`, closure 2027-01-05T13:46Z, critical path 291.34 h, floor cost 0.0 h. The `coordinator.py` order names all 29 open holders and breaks no `after` edge.
5. **INSTR-UNTRACKED-TASK before SEAM-cycle-lifecycle: the reason holds for the merge order, not for the dispatch.**
   - Cost, reproduced: the critical fix starts 12-25 03:51Z with the edge and 12-24 00:34Z without it, 27.3 h, and finishes 12-26 14:57Z against 12-25 11:40Z. Closure and critical path are the same in both.
   - Reason for it: the fix should not write the count it is judged by. That needs the enumerator merged before the fix merges. It does not need it merged before the fix starts.
   - Lost if the edge is simply dropped: the model then runs the enumerator from 12-25 08:38Z to 12-26 04:57Z, after the fix has merged. The fix has no independent before-and-after count, and the class has no barrier while it lands.
   - Recommendation: dispatch the fixer when #4839 has merged and its design is approved, and hold only its merge for the enumerator, as this revision already does for #4843. 13.3 h of the 27.3 h is the enumerator waiting for a slot after #4839 (15:15Z to 04:34Z), so dispatch it as soon as #4839 merges.
   - Neither date is reachable today. The critical finding D1-s1-71 is one of the 12 unread ids of the group's 16, so ADR-R12-045's "the design starts at once" does not hold until its text is readable. The edge is not the binding delay now; the text is.
6. **Dispatchable today with no unreadable finding text.** Unbuilt, no unread id, and no open `after` group unless stated.
   - **Fixer:** GOV-scan-coverage, GOV-selftest-seat, GOV-selftest-policy, EVAL-COVERAGE, EVAL-COVERAGE-READ, EVAL-RULE-YIELD (its one round-12 id, D14-s2-04, is readable), and INSTR-D5-SEAT-CONTINGENT (measure first; a `handoff-body` ref for it exists, so check that before dispatching).
   - **Designer:** GOV-metrics. Pipelined behind an open predecessor: SEAM-actuation-feedback (behind #4859) and NZONE-SOLVER (behind the approved NZONE-PHYSICS design).
   - **Finder seats:** the FINDERS-LATE seats not yet started, D5 s6 to s9 and D13 s1 to s3.
   - **Next, at one parent's merge, still with no unread id:** SEAM-money-settlement (#4809) and SEAM-config-flow-input (#4853), fixers. SEAM-actuation-lifecycle needs #4854 and #4839.
   - **Not clean:** GOV-ci-hazards has 2 unread ids of 9 and can start on the other seven, with those two named as unbuilt. SEAM-climate-state, SEAM-card-visual-F, SEAM-learners-sysid-F and SEAM-test-gates-F wait on no group, but every id they hold is unread. The designers of MOVE-M1, M2 and M4 are in the same position, and SEAM-cycle-lifecycle's has 12 of 16 unread. NZONE-LEARNER and MOVE-M5-CARD-SPLIT hold no unread id, but each waits on a group whose ids are all unread.

## Blocking item

1. **INSTR-UNTRACKED-TASK's stop condition cannot be checked.** Its brief says the enumerator "must list both members at the round-12 baseline 3b7bae2f98; if it cannot, stop and report". The members are D1-s1-71 and D1-s1-05. Neither has a readable text, and no line of `ADRS.md` or `PLAN.md` names a file, function or line for either. The brief does not say the texts are missing, because the label went only to the groups that hold ids. A fixer dispatched at #4839's merge can only stop or guess which sites are meant, and SEAM-cycle-lifecycle waits behind it.

   **Clears it**, in the brief and `architect_note` of INSTR-UNTRACKED-TASK, with no other group touched:
   - Replace the sentence "It must list both members ...; if it cannot, stop and report." with: "At the round-12 baseline 3b7bae2f98 it must list every task spawn in the package that unload neither cancels nor awaits; the body prints the list and names each spawn it leaves out, with the owner that drains it. D1-s1-71 and D1-s1-05 are not readable on origin: do not guess their sites. Whether both are on the list is confirmed by SEAM-cycle-lifecycle once their texts are readable, and is not a stop condition here."

## Non-blocking notes

1. **INSTR-STALE-STEP-PRECISION conflicts with #4839.** The plan says it shares two config files and merges clean. Those two merge clean, but `tools/audit/classes/n_stale_step_actuation.py` conflicts: #4839 adds `STEP_CALLS` (`plan_step_index`, `covering_index`, `_step_index`) and re-spells the fixture. The refresh must keep that set in the new join. Say so in the brief.
2. **Roll-ups that close before a round-12 member does.** This is the fault this revision corrected for #4765. The `PLAN.json` reason for each still says every member is in the closing group.
   - #4761 (N-shared-config) closes in SEAM-cycle; D10-s2-02 moved to SEAM-services-repairs-F, and D1-s1-73 is in SEAM-cycle-lifecycle.
   - #4767 (P7) is under `Closes` in #4808; D1-s2-79 is in MOVE-M1.
   - #4740 (N-entity-metadata) is under `Closes` in #4851; D10-s1-07 is in SEAM-climate-state.
   - #4763 (N-stale-step-actuation) closes in SEAM-actuation-step; D16-s2-01 is in MOVE-M2.
   - #4762 (N-silent-zero) closes in GOV-metrics, which has no edge to INSTR-CLASS-BARRIERS, the holder of D14-s2-01.

   Moving the first four to CLASS-CLOSE-PRODUCT, with `Refs` in the two open pull requests, fixes them; it already waits on each group that holds a late member, on MOVE-M2 through NZONE-CYCLE-SURFACE. For #4740 it also needs an edge from SEAM-entity-metadata, which it does not wait on now. #4762 needs only an edge from INSTR-CLASS-BARRIERS to GOV-metrics. #4808 and #4851 are the urgent ones, because they are in review. No finding is lost either way: each keeps its group.
3. **ADR-R12-045** should say that the design start depends on the texts, and carry the merge-order alternative of point 5.
4. **FINDERS-LATE:** refresh the seat list at the next edit (point 1).
5. **Closure date.** Five follow-ons and most of the other unread groups are ancestors of the closure groups, so 2027-01-04T05:19Z is a best case until the texts are readable. The plan states the condition; quote it wherever the date is quoted.
6. **The target shortfall** stays recorded with its three options and was not reopened.

Not run: the suite, `prepr`, mutation, and the dS prototypes, which this delta does not touch.
