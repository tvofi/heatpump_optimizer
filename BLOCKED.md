# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Seat fixer-repair-3872. Code head `ad71969758f3bcc2ae99ce0d735ee6fa5d3f6d1d` is on refs/heads/handoff/repair-3872; prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 there. The refused body is kept at refs/heads/handoff-wip/repair-3872-body `eada3fefa6c5df206fb41981d1fef90eb7caef82`.

Question: the relay folds the two carries below onto the round's roster (carry_audit.py land-ops) and re-runs body_push.sh repair-3872 with the body at handoff-wip/repair-3872-body; this seat may not write the roster.

Brief discrepancy, for the relay: the brief says fast-forward handoff/r11-owner-fault-hold and handoff-body/r11-owner-fault-hold; the payload's Output section restricts writes to the repair-3872 return refs, which this seat followed. Neither r11-owner-fault-hold ref was written.

body_push.sh output:

```
fill-red: `## Red checks` already names mutation; nothing written
review-packet handoff: no group at ad71969758f3, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-MODE-LEGS body item 6497127d: not in its brief or carries: '- Carry 3 (from r11-repair-3869, body item 05701723, restating carry 0\'s pin "the fault hold wins wi'
CARRY-MISSING R11-OWNER-FAULT-TEXT body item d0d9016f: not in its brief or carries: '- Carry 5 (from r11-repair-3870b, body item b9c2dda5, restating carry 1): not buildable here. At ori'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/repair-3872-body eada3fefa6c5df206fb41981d1fef90eb7caef82
```
