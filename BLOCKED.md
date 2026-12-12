Seat: fixer-r11-nightly-slow-lane-4183-coldrank-p2. Code head 1bdae0152aaf8304ae877282244715a88d276076, pushed to handoff/r11-nightly-slow-lane-4183-coldrank-p2. It builds orchestrator ruling 2026-12-12 14:02Z (inbox message 3). `tools/pr/prepr.sh` scoped (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) is clean on the body: rc=0. The body is kept at handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2-body 16d52b036f.

Stop: body_push.sh exited 4 (REFUSED CARRY-LANDED). Two carries land on the roster this seat may not write. Both are the approved design's own carries (design.md:116 and :122 at 5c457b70), which the brief leaves to the _co_optimize seam. zero-power-builds is already the roster's R11-NIGHTLY-COLD-RANK carry 6 by text, but not by this body item's id.

Command: bash tools/audit/seat/body_push.sh r11-nightly-slow-lane-4183-coldrank-p2 BODY.md
Last lines:
CARRY-MISSING R11-NIGHTLY-COLD-RANK body item a6bf4aff: not in its brief or carries: '- zero-power-builds (design.md:116 at `5c457b70`; roster carry 6), not built here: the descended arm'
CARRY-MISSING R11-NIGHTLY-COLD-RANK body item e719aee9: not in its brief or carries: "- clamped-noncoil-pricing (design.md:122 at `5c457b70`), the same seam's item, not built here: on a "
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2-body 16d52b036f238f8bffcf36a90666613d0987a355
