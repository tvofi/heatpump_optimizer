Plan review: approve b0e6e1987100533447e9c9aac4c3de978310b2f0

Delta review of e2440c6206..b0e6e198 (608deecda6 and b0e6e19871), read 2026-12-23 against origin/main b91f022aa3. Group names drop the `R12-` prefix. What earlier reviews accepted was not reopened.

## What was checked

1. **All eight standing findings are plan rows.** Each of the judge's 24 ids (058b103409) has one triage row: 8 keep, 15 merge, 1 refuse. The eight are each in one group, the same one in PLAN.json and the roster. No finding or issue is in two groups, none was lost, and the eight are the only findings added.
   - GOV-selftest-seat: D11-s3-01, D11-s3-03.
   - GOV-metrics: D13-s1-01, D13-s2-04, D13-s3-01, D13-s3-05.
   - GOV-inherited-red (new): D13-s2-01.
   - GOV-merge-classes (new): D13-s1-04.
2. **Register: true.** 896 rows, no duplicate id, and the eight new rows equal the judge's REGISTER-ROWS.json field by field.
3. **Duplicates: true.** Every issue the judge names is in the group the triage row names. D11-s2-07 also names #4607, which is in TEXT-dev-docs, and its row says so.
4. **Seams.** Every file this range adds to the four groups exists on main (three older entries do not, note 8), and all eight cited harness paths exist at their commits. In the code on main I confirmed four claims: the empty-patch comparison in `flow_metrics.pr_patch`, the untraced branch of `selftest_step.sh`, the missing exemption sentence in fix-review.md, and the classifier defect as note 1 narrows it.
5. **Review notes 2, 3, 5 and 6 are applied.** Note 2: both findings, their issues, prework and class keys are in SEAM-cycle-lifecycle, which now waits on SEAM-actuation-release and SEAM-cycle. Note 3: the 10 s exception matches the approved design 3dfeec0688. Note 5: the ADR-R12-011 heading names the group. Note 6: the #4762 reason names D14-s2-01 in INSTR-CLASS-BARRIERS.
6. **Every deviation has a reason**, the friction entry of 608deecda6 included. The two new groups follow ADR-R12-046: DESIGN-REVIEW-READINESS is done (#4822 and #4824 merged) and GOV-policy-dedup is under review (#4889 open). #4887 changes `merge_train.py` and #4889 changes fix-review.md, so both file orders are real.
7. **Edges.** No dangling edge and no cycle. Every TEXT group and both closure groups wait on both new groups.
8. **Projection: reproduced.** `replan.py` gives closure 2027-01-04T05:19Z, critical path 291.34 h, 74 batches, 24 stamps, 122 groups and 111 open; every start and finish equals the committed file. `objective-check` over a local commit on 1f27f2b044: `OBJECTIVE PASS`, 2027-01-06T15:41Z, floor cost 0.0 h.
9. **Private items: none found** in the range's added lines. The judge records 0 security or privacy items dropped.

## Notes, none blocking

1. **GOV-inherited-red's brief is wider than the defect.** `classify --pr` already reads an ordinary check that is red on main as inherited (`head_ready.class_red`). Only the `instrument-self-tests` steps are set to INTRODUCED whatever main reads. The brief's first test, "a check red on the head and red on main reads INTRODUCED today", therefore fails first only for such a step. The comment above `SELFTESTS` in `merge_train.py` also states the current rule and cites the owner (CI-4, 2026-11-21), so the fix has to answer it. Route: architect or orchestrator, before the fixer is dispatched.
   Carry: R12-GOV-inherited-red
2. **The eight friction issues are moved in prose only.** The entry of 608deecda6 says each is a carry on GOV-metrics. The roster still lists them under TRIAGE-FRICTION at `in-progress`, though #4884 has merged, and neither the brief nor the `carry` list of GOV-metrics names them. All eight are open. The plan says this is still owed. Route: architect, before the GOV-metrics designer is dispatched, because that seat reads the brief.
   Carry: R12-GOV-metrics
3. **Two stale lines in the roster.** The GOV-selftest-seat and GOV-metrics briefs still count 14 and 16 finding ids; they hold 16 and 20. SEAM-cycle-lifecycle's `resume` still says `design`, and its design is approved at 85f39dbc53. Route: orchestrator, at the next roster edit.
   Carry: R12-SEAM-cycle-lifecycle
4. **The judge's additions to #4606 are not on the issue or in its group's brief**: four more keys (absorb-verify, carry-audit, fixer-step-2, features-freeze). The plan says additions are not posted. Route: orchestrator, to the group that owns the issue.
   Carry: #4606
5. **The same for #4607**: decisions 0005 and 0006, and seven CODEOWNERS patterns that match nothing.
   Carry: #4607
6. **The same for #4630**: `remerge_main_selftest.py`, and `selftest_wiring.py` staying green over all five files.
   Carry: #4630
7. **The owner ruling of 2026-12-23 21:30Z is not in RULINGS.md** on main, which has no entry of that date. I read it only as relayed in the architect's inbox and in this review's brief. Route: orchestrator.
   Carry: #3394
8. **Three paths in GOV-selftest-seat's `files` do not exist on main**: `plan_audit.py`, `text_ledger.py` and `worktree_gc.sh` under `tools/audit/seat/instruments/`. They were there before this range. Route: orchestrator, at the next roster edit.
   Carry: R12-GOV-selftest-seat

Not run: the suite, `prepr`, mutation, and the finders' and judge's harnesses; I read the judge's recorded output.
