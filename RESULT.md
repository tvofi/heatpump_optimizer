VERDICT: FAIL
head=663c82dd84f4ed1196b5969c27a4129339192082
target=663c82dd84f4ed1196b5969c27a4129339192082
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=0c1dc111a8b91e719129e5495f5bc0cc1ed5f86a
part=a
run.sh (HPO_FAST_SHARD=1/6, stress first) rc=1 seconds=985
stress.py (alone, second run, counts) rc=1
structure rc=0 seconds=121
class_ratchet rc=0 seconds=84
policy_lint rc=0 seconds=75
briefs rc=0 seconds=136
closure no-copies rc=0 seconds=11
stress first run rc=1 (same failures, see below); stress-alone rc=1 is the counted run

Failing script: tests/stress.py. The shard run had 5 FAIL lines; the lone re-run (counted) had 4, all budget or coverage checks (wall-clock timing on this box).

FAIL lines and the 3 lines after each, from the lone re-run:
    | 90:  FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 227.3x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 214.8x over 3 re-solves (min 201.3x, max 249.4x)]
    | 91-  ok   no scenario got dramatically cheaper without a re-record
    | 92-  no scenario in the kernel doubt band
    | 93-  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    | --
    | 119:  FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    | 120-  warm production calls: 14 of 20 family members judged; re-planned: ['shoulder/cycle', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []
    | 121-  ok   the warm production-call meter counted every scenario on both trees
    | 122-  ok   no warm scenario's production calls grew past what its work counts vouch for
    | 123:  FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    | 124-  ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    | 125-  ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    | 126:  FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle (objective 14.53655258 here vs 14.69552916 at the baseline; 1584 evaluations vs 1528), winter/pv+cycle (objective 91.06301234 here vs 91.20365716 at the baseline; 2588 evaluations vs 2322), winter/tariff (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884), winter/tariff+pv (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+pv+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884)]
    | 127-  ok   the solver-work check still covers most of the sweep
    | 128-  ok   the solver-work floor is a literal, not an environment override
    | 129-  ok   the room history at 32 rooms by 672 rows stores under 0.5 MB at indent 2 and holds under 8 MB

last 40 lines of the lone re-run log:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 120.6 s of solver CPU against 1.6 s of reference CPU = 76.75x; same-host sweep CPU: 120.6 s vs baseline 104.5 s = 1.1534x over 54 scenario(s); factor is 1.414x (reference ratio 76.75x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.22x (352x x 1.1 wobble), sweep budget 0.89x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
