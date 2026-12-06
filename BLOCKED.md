# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-mutation-survivor-routing-4130-repair. The code head is pushed to
refs/heads/handoff/r11-mutation-survivor-routing-4130-repair at
529eab515ee7177937a27c6499783ee5f3778ee0. Its scoped prepr
(`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`) ended with
rc=0. The refused body is kept at
handoff-wip/r11-mutation-survivor-routing-4130-repair-body 9efd0063.

Refusing command: `bash tools/audit/seat/body_push.sh r11-mutation-survivor-routing-4130-repair <BODY.md>`

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 529eab515ee7, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 7626d9db: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutation-survivor-routing-4130-repair-body 9efd0063a1b767ec0186af2fe68d97acf17680c7
```

The relay folds the `## Forward-carry` item 7626d9db onto the roster and then
re-runs body_push.sh.

The repair delta from 41603df5, the head the last verdict read:
- d96db41c merges origin/main 0718b3c6, which includes #4119.
- 0880fa88 changes tests/closure.py: tests/mutation_survivors.json leaves INERT, and tools/audit/check_scopes.py and tools/audit/enumerate.py join INERT_EXCEPT. This PR's own routing checks read all three.
- 0480ef6e routes in tests/mutation_survivors.json, changing only owner lines: the 24 rows main added get owners, and 25 rows go to the live MUTPIN groups that now name them.
- 089d4a96 re-derives tests/closures.json with `derive_closures.sh --single tests/entities.py`.
- 529eab51 merges origin/main 66f542ec. It resolves the survivor-record conflict, where frontend's pin retired one row.
