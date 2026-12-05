# BLOCKED: body_push REFUSED CARRY-LANDED (R11-OWNER-FLOW-METER-HEAT repair)

Code head: b454807cd5d393fe48bccfb3e44d0ad7d91ee27d, pushed to refs/heads/handoff/r11-owner-flow-meter-heat.
Refused body kept at handoff-wip/r11-owner-flow-meter-heat-body 62cb07694ebf17bb8f4655c0aa7f6820c4e481b0.

Refusing command: bash tools/audit/seat/body_push.sh r11-owner-flow-meter-heat <BODY.md>

```
review-packet handoff: R11-OWNER-FLOW-METER-HEAT at b454807cd5d3, 2 live, 2 dispatched carries, 0 refused
CARRY-MISSING R11-CLOSEOUT-CLEANUP body item ae97f2f6: not in its brief or carries: "- ci-autofix.md: cost: `tests/mutation_table.py`'s lazy baseline runs on a worker tree right after a"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-flow-meter-heat-body 62cb07694ebf17bb8f4655c0aa7f6820c4e481b0
exit 4
```

The carry is the body's second ## Friction line (Carry: R11-CLOSEOUT-CLEANUP): tests/mutation_table.py's lazy baseline on a just-restored worker tree read tests/features_inputs.py red (CI shard 1 at 85c3aba161 and locally), green under PYTHONDONTWRITEBYTECODE=1. The relay folds it and re-runs body_push.sh.
