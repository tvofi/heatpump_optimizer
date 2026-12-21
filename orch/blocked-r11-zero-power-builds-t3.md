Question: none

`tools/audit/seat/body_push.sh` exited 4 (`CARRY-LANDED`) because the new forward-carry item (`ed7f4866`, `R11-COLD-RANK-BOUND-REMEASURE`) has not yet been landed on the round's roster branch (`origin/handoff/audit-r11-roster`), which a fixer seat may not write. Code at `8a554e60bca1937ef03d4056311ede512af8fa81` (`refs/heads/handoff/r11-zero-power-builds-t3`) and the refused PR body + `REFUSAL` at `3d3f728c70f6e41d9d230d01ac6a7960fe0b9145` (`refs/heads/handoff-wip/r11-zero-power-builds-t3-body`) are already pushed and verified (`PREPR_RC=0`, `BODYCHECK_RC=0`).

## Refusal output

```
review-packet handoff: R11-ZERO-POWER-BUILDS-T3 at 8a554e60bca1, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-COLD-RANK-BOUND-REMEASURE body item ed7f4866: not in its brief or carries: '- `dev/programme/rosters/wave-r11-groups.json` (`R11-COLD-RANK-BOUND-REMEASURE`): unblocked once thi'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
exit 4
```

## Needed roster op

```
append-carry R11-COLD-RANK-BOUND-REMEASURE 'From r11-zero-power-builds-t3, body item ed7f4866: `dev/programme/rosters/wave-r11-groups.json` (`R11-COLD-RANK-BOUND-REMEASURE`): unblocked once this PR merges (`_off_breaches_hot_water` reads descended `dhw_shortfall_k`, which moves on coil fixtures while the all-off arm'\''s walk stays byte-identical; re-measure at its merge base). Carry: R11-COLD-RANK-BOUND-REMEASURE (items ed7f4866)'
```
