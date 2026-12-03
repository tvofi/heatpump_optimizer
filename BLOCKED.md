# R11-OWNER-WOOD-COST-SAVING: body_push refused CARRY-LANDED

Question: the relay folds the carry below onto the round's roster (carry_audit.py land-ops), then re-runs body_push.sh for this topic. Code head handoff/r11-owner-wood-cost-saving is 89ea39b7f1e01c9aac71ef16a4b06352e9dc9cb2. The body that body_push refused is kept at handoff-wip/r11-owner-wood-cost-saving-body 434446fd5e961176d626578a0dd90013ed6cc146, and its prepr run was clean (rc=0).

```
review-packet handoff: R11-OWNER-WOOD-COST-SAVING at 89ea39b7f1e0, 2 live, 2 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE body item 1199c51d: not in its brief or carries: '- R11-OUTSIDE-HYBRID-SOURCE part 4 plugs into this interface: - Its planned heat enters `_planned_fu'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-wood-cost-saving-body 434446fd5e961176d626578a0dd90013ed6cc146
```
