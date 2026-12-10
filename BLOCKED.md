# BLOCKED: R11-D12-CAUSE-LANGUAGE-POLICY, body_push CARRY-LANDED (exit 4)

Code head pushed: refs/heads/handoff/r11-d12-cause-language-policy = a015390e93c6eea83495dad35285d8905cef6e04
(prepr.sh scoped: rc=0, PRE-PR a015390e93 000000000000000000; vacuous_probe PASS).
Refused body kept at handoff-wip/r11-d12-cause-language-policy-body 43144619aa5eaa739dbd3ee33bd9702cb3947c0f.

Refusing command:

    bash tools/audit/seat/body_push.sh r11-d12-cause-language-policy <BODY.md>

Last lines:

    fill-red: `## Red checks` already names tests / mutation; nothing written
    ref_privacy (body) ok: no host identity in the body
    review-packet handoff: R11-D12-CAUSE-LANGUAGE-POLICY at a015390e93c6, 2 live, 2 dispatched carries, 0 refused
    CARRY-MISSING R11-SEAM-REASON-TEXT-SPLICE body item 707f90bc: not in its brief or carries: '- `supply_hold.py` passes `pump_mode.ModeCapability.label`, a hard-coded English name (`pump_mode.py'
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED

The carry to fold (body item 707f90bc, destination R11-SEAM-REASON-TEXT-SPLICE): supply_hold.py passes
pump_mode.ModeCapability.label (hard-coded English: "Cooling", "Heating", "Hot water only", ...) as {mode}
into the sv and de text of pump_mode_cooling and pump_mode_cooling_kept (#3798's class). The design asked
this fixer to confirm and report it; it is outside this group's seams. After the relay folds it, re-run
body_push.sh with the body at handoff-wip/r11-d12-cause-language-policy-body.
