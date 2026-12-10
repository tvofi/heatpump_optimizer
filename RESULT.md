head=eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec
main=d7892d1cd28c67321a1a51682a55765ad5fde7b4
merged-tree=e6c70a5530e7aca29731564b6227b23dac6f315b
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself)
selftests rc=0 48 steps selected by selftest_scope.py select (MODE: SCOPED -- 48 step(s) run), run via selftest_step.sh in CI step order incl. launch/waiters; drift skipped (SELFTEST_TRACE empty on PR)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0
VERDICT: FAIL

NOTE: the only failing script in run.sh is tests/stress.py, one timing check: 'the sweep as a whole costs what it has always cost, relative to this machine [124.4 s solver CPU vs 2.3 s reference CPU = 53.07x, over the 52.44x budget]' (1 of 123 checks). It failed in run.sh (903s) while my self-tests ran concurrently, and failed again re-run alone (53.07x vs 52.44x, 1.2% over). Likely machine-timing noise on the cloud box, not a logic failure; all other 122 stress checks and every other script passed. Not bent.

--- run.sh failure summary
96:  [13:03:05] FAILED python3 tests/stress.py (903s)
5525:  ok   a pump command that FAILED is not remembered as done
12868:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
12872:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
12873:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
20674:1 of 123 STRESS CHECKS FAILED
20675:>>> FAILED: python3 tests/stress.py
20850:1 TEST SCRIPT(S) FAILED
--- last 60 lines of stress.py alone
  winter/tariff                      RSS peak   107.4 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 83 / 8 / 1.8)
  winter/tariff+cycle                RSS peak   107.4 MiB, attributable   0.3 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   107.4 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   107.4 MiB, attributable   0.3 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   107.4 MiB, attributable   0.3 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   107.4 MiB, attributable   0.3 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   107.4 MiB, attributable   0.3 MiB, traced   3.3 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   107.4 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   107.4 MiB, attributable   0.3 MiB, traced   1.9 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   107.4 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   107.4 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   107.4 MiB, attributable   0.3 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 42634 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.2 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter;
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 124.4 s of solver CPU against 2.3 s of reference CPU = 53.07x; budget is 52.44x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [124.4 s of solver CPU vs 2.3 s of reference CPU = 53.07x, over the 52.44x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.32x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenari
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.35x (244x x 1.1 wobble), sweep budget 0.99x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI ru
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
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

1 of 123 STRESS CHECKS FAILED
