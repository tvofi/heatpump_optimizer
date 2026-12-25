# RESULT: batchf-ac02a021-gate-2of4

head=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
target=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
main=659aa761a9d82437857193287e2270798c9fe431
tree=3afc6195f3151bb2d5e44afb2eaffe55e3cafb2c

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (65 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (6 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=0 (315 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (3 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=0 (10 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (10 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py rc=0 (226 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (731 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest rc=0 (4 s, logs/010.log)
instrument self-tests rc=0 (1 of 1 steps)

    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 263.9x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 238.7x over 3 re-solves (min 228.0x, max 264.6x); winter/tariff+pv+cycle at 248.0x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 111.0 s of solver CPU against 1.4 s of reference CPU = 77.71x; same-host sweep CPU: 111.0 s vs baseline 105.3 s = 1.0537x over 54 scenario(s); factor is 1.414x (reference ratio 77.71x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.16x (352x x 1.1 wobble), sweep budget 0.88x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
BOX: missing memory (a command was killed with signal 9)
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 263.9x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 238.7x over 3 re-solves (min 228.0x, max 264.6x); 
VERDICT: INCOMPLETE
