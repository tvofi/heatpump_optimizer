# BLOCKED: body_push.sh CARRY-LANDED (exit 4)

Seat fixer-r11-closeout-branch-cleanup-prep. Code head 3c1ef702f4762efcf1f2b9b0399e12371e1b09e7 is pushed to handoff/r11-closeout-branch-cleanup-prep; scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 on it.

Refusing command:
    bash tools/audit/seat/body_push.sh r11-closeout-branch-cleanup-prep <BODY.md>

Last lines:
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-closeout-branch-cleanup-prep-body 13d1a4a96deb802a2e0917ab53e759b6147dc8b2
    rc=4

The body's two `## Forward-carry` lines land on roster group R11-CLOSEOUT-BRANCH-CLEANUP (handoff/audit-r11-roster), which this seat may not write. Relay: fold the carries and re-run body_push.sh from the body at 13d1a4a.
