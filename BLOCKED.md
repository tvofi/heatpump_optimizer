# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Question: the relay folds these carries onto the round roster (a branch this seat may not write) and re-runs body_push.sh for r11-instr-head-readiness-p3; code head handoff/r11-instr-head-readiness-p3 at 798e158f86490fc29eef3149a300d031d814b502, prepr.sh clean there (PRE-PR rc=0), body kept at handoff-wip/r11-instr-head-readiness-p3-body.

body_push.sh output:

```
CARRY-STATUS R11-INSTR-head-readiness-P3 body item fda6671d: a status line on its own carry, lands nothing: '- Carry 0 (row R and the flow board): re-measured, `grep -c 2026-11-29 dev/programme/RULINGS.md` pri'
CARRY-MISSING R11-CARRY-MERGE-TRAIN-P3 body item 5b2a78e0: not in its brief or carries: "- Carry 2: confirm's signed-not-posted state and the carried live head are part B (#4068, `posted-ve"
CARRY-MISSING R11-CARRY-MERGE-TRAIN-P3 body item 8b41b061: not in its brief or carries: '- Carry 4: non-commit carry id and an unreadable roster ancestor (part C), the pre-flight fetch, `ad'
CARRY-MISSING R11-CARRY-MERGE-TRAIN-P3 body item 84f8c80c: not in its brief or carries: "- Part D's other half, the three in-process `classify_at` readers of merge_train.py (`classify_cmd`'"
CARRY-MISSING R11-INSTR-head-readiness-P3 body item 0b72e211: not in its brief or carries: "- Part E (orchestrator_tick.py's review and merge readers, proof_watch.py's `required_state`), a spl"
CARRY-LANDED: 4 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-instr-head-readiness-p3-body c2655307fb67ffe2e3a1532f9889b3dcfaef33bd
```
