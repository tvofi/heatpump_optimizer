# BLOCKED: R11-CARRY-TICK-OWED part 1 (carries 0-4) -- body_push REFUSED CARRY-LANDED

The machinery-ratchet question is answered (inherited from main; PR #4012's re-anchor clears it), and BODY.md `## Red checks` now names that step as inherited.
Code head c733eabefd2b8135480239dcbd10bb2b8d69a131 is pushed to handoff/r11-carry-tick-owed. The refused body is kept at handoff-wip/r11-carry-tick-owed-body d2d1f60894f94da6fbcfb03d22eea9cafa22d2a7 (and as BODY.md here).

`bash tools/audit/seat/body_push.sh r11-carry-tick-owed BODY.md` exited 4:

```
review-packet handoff: R11-CARRY-TICK-OWED at c733eabefd2b, 12 live, 5 dispatched carries, 0 refused
CARRY-MISSING R11-CARRY-TICK-OWED body item 972f001c: not in its brief or carries: "- The tick's `wc -l` stands at 6159 against 6140 at base after part 1. Part 2 owes the decrease that"
CARRY-MISSING R11-CARRY-TICK-OWED body item 7d584d1a: not in its brief or carries: '- `orphans` now reads the roster when a ref is stranded. With the roster unreadable, REPLAN prints t'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

The two carries land on the roster this seat may not write; the relay folds them and re-runs body_push.sh.
