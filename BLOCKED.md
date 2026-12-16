# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Code is pushed at refs/heads/handoff/r11-outside-hybrid-source-p3c-4297-r2-1216 = 58fbdc248ca9851a46db6068aac163bceb04a45b; scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 after a code-lane run whose only refusal was the body) reads rc=0. The refused body is kept at handoff-wip/r11-outside-hybrid-source-p3c-4297-r2-1216-body 8faf2c8001f062ddb12f9e64e964fa61061289ba. The relay must fold the carry into R11-OUTSIDE-HYBRID-SOURCE-P4 and re-run body_push.sh.

Command: bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3c-4297-r2-1216 BODY.md

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 58fbdc248ca9, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P4 body item fa94e1a9: not in its brief or carries: "- Destination: `dev/programme/rosters/wave-r11-groups.json`, group `R11-OUTSIDE-HYBRID-SOURCE-P4`'s "
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p3c-4297-r2-1216-body 8faf2c8001f062ddb12f9e64e964fa61061289ba
```
