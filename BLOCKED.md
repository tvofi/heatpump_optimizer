Blocked: body_push REFUSED CARRY-LANDED (exit 4); the relay folds the carry and re-runs body_push.sh.

Code tip: handoff/r11-dx0-mirror-current-4193-mutvac2 = cabaf17bd944d6b693a06bdfdde78e82eed43f6a
Body: handoff-wip/r11-dx0-mirror-current-4193-mutvac2-body (refused body kept)

Command: bash tools/audit/seat/body_push.sh r11-dx0-mirror-current-4193-mutvac2 BODY.md
```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at cabaf17bd944, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-DX0-MIRROR-CURRENT body item 9d76c7f8: not in its brief or carries: "fixer-own-seam: contradiction: fixer.md builds a finding in the group's own seam in its PR, and this"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-dx0-mirror-current-4193-mutvac2-body 6f1654d8c08e2320e14306dd140736ffc500525f
```
