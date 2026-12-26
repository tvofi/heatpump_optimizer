# RESULT: d2-ca2af75a-gate-2of4

head=ca2af75a9dacc7068d1746f81383be35eba31db9
target=ca2af75a9dacc7068d1746f81383be35eba31db9
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=80bf72c898b369f328c2f02fb1845118466c6876

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (40 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (166 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=0 (256 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (3 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=0 (11 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (8 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py rc=0 (228 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (545 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest rc=0 (3 s, logs/009.log)
instrument self-tests rc=0 (1 of 1 steps)

    FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space/valve-direct-slab: 358307 production calls against the baseline's 429807 = 0.834x on work the counts vouch at 0.530x, over the 1.05x allowance (thermal_model.py +61521, valv
    ok   the production-call check covers at least 15 of 20 families
    warm production calls: 20 of 20 family members judged; re-planned: []; new on this branch: []
    ok   the warm production-call meter counted every scenario on both trees
    FAIL no warm scenario's production calls grew past what its work counts vouch for  [summer/2z/space/valve-direct-slab: 376842 production calls against the baseline's 429614 = 0.877x on work the counts vouch at 0.558x, over the 1.05x allowance (thermal_model.py +65725, valve_store.py +28435, zone_sol
    ok   the warm production-call check covers at least 15 of 20 families
    ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    FAIL no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR  [summer/2z/dhw stepped the simulation 145663 step-equivalents against the baseline's 80536 = 1.81x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 144223 step-equ
    FAIL no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR  [summer/2z/dhw stepped the simulation 145663 step-equivalents against the baseline's 80536 = 1.81x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 144223 step-equ
    ok   the warm solver-work check covers at least 15 of 20 families
    ok   the solver-work check still covers most of the sweep
    ok   the solver-work floor is a literal, not an environment override
    FAIL the probed scenarios' memory peaks stay within their recorded budgets  [flat/1z/dhw traced peak 5.8 MiB vs recorded 2.0 MiB (x1.5); flat/1z/space traced peak 4.4 MiB vs recorded 1.7 MiB (x1.5); flat/2z/dhw traced peak 11.2 MiB vs recorded 1.8 MiB (x1.5); heavy_old/shoulder traced peak 6.0 MiB v
    ok   no probed scenario's memory got dramatically cheaper without a re-record
    ok   every memory-pass scenario has recorded peaks
    ok   the memory pass retains less than 512 MiB of RSS in the parent
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 78.0 s of solver CPU against 1.4 s of reference CPU = 55.98x; same-host sweep CPU: 78.0 s vs baseline 108.3 s = 0.7198x over 54 scenario(s); factor is 1.414x (reference ratio 55.98x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.62x (352x x 1.1 wobble), sweep budget 1.22x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.101 -- these must match for the ratio above to be a pure work ratio that travels to another machine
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
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space/valve-direct-slab: 358307 production calls against the baseline's 429807 = 0.834x on work the counts vou
VERDICT: INCOMPLETE
