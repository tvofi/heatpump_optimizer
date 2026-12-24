VERDICT: FAIL
head=d7753c6b71e2365f233a0b8056a31c061f4afcef
target=d7753c6b71e2365f233a0b8056a31c061f4afcef
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=a42a99660fcf5feae7f071ba46250b99150928db
merge-commit=b1e2845e021b84d255f26f3a2674f39b65ca3797
part=a
MODE: SCOPED -- 43 script(s) run, 1 scoped out (run.sh, GATE_SCOPE=auto); SHARD: 1/6
run.sh rc=1 seconds=792
structure rc=0 seconds=n/a
class_ratchet rc=0 seconds=n/a
policy_lint rc=0 seconds=n/a
brief_lint rc=0 seconds=n/a
closure-no-copies rc=0 seconds=n/a
stress-alone rc=1 seconds=n/a (gate_lock take rc=0; second run counts, also rc=1)

Reason: tests/stress.py failed in both the shard run and the lone re-run (4 of 136 checks each), so run.sh rc=1. Failing checks:
  - no scenario exceeds its own recorded cost by the budget factor (winter/tariff+cycle, winter/tariff+pv+cycle; light_new/winter in the lone run)
  - production-call, warm production-call and warm solver-work checks cover 14 of 20 families against a floor of 15

Full FAIL lines with following lines, and the last 40 lines of each log, are in logs/ beside this file. The shard run's per-script rc table (scripts.tsv) was not present on this box, so only run.sh's rc and the five steps above are recorded; no other script's rc is claimed.
Inherited/not read here: red-history lint skipped by boxlint (UNCHECKED); not this PR's concern as this is an orphan result ref.

## Last 40 lines of logs/shard-1of6-run.log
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
    | >>> FAILED: python3 tests/stress.py
    | 
    | SKIP: tests/harness_headers.py (fast shard 5/6 runs it)
    | 
    | ########## wall clock ##########
    |      791s  python3 tests/stress.py
    |      791s  TOTAL (3 lane(s))
    | 
    | ########## NOT RUN: scoped out of this gate ##########
    |   tests/layout.py          did NOT run -- no changed file is in its measured closure (closure: 3 files)
    | 
    |   Each line above is a claim that no file changed by this branch is in
    |   that script's MEASURED closure (tests/closures.json, recorded by
    |   tests/derive_closures.sh from real instrumented runs). The claim is
    |   re-checked in full: every push to main touching production runs this
    |   suite unscoped, so a closure that is wrong turns main red at that push.
    |   Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
    | 
    | 1 TEST SCRIPT(S) FAILED

## Last 40 lines of logs/stress-alone.log
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 119.7 s of solver CPU against 1.6 s of reference CPU = 74.91x; same-host sweep CPU: 119.7 s vs baseline 109.9 s = 1.0885x over 54 scenario(s); factor is 1.414x (reference ratio 74.91x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.24x (352x x 1.1 wobble), sweep budget 0.91x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
