VERDICT: FAIL -- tests/stress.py rc=1 (4 of 136 checks failed)

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
ref=refs/heads/handoff-wip/r12-batch-c-work (detached)
main=78ae7f5d9af4 (merge base used by the run's baseline)
command: PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -u tests/stress.py  (alone on the box)
tree=clean checkout of ff89bc1

## Planned commands
- tests/stress.py  rc=1  (log: ciproxy-stress/stress.log)

## Failed checks (full lines)
1. line 89: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 263.5x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 252.8x over 3 re-solves (min 241.6x, max 259.5x); winter/tariff+pv+cycle at 259.6x its reference vs its own budget 212.0x (recorded 70.7x x 3); confirmed at median 279.2x over 3 re-solves (min 264.1x, max 283.6x); light_new/winter at 56.8x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 56.2x over 3 re-solves (min 55.0x, max 57.7x)]
2. line 118: FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
3. line 122: FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
4. line 125: FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: shoulder/cycle (objective 14.53655258 here vs 14.69552916 at the baseline; 1584 evaluations vs 1528), winter/pv+cycle (objective 91.06301234 here vs 91.20365716 at the baseline; 2550 evaluations vs 2322), winter/tariff (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884), winter/tariff+pv (objective 154.3028441 here vs 154.8503271 at the baseline; 2256 evaluations vs 1856), winter/tariff+pv+cycle (objective 153.0545891 here vs 155.2058754 at the baseline; 2622 evaluations vs 1884)]

## Requested readings
shoulder/tariff+pv+cycle: one reading in this run, worst scenario, 9969 ms CPU = 353.4x its 28.2 ms reference; budget 387x. Not re-planned, so no evaluation count is printed for it.
winter/tariff+cycle: CPU 263.5x (first pass, budget 207.3x); 3 re-solves 252.8x median (241.6, 259.5). Evaluations 2618 vs baseline 1800 (re-planned).
winter/tariff+pv+cycle: CPU 259.6x (first pass, budget 212.0x); 3 re-solves 279.2x median (264.1, 283.6). Evaluations 2618 vs baseline 1800 (re-planned).
Reference point from the brief: last reading at 18316ac1 was 390 against 387 on processor time (not re-measured here).

## Tail of the run (last 40 lines)
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 124.3 s of solver CPU against 1.6 s of reference CPU = 76.37x; same-host sweep CPU: 124.3 s vs baseline 117.6 s = 1.0568x over 54 scenario(s); factor is 1.414x (reference ratio 76.37x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.10x (352x x 1.1 wobble), sweep budget 0.90x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
