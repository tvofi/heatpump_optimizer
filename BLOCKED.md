# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Code head: e02a18573725d2653f59f65c8bf9657457fa7b7b, pushed to refs/heads/handoff/r11-outside-wood-masonry-heater-p2-mm-1218.
Body: refs/heads/handoff-wip/r11-outside-wood-masonry-heater-p2-mm-1218-body 6a9f6b4af4aabe137c6e0defd939abf695e3ce1f (scoped prepr rc=0 on it).

Command: bash tools/audit/seat/body_push.sh r11-outside-wood-masonry-heater-p2-mm-1218 <BODY.md>
Last lines:
    fill-red: `## Red checks` already names tests / mutation; nothing written
    ref_privacy (body) ok: no host identity in the body
    review-packet handoff: no group at e02a18573725, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-OWNER-ROLE-SLOT-PICKERS body item 6865b2e1: not in its brief or carries: '- Roster carry 1 (#4301 body item 53f6faa5): publishing the six `room_source_{a,b}_{flag,power,surfa'
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-outside-wood-masonry-heater-p2-mm-1218-body 6a9f6b4af4aabe137c6e0defd939abf695e3ce1f

For the relay: fold the body's `## Forward-carry` item 6865b2e1 (roster carry 1, #4301 item 53f6faa5: publish the six room-source roles as setup_topology slots) into R11-OWNER-ROLE-SLOT-PICKERS, then re-run body_push.sh. Roster carry 0 (#4301 item 7f22d122, the plant's room heat source from the kind keys) is built in this head (04d5c92121).
