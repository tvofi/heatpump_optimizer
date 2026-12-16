# BLOCKED: body_push.sh exit 4 (REFUSED CARRY-LANDED)

Code head: 77cb0cf5830dcd79d375458fbfb60887625f6fc6, pushed to refs/heads/handoff/r11-ai-setup-assistant-p2-4314-r1-1216; scoped prepr clean at it (PRE-PR rc=0).
Refused body kept at refs/heads/handoff-wip/r11-ai-setup-assistant-p2-4314-r1-1216-body (8fa0446384).
The three carries are the PR's pre-existing ## Forward-carry items (Carry 0, 1, 2, group R11-AI-SETUP-ASSISTANT-P2); this seat added none. Per the brief, the relay folds them onto the roster and re-runs body_push.sh.

Refusing command: bash tools/audit/seat/body_push.sh r11-ai-setup-assistant-p2-4314-r1-1216 <BODY.md>

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 77cb0cf5830d, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-AI-SETUP-ASSISTANT-P2 body item cab1a2b5: not in its brief or carries: '- Carry 0, `DiagnosisReport` numeric fields in the brief path table: `_BRIEF_PATH_TABLE` in `assista'
CARRY-MISSING R11-AI-SETUP-ASSISTANT-P2 body item edb645fa: not in its brief or carries: '- Carry 1, `flow_curve_cop_enabled` behind a throttling valve on the building page save: refused by '
CARRY-MISSING R11-AI-SETUP-ASSISTANT-P2 body item f2bbcd2e: not in its brief or carries: '- Carry 2, the token and model-size guidance in `docs/setup.md` and `docs/configuration.md` opens "A'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-ai-setup-assistant-p2-4314-r1-1216-body 8fa0446384fbb711c1a861fdca5f0d8ae9d3e71a
rc=4
```
