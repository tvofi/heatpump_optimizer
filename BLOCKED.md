# BLOCKED: fixer-r11-owner-flow-meter-heat (body_push exit 4)

Question: may the relay fold the two carries below into R11-OWNER-FLOW-METER-HEAT's roster brief and re-run body_push.sh? The code head is pushed at refs/heads/handoff/r11-owner-flow-meter-heat bba13a7ee91fcb6003b97317aeb2b3e20c3d6512 (prepr.sh rc=0 on it); the refused body is kept at refs/heads/handoff-wip/r11-owner-flow-meter-heat-body c9e3bc7c45.

`bash tools/audit/seat/body_push.sh r11-owner-flow-meter-heat <BODY.md>` output:

```
fill-red: `## Red checks` already names mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-OWNER-FLOW-METER-HEAT at bba13a7ee91f, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-FLOW-METER-HEAT body item 9e5c1d47: not in its brief or carries: "- Release notes, a one-time re-learning on every install in n2's set (the design's note for the fixe"
CARRY-MISSING R11-OWNER-FLOW-METER-HEAT body item 0fa626dc: not in its brief or carries: "- P2 (items d and f, the house-circuit meter) is the approved plan's second part, after R11-OUTSIDE-"
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-flow-meter-heat-body c9e3bc7c453f80cc9c6896454884a933cd10c58c
```
