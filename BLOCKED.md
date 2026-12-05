# BLOCKED: body_push.sh exit 4 (CARRY-LANDED)

Code head: 05e6703cf5413a24f21a21867fbd61e8a6bf0a7e on refs/heads/handoff/r11-carry-merge-train-p3 (prepr.sh rc=0 at it).
Refused body kept at handoff-wip/r11-carry-merge-train-p3-body d1a5c4696c18f9600d15012f4847bc20a79c50e2.

body_push.sh output, verbatim:

```
review-packet handoff: R11-CARRY-MERGE-TRAIN-P3 at 05e6703cf541, 6 live, 6 dispatched carries, 0 refused
CARRY-MISSING R11-TOOLCHAIN-FRESHNESS body item 927492ae: not in its brief or carries: '- R10-TRAIN-RESIDUE-P2 carry 9 (TRAIN-NO-RECARRY-AFTER-RED-FIX, triage s6-batch141.md#P530), open at'
CARRY-MISSING R11-INSTR-head-readiness-P3 body item fba77d2f: not in its brief or carries: '- R10-TRAIN-RESIDUE-P2 carry 14 (S14-FAILURE-LOGS-HIDES-OLDER-GATE, triage s6-batch159.md#P571), ope'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-carry-merge-train-p3-body d1a5c4696c18f9600d15012f4847bc20a79c50e2
```
