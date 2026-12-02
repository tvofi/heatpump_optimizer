# BLOCKED: body_push.sh exited 4 (REFUSED CARRY-LANDED)

Question: the relay lands the two carries below on the round-11 roster (carry_audit.py land-ops), which this seat may not write, then re-runs `bash tools/audit/seat/body_push.sh r11-seam-store-cells <body>`.

Code head: handoff/r11-seam-store-cells at a4b933e87c8b92331670d22a941d3abb2da1dd35 (prepr.sh rc=0).
Refused body: handoff-wip/r11-seam-store-cells-body at 664633f667475f3a3e3d60172edef642909891d4.

body_push.sh output, verbatim:

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-SEAM-store-cells at a4b933e87c8b, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-DUTY-LEDGER-KEPT body item 44ed2818: not in its brief or carries: "- duty-ledger-leaves (design-review note): the `pump_duty` leaves R11-OUTSIDE-DUTY-LEDGER-KEPT's des"
CARRY-MISSING R11-CARRY-PREDICT body item 336c1354: not in its brief or carries: '- carry_audit.GROUP_TOK: contradiction: `tools/audit/carry_audit.py` reads a destination token only '
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-seam-store-cells-body 664633f667475f3a3e3d60172edef642909891d4
```
