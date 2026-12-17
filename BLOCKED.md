BLOCKED: body_push refused CARRY-LANDED (exit 4); the carry lands on the roster this seat may not write.

Code head d9dd6098259f89bf8b5c1e530ae8a450b1306260 is pushed to refs/heads/handoff/r11-owner-setup-process-view-p1-mm-1217 (origin/main d42a3b3010 merged in, scoped prepr rc 0, PR-BODY 0 errors, CARRY-AUDIT 8 routed). The refused body is kept at handoff-wip/r11-owner-setup-process-view-p1-mm-1217-body ec564cea8bf7c1b8ee0b9d8419bf75b5631afdee.

Refusing command: bash tools/audit/seat/body_push.sh r11-owner-setup-process-view-p1-mm-1217 BODY.md
Last lines:
review-packet handoff: no group at d9dd6098259f, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-SETUP-PROCESS-VIEW body item 93ed3cfb: not in its brief or carries: '- Carry 2 (from #4321, item e8d8bad2, ten roles unpublished for `_FANOUT`): not built in P1, which p'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED

Note: handoff/audit-r11-roster (wave-r11-groups.json) holds #4321's item e8d8bad2 addressed to R11-OWNER-SETUP-PROCESS-VIEW, but not this body's re-carry of it to P2 (item 93ed3cfb). Fold 93ed3cfb, then re-run body_push.sh with the refused body.
