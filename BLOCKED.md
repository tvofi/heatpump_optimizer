# BLOCKED

Code head 91a3af776989c9a0d7bd837e2ac8f218dd92a227 is at refs/heads/handoff/r11-dispatch-stop-text (prepr.sh rc=0 at that head). body_push.sh exited 4; its output:

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-DISPATCH-STOP-TEXT at 91a3af776989, 7 live, 7 dispatched carries, 0 refused
CARRY-MISSING R11-CARRY-TICK-OWED-P2 body item 251cbb09: not in its brief or carries: "- `dev/programme/rosters/wave-r11-groups.json`, group R11-CARRY-TICK-OWED-P2's brief (it shares `clo"
CARRY-MISSING R11-CARRY-TICK-OWED-P2 body item 96a764e5: not in its brief or carries: '- `dev/programme/rosters/wave-r11-groups.json`, the same brief: Carry 5 and Carry 6 (design D (vi), '
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-dispatch-stop-text-body 62aa0dd63522f5358519795a58457e5738598b83
```
