# BLOCKED: body_push.sh exit 4, REFUSED CARRY-LANDED

Refusing command: `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3a-4249-repair BODY.md` (rc=4).

Code handoff pushed: refs/heads/handoff/r11-outside-hybrid-source-p3a-4249-repair = 5b127c80928bb9558b9b4eed02a237430571dffd (clean scoped prepr rc=0 at that head).
Body kept by body_push at handoff-wip/r11-outside-hybrid-source-p3a-4249-repair-body e0b0683e7e05227b4e7881ea8a04efdaccc0dc66.

The carry to land on the roster (the reviewer's residual from 6ddcc2e63f verdict.md, routed to the group): body item 99e30e0d, Carry: R11-OUTSIDE-HYBRID-SOURCE-P3.

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 5b127c80928b, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P3 body item 99e30e0d: not in its brief or carries: "- Residual: the verdict's equivalent mutants at this part — `availability_reason` checking stale aft"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p3a-4249-repair-body e0b0683e7e05227b4e7881ea8a04efdaccc0dc66
```
