# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-d12-card-buffer-label-repair, body-only repair of PR #4116 at e80285823c7c7652e7fea9f06e3999740bdc0bda.

Done: handoff/r11-d12-card-buffer-label fast-forwarded 6c100b9d67 -> e80285823c. The repaired body (`## Red checks` names `tests / mutation`; `## Head` names e80285823c and its two commits over 6c100b9d67) passes `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <BODY>`: `PRE-PR: e80285823c... rc=0`, `PR-BODY: 0 error(s)`, `CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted`.

The refused body is kept at handoff-wip/r11-d12-card-buffer-label-body 6939c32d6e91024d0d0c97dbf5f3c961780bbdf7 (BODY.md). The relay folds the carry and re-runs body_push.sh with that body.

Refusing command: `bash tools/audit/seat/body_push.sh r11-d12-card-buffer-label <BODY.md>`, last lines:

```
CARRY-MISSING R11-PREDICT-RESIDUE body item 6743c6f0: not in its brief or carries: "- `defect-root-cause.md`: stale: prepr's `fill_red` (`tools/pr/prepr.sh`, the same at origin/main) w"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-card-buffer-label-body 6939c32d6e91024d0d0c97dbf5f3c961780bbdf7
```

The carry (from `## Friction`): prepr's `fill_red` writes `` `mutation` `` under `## Red checks`, while pr-contract's red history names the check `tests / mutation`; policy_lint.mjs matches by substring, so a prepr-filled body passes prepr and is refused by pr-contract (this PR, gate run 47560192610). Routed to R11-PREDICT-RESIDUE (prepr body-check parity with pr-contract).
