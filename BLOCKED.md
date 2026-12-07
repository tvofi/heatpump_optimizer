BLOCKED fixer-r11-churn-guard-4127-repair2: body_push REFUSED CARRY-LANDED (rc 4)

Code: handoff/r11-churn-guard-4127-repair2 at 64dea10559a4a9cc9d0ba4aebca8e82ba69126e5 (pushed).
Refused body kept at handoff-wip/r11-churn-guard-4127-repair2-body 7257586a32137cc84104ce5cd71f282155217c00.

Command: bash tools/audit/seat/body_push.sh r11-churn-guard-4127-repair2 BODY.md
Last lines:
review-packet handoff: no group at 64dea10559a4, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-CHURN-GUARD body item 8a2f4b07: not in its brief or carries: "- The PR's instrument-self-tests read sets miss its own files (six `UNDER-SCOPED` precheck lines at "
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-churn-guard-4127-repair2-body 7257586a32137cc84104ce5cd71f282155217c00

The carry to fold into R11-CHURN-GUARD (the body's ## Forward-carry, verbatim):
- The PR's instrument-self-tests read sets miss its own files (six `UNDER-SCOPED` precheck lines at 6235dda2 and at 64dea10559, Figures); `selftest_scope.py record` for beat-job-rows, merge-train, ci-shards and gantt-and-verdict-audit is owed on this pull request by the seat that may write `tools/ci/selftest_closures.json`, or by the selftest-scope autofix. Carry: R11-CHURN-GUARD

Then re-run body_push.sh on the kept body. prepr.sh at 64dea105: one REFUSE, ci predict, seven SELFTEST SCOPE UNDER-SCOPED lines that 6235dda2 already prints (selftest_scope.py precheck, rc 1, same six non-base lines); their repair writes tools/ci/selftest_closures.json, outside this round's three files, so the body names them (fixer.md step 5) and carries the record.
