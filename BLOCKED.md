# BLOCKED: R11-CI-CASE-SELECT-P3 -- body_push.sh exited 4 (REFUSED CARRY-LANDED)

Question: the relay folds the two CARRY-MISSING carries below onto the round roster and re-runs body_push.sh; the code is at handoff/r11-ci-case-select-p3 305cf8ea5012301ded10ae47ac610eb35fb72a6b (prepr.sh clean, PRE-PR rc=0), the refused body at handoff-wip/r11-ci-case-select-p3-body.

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-CI-CASE-SELECT-P3 at 305cf8ea5012, 4 live, 4 dispatched carries, 0 refused
CARRY-STATUS R11-CI-CASE-SELECT-P3 body item 6dc66b50: a status line on its own carry, lands nothing: "- Carry 0 (7e76f77d, the table goes stale on every script edit): answered by the note's design, not "
CARRY-STATUS R11-CI-CASE-SELECT-P3 body item 74328d17: a status line on its own carry, lands nothing: '- Carry 1 (f21fcf14, recorder overhead): nothing records on a pull request in this diff, and `record'
CARRY-STATUS R11-CI-CASE-SELECT-P3 body item 89de23e1: a status line on its own carry, lands nothing: '- Carry 2 and Carry 3 (FRACTION 0.3, pending owner ruling, one finding carried twice): this diff lea'
CARRY-MISSING R11-CI-CASE-SELECT-P3 body item c4718efc: not in its brief or carries: '- Part B (section 2 item 4 and section 4: the nightly `case-closures` job, its `REQUIRED_LANES` entr'
CARRY-MISSING R11-CI-CASE-SELECT-P3 body item d7532489: not in its brief or carries: '- The gate-scoping.md line (design section 7, carry key-line: seats key on `CASES:` as on `MODE:`; `'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-ci-case-select-p3-body e0bb5716f539d76532eb395c6491873022ef6f51
```
