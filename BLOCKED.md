# BLOCKED: body_push CARRY-LANDED (fixer-r11-owner-topology-4321-hh-1217)

Code is handed off: refs/heads/handoff/r11-owner-topology-4321-hh-1217 = ed27743c8e309740dc9821f48f4727f088d3b862
(scoped prepr rc=0, harness_headers 112/112, structure ok, entities 3120/3120, golden no unclaimed drift).
The refused body is kept at handoff-wip/r11-owner-topology-4321-hh-1217-body 3c4b0237ed83d0bff9f92c1ea59572d87c10a3b4.

Refusing command: bash tools/audit/seat/body_push.sh r11-owner-topology-4321-hh-1217 BODY.md  (exit 4)
Last lines:

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at ed27743c8e30, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item dc8bdb95: not in its brief or carries: "- No mixing-valve position feedback key exists. The owner's dashboard maps the snake-case form of mi"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-topology-4321-hh-1217-body 3c4b0237ed83d0bff9f92c1ea59572d87c10a3b4
```

The carry is carried over unchanged from the PR's live body (an earlier seat's item), not added by this repair.
Relay: fold that carry into R11-OPTIONS-FLOW-CONSOLIDATION's carries and re-run body_push.sh.
