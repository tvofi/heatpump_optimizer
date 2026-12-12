# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-outside-dhw-evidence, part 1 (docs) of R11-OUTSIDE-DHW-EVIDENCE.
Code head: 01f0bad86a373574ea0c0858000171bd7181e928, pushed to refs/heads/handoff/r11-outside-dhw-evidence.
prepr.sh clean at that head (PREPR_SKIP_CLOSURES=1, then PREPR_SKIP_CODE=1 after a body-only repair), rc=0.
Refused body kept at refs/heads/handoff-wip/r11-outside-dhw-evidence-body 1ecbe56edc5d515c3f1b2e86434a498d0475b903.

Command: `bash tools/audit/seat/body_push.sh r11-outside-dhw-evidence <BODY.md>`

```
review-packet handoff: R11-OUTSIDE-DHW-EVIDENCE at 01f0bad86a37, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-DHW-EVIDENCE body item 8524d686: not in its brief or carries: "- `dev/programme/rosters/wave-r11-groups.json` (the group's own roster entry): part 2 of this group "
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

The carry is the approved design's part 2 (design.md at 49fe4a3176, section 7: the code in duty_ledger.py, pump_arbiter._observe, inputs.py, tests/block_duty.py, and its update of the echo caveat in the new docs section). For the relay to fold into the group's roster entry, then re-run body_push.sh against the kept body.
