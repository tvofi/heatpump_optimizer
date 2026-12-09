# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Code head handed off: a420f1ef83c69569ef6bb46c833e32bf0a9052b7 on refs/heads/handoff/r11-owner-wood-cost-saving-4067-conflict (merge of origin/main 14c9247afee4 into f1c73a52; tests/features_surface.py conflict resolved by keeping both sections). Scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 at that head with the body below.
Refused body kept at refs/heads/handoff-wip/r11-owner-wood-cost-saving-4067-conflict-body a1c2b14feb0ac97c5a5d65ca734d7197b89bb008.

The carry lands on the roster, which this seat may not write. The relay folds it and re-runs body_push.sh.

Refusing command: `bash tools/audit/seat/body_push.sh r11-owner-wood-cost-saving-4067-conflict <BODY.md>`

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at a420f1ef83c6, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P4 body item 733abed6: not in its brief or carries: '- R11-OUTSIDE-HYBRID-SOURCE part 4 plugs into this interface: - Its planned heat enters `_planned_fu'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-wood-cost-saving-4067-conflict-body a1c2b14feb0ac97c5a5d65ca734d7197b89bb008
```
