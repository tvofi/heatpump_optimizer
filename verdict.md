Plan review: revise 85eb16f2da364899954bedff7dea4be0d66e2c1d

Review of plan revision 4 (Revision 15 in PLAN.md, with ADR-R12-053, PLAN.json, the roster and REV4-PLACEMENT.md), read 2026-12-24 against main 4230235a, batch C f1745e2e, #4871 at 1d8f7cf7 and the judge's ruling 624787ea. Group names drop the `R12-` prefix.

Version A is the right choice and its content holds. The score figures and the closure of 2 January reproduce, and every open item is placed. Three things in the text tvofi decides on have to change first: the half-speed date, the stop rule of the added move, and the share of the copies. All three are edits of text and roster lines. No group has to be re-cut, and work in flight goes on.

## Must change

1. **The half-speed closure is 11 January, not 7 January.** The plan says that half speed doubles every duration in hours of `durations.json`. Its date comes out only when the single numbers are doubled and the tables by size are not. The model reads its first-round hours from such a table, `first_round_by_class_hours`.

   | version A, cap 3, start 12-24T15:00Z | critical path | closure |
   |---|---|---|
   | as measured | 210.52 h | 2027-01-02T11:30Z |
   | single numbers doubled, tables not | 333.43 h | 2027-01-07T14:28Z, the plan's figure |
   | every duration in hours doubled | 421.05 h | **2027-01-11T06:05Z** |

   So half speed misses 4 January by a week and not by three days. The date is the same without M6, so the recommendation does not change. Correct the half-speed column, version B's included, the sentence for tvofi and the commit text, and work out again how far the first two links may slip.
   Carry: R12-P3-REPLAN

2. **M6 has no stop date of its own, and five groups wait for it.** The four stops are the merge of NZONE-SOLVER, a flag per path, a differing plan bit and a slower solve. None fires when M6's own design or review runs long. TEXT-comments-production, TEXT-docs-mechanics, TEXT-comments-tests, TEXT-dev-docs and CLASS-CLOSE-GOV would then wait without limit. The plan itself says that the design is not priced and that the review is long. I put one and two more L-sized steps between NZONE-SOLVER and M6:

   | M6 starts late by | closure | against the target of 01-04T05:19Z |
   |---|---|---|
   | 0 h | 2027-01-02T11:30Z | 41.8 h early |
   | 35.5 h | 2027-01-02T15:20Z | 38 h early |
   | 71 h | 2027-01-04T02:52Z | 2.4 h early |

   The 31 h of room is right, but nothing keeps M6 inside it. Add a date for an approved design and a date for the handoff or merge, and say that the five edges are dropped when either passes. Put both in the ADR, the roster brief and PLAN.json; the brief names only the NZONE-SOLVER date today.
   Carry: R12-MOVE-M6-SOLVE-FRAME

3. **Copies supply 77 % of the gain, not two thirds.** By the plan's own figures copies go from 9 to 1, which is 20.73 of 27.04. Without M6 it is 15.51 of 21.82, 71 %. The next sentence of the plan (the others give 6.3 and would need 31) agrees with 77 %, not with two thirds. tvofi's option (c) was given on a plan where the share was 66 %. The added move raises it, and the text says that the old ruling covers it. State 77 % and let tvofi confirm it with the plan. That the limit cannot be met is right: the other high-priced arms read 0 once the shared write is gone.
   Carry: R12-MOVE-M6-SOLVE-FRAME

## Notes, not blocking

4. **The last counted pair is not mentioned.** After P4, #4871 and M6 one copy is left: `simulate_trajectory` and `simulate_trajectory_with_dhw` in thermal_model.py. It is the dearest in the score, +8.93, and is missing from the lists of what was looked at and refused. In the code the two share only four set-up statements and the return statement; the loops differ. Moving the set-up would earn 8.93 for almost nothing, so leaving it is sound. Say so in one line, as was done for `update_floor`, so that no seat takes it for the number.
   Carry: R12-MOVE-M3-DUPLICATION
