# BLOCKED: body_push CARRY-LANDED (exit 4), r11-main-selftest-timeout-4203-vbus

Code handed off unchanged: refs/heads/handoff/r11-main-selftest-timeout-4203-vbus = b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 (no repair owed: verdict-bus and tests/stress.py both pass alone at the head merged with origin/main 2ebc53eb and at main; figures in the body).
prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) on that head with the body: rc=0.
Refused body kept at handoff-wip/r11-main-selftest-timeout-4203-vbus-body ecdb3f47017a88e04ae49c31b528dfc521f9e980.

Refusing command: bash tools/audit/seat/body_push.sh r11-main-selftest-timeout-4203-vbus <BODY.md>
Last lines:
review-packet handoff: no group at b0eb2ecaa690, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-CI-SELFTEST-TIMEOUT body item 23035be5: not in its brief or carries: '- rtb-c0 (R11-REINTAKE-test-barriers c0, moved into this group by the roster): the drift step `tools'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED

The carry is rtb-c0, which the brief says the roster moved into this group but which is not yet on handoff/audit-r11-roster (no rtb-c0 at 46e29399). The relay folds it and re-runs body_push.sh.
