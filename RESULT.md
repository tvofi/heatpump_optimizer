INCOMPLETE
# par-b-audit-plan-permanent: R13-AUDIT-PLAN-PERMANENT made ready for a builder
Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, R13-CHECKS-SAY-RED cea670e7c1, R13-POLICY-standin e6bae18a88a2.
The build note is PREP.md; what was run, and the patches that passed, stand at its end.

## Findings, by weight
1. One pull request cannot land this group: CI runs the base's check-wave-script.mjs on the branch's audit-plan.js. Measured: 383 passed, 0 failed on
   main's workflow; 362 passed, 9 failed on the architect's copy. Two pull requests, the grader first.
2. R13-POLICY-standin rewords the target sentence plan_check.py reads: from round 14 it states a rule and no number, and the checker then refuses
   every plan. The roster has no edge between the two groups.
3. The copy tells its seats to run find.py in the working folder; nobody delivers or writes that file (git ls-tree, git grep). Round 14's survey stops at its first read.
4. The read stage needs a TABLE.tsv that no tool writes (git grep).
5. The trial's script ends REVIEWED for a change with no test in the tree: readReview reads neither own_mutant.killed nor anything about a tree test
   (the trial's pair 5 is the live case). The roster's brief does not name this item at all.
6. A seat that answered 50 of 53 rows passes unless the caller stated the rows, which stage "all" cannot know.
7. With the calling session as architect, the first `revise` is recorded as the owner's decision; plan-review.md gives two rounds first.
8. An update's publish reads before/PLAN.json, which no step writes.
9. The copy's own test throws from the folder the group names (measured), and no CI step would start it.
10. make_packs.py and merged_bodies.py have no self-test; the predecessor's wiring rule refuses such a tool.
11. audit-verify.js:356 writes the draft into .claude/workflows/ and lints with no path; once the draft moves, that lint says nothing about it.

## Followed and found right
- plan_audit.py and check_scopes.py have every option the copy calls; an unmarked card or group is still in the lists plan_check.py reads.
- plan_check.py's self-test passes at the new path: 40 checks, 0 failed. New files there need no closure entry (read).
- The base's grader accepts audit-verify.js's new roster path: its line 2142 asks for the basename only (read).

Left: the three Python tools' changes (find verb, the judge's record as input, self-tests, the computed target) are described, not written; the grader's full run on both workflows where PREP.md does not show it; whether archscore already computes the new target.
