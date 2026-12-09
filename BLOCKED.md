# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code handed off at refs/heads/handoff/r11-outside-hybrid-source-p2-red2 = cc1c2d107c99e37cf5b9dca87d7f70927739453f (prepr scoped rc=0).
Body (prepr-clean) kept by body_push at refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red2-body 1f3bfbbc01e4b38a3101934a672f1ddb1f202a9d.
Relay: fold the carry below onto the roster and re-run body_push.sh r11-outside-hybrid-source-p2-red2 with that BODY.md.

Command: bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p2-red2 <BODY.md>
```
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item ee78bfbf: not in its brief or carries: "- Roster Carry 5 (from r11-outside-thermal-price, item 2c593fbb: the hybrid source's own cost per kW"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
exit 4
```
