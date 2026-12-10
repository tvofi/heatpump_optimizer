body_push REFUSED CARRY-LANDED (exit 4): R11-OUTSIDE-DHW-RESTART-HEATING-CUT

Seat: fixer-r11-outside-dhw-restart-heating-cut. Code head e8f84f7b52339649607be8f5ac43c68126da7ba9 is pushed to refs/heads/handoff/r11-outside-dhw-restart-heating-cut (prepr.sh scoped, PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1: rc=0 at that head). The PR body is kept at refs/heads/handoff-wip/r11-outside-dhw-restart-heating-cut-body (19a20794fd). The carries land on the roster this seat may not write; the relay folds them and re-runs body_push.sh.

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-dhw-restart-heating-cut BODY.md

Its output:

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-OUTSIDE-DHW-RESTART-HEATING-CUT at e8f84f7b5233, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-DHW-RESTART-HEATING-CUT body item 2008e13c: not in its brief or carries: "- The contributor's mode-select history before 11:42:17Z decides one thing: a mode other than Heatin"
CARRY-MISSING R11-OUTSIDE-DHW-RESTART-HEATING-CUT body item fdea0996: not in its brief or carries: '- D12 gap outside this scope: on an install with `dhw_enabled` False whose pump charges hot water it'
CARRY-MISSING R11-OUTSIDE-DHW-APPROACH-LEARNER body item fde74ff7: not in its brief or carries: '- `duty_switch.note_mode_write` and `_kept_leg` are shared with the approach learner: whichever merg'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-dhw-restart-heating-cut-body 19a20794fdaca1315f82585af63797fcc88a54cf
```
