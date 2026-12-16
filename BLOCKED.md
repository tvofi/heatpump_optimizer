# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-owner-topology-role-slots, group R11-OWNER-TOPOLOGY-ROLE-SLOTS.

- Code head: `refs/heads/handoff/r11-owner-topology-role-slots` = f1116617b47c3b21de189dd23c9abbf6980d30e3. `tools/pr/prepr.sh` exits 0 there, run as `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (`PRE-PR: f1116617b47c... rc=0`).
- Refused body: kept at `refs/heads/handoff-wip/r11-owner-topology-role-slots-body` = 504ef81591c41f923c055557ffd8235266f85159.

Per the brief, the carries land on the roster, which this seat may not write. The relay folds them and re-runs `bash tools/audit/seat/body_push.sh r11-owner-topology-role-slots <BODY.md>`.

Refusing command: `bash tools/audit/seat/body_push.sh r11-owner-topology-role-slots BODY.md`

Last lines:

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-OWNER-TOPOLOGY-ROLE-SLOTS at f1116617b47c, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-SETUP-PROCESS-VIEW body item e8d8bad2: not in its brief or carries: '- Ten further measured roles stay unpublished in `tests/entities.py` `_UNPUBLISHED_ROLES` (reason `_'
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item dc8bdb95: not in its brief or carries: "- No mixing-valve position feedback key exists. The owner's dashboard maps the snake-case form of mi"
CARRY-MISSING R11-OPTIONS-FLOW-CONSOLIDATION body item 8c0e5004: not in its brief or carries: '- Pre-existing, not moved by this diff: 17 of the 21 earlier slots accept more domains than their op'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-topology-role-slots-body 504ef81591c41f923c055557ffd8235266f85159
```

The three carries, verbatim in the kept body's `## Forward-carry`:

1. Carry: R11-OWNER-SETUP-PROCESS-VIEW. Ten further measured roles stay unpublished in `tests/entities.py` `_UNPUBLISHED_ROLES` under reason `_FANOUT`: COP, heat energy, compressor-frequency sensor, backup heater, DHW booster, capacity limit, cold-water inlet, buffer-room temperature, indoor humidity, disinfection switch. Publishing them takes topology.py over `const_modules_over_50`. The payment is moving `topology._SLOTS` to a module of its own; the alternative is an owner raise.
2. Carry: R11-OPTIONS-FLOW-CONSOLIDATION. No mixing-valve position feedback key exists. Adding one in the mixing-valve key family is a new stored option key, which is that group's seam.
3. Carry: R11-OPTIONS-FLOW-CONSOLIDATION. This one predates the diff: 17 of the 21 earlier slots accept more domains than their options picker offers.
