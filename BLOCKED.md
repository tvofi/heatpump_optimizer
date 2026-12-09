# BLOCKED: body_push REFUSED CARRY-LANDED

Code head pushed to handoff/r11-d12-no-indoor-house-4120-conflict at cb3d50fdf12ba590d31a9508de4be0bbf52e3591 (origin/main 436c55a491 merged into 0329292f with the merge drivers; `tests/structure.py` PASSED, module_excess_loc 21478 <= 21478; scoped prepr rc=0). Body kept at handoff-wip/r11-d12-no-indoor-house-4120-conflict-body 1ef59123e99d3bc5b940ee0da5ca4360628e1b19. The missing carry is the live body's inherited Carry 0 line, not added by this seat; it lands on the roster this seat may not write.

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at cb3d50fdf12b, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-no-indoor-house body item bb1d93cc: not in its brief or carries: "- Carry 0: this group's entry in `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-no-indoor-house-4120-conflict-body 1ef59123e99d3bc5b940ee0da5ca4360628e1b19
```
