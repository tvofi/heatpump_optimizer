Question: body_push.sh exited 4 (REFUSED CARRY-LANDED); the four carries below land on the round's roster, which this seat may not write. Fold them and re-run body_push.sh.

Code handoff pushed: refs/heads/handoff/r11-reintake-card-slot-floor at deb2e8f1c77ffe0e32a138f02574a35a25d83cd5 (prepr.sh scoped, rc 0). Refused body kept at handoff-wip/r11-reintake-card-slot-floor-body 5c1c1e3ccc4468e1257cce76792074245d312b44.

body_push.sh output:

    fill-red: the diff adds no unpinned mutation site; nothing written
    ref_privacy (body) ok: no host identity in the body
    review-packet handoff: R11-REINTAKE-card-slot-floor at deb2e8f1c77f, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-REINTAKE-card-slot-floor body item af12f441: not in its brief or carries: '- `restoreFocus` matched `.slot-hit` on `data-index` only; it now matches `data-members` too (`targe'
    CARRY-MISSING R11-REINTAKE-card-slot-floor body item 1ba80e86: not in its brief or carries: '- The re-layout compares against `minTarget - 1e-6`, the tolerance `slotHitExtents` uses; without it'
    CARRY-MISSING R11-REINTAKE-card-slot-floor body item 12d68671: not in its brief or carries: '- vacuous_probe run at this head per the round note: `VACUOUS-PROBE: PASS -- 0 changed production fi'
    CARRY-MISSING R11-REINTAKE-card-slot-floor body item f58199e5: not in its brief or carries: '- Residual: a free run boxed in between two locked runs cannot reach the floor without covering lock'
    CARRY-LANDED: 4 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-reintake-card-slot-floor-body 5c1c1e3ccc4468e1257cce76792074245d312b44
