# BLOCKED: body_push CARRY-LANDED (exit 4)

Code handed off: refs/heads/handoff/r11-docs-supported-installs = 41b76d6de445b16306dcba7a98a8436aae692fe2
(prepr scoped, PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1: rc=0 at 41b76d6de445).
Body kept by body_push at handoff-wip/r11-docs-supported-installs-body 83a7d4bfc588156c4e8c596f65d62b530eae74ce.

Refusing command:

    bash tools/audit/seat/body_push.sh r11-docs-supported-installs <scratch>/fixer-r11-docs-supported-installs/BODY.md

Last lines:

    review-packet handoff: R11-DOCS-SUPPORTED-INSTALLS at 41b76d6de445, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-D12-tank-ambient-entity body item b1c9c37d: not in its brief or carries: '- Verdict note 2 (the per-step tank-surroundings gate): the row is not in the table, its predicate u'
    CARRY-MISSING R11-OWNER-WOOD-COST-SAVING body item 3ee8a4f0: not in its brief or carries: '- Design Carry 3: a group that merges after this one and moves a gate the table renders reddens `che'
    CARRY-MISSING R11-D12-tank-ambient body item eee44c8d: not in its brief or carries: '- The same for the standing-loss row: when R11-D12-tank-ambient\'s option lands, a row "Tank standing'
    CARRY-MISSING R11-SEAM-docs body item d28e5b31: not in its brief or carries: "- Round-end regeneration (design §8 (4) is the LEVELS group's): the round-end docs pass re-runs `--m"
    CARRY-LANDED: 4 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-docs-supported-installs-body 83a7d4bfc588156c4e8c596f65d62b530eae74ce
    exit 4

The four carries land on the round's roster (handoff/audit-r11-roster), which this seat may not write; the relay folds them and re-runs body_push.sh.