5. **M6 can be paid without being done.** The counter joins the two solve paths by 12 statements each. Nine are set-up before the solve; three come after it (fuel, saving, elapsed time). A helper for a few of them could end the match and earn +5.22 with the settlement still written twice. Add to the fitness functions that the baseline, the settlement, the fuel cost and the saving each have one call site. The design should also answer two real differences: the baseline cost includes hot water on one path only, and the end state is replayed on one path and read from the published walk on the other.
   Carry: R12-MOVE-M6-SOLVE-FRAME
6. **M3's brief still orders all seven prototypes.** The new carry and the text to the seat narrow it, but they differ: the text says that P6 and P7 are in the tree, and the carry says to read them again. Both are in batch C, each rule with one owner. Rewrite the brief to P4, D7-s3-02 and D7-s3-03. Both findings are still open in batch C.
   Carry: R12-MOVE-M3-DUPLICATION
7. **The false count of `update_floor` is sent to a group that is not on the roster.** OWNER-ARCHSCORE-RECALIBRATION is in neither this roster nor the live one at 24f6fe78. Add it, or give the item to the group of #4862. The reading itself is right: the only caller is `DrawRange.observe`, on its own object.
   Carry: R12-ARCHSCORE-COUNTERS
8. **The row "live roster as written" does not reproduce here.** With the roster at 24f6fe78 and the same options I get 212.05 h and 2027-01-04T10:42Z; the plan has 246.0 h and 2027-01-03T22:59Z. I did not trace the difference. No decision rests on this row. Name the command and the state of the refs it was read with.
   Carry: R12-P3-REPLAN
9. **Option (c) is not in RULINGS.md.** It is recorded in PLAN.md and in ADR-R12-042 only. The line in RULINGS.md is owed by the orchestrator.
   Carry: R12-P3-REPLAN

## The judge's question and the owner's words of 24 December

- **The gap to 22.7 is answered.** The judge's rough 17.6 becomes 21.8 without a new move, because batch C already reads +15.10. M6 takes it to 27.0. The plan says that a miss of 0.9 is recorded if M6 falls out, and that nothing is pulled in for the number.
- **A refactoring without a bug is planned on its merit.** M6 names no finding, gives its reason (this round's solver groups change both paths for one rule), and promises no fall in faults. ADR-R12-053 says which benefit is counted, which was tested and not shown, and which is a judgement.
- **Moves that read 0 were weighed.** M1 stays with its reason. The store schema and the learners' owner are refused for round 12 with measured or counted cost, and proposed for round 13.
- **Gaming is refused by name:** public renames and the `update_floor` method.
- **The batches are left as they are, and two versions are given.**

## Checked and holding

- **Triage.** 1066 register rows: 1058 are in exactly one group and the other 8 have a triage row with a reason. No finding or issue is in two groups. All 268 open issues and 17 open pull requests have a group or a line in REV4-PLACEMENT.md, and every group named there is on the roster. #4867 does say that D4-s1-01, D4-s1-02 and D4-s3-03 stay open; they are now in OWNER-PROCESS-FLOW-CARD.
- **Score, run with `score.py --diff` from 3b7bae2f.** Main +10.6145, WORSENS by `coord_footprint` 2515 to 2516. Batch C +15.0958, IMPROVES, 9 copies to 4. Batch C with the P4 patch +17.9699, IMPROVES, 4 copies to 3. The patch applies cleanly. The pair P2 was cut for is not a counted pair on #4871's head. Four copies to two is +6.58, and two to one is +5.22, by the frozen weight.
- **M6's seam is real.** The two solve paths are one counted group on the fork, main, batch C and #4871, and the steps before and after the solve match in the code.
- **Time.** Version A reproduces: 210.52 h, 2027-01-02T11:30Z, the same with and without M6. The critical chain is as stated. Pricing M6 as XL does not move the closure.
- **`objective-check`: OBJECTIVE PASS** on a local commit of the plan directory over main 4230235a, with the same lines as OBJECTIVE-CHECK.txt except the one that reports writing the projection file.

## Not run

The suite, `prepr`, mutation, the stress lane and the finders' harnesses. The score of batch B, the corrected counters' column, the solve pipeline's prototype and version B's projection were not measured again. #4871 was not merged with batch C: the merge conflicts in optimizer.py, as the plan's use of a re-cut P2 implies. The 7,088 recorded outputs of the P4 patch were not repeated. The three attacked groupings were M6, M3 and the solver chain; other groups were reviewed at earlier revisions and only recounted here.
