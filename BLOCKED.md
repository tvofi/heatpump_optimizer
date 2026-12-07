BLOCKED: body_push exit 4 (CARRY-LANDED) at code head 4ad87d11e41a538c6d35f1644e0ad3e1cbf7f0bd

Command: bash tools/audit/seat/body_push.sh r11-toolchain-freshness-p2 <seat>/BODY.md

Code head pushed to refs/heads/handoff/r11-toolchain-freshness-p2 (prepr scoped rc=0 at that head). Refused body kept at handoff-wip/r11-toolchain-freshness-p2-body c02e260d5f094ab57fb09bc6e88988882764ff6d. The four carries below route to R11-TRAIN-THROUGHPUT, the one valid target prepr names; the relay folds them and re-runs body_push.sh.

```
review-packet handoff: R11-TOOLCHAIN-FRESHNESS at 4ad87d11e41a, 6 live, 6 dispatched carries, 0 refused
CARRY-MISSING R11-TRAIN-THROUGHPUT body item 53cbf50d: not in its brief or carries: '- Carry 2, item 927492ae (R10-TRAIN-RESIDUE-P2 carry 9, the PR 3329 shape): re-measured at 7a0615c59'
CARRY-MISSING R11-TRAIN-THROUGHPUT body item 05f6f03b: not in its brief or carries: '- Carry 4, item 51f57968: re-measured at 7a0615c593 by `grep -n "classify_at(" tools/audit/seat/merg'
CARRY-MISSING R11-TRAIN-THROUGHPUT body item 3d8ff069: not in its brief or carries: "- Carry 1, item 3a999745's remainder, carried by #4117: re-measured at 7a0615c593, open: `grep -c -i"
CARRY-MISSING R11-TRAIN-THROUGHPUT body item 0ed56677: not in its brief or carries: "- Carry 3's open half: the no-copies check at merge (the design's evidence row D, a composed pair in"
CARRY-LANDED: 4 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-toolchain-freshness-p2-body c02e260d5f094ab57fb09bc6e88988882764ff6d
```
