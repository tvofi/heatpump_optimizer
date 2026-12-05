BLOCKED: fixer-r11-d12-apply-schedule-dhw, stop by the brief's CARRY-LANDED rule (body_push.sh exit 4).

Code head: 2ca0490d9a8a7a1d725f299102b94b0f340de543, pushed to refs/heads/handoff/r11-d12-apply-schedule-dhw.
prepr.sh at that head: `PRE-PR: 2ca0490d9a8a7a1d725f299102b94b0f340de543 000000000000000000000000000000000000 rc=0`.
The refused body is kept at refs/heads/handoff-wip/r11-d12-apply-schedule-dhw-body a321b33655fbdb68b12d7adb302a813893b15137.

Refusing command:
  bash tools/audit/seat/body_push.sh r11-d12-apply-schedule-dhw <scratch>/fixer-r11-d12-apply-schedule-dhw/BODY.md

Its last lines:
  review-packet handoff: R11-D12-apply-schedule-dhw at 2ca0490d9a8a, 0 live, 0 dispatched carries, 0 refused
  CARRY-MISSING R11-D12-apply-schedule-dhw body item add2e33b: not in its brief or carries: '- `set_thermal_parameters` stores `dhw_windows` or `dhw_tank_volume` on a tank-less entry and turns '
  CARRY-LANDED: 1 missing
  body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
  body_push: REFUSED CARRY-LANDED
  body_push: refused body kept at handoff-wip/r11-d12-apply-schedule-dhw-body a321b33655fbdb68b12d7adb302a813893b15137

For the relay: the one carry is the body's `## Forward-carry` item (add2e33b), `Carry: R11-D12-apply-schedule-dhw`, a pending ruling.
set_thermal_parameters persists `dhw_windows` and `dhw_tank_volume` into options on an entry without hot water, and hot water then reads as on.
The scratch probe reads dhw_before=0 dhw_after=1 for each key; its null arm, house_thermal_mass, reads 0 -> 0.
No live group but this one owns services.py. Fold the carry, then re-run body_push.sh with the kept body.
