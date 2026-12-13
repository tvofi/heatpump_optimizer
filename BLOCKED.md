BLOCKED: body_push.sh r11-d12-clamped-floor-4276-repair exited 4 (REFUSED CARRY-LANDED); the carries land on the roster this seat may not write. The relay folds the carries and re-runs body_push.sh.

Code head: handoff/r11-d12-clamped-floor-4276-repair = 66de01d588c613c5fa664f99dfacb73de03332a4 (prepr scoped rc=0 on the body).
Body: refs/heads/handoff-wip/r11-d12-clamped-floor-4276-repair-body (last refused copy).

Refusing command: bash tools/audit/seat/body_push.sh r11-d12-clamped-floor-4276-repair BODY.md
```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 66de01d588c6, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-clamped-floor body item a07f7669: not in its brief or carries: "- Carry 0: built. `_capacity_caps` floors the envelope at a clamped pump's p_min (env-unit, env-wire"
CARRY-MISSING R11-D12-clamped-floor body item d47a4d8f: not in its brief or carries: '- Carry 1: built. The silent-mode step refuses a fraction whose ceiling is under a declared on/off c'
CARRY-MISSING R11-D12-clamped-floor body item e2712166: not in its brief or carries: '- Carry 2: built. `run_levels` reads the cap per step (dhw-one0: clamped 65.25 → 12.00 kWh, modulati'
CARRY-MISSING R11-D12-clamped-floor body item d527b022: not in its brief or carries: '- Carry 4: built (the same item as Carry 0, body item b6a62853). Carry: R11-D12-clamped-floor'
CARRY-LANDED: 4 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-clamped-floor-4276-repair-body 36f04cd85c8c7c07a96784c9b0db809443fc8d7d
```
