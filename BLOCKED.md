# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head: e6d75d77a81ace7b7262b0d697c2e49dc44bc0cb, pushed to refs/heads/handoff/r11-ci-mutation-budget-4138-budget (max_unpinned_sites 945 -> 779, measured at 7f164b6dcb; scoped prepr rc=0 at e6d75d77a8).
Body: refused body kept at refs/heads/handoff-wip/r11-ci-mutation-budget-4138-budget-body.

Refusing command: bash tools/audit/seat/body_push.sh r11-ci-mutation-budget-4138-budget <BODY.md>

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at e6d75d77a81a, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-CI-MUTATION-BUDGET body item eeb88ae7: not in its brief or carries: '- The hand mutant `_resolve` dropping `f"{stem}/__init__.py"` (tools/ci/nightly_gate.py, the import-'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-ci-mutation-budget-4138-budget-body 16be9a7c05549c3d35b2439367b8171c61d9f360
exit=4
```

The carry is verdict/4138's Findings item (the _resolve __init__.py survivor), kept with Carry: R11-CI-MUTATION-BUDGET as the reviewer wrote it; it lands on the round roster, which this seat may not write. The relay folds it and re-runs body_push.sh.
