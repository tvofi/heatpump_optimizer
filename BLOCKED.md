# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head handed off: 21414754198d1410e65388a021ad769061fdb363 on refs/heads/handoff/r11-outside-hybrid-source-p2-conflict (origin/main 6ece58f66e merged; optimizer.py conflict resolved; prepr scoped rc=0).
Body kept at handoff-wip/r11-outside-hybrid-source-p2-conflict-body. The relay folds the carry and re-runs body_push.sh.

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p2-conflict BODY.md

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 21414754198d, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P4 body item 6c34322b: not in its brief or carries: "- #4067's `_planned_fuel_sek` subtracts each registered supplier's planned fuel from the saving. Thi"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p2-conflict-body 2bd56c660187a7c02889f8a8476571fe3c23617f
rc=4
```
