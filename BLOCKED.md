Question: body_push.sh r11-carry-predict exited 4 (REFUSED CARRY-LANDED); the two carries below land on the round-11 roster, which this seat may not write. Fold them into R11-CARRY-PREDICT-P2 and re-run body_push.sh.

Code head (handoff/r11-carry-predict): 31c447c616644aba91513ebf512e9488b21b2102, prepr.sh clean at it (PRE-PR rc=0).
Refused body: handoff-wip/r11-carry-predict-body 55b55b0de37037f525313d12e2d41c7803c63a42

body_push output:
review-packet handoff: R11-CARRY-PREDICT at 31c447c61664, 11 live, 11 dispatched carries, 0 refused
CARRY-MISSING R11-CARRY-PREDICT-P2 body item 8dc2ac94: not in its brief or carries: "- Carry 10 is pending the owner's ruling on the Friction vocabulary. One table can own it only if `c"
CARRY-MISSING R11-CARRY-PREDICT-P2 body item 15664172: not in its brief or carries: '- `dev/audit/harnesses/r10_carry_parser_mutants.py` aborts at the merge base on `PATTERN NOT FOUND O'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
