# BLOCKED: body_push CARRY-LANDED (relay folds the carry and re-runs body_push.sh)

Code head 3015aeed95dccfd85e072ec34d27a773d3195c35 is on refs/heads/handoff/r11-mutpin-sysid (prepr scoped rc=0). Body kept at handoff-wip/r11-mutpin-sysid-body (d74e9a98).

Refusing command: bash tools/audit/seat/body_push.sh r11-mutpin-sysid BODY.md

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-MUTPIN-sysid at 3015aeed95dc, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 67e826d0: not in its brief or carries: '- The ledger holds one disposition per anchor, but `pin_reverification` re-drives per site. On the s'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutpin-sysid-body d74e9a9817baf570f20dee408a67f04011090eb4
exit=4
```
