INCOMPLETE
# par-b-audit-plan-permanent: R13-AUDIT-PLAN-PERMANENT made ready for a builder

Base read: main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829.

1. One pull request cannot land this group. CI restores tools/policy/check-wave-script.mjs from the base commit
   (governance.yml, "Restore the check source from the base commit"; step "Drive the wave script's branching") and runs it on the
   branch's audit-plan.js. Measured: main's grader on main's workflow 383 passed, 0 failed; the same grader on the
   architect's copy 362 passed, 9 failed (the first: "args.work is required"). Two pull requests: the grader learns both shapes, then the workflow lands.
2. The copy's own test does not run where the group puts it: test_audit_plan.mjs reads ./audit-plan.js beside itself and throws
   from tools/audit/seat/p3/.

Being read: the tools it calls, branches in flight, the draft roster's path, the script trial. PREP.md follows.
