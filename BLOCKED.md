# BLOCKED: r11-d12-no-indoor-lower-floor (fixer), body_push CARRY-LANDED

Code head f4e3c4b13557c69c4ba3d2d5f671940f3820b79f is pushed to refs/heads/handoff/r11-d12-no-indoor-lower-floor; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` is clean there (rc=0). The body is kept at refs/heads/handoff-wip/r11-d12-no-indoor-lower-floor-body 2fb8e9bc63c27411c503a22937113bb089da390d.

Refusing command: `bash tools/audit/seat/body_push.sh r11-d12-no-indoor-lower-floor BODY.md` (exit 4). Its last lines:

```
review-packet handoff: R11-D12-no-indoor-lower-floor at f4e3c4b13557, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-no-indoor-lower-floor body item 9d280c72: not in its brief or carries: '- Lead measured, holds, not built here: with the indoor entity mapped and no lower-floor sensor on a'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-no-indoor-lower-floor-body 2fb8e9bc63c27411c503a22937113bb089da390d
```

The carry is the body's `## Forward-carry` item: the brief's unverified lead (two zones, indoor mapped, no lower-floor sensor: `house_heat_loss_scale` drifts to 0.8138 / 0.8104 / 0.8086 at P=1.15 / 1.29 / 1.43, null 0.9998 / 1.0000 / 1.0000) measured and holding. Its fix is not a gate on `learner_room_unread`, so by the brief it routes to a designer before building; it is written `Carry: R11-D12-no-indoor-lower-floor (pending orchestrator ruling: designer routing)`. The relay folds it onto the roster (or names a designer group) and re-runs body_push.sh.
