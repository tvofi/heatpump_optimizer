# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-mutpin-optimizer. Code head `e4ede30b9ad129b56224e1b128b29f27b8fa4058` is on
`refs/heads/handoff/r11-mutpin-optimizer`; the refused body is kept at
`refs/heads/handoff-wip/r11-mutpin-optimizer-body` (e84b1b1cb07702d1cb5472c67bffc5396e0cb45e).
`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <body>` was clean at that head (rc=0).
The carry lands on the round roster, which this seat may not write: the relay folds it and re-runs
body_push.sh.

Refusing command: `bash tools/audit/seat/body_push.sh r11-mutpin-optimizer <BODY.md>`

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-MUTPIN-optimizer at e4ede30b9ad1, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 55e1d0f5: not in its brief or carries: "- mutation-table-const-literal: unenforced: the CONST operator's `_NUM` pattern (`-?\\d+\\.?\\d*`) doub"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutpin-optimizer-body e84b1b1cb07702d1cb5472c67bffc5396e0cb45e
```

The carry (the body's `## Friction` line, destination R11-MUTATION-SURVIVOR-ROUTING): the CONST
operator's `_NUM` pattern doubles only a literal's leading digits, so 3 of the tree's 310 CONST
inventory mutants do not compile (rule: `compile()` each `mutation_table.py --list CONST` mutant
line): `fault_log.py` REGISTER_MAX (0xFFFFFFFF), `modbus_prefill.py` _DAY_BITS (0b1111111), and
`optimizer.py` _LBFGSB_RESTART_KEEP_REL (2e-5 -> `4e-05e-5`). The drain box recorded the
optimizer.py one alive; this PR's merge-base run of tests/guard_pins.py reads it killed.
