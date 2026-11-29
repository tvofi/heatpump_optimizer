# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Seat fixer-repair-3872. Code head `ea3141f5931af27ee74baa0fe47426ed3de5d3cf` is on refs/heads/handoff/repair-3872; prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 there. The refused body is kept at refs/heads/handoff-wip/repair-3872-body `65508e25b97b8a88743b0c3d1731109d708fea73`; it carries `## Raise justification` (lines 105810 -> 106412, one span) and `Architecture score: dS +0.0006 IMPROVES`.

Question: the relay folds the two carries below onto the round's roster (carry_audit.py land-ops) and re-runs body_push.sh repair-3872 with the body at handoff-wip/repair-3872-body; this seat may not write the roster. Both are restatements of carries 0 and 1, which have already landed.

body_push.sh output:

```
fill-red: `## Red checks` already names mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at ea3141f5931a, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-MODE-LEGS body item 6497127d: not in its brief or carries: '- Carry 3 (from r11-repair-3869, body item 05701723, restating carry 0\'s pin "the fault hold wins wi'
CARRY-MISSING R11-OWNER-FAULT-TEXT body item d0d9016f: not in its brief or carries: '- Carry 5 (from r11-repair-3870b, body item b9c2dda5, restating carry 1): not buildable here. At ori'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/repair-3872-body 65508e25b97b8a88743b0c3d1731109d708fea73
```
