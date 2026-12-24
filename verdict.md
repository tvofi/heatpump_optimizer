Plan review: approve 7f2d990df5ba9e57029013954bf6ab21e5f0d1d9

Delta review of cfa436c3..7f2d990d, read 2026-12-24 against origin/main d46b45d3 and GitHub. Group names drop the `R12-` prefix. All ten points of the review bcac7a17 are answered. The notes below do not block; note 1 has to be placed in the next plan move.

## The ten points

| point | answer | how it was checked |
|---|---|---|
| 1 (blocking) #4700 | holds | It is only in LEDGERED-SURVIVORS (not started), in the roster and in PLAN.json, and CLASS-CLOSE-GOV waits for that group. The finder's `M5_pin.py --list-unpinned` at 9e8d9ab5 lists 73 sites: 31, 13, 29 and 0. The false sentence is corrected |
| 2 (blocking) friction keys | holds | The four keys are in the brief of GOV-metrics (stage design) and gone from GOV-record-contracts. The body of #4888 names none of them |
| 3 (blocking) D14-s2-04 | holds | Closed with its number. Re-run: 1 phantom seam at 3b7bae2f and 0 at 9e8d9ab5. The repair arm reads 0 at both and the null arm 0 at both |
| 4, 5, 6 D15 instruments | hold | HARN-D15-REPLAY holds all three with a control each. The three D15 catch-up passes wait for it |
| 7 D2.M5 findings | holds | All three are judged and are in SEAM-learners-sysid-F |
| 8 six edges | holds | All six are in the roster. My edge scan finds no missing edge for a verification group |
| 9 six rows | holds | The table gives the reason. Both text groups do wait for NZONE-CYCLE-SURFACE and NZONE-CONFIG-FLOW, and all five verification groups wait for NZONE-CARD-DOCS |
| 10 GOV-ledger-tools | holds | It waits for #4887, #4888 and #4870. GOV-selftest-seat and GOV-scan-coverage wait for it |

## Notes

1. **#4870 merged at 01:38Z, six minutes after this plan was committed, and leaves four issues open without an open group.** The plan has CLASS-R11-RESIDUE as in-review, which was true when it was written; the live roster now reads `carries-open`. The pull request says `Refs` for all ten of its issues. It calls #3761, #3766, #3770, #3771, #3788 and #3792 ready to close, and names open residue on #3783, #3794, #3796 and #3800. No other group of this plan holds any of those four. Its Forward-carry says that no roster group exists for the production items: the card's step-grid inputs and `pump_arbiter._write` (#3783), `_audit_grid_fee` and `dhw_disinfection_switch_lost_{}` (#3796), and 20 `p11_write_record.py` sites (#3800). This is the case of point 1 again, but it arose after the head, so it does not block. The next move should put the four issues in open groups and close the six with their readings.
   Carry: R12-P3-REPLAN
2. **HARN-D15-REPLAY and EVAL-REGRET-INSTALLS both list D15.md, with no order between them.** EVAL-COVERAGE lists it too, but #4896 does not touch it. Name which of the two merges first when HARN-D15-REPLAY is dispatched.
   Carry: R12-HARN-D15-REPLAY
3. **The stamp count depends on the tool's version.** The plan's own copy of `replan.py` gives the 22 stamps it states; main's copy gives 23. The closure, the batches and every group's start and finish are the same with both.
   Carry: dismissed: no date or order moves with it

## Checked and holding

- **Closure: reproduced.** `replan.py` at coordinator cap 3 from 2026-12-24T01:30Z gives 2027-01-04T03:00Z and 69 batches. The other rows of the table also reproduce: after, from 23:30Z, 01-04T01:00Z; before, 01-03T23:18Z and 01-04T01:18Z; before with today's states, 01-04T01:18Z and 67 batches. Cap 2 gives 01-07T08:08Z. The critical path is the committed one.
- **`objective-check`: OBJECTIVE PASS** on a local commit over main 9e8d9ab5: critical path 242.82 h, floor cost 0.0 h.
- **Catch-up findings.** 36 judged. The 17 that stand are each in one group, and their register rows equal the judges' rows in verdict, severity, class and stop-rule class. The 19 duplicates have one triage row each. Every duplicate to which the judge adds something has its carry; the others add nothing. Five leads are carries and the sixth is #4447.
- **The two changed placements are right.** D6-s1-86 tells the reader that the main fuse is protected when the guard is off, so it goes first by point 4 of the text order. D6-s5-81 goes to the group that owns tests/README.md.
- **No id lost.** 1032 findings became 1048: D14-s2-04 left with its number and 17 came. The 444 issues are the same. No id is in two groups. The roster and PLAN.json agree. No edge dangles and there is no cycle.
- **No new carry to a merged or handed-off group.** Every group that gained a finding, an issue or a carry is not started or in design.
- **The six findings of SEAM-store.** The body of #4897 names none of them. They are in SEAM-entry-config-F and SEAM-learners-sysid-F, to be measured first. No other done group holds a round-12 finding that its pull request does not name, and none holds an open issue.
- **Delivery states.** All 57 groups with a pull request were read on GitHub. Only #4870 differs (note 1). The heads of two open ones have moved since.
- **Private items: none found** in the added lines, by a pattern scan and by reading the prose, the briefs and the register rows.

Not run: the suite, `prepr`, mutation, and the judges' harnesses. Points 4 to 6 were read in the code and not run. The D14 M3/M4 pass is verified but has no judge's ref yet; it is a later addition, as the plan says.
