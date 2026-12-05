BLOCKED: body_push.sh exit 4, REFUSED CARRY-LANDED (the carry lands on the roster this seat may not write; the relay folds it and re-runs body_push.sh).

Code head: 6a9531af7f41dcf4e9165a167b4139c2030f9613, pushed to refs/heads/handoff/r11-ci-mutation-budget.
Body: kept at refs/heads/handoff-wip/r11-ci-mutation-budget-body f586f05fce3ffea62b2d8658747baa34fe2d9f4e.

Command: bash tools/audit/seat/body_push.sh r11-ci-mutation-budget <body>/BODY.md

Last lines:
```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-CI-MUTATION-BUDGET at 6a9531af7f41, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 161aaefe: not in its brief or carries: '- The drain push does not re-record `max_unpinned_sites` down: `drain_write_set_problems` and `drain'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-ci-mutation-budget-body f586f05fce3ffea62b2d8658747baa34fe2d9f4e
exit=4
```

The carry to fold (R11-MUTATION-SURVIVOR-ROUTING): the drain push (mutation-ledger-push) does not re-record max_unpinned_sites down, because widening the ledger writer's grant (drain_write_set_problems / drain_push_problems, decision 0011 amendment) to tests/mutation_budgets.json is a contract change, pending owner confirmation. Until then pin batches re-record with python3 tests/mutation_table.py --record-total; a stale-high cap is looser, never wrong.
