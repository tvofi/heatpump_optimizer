batch=85a2eff633efa79f7d189eba34dd99517b943d71
tree=a351f4e06de427a1b826e5f59e433c965c1023de
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=a
merge-driver rc=0 seconds=n/a (not timed)
import-check rc=0 seconds=n/a (not timed)
run.sh HPO_FAST_SHARD=1/4 rc=1 seconds=782
MODE: SCOPED -- 42 script(s) run, 2 scoped out.
SHARD: 1/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
stress.py alone, second run (lease) rc=1 seconds=n/a (not timed)
stress.py alone, plain BASE checkout (lease) rc=1 seconds=n/a (not timed)
env_drift.py --claims-only 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62 rc=0 seconds=n/a (not timed)
structure.py rc=0 seconds=n/a (not timed)
policy_lint.mjs rc=0 seconds=n/a (not timed)
brief_lint.mjs rc=0 seconds=n/a (not timed)
closure.py no-copies rc=0 seconds=n/a (not timed)

VERDICT: FAIL -- part a holds tests/stress.py, red on the batch tree in both runs alone and red on a plain BASE checkout (see below). Every other script of shard 1/4 passed.

Stress, paired reading (every ratio and budget as printed):
Run 1 (shard 1/4): worst scenario shoulder/tariff+pv+cycle 283.8x, budget 387x (ok); winter/tariff+pv+cycle 213.5x vs own budget 212.0x (FAIL, median 218.5x); production calls 5 of 20 (FAIL); sweep 73.94x vs budget 68.54x (FAIL); shoulder 4.76 vs 3.96 (FAIL). 7 of 133 failed.
Run 2 (alone, lease): worst scenario 274.6x vs 387x (ok); sweep 71.34x vs 68.54x (FAIL); shoulder 4.76 vs 3.96 (FAIL); production and warm solver-work coverage 5 of 20 (FAIL); winter/tariff+pv+cycle not over budget in this run. 6 of 133 failed.
BASE alone (plain checkout): worst scenario 322.0x vs 387x (ok); sweep 68.28x vs 68.54x (ok); shoulder ok. 7 of 124 failed, but the failures are 'no baseline was captured': the harness compares BASE against itself, so they measure nothing.

Attribution: the sweep-cost and shoulder checks pass on BASE and fail on the batch tree in both batch runs, so they are batch-caused. The production-call and solver-work coverage failures name scenarios this diff re-plans (light_new/shoulder, shoulder/cycle, summer/*, winter/pv, winter/pv+cycle, winter/tariff+cycle, winter/tariff+pv+cycle); the brief names #4871 and #4859 as plan-movers, but I did not trace the files to a single pull request, so the pull request is not identified. Not part of this verdict: the known class_ratchet red (shard 4/4) and part f.

FAIL lines (run 2, alone):
  FAIL the production-call check covers at least 15 of 20 families  [5 covered; re-planned: light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, winter/pv, winter/pv+cycle, winter/tariff+cycle, winter/tariff+pv+cycle]
  FAIL the warm production-call check covers at least 15 of 20 families  [5 covered; re-planned: light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, winter/pv, winter/pv+cycle, winter/tariff+cycle, winter/tariff+pv+c
  FAIL the warm solver-work check covers at least 15 of 20 families  [5 covered; re-planned: light_new/shoulder (objective 2652.293391 here vs 1131.655897 at the baseline; 670 evaluations vs 366), shoulder/cycle (objective 14.53906881 here vs 14.69552916 at the baseline; 1382 evaluations vs 1528), summer/1z/dhw (objective 13957.03508 here vs 6437.293437 at the baseline; 126 evaluations vs 66), sum
  FAIL the solver-work check still covers most of the sweep  [only 14 of 54 scenarios are judged, against a floor of 40: 40 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a delibe
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [106.3 s of solver CPU vs 1.5 s of reference CPU = 71.34x, over the 68.54x budget]
  FAIL shoulder: cheaper than holding the setpoint  [4.76 vs 3.96]

Last 60 lines of stress run 2 log:
  winter_extreme/1z/space            RSS peak   110.3 MiB, attributable   0.4 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   110.3 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   110.3 MiB, attributable   0.4 MiB, traced   2.1 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   110.3 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   110.3 MiB, attributable   0.4 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   110.3 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   110.3 MiB, attributable   0.4 MiB, traced   2.1 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39417 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 181.0 B/solve over 60 solves; 2077.9 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 106.3 s of solver CPU against 1.5 s of reference CPU = 71.34x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [106.3 s of solver CPU vs 1.5 s of reference CPU = 71.34x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.41x (352x x 1.1 wobble), sweep budget 0.96x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  FAIL shoulder: cheaper than holding the setpoint  [4.76 vs 3.96]
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

6 of 133 STRESS CHECKS FAILED
rc=1

Last 60 lines of shard 1/4 log, failing script excerpt:
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.36x (352x x 1.1 wobble), sweep budget 0.93x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  FAIL shoulder: cheaper than holding the setpoint  [4.76 vs 3.96]
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

7 of 133 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py

SKIP: tests/harness_headers.py (fast shard 3/4 runs it)

########## wall clock ##########
     780s  python3 tests/stress.py
     781s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          did NOT run -- no changed file is in its measured closure (closure: 3 files)

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

real	13m2.386s
user	30m31.605s
sys	0m9.596s
rc=1
TOKENS input_tokens=64 output_tokens=20286 cache_creation_input_tokens=74312 cache_read_input_tokens=2019682 turns=32
METER started=2026-12-23T12:10:51Z finished=2026-12-23T13:04:59Z wall_s=3248 logs_bytes=133569 model=claude-haiku-5-5
