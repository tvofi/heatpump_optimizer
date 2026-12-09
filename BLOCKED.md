Stop: body_push.sh exits 4, REFUSED CARRY-LANDED. Per the dispatch brief, the relay folds the carries and re-runs body_push.sh.

Seat fixer-r11-reintake-dhw-seeds-4174-d09, PR #4174. Code tip 3367e9cef8d48e960f97078186b501dbe02dd4d0 on refs/heads/handoff/r11-reintake-dhw-seeds-4174-d09. It holds #4174's head 47c0e93392 plus one commit, the r3 option 3 cut: production and every test, stress, budget, claim and pin file are byte-identical to merge base c9ec8f16b5. Only the sweep harness (docstring corrected), its closures line and the delivery row remain.
Body: refused body kept at handoff-wip/r11-reintake-dhw-seeds-4174-d09-body 4bd175b6e1. It passed `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: `PRE-PR: 3367e9cef8d48e960f97078186b501dbe02dd4d0 00000000000000000 rc=0`. Vacuous probe: `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

Refusing command: `bash tools/audit/seat/body_push.sh r11-reintake-dhw-seeds-4174-d09 BODY.md`. Its output:

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 3367e9cef8d4, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-REINTAKE-dhw-seeds body item ab537623: not in its brief or carries: "- D0-s1-01 stays open at main's five-start set. Finder cells at main, Haswell: winter_typical gap +0"
CARRY-MISSING R11-REINTAKE-dhw-seeds body item 183dcc92: not in its brief or carries: '- The flat-fee finding: the fee solve finds a lower-objective basin than the no-fee solve, a propert'
CARRY-MISSING R11-REINTAKE-dhw-seeds body item dd9d2161: not in its brief or carries: '- The `warm` residual at winter_moderate and the coordinator.py summer_negative/coord_all_features +'
CARRY-MISSING R11-REINTAKE-dhw-seeds body item d5019e2a: not in its brief or carries: '- `ruling-reading`: `unclear`: the ruling says "the seed set closes at FIVE starts (the r3 option 3 '
CARRY-LANDED: 4 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-reintake-dhw-seeds-4174-d09-body 4bd175b6e123f1c9154eab41301bb41d6e6e2d92
```

Each carry is `Carry: R11-REINTAKE-dhw-seeds`, pending orchestrator routing. No live roster group owns optimizer.py's multi-start solve: R11-MUTPIN-optimizer is mutation pins, and R11-D12-clamped-floor is clamped-install residuals. One item asks the orchestrator to confirm that "the r3 option 3 cut" means main's five-start set, not variant m.
