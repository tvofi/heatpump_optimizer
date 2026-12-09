# BLOCKED: R11-OUTSIDE-THERMAL-PRICE, body push refused CARRY-LANDED

Refusing command: `bash tools/audit/seat/body_push.sh r11-outside-thermal-price <BODY.md>` (exit 4)

Code head pushed to refs/heads/handoff/r11-outside-thermal-price: a9d133831a814ab7ec4b17e5bd06a0a635b295b5 (prepr scoped clean at this head, rc=0).
Refused body kept at refs/heads/handoff-wip/r11-outside-thermal-price-body.

The three carries name live roster groups this seat may not write; the relay folds them into
dev/programme/rosters/wave-r11-groups.json on handoff/audit-r11-roster and re-runs body_push.sh.

Last lines:

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-OUTSIDE-THERMAL-PRICE at a9d133831a81, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-DOCS-SCREENSHOTS-CARD body item 898423b4: not in its brief or carries: '- docs/img/card/card-plan-chart.png shows neither series (both start hidden); a re-render with one t'
CARRY-MISSING R11-OWNER-LANGUAGES body item 481c7570: not in its brief or carries: '- The four new `STRINGS` keys (`series.heat_space`, `series.heat_dhw`, `series.heat_note`, `series.h'
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item 2c593fbb: not in its brief or carries: "- The hybrid source's own cost per kWh of heat is the comparison line for this panel: a third series"
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-thermal-price-body 1e5a538350d98c8a09dda6efa8112ef2e6c82817
```
