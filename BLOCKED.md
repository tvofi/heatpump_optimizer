# BLOCKED: r11-d12-cause-language-policy-4222-dest

Stop by the brief's CARRY-LANDED rule: `body_push.sh` exited 4. The carry lands on the round roster, which this seat may not write; the relay folds it and re-runs body_push.sh.

Code head (unchanged, no code edit): `ea271c3ca0c3441bf8c6bf2daa6fa1670655cc54`, pushed to refs/heads/handoff/r11-d12-cause-language-policy-4222-dest.
Repaired body: refs/heads/handoff-wip/r11-d12-cause-language-policy-4222-dest-body (the refused body body_push.sh kept, e4e795978a).

Refusing command: `bash tools/audit/seat/body_push.sh r11-d12-cause-language-policy-4222-dest BODY.md`, rc 4, last lines:

```
review-packet handoff: no group at ea271c3ca0c3, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-SEAM-MODE-LABEL-SPLICE body item 720c1c69: not in its brief or carries: '- `supply_hold.py` passes `pump_mode.ModeCapability.label`, a hard-coded English name (`pump_mode.py'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

Checks run at ea271c3c with the repaired body:
- `python3 tools/audit/carry_audit.py check --body BODY.md --branch fix/r11-d12-cause-language-policy` (roster at origin/handoff/audit-r11-roster 7c41afb784): rc 0, `CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)`.
- `node tools/policy/policy_lint.mjs --pr-body BODY.md`: rc 0, `PR-BODY: 0 error(s)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`: rc 0, `PRE-PR: ea271c3ca0c3 ... rc=0 elapsed=175s`.
