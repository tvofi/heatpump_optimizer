Question: have the three CARRY-LANDED carries (R11-DOCS-SUPPORTED-INSTALLS-LEVELS items 75f36180 and 6dd5011d, R11-D12-tank-ambient-entity item b9616ad9) been landed on the round r11 roster so body_push.sh can be re-run on body 150f3516? This seat may not write the roster.

Re-fire 2026-12-06: the seat did not re-run body_push.sh (the session refused it); the code head f2c0f046 and body 150f3516 are unchanged.

BLOCKED: body_push.sh exit 4, REFUSED CARRY-LANDED: three carries land on the round roster, which this seat may not write. The relay folds them and re-runs body_push.sh.

Command: bash tools/audit/seat/body_push.sh r11-d12-tank-ambient-entity <BODY.md>

Code: handoff/r11-d12-tank-ambient-entity at f2c0f0466c7371b0153d8010550be2e5fbc831e9 (prepr.sh rc=0, PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1). Body: kept at handoff-wip/r11-d12-tank-ambient-entity-body 150f3516fa0cf9fbf3cb223fe558c8cd62515a6b.

Last lines:

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-D12-tank-ambient-entity at f2c0f0466c73, 2 live, 2 dispatched carries, 0 refused
CARRY-MISSING R11-DOCS-SUPPORTED-INSTALLS-LEVELS body item 75f36180: not in its brief or carries: '- Carry 0, installs table row for the probe (body item b1c9c37d): the supported-installs registry (`'
CARRY-MISSING R11-DOCS-SUPPORTED-INSTALLS-LEVELS body item 6dd5011d: not in its brief or carries: '- Carry 1, tank standing loss by surroundings (body item eee44c8d): enters only citing a production '
CARRY-MISSING R11-D12-tank-ambient-entity body item b9616ad9: not in its brief or carries: '- A forecast-following buffer room: an outdoor buffer could follow the outdoor forecast per plan ste'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-tank-ambient-entity-body 150f3516fa0cf9fbf3cb223fe558c8cd62515a6b
```
