# RESULT: batchb-2731b30f-b3

head=2731b30fa2cfa257534b17c7ff5612a196b32486
target=2731b30fa2cfa257534b17c7ff5612a196b32486
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
tree=2a3bf6477890d7fc7b6e612610f85c68679e2cfe

env_drift-all rc=0 (355 s, logs/000.log)
stress rc=1 (945 s, logs/001.log)

    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 296.1x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 254.9x over 3 re-solves (min 250.0x, max 266.1x); winter/tariff+pv+cycle at 280.9x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    warm production calls: 14 of 20 family members judged; re-planned: ['shoulder/cycle', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []
    ok   the warm production-call meter counted every scenario on both trees
    ok   no warm scenario's production calls grew past what its work counts vouch for
    FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle (objective 14.53655258 here vs 14.69552916 at the baseline; 1584 evaluations vs 1528), winter/pv+cycle (objective 91.06301234 here vs 91.20365716 at the baseline; 2588 evaluations vs 2322), win
    FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle (objective 14.53655258 here vs 14.69552916 at the baseline; 1584 evaluations vs 1528), winter/pv+cycle (objective 91.06301234 here vs 91.20365716 at the baseline; 2588 evaluations vs 2322), win
    ok   the solver-work check still covers most of the sweep
    ok   the solver-work floor is a literal, not an environment override
    ok   the room history at 32 rooms by 672 rows stores under 0.5 MB at indent 2 and holds under 8 MB
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 123.2 s of solver CPU against 1.6 s of reference CPU = 75.69x; same-host sweep CPU: 123.2 s vs baseline 111.2 s = 1.1080x over 54 scenario(s); factor is 1.414x (reference ratio 75.69x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.25x (352x x 1.1 wobble), sweep budget 0.91x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
    | 4 of 136 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: stress rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 296.1x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 254.9x over 3 re-solves (min 250.0x, max 266.1x); winter/tariff+pv+cycle at 280.9x its reference vs its ow
VERDICT: INCOMPLETE
