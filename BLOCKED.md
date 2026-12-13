# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-outside-hybrid-source-p3b-4273-d12. Code handed off: refs/heads/handoff/r11-outside-hybrid-source-p3b-4273-d12 = b0cb797fe316818fec0c76ed73d5bcaec15503df (descendant of afbf95c9df; one commit, tests/features_model.py only). Scoped prepr rc=0 at that head. The body is kept at handoff-wip/r11-outside-hybrid-source-p3b-4273-d12-body c68f41e60c; the relay folds the carry and re-runs body_push.sh.

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3b-4273-d12 BODY.md

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at b0cb797fe316, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P3C body item 9cdf6c3d: not in its brief or carries: "- Review a0466dec's residual: a stored mode on a layout D7 refuses, with the switch enabled and the "
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p3b-4273-d12-body c68f41e60cd2feb30f7926aec0af20ee0ac2522f
exit=4
```
