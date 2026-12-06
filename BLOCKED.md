# BLOCKED: body_push REFUSED CARRY-LANDED (fixer-r11-d12-tank-ambient-entity-4154-conflict)

Refusing command: `bash tools/audit/seat/body_push.sh r11-d12-tank-ambient-entity-4154-conflict <BODY.md>` (exit 4).

Code head: ec8b3262c466a2e5f7edc1e2a2b217d7edf538d6 (merge of 1cef92f1f5, then of origin/main 0dca3ae40a; resolved tests/features_inputs.py and tests/golden/claimed_drift.txt by hand), pushed to refs/heads/handoff/r11-d12-tank-ambient-entity-4154-conflict. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` rc=0 at that head. The refused body is kept at handoff-wip/r11-d12-tank-ambient-entity-4154-conflict-body a64523513c630843a5fdfaead80002ec87b84059. The two forward-carries were re-pointed from R11-DOCS-SUPPORTED-INSTALLS-LEVELS to R11-DOCS-SCREENSHOTS because prepr's carry audit reads the former as absorbed into the latter. They are not yet on R11-DOCS-SCREENSHOTS' brief or carries; the relay folds them and re-runs body_push.sh.

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at ec8b3262c466, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-DOCS-SCREENSHOTS body item 1af37daf: not in its brief or carries: '- Carry 0, installs table row for the probe (body item b1c9c37d): the supported-installs registry (`'
CARRY-MISSING R11-DOCS-SCREENSHOTS body item 296550d7: not in its brief or carries: '- Carry 1, tank standing loss by surroundings (body item eee44c8d): enters only citing a production '
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-tank-ambient-entity-4154-conflict-body a64523513c630843a5fdfaead80002ec87b84059
exit=4
```
