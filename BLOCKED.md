# BLOCKED: r11-mutation-table-baseline

Stop by the brief's CARRY-LANDED rule: body_push.sh exited 4; the carry lands on the roster this seat may not write. The relay folds the carry and re-runs body_push.sh.

Code head: handoff/r11-mutation-table-baseline at 7dcc81caa941c5beaa225490e101f6a802097fa4 (prepr.sh scoped, PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1: rc=0).
Body: handoff-wip/r11-mutation-table-baseline-body (refused body kept there).

Refusing command: bash tools/audit/seat/body_push.sh r11-mutation-table-baseline BODY.md

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-MUTATION-TABLE-BASELINE at 7dcc81caa941, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item e2ce900f: not in its brief or carries: "- `dev/programme/rosters/wave-r11-groups.json`, group R11-MUTATION-SURVIVOR-ROUTING's brief: survivo"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutation-table-baseline-body 5d389f1295e21dbfd5a2cdb113b0e5c5032523eb
rc=4
```
