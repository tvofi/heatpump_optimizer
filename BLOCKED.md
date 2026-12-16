# BLOCKED: fixer-r11-replay-cost-class-rule (p2), body_push CARRY-LANDED

Code: refs/heads/handoff/r11-replay-cost-class-rule at 267c51d83eef1e307cad8a9ca64a702929e73b18 (prepr.sh scoped rc=0).
Refused body: refs/heads/handoff-wip/r11-replay-cost-class-rule-body at ec6b8084406e2e74cdd2f9a072ccd6c2992f5a00.

Refusing command: `bash tools/audit/seat/body_push.sh r11-replay-cost-class-rule <BODY.md>` (exit 4). Last lines:

```
review-packet handoff: R11-REPLAY-COST-CLASS-RULE at 267c51d83eef, 2 live, 2 dispatched carries, 0 refused
CARRY-MISSING R11-HOTFIX-REPLAY-CYCLE-COST body item 645c8049: not in its brief or carries: '- Under D3 (i), the live lane reads 12 ref23 synthetic jobs (2026-12-13..16, the union above) over t'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

The carry to fold into R11-HOTFIX-REPLAY-CYCLE-COST's brief (body item 645c8049) is the `## Forward-carry` bullet of the refused body: under D3 (i), the live lane reads 12 ref23 synthetic jobs over the flat `loop_cpu_ratio` 0.1527, and ref28/ref31 over on `cpu_ratio` (16, the design's). The residual bisect must take the loop-thread share and not re-record the flat loop budget without an attributing step; re-measure with `dev/audit/harnesses/r11_replay_cost_class_rule.py` at that stage's merge base.

Note: this commit's parent is p1's stale BLOCKED commit 5161cb8d1a, kept so the push is a fast-forward; auto mode refused deleting that ref, and the code branch does not carry it.
