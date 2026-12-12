# BLOCKED: body_push.sh REFUSED CARRY-LANDED (relay folds the carry)

Code handed off: refs/heads/handoff/r11-outside-dhw-evidence-p2-4258-duty = 63d10c0a6b68efed5d7ec3aff11146cf0ad6f893
(clean scoped prepr at that head: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`, rc=0).
Refused body kept at: refs/heads/handoff-wip/r11-outside-dhw-evidence-p2-4258-duty-body 0ddb203d779c37839faa52bbd5c62ab644c559c9

Refusing command: `bash tools/audit/seat/body_push.sh r11-outside-dhw-evidence-p2-4258-duty BODY.md`, last lines:

```
review-packet handoff: no group at 63d10c0a6b68, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-DHW-EVIDENCE-P2 body item 886c2ffb: not in its brief or carries: "- `heat_energy.HeatEnergy.observe_mode` (`heat_energy.py:472`) and the flow meter's duty (`flow_mete"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

The carry (brief step 5, the reviewer's out-of-scope finding plus `flow_meter.py:307`) is routed
`Carry: R11-OUTSIDE-DHW-EVIDENCE-P2`, pending an orchestrator ruling. The first target, `R11-SEAM-learners`
(the group listing `heat_energy.py`), reads `resume.stage done` on origin/handoff/audit-r11-roster ac543e0a49.
`carry_audit.py check --pr-group R11-OUTSIDE-DHW-EVIDENCE-P2` names `valid targets: none live after
R11-OUTSIDE-DHW-EVIDENCE-P2`. The relay folds it, either into a new group (`roster_edit.py append-group`) or
into this group's carries, then re-runs body_push.sh with the refused body above.
