# BLOCKED: R11-INSTR-roster-queue part 1, body_push exit 4 (CARRY-LANDED)

Code head: 70a25e7bd12194478b1e8eb466e39a40c421e8dd, pushed to refs/heads/handoff/r11-instr-roster-queue.
Refused body kept at refs/heads/handoff-wip/r11-instr-roster-queue-body 6eae5a95e445542ad6773284e34a5754491341b8.

Question: the relay folds the two carries below onto R11-CARRY-BEAT-RECORD on the round's roster branch and re-runs `bash tools/audit/seat/body_push.sh r11-instr-roster-queue <body>`; this seat may not write the roster.

body_push output:

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-INSTR-roster-queue at 70a25e7bd121, 8 live, 5 dispatched carries, 0 refused
CARRY-MISSING R11-CARRY-BEAT-RECORD body item 34ce239a: not in its brief or carries: '- The two drain figures (refused share, gating wait) are owed after this merge from the live state: '
CARRY-MISSING R11-CARRY-BEAT-RECORD body item d2fae44d: not in its brief or carries: '- `cloud_dispatch` now refuses PENDING-STAGE for a group with a queued, unapplied set-stage or set-r'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-instr-roster-queue-body 6eae5a95e445542ad6773284e34a5754491341b8
```

Open for the relay or reviewer: prepr at the head refuses only `machinery ratchet` (governance / policy-docs, a required check). `machinery_ratchet.py --check --base origin/main --head origin/main` refuses identically (`FAIL target nonproduction_merges 453 <= 430 + band 5`), so this diff does not cause it, and the payment is the orchestrator's or the owner's.
