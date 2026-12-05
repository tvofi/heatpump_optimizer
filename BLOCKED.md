# BLOCKED: body_push.sh REFUSED CARRY-LANDED (fixer-r11-d12-wood-hp-tank-probe)

Code head: 5af3fc5e523d608b72b5d52991921607fe005eb7, pushed to refs/heads/handoff/r11-d12-wood-hp-tank-probe.
prepr.sh at that head: rc=0 (PREPR_SKIP_CLOSURES=1; pr-body 0 errors; diff mutants no survivor).
Refused body kept at refs/heads/handoff-wip/r11-d12-wood-hp-tank-probe-body 9e62ceeba38121946a9cf738f53707ae116fa824.

Command: bash tools/audit/seat/body_push.sh r11-d12-wood-hp-tank-probe <BODY.md>

Last lines:

    review-packet handoff: R11-D12-wood-hp-tank-probe at 5af3fc5e523d, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-D12-wood-plant body item 889297f5: not in its brief or carries: '- D12 gap outside this diff: on a single-tank layout, a wood install now gets no mix credit (free he'
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED

The carry to fold into R11-D12-wood-plant is the body's `## Forward-carry` item. On a single-tank layout, a wood install now gets no mix credit (free heat 0, wood energy None) unless a buffer probe is mapped, and no surface says so. The `valve_outlet_temp_entity` description in translations/en.json reads "With the tank sensors it tells the plan how much of the heating a fire is covering". The `buffer_tank_temp_entity` description names only standing-loss learning. The wood plant's setup surface should name the buffer probe as the mix's cold side outside the two-tank layout.
