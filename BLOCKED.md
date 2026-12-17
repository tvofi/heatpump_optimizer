# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head: b538fee29a76439733388407dc5a2f713188ca27, pushed to refs/heads/handoff/r11-options-flow-consolidation; prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 at that head. Refused body kept at handoff-wip/r11-options-flow-consolidation-body 3d549ef63bf36ec7a6f3b9c0c5853470e4fcf9a3.

Command: bash tools/audit/seat/body_push.sh r11-options-flow-consolidation <BODY.md>

```
review-packet handoff: R11-OPTIONS-FLOW-CONSOLIDATION at b538fee29a76, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-DOCS-TRUTH-AUDIT body item e428384f: not in its brief or carries: '- Card and setup screenshots in `docs/img/card/` and `docs/img/setup/` that show the old first menu '
CARRY-MISSING R11-OWNER-TOPOLOGY-ROLE-SLOTS body item 97efb1e4: not in its brief or carries: '- From R11-OWNER-TOPOLOGY-ROLE-SLOTS (orchestrator NOTE 1): no mixing-valve position feedback option'
CARRY-MISSING R11-OWNER-TOPOLOGY-ROLE-SLOTS body item df55a259: not in its brief or carries: '- Carry 0 (roster, from R11-OWNER-TOPOLOGY-ROLE-SLOTS body item 8c0e5004): 17 of 21 earlier slots ac'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-options-flow-consolidation-body 3d549ef63bf36ec7a6f3b9c0c5853470e4fcf9a3
rc=4
```

The relay folds these carries onto the round roster and re-runs body_push.sh.
