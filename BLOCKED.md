# BLOCKED: body_push.sh exit 4 (REFUSED CARRY-LANDED)

Question: the relay folds the three carries below onto the R11 roster and re-runs body_push.sh for r11-outside-dhw-short-charge. The code head is handoff/r11-outside-dhw-short-charge at d78290df8cb0290c63023489415e95cd2ffefdf8, and the refused body is kept at handoff-wip/r11-outside-dhw-short-charge-body e9cedf121facba3273017f20dc04da76de82c910.

body_push.sh output:

```
review-packet handoff: R11-OUTSIDE-DHW-SHORT-CHARGE at d78290df8cb0, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-DUTY-LEDGER-KEPT body item 7fe73eef: not in its brief or carries: '- Carry 0 (item 33de40d6): a top-of-tank sensor lagging a charge, and a 1 degC resolution rounding a'
CARRY-MISSING R11-OUTSIDE-DUTY-LEDGER-KEPT body item 48ddd6f6: not in its brief or carries: '- Design note d2: the 1-to-5-min releases of 28.11. 15:00, 29.11. 02:15 and 14:15 and 30.11. 03:31 c'
CARRY-MISSING R11-OUTSIDE-START-APPROACH body item 2b1802d5: not in its brief or carries: '- Design notes d3 and d6: a learned approach, and a hot-water share entered from running heating (ru'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-dhw-short-charge-body e9cedf121facba3273017f20dc04da76de82c910
```
