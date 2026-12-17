# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head: 98926de9a906f380685f9a65f31f3d79536646e0, pushed to refs/heads/handoff/r11-outside-wood-masonry-heater-4301-mm3-1217 (prepr scoped rc=0).
Refused body kept at refs/heads/handoff-wip/r11-outside-wood-masonry-heater-4301-mm3-1217-body.

Command: bash tools/audit/seat/body_push.sh r11-outside-wood-masonry-heater-4301-mm3-1217 <seat>/BODY.md

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 98926de9a906, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-WOOD-MASONRY-HEATER body item 6890b437: not in its brief or carries: '- Owner order 2026-12-15 (every optional entity role published as a `setup_topology` slot): the six '
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-wood-masonry-heater-4301-mm3-1217-body 285b5db5079aa8c14a7af2bea56fffef8cfae94a
```

The carry is the body's Forward-carry line on the owner order of 2026-12-15 (six room-source roles registered unpublished in tests/entities.py, publication left to #4244 part 2). The relay folds it into R11-OUTSIDE-WOOD-MASONRY-HEATER and re-runs body_push.sh.
