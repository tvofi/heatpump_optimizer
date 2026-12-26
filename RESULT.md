# RESULT: outsidebox-8144e1b8

head=8144e1b86263666f4718665e051e21d12186fba1
target=8144e1b86263666f4718665e051e21d12186fba1
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=ef41407c3646d02cd026df7adb76e9541aa77f6a

arch_score rc=0 (1897 s, logs/000.log)
features_surface rc=0 (121 s, logs/001.log)
features_plan rc=0 (954 s, logs/002.log)
stress rc=1 (1163 s, logs/003.log)

    FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 12810 ms of CPU = 430x the 29.8 ms reference measured beside it (budget 387x)]
    ok   every scenario has a per-scenario budget on record
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 290.3x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 257.3x over 3 re-solves (min 239.1x, max 275.1x); winter/tariff+pv+cycle at 300.7x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 290.3x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 257.3x over 3 re-solves (min 239.1x, max 275.1x); winter/tariff+pv+cycle at 300.7x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    kernel doubt band: re-solved 1 scenario(s) 3x on both trees in 6.0 s (a worktree of origin/main); winter/1z/space/pin-off median 68 ms against 63 ms
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 149.1 s of solver CPU against 2.0 s of reference CPU = 76.17x; same-host sweep CPU: 149.1 s vs baseline 144.2 s = 1.0346x over 54 scenario(s); factor is 1.414x (reference ratio 76.17x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 0.90x (352x x 1.1 wobble), sweep budget 0.90x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
    | 2 of 136 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: stress rc=1: FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 12810 ms of CPU = 430x the 29.8 ms reference measured beside it (budget 387x)]
VERDICT: INCOMPLETE
