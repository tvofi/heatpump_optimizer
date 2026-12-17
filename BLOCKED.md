BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4). The relay folds the carry and re-runs body_push.sh.

Code: handoff/r11-docs-truth-audit-4328-mm-1217 at e6953d4ca26dc5a27fed04b095d33c39b572f2a5 (merge of origin/main 99d5cea938 into 8f60f0ab1b, plus two repairs); scoped prepr rc=0 at that head.
Body: kept at handoff-wip/r11-docs-truth-audit-4328-mm-1217-body 669ac90b5c2fcc35a8e5c201c5364ce11a4460c0.

Command: bash tools/audit/seat/body_push.sh r11-docs-truth-audit-4328-mm-1217 <BODY.md>
Last lines:
review-packet handoff: no group at e6953d4ca26d, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-DOCS-TRUTH-AUDIT body item d4dc0a54: not in its brief or carries: '- Carry 0 (item e428384f, the screenshot refresh carried from r11-options-flow-consolidation): `docs'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
