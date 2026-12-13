# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Code head: `d055ae6e4cf44c68a97787b85d208e39108f9f23`, pushed to `refs/heads/handoff/r11-d0-combi-dhw-breach-price-4254-repair`.
Body: kept by body_push.sh at `refs/heads/handoff-wip/r11-d0-combi-dhw-breach-price-4254-repair-body` (`6f1b47a8cb11b912fff8e4b73047cec58540a08d`).
prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <body>` rc=0 at d055ae6e4c.

Refusing command: `bash tools/audit/seat/body_push.sh r11-d0-combi-dhw-breach-price-4254-repair <body>`

Last lines:

```
review-packet handoff: no group at d055ae6e4cf4, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-NIGHTLY-COLD-RANK body item 2b560ef4: not in its brief or carries: "- all-off-arm-breach-priced: #4183's all-off arm ranks through `_lowest_arm`, so on this head its ho"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

The carry lands on the round's roster, which this seat may not write. The relay folds it and re-runs body_push.sh.
