# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Code is complete at `fc5697e61975c44a12819c817c8c21500bf03cb1`, pushed to refs/heads/handoff/r11-options-flow-consolidation-4324-mm2-1217. Scoped `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` rc=0 at that head. The body is kept at refs/heads/handoff-wip/r11-options-flow-consolidation-4324-mm2-1217-body (49a2e0af83). Per the brief, the relay folds the carries on the roster and re-runs body_push.sh.

Refusing command: `bash tools/audit/seat/body_push.sh r11-options-flow-consolidation-4324-mm2-1217 BODY.md`

```
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item 1ff25902: not in its brief or carries: "- Received from #4325's merge verdict (`refs/heads/probe/rev-4325-8d05bab9` `3fbd6a7507`): an AI Tas"
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item ef7ce3f0: not in its brief or carries: '- From R11-OWNER-TOPOLOGY-ROLE-SLOTS (orchestrator NOTE 1): no mixing-valve position feedback option'
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item cb32429b: not in its brief or carries: '- Carry 0 (roster, from R11-OWNER-TOPOLOGY-ROLE-SLOTS body item 8c0e5004): 17 of 21 earlier slots ac'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-options-flow-consolidation-4324-mm2-1217-body 49a2e0af83281bd29fb9b3f0d4c27fc53b759b8f
```

The three items, all under `## Forward-carry` with `Carry: R11-OPTIONS-FLOW-CONSOLIDATION`:
- 1ff25902: the #4325 merge-verdict carry, received and built here (019465be49).
- ef7ce3f0, cb32429b: inherited from the -cf- body as `Carry: R11-OWNER-TOPOLOGY-ROLE-SLOTS`, which prepr's carry audit refused (BAD-DEST: that group is carries-open; `carry_audit.py check --pr-group R11-OPTIONS-FLOW-CONSOLIDATION` lists no live group after this one), so they are rerouted to this group, pending an orchestrator ruling on their destination.
