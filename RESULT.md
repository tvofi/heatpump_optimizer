# RESULT: ciproxy-late-bbd66bd9-stress

head=bbd66bd9675b9982eb05519ed6522e5ada93054a
target=bbd66bd9675b9982eb05519ed6522e5ada93054a
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=26556bb3f122c103b25a904825245144eb4ee7e7

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (769 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (765 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py rc=0 (164 s, logs/002.log)

    FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 60.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 62.8x over 3 re-solves (min 58.0x, max 65.2x)]
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    FAIL production calls were captured on this tree and the baseline  [no capture, so the production-call check compared nothing: a production-call capture exited 1:      ~~~~~~~~~~~~~~~~~~~^
    initial_state=run["initial"],
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<10 lines>...
    FAIL the solver-work check still covers most of the sweep  [only 36 of 55 scenarios are judged, against a floor of 40: 18 were re-planned by this branch and 1 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    ok   a doubled room history fails both room-history limits
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 110.6 s of solver CPU against 1.6 s of reference CPU = 68.53x; same-host sweep CPU: 106.3 s vs baseline 208.1 s = 0.5108x over 54 scenario(s); factor is 1.414x (reference ratio 68.53x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.44x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 55 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.48x (352x x 1.1 wobble), sweep budget 1.00x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
    | 3 of 131 STRESS CHECKS FAILED
    FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 58.6x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 60.7x over 3 re-solves (min 57.8x, max 61.2x)]
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    FAIL production calls were captured on this tree and the baseline  [no capture, so the production-call check compared nothing: a production-call capture exited 1:      ~~~~~~~~~~~~~~~~~~~^
    initial_state=run["initial"],
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<10 lines>...
    FAIL the solver-work check still covers most of the sweep  [only 36 of 55 scenarios are judged, against a floor of 40: 18 were re-planned by this branch and 1 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    ok   a doubled room history fails both room-history limits
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 118.9 s of solver CPU against 1.8 s of reference CPU = 67.48x; same-host sweep CPU: 114.2 s vs baseline 189.0 s = 0.6043x over 54 scenario(s); factor is 1.414x (reference ratio 67.48x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.44x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 55 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.28x (352x x 1.1 wobble), sweep budget 1.02x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
    | 3 of 131 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 60.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 62.8x over 3 re-solves (min 58.0x, max 65.2x)]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 58.6x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 60.7x over 3 re-solves (min 57.8x, max 61.2x)]
VERDICT: INCOMPLETE
