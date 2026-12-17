# BLOCKED: body_push.sh exit 4 (REFUSED CARRY-LANDED)

Code tip: `2e459b60709037d736ca8ffe70ba233dd248f08f` on refs/heads/handoff/r11-owner-scenario-savings-slot-1217 (scoped prepr rc=0; tests/entities.py ALL 3135 ENTITY CHECKS PASSED). Refused body kept at handoff-wip/r11-owner-scenario-savings-slot-1217-body. The carry lands on the roster this seat may not write; relay folds it and re-runs body_push.sh.

Command: `bash tools/audit/seat/body_push.sh r11-owner-scenario-savings-slot-1217 BODY.md`

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 2e459b607090, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-ROLE-SLOT-PICKERS body item c46a65ad: not in its brief or carries: '- `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit-r11-roster`), group R11-OWNER-'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-scenario-savings-slot-1217-body 73e25e0ae4920d835dc136d036e7c66108992087
```
