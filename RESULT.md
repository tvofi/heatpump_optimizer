INCOMPLETE
# par-b-audit-plan-permanent: R13-AUDIT-PLAN-PERMANENT made ready for a builder
Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, R13-CHECKS-SAY-RED cea670e7c1. The build note is PREP.md.

## Findings, by weight
1. One pull request cannot land this group: CI runs the base's check-wave-script.mjs on the branch's audit-plan.js. Measured: 383 passed, 0 failed on
   main's workflow; 362 passed, 9 failed on the architect's copy. Two pull requests, the grader first.
2. The copy tells its seats to run find.py in the working folder; nobody delivers or writes that file (git ls-tree, git grep). Round 14's survey stops at its first read.
3. The read stage needs a TABLE.tsv that no tool writes (git grep).
4. The trial's script ends REVIEWED for a change with no test in the tree: readReview reads neither own_mutant.killed nor anything about a tree test
   (read; the trial's pair 5 is the live case). The roster's brief does not name this item at all.
5. A seat that answered 50 of 53 rows passes unless the caller stated the rows, which stage "all" cannot know (read).
6. With the calling session as architect, the first `revise` is recorded as the owner's decision (read).
7. The delta publish reads before/PLAN.json, which no step writes (read).
8. The copy's own test throws from the folder the group names (measured), and no CI step would start it.
9. make_packs.py and merged_bodies.py have no self-test; the predecessor's wiring rule refuses such a tool (read from its text, not run).
10. audit-verify.js:356 writes the draft into .claude/workflows/ and lints with no path; once the draft moves, that lint says nothing about it.

## Followed and found right
- plan_audit.py has every option the copy calls (snapshot, settle, objective-check). The contract states 22.2 from round 13 in the form plan_check.py reads.
- plan_check.py's self-test passes at the new path: 40 checks, 0 failed. New files there need no closure entry (read).

Left: run 5, 6 and 9; write the grader's new half and the trial's change as patches and run both ways; read plan-review.md, check_scopes.py's options, the judge's record's fields, the policy branches in flight.
