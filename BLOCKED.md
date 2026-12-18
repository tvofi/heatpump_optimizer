BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4) -- relay folds the carry and re-runs body_push.sh

Code tip: a3fb542b8c1445552377a3ad7a3e72485b4f79c6 (pushed to refs/heads/handoff/r11-owner-role-slot-pickers-4347-r2)
Body: refused body kept at handoff-wip/r11-owner-role-slot-pickers-4347-r2-body
Command: bash tools/audit/seat/body_push.sh r11-owner-role-slot-pickers-4347-r2 <BODY.md>

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at a3fb542b8c14, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-ROLE-SLOT-PICKERS body item 819911e7: not in its brief or carries: '- Carry 3 (item fbc87816, refresh setup and card screenshots that show the old first menu or Advance'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-role-slot-pickers-4347-r2-body 5b5b68bd7043c65c1c5992be12378eacb42120b8
exit=4
```
