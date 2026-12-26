# RESULT: outsidea-f0fca11d-r-gate

head=f0fca11d46be6658cabd43f0c2dffb939a735ff1
target=f0fca11d46be6658cabd43f0c2dffb939a735ff1
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=732f57a576fc9e0d96a06c62eb34df4a54f3adbc

fold_ledger check rc=0 (1 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (0 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (26 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (0 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (1 s, logs/005.log)
policy_lint rc=0 (77 s, logs/006.log)
closure no-copies rc=0 (11 s, logs/007.log)
structure rc=0 (45 s, logs/008.log)
class_ratchet rc=0 (87 s, logs/009.log)
run.sh rc=1 (7722 s, logs/010.log)
features rc=0 (1750 s, inside tests/run.sh, logs/011.log)
features_actuation rc=0 (123 s, inside tests/run.sh, logs/012.log)
features_cycle rc=0 (2 s, inside tests/run.sh, logs/013.log)
features_dhw rc=0 (11 s, inside tests/run.sh, logs/014.log)
features_inputs rc=0 (52 s, inside tests/run.sh, logs/015.log)
features_model rc=0 (203 s, inside tests/run.sh, logs/016.log)
features_plan rc=0 (1339 s, inside tests/run.sh, logs/017.log)
features_surface rc=0 (166 s, inside tests/run.sh, logs/018.log)
entities rc=0 (1682 s, inside tests/run.sh, logs/019.log)
guard_pins rc=0 (13 s, inside tests/run.sh, logs/020.log)
wave-script rc=0 (5 of 5 steps)

    >>> FAILED: python3 tests/stress.py
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 261.7x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 265.9x over 3 re-solves (min 260.5x, max 275.2x); winter/tariff+pv+cycle at 267.9x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [typical_slab/winter: 470789 production calls against the baseline's 446860 = 1.054x on work the counts vouch at 1.002x, over the 1.05x allowance (thermal_model.py +23128, cop_law.py +699, v
    ok   the production-call check covers at least 15 of 20 families
    warm production calls: 20 of 20 family members judged; re-planned: []; new on this branch: []
    ok   the warm production-call meter counted every scenario on both trees
    FAIL no warm scenario's production calls grew past what its work counts vouch for  [typical_slab/winter: 473439 production calls against the baseline's 449510 = 1.053x on work the counts vouch at 1.002x, over the 1.05x allowance (thermal_model.py +23123, cop_law.py +699, valve_store.py +277)]
    ok   the warm production-call check covers at least 15 of 20 families
    ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    the last lines of python3 tests/stress.py:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 158.3 s of solver CPU against 2.1 s of reference CPU = 77.12x; same-host sweep CPU: 158.3 s vs baseline 154.3 s = 1.0260x over 54 scenario(s); factor is 1.414x (reference ratio 77.12x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.19x (352x x 1.1 wobble), sweep budget 0.89x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
    | 3 of 136 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: run.sh rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 261.7x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 265.9x over 3 re-solves (min 260.5x, max 275.2x); winter/tariff+pv+cycle at 267.9x its reference vs its ow
VERDICT: INCOMPLETE
