# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head pushed to refs/heads/handoff/r11-ai-setup-assistant-p3 at d635df79d6834db2bb07f8b1e48809ae677bcd65 (prepr scoped rc=0 at that head).
Refused body kept at refs/heads/handoff-wip/r11-ai-setup-assistant-p3-body (body_push's own push).
The carry lands on R11-OPTIONS-FLOW-CONSOLIDATION's brief (roster this seat may not write); the relay folds it and re-runs body_push.sh.

Command: bash tools/audit/seat/body_push.sh r11-ai-setup-assistant-p3 <BODY.md>

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-AI-SETUP-ASSISTANT-P3 at d635df79d683, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item 632d40ca: not in its brief or carries: '- design/r11-options-flow-consolidation re-homes the options assistant page; whichever merges second'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-ai-setup-assistant-p3-body 10cffecc4ccc72bfb48d69f851b178c30417cd3a
exit=4
```
