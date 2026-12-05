# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-d12-tank-ambient. Code head df624d4bc13c09e68d70b220fe9b51f18a864ca6 is pushed to refs/heads/handoff/r11-d12-tank-ambient (prepr.sh rc=0 at it, full and text-only passes). The body is kept at refs/heads/handoff-wip/r11-d12-tank-ambient-body 046772500101aca10c35d193ac758d0313daa882.

Refusing command:

    bash tools/audit/seat/body_push.sh r11-d12-tank-ambient <scratch>/fixer-r11-d12-tank-ambient/BODY.md

Its last lines:

    fill-red: `## Red checks` already names mutation; nothing written
    ref_privacy (body) ok: no host identity in the body
    review-packet handoff: R11-D12-tank-ambient at df624d4bc13c, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-D12-tank-ambient body item 19bc2919: not in its brief or carries: '- Outdoor placement: a buffer standing outdoors needs a room that follows the outdoor sensor per ste'
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED

The carry to land (body item 19bc2919, `## Forward-carry`, `Carry: R11-D12-tank-ambient`, a pending owner product ruling): outdoor placement. A buffer standing outdoors needs a tank room that follows the outdoor sensor per step; the shipped option is one number (a yearly mean). A per-step room turns the DHW planner LP's constant standby gain UA*T_room*dt/C into a per-step series and the buffer loss into a per-step input: an owner question (a second option, or an entity with the number as fallback) the 2026-12-05 decision did not cover.

The roster is outside this seat's writable refs; per the brief the relay folds the carry and re-runs body_push.sh with the body at the ref above.
