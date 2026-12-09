# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code handed off at handoff/r11-mutation-survivor-routing-4130-d09 = 1010bbc7cc57795f3c7570dc203434aaeafffac4. Body at handoff-wip/r11-mutation-survivor-routing-4130-d09-body (refused body kept). The relay folds the carry and re-runs body_push.sh.

Command: bash tools/audit/seat/body_push.sh r11-mutation-survivor-routing-4130-d09 <BODY.md>

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 1010bbc7cc57, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 139a8310: not in its brief or carries: '- fixer.md: cost: `mutant_run.py --probe` cannot measure a kill by `tests/entities.py` in its defaul'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutation-survivor-routing-4130-d09-body 8828818532de20958fe1a300f456368f5c446978
```
