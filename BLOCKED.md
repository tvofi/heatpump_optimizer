# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-d0-combi-dhw-breach-price. The code is complete and pushed: `refs/heads/handoff/r11-d0-combi-dhw-breach-price` at `340f93134d1fee5c2ba88dc7436a574ff903835d`. Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`) reads rc=0 at that head. The refused body is kept at `handoff-wip/r11-d0-combi-dhw-breach-price-body` `1c05a5d01093c69d49d98c5f88c7f4360bd9e1a6`.

Refusing command: `bash tools/audit/seat/body_push.sh r11-d0-combi-dhw-breach-price <BODY.md>`

Its last lines:

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-D0-COMBI-DHW-BREACH-PRICE at 340f93134d1f, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-NIGHTLY-COLD-RANK body item fafb34c9: not in its brief or carries: "- all-off-arm-breach-priced: #4183's all-off arm ranks on the same `objective_value` through `_lowes"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d0-combi-dhw-breach-price-body 1c05a5d01093c69d49d98c5f88c7f4360bd9e1a6
```

The carry to land on R11-NIGHTLY-COLD-RANK is the body's `## Forward-carry` item `all-off-arm-breach-priced`. Per the brief, the relay folds the carry and re-runs body_push.sh. This seat writes no roster.
