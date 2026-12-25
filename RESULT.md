VERDICT: FAIL
head=c298fec7f18ac9ff7ae753c89edd6c29556035e9
target=c298fec7f18ac9ff7ae753c89edd6c29556035e9
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=fde7f699c501217b55cf8637bdd6f82a3574079a
stress.py rc=1 seconds=841

FAIL lines (3 lines after each):

last 40 lines of stress.py output:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 119.8 s of solver CPU against 1.5 s of reference CPU = 77.45x; same-host sweep CPU: 119.8 s vs baseline 114.0 s = 1.0507x over 54 scenario(s); factor is 1.414x (reference ratio 77.45x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.15x (352x x 1.1 wobble), sweep budget 0.88x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
    | 1 of 136 STRESS CHECKS FAILED
