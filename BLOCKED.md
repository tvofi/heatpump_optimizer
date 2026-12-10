# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Code head 120dba8670f5576b137349d1ad6024b34018977a is pushed to handoff/r11-d12-no-indoor-lower-floor-4216-block: `tests/features_frozen_budgets.json` lines 106371 -> 106372 (re-record down against origin/main cap 106383). features_freeze.py --check HOLDS; tests/entities.py ALL 2933 PASSED (4 freeze rows FAILED at eb8cb70fc1, the null control); structure.py PASSED; scoped prepr rc=0 at 120dba8670f5576b137349d1ad6024b34018977a.

The relay folds the carry below onto the round roster and re-runs:
`bash tools/audit/seat/body_push.sh r11-d12-no-indoor-lower-floor-4216-block <BODY.md>`, BODY.md at handoff-wip/r11-d12-no-indoor-lower-floor-4216-block-body.

Command: `bash tools/audit/seat/body_push.sh r11-d12-no-indoor-lower-floor-4216-block BODY.md`

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 120dba8670f5, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-no-indoor-lower-floor body item 0fe76457: not in its brief or carries: '- Carry 0 (roster item 9d280c72, landed on the roster from this body; not built here): Lead measured'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-no-indoor-lower-floor-4216-block-body a669baef7cee4527a2e143230bc853853f5d5e97
exit=4
```
