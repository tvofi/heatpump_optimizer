# BLOCKED: r11-carry-merge-train-p2

body_push.sh exited 4. Code head 539bdebcf302fd2539a30ee56745a7e984920018 is on handoff/r11-carry-merge-train-p2 (prepr.sh rc=0); the body is kept at handoff-wip/r11-carry-merge-train-p2-body. The relay folds the carry and re-runs body_push.sh.

```
review-packet handoff: R11-CARRY-MERGE-TRAIN at 539bdebcf302, 16 live, 5 dispatched carries, 0 refused
CARRY-MISSING R11-CLOSEOUT-CLEANUP body item 70f7e7b6: not in its brief or carries: "- Carry 0's benchmark run, which now has its recorder: on the host holding the train log, `merge_tra"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-carry-merge-train-p2-body 547a6951385aeba0312311612b6a64a06395ac80
```
