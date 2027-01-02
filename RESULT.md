Fix done: 74f122bce75c41f5c5979000f3792a7c88b48a62

Group R13-PLAN-one-date, branch handoff-wip/r13-plan-one-date-d, from 8d7ef269. Main not merged again; merge-tree against origin/main was clean.
Blocking 1 fixed: done, rca-done and carries-open count; the merge is the roster's commit, else the pull request's merge on origin/main. A commit on a group under way or absorbed is not counted (its size is charged as open work, or to its host). Check on roster 85c6e9c782: 103 of round 12 and 7 of round 13, the same as "counted whatever follow-ups" at all three starts. Carry: R13-PLAN-one-date
Blocking 2 fixed: the part reads "left of this week: A 5 %, ...", from the figure its hours are drawn with. Carry: R13-PLAN-one-date
Blocking 3 fixed: every mutant of check/mut.py and check/mut2.py is killed (anchors updated where the code moved); new replan and page rows. Carry: R13-PLAN-one-date
Blocking 4 fixed: a recorded commit that cannot be read is named and leaves no date, as is a pull request's merge not found in a shallow clone. Carry: R13-PLAN-one-date
Note (date to the minute) fixed: the page and CLI give the day with "from 22 days too early to 27 too late". plan.json keeps the instant; schedule tables keep their times. Carry: R13-PLAN-one-date
Note (plan_audit) fixed: "not dated: <unread input>" instead of an empty field. Carry: R13-PLAN-one-date
Back-tests re-run at this head: -22.3 to +27.1 days, so the printed bounds stand. The old rosters record commits no full clone can read (34ed8ee7, 32abdaab, 301abb21 among them); for the back-tests only they were dropped. Carry: dismissed: historical rosters, no current pace window reads them
A future roster recording such a commit gives no date until it is corrected; that is blocking 4 as ordered. Carry: dismissed: intended refusal, names the commit
Ran at this head, exit 0: replan self-test with its mutants, plan_page (181), sweep_gantt (28), plan_audit (123), selftest_wiring --check, doc_claims (493), entities (3533), the 15 phases-discovered and closing-* page mutants (0 survive), check scopes caps. No budget file changed.
Not run: the scoped gate, prepr, the rest of r10_plan_page_mutants.py, closure derivation, stress, body lint's red history.
