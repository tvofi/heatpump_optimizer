# The plan review, and the answers

First round: `Plan review: revise` on `b34cfb8d19a` (revision 2), read at `11713ad3fa2f`. Four points and seven notes. All are answered in revision 3, which also carries the owner's answers of 1 January. The second round is at the end.

## Points

| # | point | answer | where |
|---|---|---|---|
| R1 | D2-s2-01 and D5-s3-01 do not stand at the baseline | taken. Both are void, and D7-s3-06, which was merged into the first, goes with them. 953 findings are left, 303 of them bugs, 105 of medium effect; product faults of medium effect 84. D5-s3-34 keeps five of nine units, and its group's brief names the lines that are true and must be left alone | PLAN.md sections 1, 4, 8; R12-TEXT-comments-production; R13-LEARNER-LAWS |
| R2 | The speed group is two pull requests in the text and one group in the data | taken. R13-SEAM-SPEED is the valved walk; the new R13-QUICK-SOLVE comes after it and R13-SEAM-SOLVE-RECORD. R13-STEP-INPUT and R13-SEAM-OBJECTIVE wait for the walk; R13-THERMOSTAT, R13-NZONE-ROOM-LAW and R13-WHAT-IF-PAGE for the quick solve | PLAN.json, GROUPS.md, ADR-R13-007 |
| R3a | Nobody removes the help page's sentence about running short of hot water | taken. R13-HOT-WATER-STEP removes it and holds the help page's files. If it lands first, the page ships without the sentence | both groups |
| R3b | The help page's form step is ordered only in prose | the order is dropped, not added. The approved design puts the page in the options menu and adds no setting, so there is nothing that the settings table would own; the order came from this plan's own answer to the attack, point 8 of the last table. What is left is a shared file, and HOT-FILES.md orders it | R13-HELP-PAGE |
| R3c | The messages' form step is ordered only in prose | taken. It is a group of its own, R13-MESSAGE-FORM, after R13-MESSAGE-PATH and R13-SETTINGS-TABLE. v12.1 has the messages with today's settings, v12.2 the new choices | PLAN.json |
| R4 | The checks that guard the target do not reach the seats | taken. Every group that has checks carries them as data and in its brief on the roster. The rule on the two dear measures stands in the brief of each of the 16 groups that edit one of the five files | roster, PLAN.json `moves` |

## Notes

| # | note | answer |
|---|---|---|
| N1 | What does the step pass take from the hold ledger? | Nothing but the file. It takes one answer from the write door, so the edge now goes there |
| N2 | The ledger replaces eight tables, not five | all eight are named in the brief and in ADR-R13-001; the write door builds on `inputs.write_setpoint` |
| N3 | RELEASE_NOTES.md and SECURITY.md are read by users | both, with their two findings, moved to R13-TEXT-DOCS, which waits for the product groups |
| N4 | 138 comment findings on the last chain, timed as one large group | four parallel lanes by seam. The closing date still counts one large group |
| N5 | `brief_lint.mjs` gives one error in the reviewer's clone | 0 errors here, run again on revision 3. The line comes from the live roster's brief of R12-LEDGERED-SURVIVORS and is not changed by this plan |
| N6 | The aim of 10 seconds needs a check in the quick solve | taken, in R13-QUICK-SOLVE: one row per kind of house. Under 9 s it stays there; above it the figure is listed and may only fall |
| N7 | The card helpers' prototype lacks its fourth part, and the notices' prototype breaks the move's own check | the fourth part is now in `source/prototypes/moves-card-pD.patch`; +1.04 was measured with all four, +0.76 is the other three. The 48 differences are blanks between attributes: they are claimed, and nothing else may differ. For the notices the +1.00 is the score of the prototype; the brief now says what is missing, that no check takes `hass` and that block_duty passes |

## What the review measured, and the plan uses

- The kernel: 57 golden scenarios identical, 992 setup houses over 24 steps and 2,232 steady states equal to the last bit.
- The eight prototypes together: +25.18. Without the estimate for repeated rows (+0.98), which has no prototype, the plan's sum is +25.2.
- What one week's allowance buys moves the closing date more than anything else: a quarter less costs about three days.

# Second round

`Plan review: revise` on `0d6f1f53a05`, read at `ac9ca29f5f7e`. Round 1's points are met but for N1. There is no third round: the four points go to the owner with the plan.

| # | point | cure |
|---|---|---|
| S1 | Control of bare valves waited for the form only in prose, and the file order said the opposite | R13-NZONE-BARE-FORM, a small group after R13-NZONE-BARE-VALVES and R13-NZONE-FORM, holds the test, the warning, its acceptance and the switch. The writer refuses a valve without a stored acceptance, with a check; both briefs say so. The first group no longer edits the form, the texts or the card |
| S2 | The step pass needs the hold ledger for D12-s1-01 | the edge is back, and the brief names the hand-back |
| S3 | Two orders for the quick solve and the objective | R13-QUICK-SOLVE first, in both briefs, as in HOT-FILES.md. Nothing in the code asks for the other order: both rewrite the same descents. An order, not an edge |
| S4 | The what-if page's date was from before the split | PLAN.md, section 6: about 15 January, in v12.2, and no claim that it comes days earlier |

| note | answer |
|---|---|
| N2, rest | VIEWS.md says eight tables |
| M1 | taken. The options menu is for administrators; the others read the page through the action and a tab on the card, the last step of R13-HELP-PAGE. `services.py`, `coordinator.py` and the card are now among its files |
| M2 | taken: the feedback row is added to the drawn states before the drift is claimed |
| M3 | taken: the edge on R13-HONEST-SAVING |
| M4 | no change |
