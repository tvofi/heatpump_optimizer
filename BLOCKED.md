# BLOCKED: body_push CARRY-LANDED (expected; the relay folds the carry)

Code tip: 45c3c172e4fbe015fc9c346f0a9c14d260bc0663 (pushed to refs/heads/handoff/r11-d12-meter-standby-residual-4226-narrow).
Refused body kept at refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-narrow-body.

Refusing command: bash tools/audit/seat/body_push.sh r11-d12-meter-standby-residual-4226-narrow <BODY.md>, rc=4

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 45c3c172e4fb, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-DHW-EVIDENCE-P2 body item f25536b5: not in its brief or carries: "**Out of scope: minimum unset x gate-held flow set-point, pump running on its own** (the verdict's c"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
remote: Create a pull request for 'handoff-wip/r11-d12-meter-standby-residual-4226-narrow-body' on GitHub by visiting:        
body_push: refused body kept at handoff-wip/r11-d12-meter-standby-residual-4226-narrow-body a13f441a820b85b82e1bda001a88fc51d9cec9e8
```
