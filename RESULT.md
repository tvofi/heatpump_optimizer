# RESULT: ciproxy-brc-820242c6-stress

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (739 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (663 s, logs/001.log)

    FAIL no scenario exceeds its own recorded cost by the budget factor  [shoulder/1z/space at 40.8x its reference vs its own budget 37.1x (recorded 12.4x x 3); confirmed at median 45.5x over 3 re-solves (min 40.0x, max 46.0x); flat/1z/dhw at 54.5x its reference vs its own budget 49.4x (recorded 16.5x x
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
    ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
    ok   production calls were captured on this tree and the baseline
    production calls: 0 of 20 family members judged against 5f85c2f1743fcf3e5db7ce83e10010721040c5d1 (5f85c2f1743f) in 175 s; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', '
    FAIL the production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-
    warm production calls: 0 of 20 family members judged; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-di
    ok   the warm production-call meter counted every scenario on both trees
    ok   no warm scenario's production calls grew past what its work counts vouch for
    FAIL the warm production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/v
    ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), sho
    FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), sho
    FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved 
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved 
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    ok   a doubled room history fails both room-history limits
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 102.4 s of solver CPU against 1.7 s of reference CPU = 58.72x; same-host sweep CPU: 102.4 s vs baseline 194.4 s = 0.5268x over 54 scenario(s); factor is 1.414x (reference ratio 58.72x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.64x (352x x 1.1 wobble), sweep budget 1.17x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 6 of 140 STRESS CHECKS FAILED
    FAIL no scenario exceeds its own recorded cost by the budget factor  [shoulder/1z/space at 41.7x its reference vs its own budget 37.1x (recorded 12.4x x 3); confirmed at median 42.8x over 3 re-solves (min 41.9x, max 43.6x); flat/1z/dhw at 52.7x its reference vs its own budget 49.4x (recorded 16.5x x
    FAIL no scenario got dramatically cheaper without a re-record  [light_new/shoulder at 3.2x vs recorded 11.5x (cheaper by more than 3.5x: re-record, or a regression back to the old cost would pass unnoticed)]
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    FAIL no scenario got dramatically cheaper without a re-record  [light_new/shoulder at 3.2x vs recorded 11.5x (cheaper by more than 3.5x: re-record, or a regression back to the old cost would pass unnoticed)]
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    solver work: 0 of 54 scenarios judged against the baseline captured beside this run, at 1.80x; 54 re-planned by this branch, 0 new here, 0 dropped
    FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
    ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
    ok   production calls were captured on this tree and the baseline
    production calls: 0 of 20 family members judged against 5f85c2f1743fcf3e5db7ce83e10010721040c5d1 (5f85c2f1743f) in 141 s; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', '
    FAIL the production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-
    warm production calls: 0 of 20 family members judged; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-di
    ok   the warm production-call meter counted every scenario on both trees
    ok   no warm scenario's production calls grew past what its work counts vouch for
    FAIL the warm production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/v
    ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), sho
    FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), sho
    FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved 
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved 
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    ok   a doubled room history fails both room-history limits
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 95.8 s of solver CPU against 1.6 s of reference CPU = 60.41x; same-host sweep CPU: 95.8 s vs baseline 179.9 s = 0.5324x over 54 scenario(s); factor is 1.414x (reference ratio 60.41x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.69x (352x x 1.1 wobble), sweep budget 1.13x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 7 of 140 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [shoulder/1z/space at 40.8x its reference vs its own budget 37.1x (recorded 12.4x x 3); confirmed at median 45.5x over 3 re-solves (min 40.0x, max 46.0x); flat/1z
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [shoulder/1z/space at 41.7x its reference vs its own budget 37.1x (recorded 12.4x x 3); confirmed at median 42.8x over 3 re-solves (min 41.9x, max 43.6x); flat/1z
VERDICT: INCOMPLETE
