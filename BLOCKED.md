# BLOCKED: body_push.sh exit 4 (REFUSED CARRY-LANDED)

Code head: 548c667a37077396e6131fd6f7e36571b69eab77 on refs/heads/handoff/r11-options-flow-4324-mm2 (merge of origin/main edecd2c82e into 328507e2f0; scoped prepr rc=0).
Refused body kept at handoff-wip/r11-options-flow-4324-mm2-body ae4f383a6a.

Command: bash tools/audit/seat/body_push.sh r11-options-flow-4324-mm2 BODY.md
```
review-packet handoff: no group at 548c667a3707, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item 6c90ea4a: not in its brief or carries: '- Card and setup screenshots in `docs/img/card/` and `docs/img/setup/` that show the old first menu '
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-options-flow-4324-mm2-body ae4f383a6af74857c55bb2d7fdbe3c78a7556a0b
```

The carry lands on the roster this seat may not write: fold the screenshot carry (Carry: R11-OPTIONS-FLOW-CONSOLIDATION, pending orchestrator ruling) and re-run body_push.sh.

Addendum: `PYTHONPATH=tests/hastub python3 tests/entities.py` at 548c667a37, run unbounded after the BLOCKED push: rc=0, `ALL 3211 ENTITY CHECKS PASSED`. The kept body says it exceeded the 900 s bound; the relay may replace that sentence with this result.
