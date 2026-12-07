# BLOCKED: body_push.sh REFUSED CARRY-LANDED (r11-d12-clamped-caps-4179-conflict)

Code: handoff/r11-d12-clamped-caps-4179-conflict = baed48d9d8069a48ab921a316ea24dcd128ae49f,
a merge of origin/main 3deb75ef5484b98c6538d51ecb619c0946935181 into PR #4179's head
0c77e0f81ba8c60653e8035ea41ab4ea635ac484. The one conflict, tests/features_plan.py, is
resolved as the union. Scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 at
baed48d9; tests/features_plan.py ALL 187 PASSED; the vacuous probe PASSES (rule C 0).
The body is kept at handoff-wip/r11-d12-clamped-caps-4179-conflict-body 6d26cc8dee156d19b9a070ac57eb002666f813c9.

Refusing command: bash tools/audit/seat/body_push.sh r11-d12-clamped-caps-4179-conflict <BODY.md>

Last lines:

    review-packet handoff: no group at baed48d9d806, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-D12-clamped-floor body item b6a62853: not in its brief or carries: '- Carry 1 (body item cdd1a448, `coordinator._capacity_caps` floor under p_min on a clamped install):'
    CARRY-MISSING R11-D12-clamped-floor body item a37a98bb: not in its brief or carries: '- Carry 2 (body item cf3de0a9, the config-flow silent-mode fraction whose ceiling is under p_min): n'
    CARRY-MISSING R11-D12-clamped-floor body item b3fe9096: not in its brief or carries: "- Carry 3 (body item eadb0f39, `_dhw_build`'s scalar `p_run_cap = min(caps)`): not built here, and u"
    CARRY-LANDED: 3 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
