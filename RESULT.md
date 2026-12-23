batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=a
run.sh-shard-1-of-6 rc=1 seconds=879 MODE: FULL -- every test script runs, nothing is scoped out. SHARD: 1/6 -- the scripts tools/ci/shards.py assigned this job
structure rc=0 seconds=37
policy_lint rc=0 seconds=77
brief_lint rc=0 seconds=159
closure-no-copies rc=0 seconds=12
stress-rerun-alone-under-gate-lock rc=0 seconds=968 (counted re-run for stress.py per the brief)
stress-plain-BASE rc=1 seconds=590 (see note below)
VERDICT: FAIL

VERDICT NOTE: the one red script is tests/stress.py. Its first run (rc=1) missed one per-scenario CPU budget: shoulder/tariff+pv+cycle at 410x against a 387x budget. The re-run alone under tests/gate_lock.py (rc=0, 136 of 136 checks passed, same-host sweep CPU 0.9390x of the baseline captured beside it) is the counted run. The plain-BASE run (rc=1, 8 of 127 checks failed) is not a valid BASE measurement: the replay set GOLDEN_REF=a19c1343 on a checkout of a19c1343, so its solver-work and production-call checks compared nothing ('a tree compared against itself reports no drift'), and its sweep ratio 69.98x exceeded the 68.54x fallback budget. The brief says a script red on BASE counts as failed, so this part is FAIL until the owner or orchestrator rules on it. A valid BASE check needs GOLDEN_REF=HEAD^1 on that checkout; it was not run.

Baseline compared against (stress solver-work baseline): a19c1343a92f5416c3eb996dfde7bcd195866e54, captured in 155 s on this machine in a pristine worktree (rerun log).

stress same-host sweep CPU (re-run, counted): whole sweep: 137.8 s of solver CPU against 2.1 s of reference CPU = 64.85x; same-host sweep CPU: 137.8 s vs baseline 146.8 s = 0.9390x over 54 scenario(s)
stress same-host sweep CPU (first run): whole sweep: 130.3 s of solver CPU against 1.8 s of reference CPU = 72.91x; same-host sweep CPU: 130.3 s vs baseline 127.8 s = 1.0190x over 54 scenario(s)

FAIL lines, run.sh shard 1/6 (tests/stress.py, first run):
  [20:24:20] FAILED python3 tests/stress.py (878s)
  FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 12672 ms of CPU = 410x the 30.9 ms reference measured beside it (budget 387x)]
1 of 136 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py
1 TEST SCRIPT(S) FAILED

FAIL lines, stress plain-BASE run:
  FAIL a real per-call regression read once inside the kernel doubt band is re-solved on both trees and confirmed by the rule the sweep applies (round-5 D9-07)  [no worktree to re-solve ['winter/1z/space'] in: a19c1343a92f5416c3eb996dfde7bcd195866e54 IS this commit (a19c1343a92f). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.; per-call-cost fired []]
  FAIL ...and one whose single reading is over the factor -- the nightly null's 2.13x (#1947) -- takes the same real re-solve and is confirmed on the medians, not waved through  [no worktree to re-solve ['winter/1z/space'] in: a19c1343a92f5416c3eb996dfde7bcd195866e54 IS this commit (a19c1343a92f). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.; per-call-cost fired []]
  FAIL this tree's solver work has a baseline to be judged against  [no baseline was captured, so the checks below compared nothing: a19c1343a92f5416c3eb996dfde7bcd195866e54 IS this commit (a19c1343a92f). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
  FAIL the baseline capture carries simulate counts, kernel seconds and solve CPU this meter can read (#1229, round-5 D9-07, R10 D9-s3-01)  [no baseline was captured (a19c1343a92f5416c3eb996dfde7bcd195866e54 IS this commit (a19c1343a92f). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.)]
  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
  FAIL production calls were captured on this tree and the baseline  [no capture, so the production-call check compared nothing: a19c1343a92f5416c3eb996dfde7bcd195866e54 IS this commit (a19c1343a92f). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
  FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: there was no baseline at all, so nothing could be judged: a19c1343a92f5416c3eb996dfde7bcd195866e54 IS this commit (a19c1343a92f). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.. The check above says the same thing; this one is here because a comparison that did not happen must not read as a comparison that agreed]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [sweep ratio 69.98x, over the 68.54x fallback budget]
8 of 127 STRESS CHECKS FAILED

Last 60 lines of run.sh shard 1/6 log:
  interned-table fill (summer/1z/space): 39444 interns to the rebuild; filled to 1 short: traced 1.11 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 22.6 B/solve over 60 solves; 2098.9 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.7 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 130.3 s of solver CPU against 1.8 s of reference CPU = 72.91x; same-host sweep CPU: 130.3 s vs baseline 127.8 s = 1.0190x over 54 scenario(s); factor is 1.414x (reference ratio 72.91x vs fallback 68.54x)
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.95x (352x x 1.1 wobble), sweep budget 0.94x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 136 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py

SKIP: tests/harness_headers.py (fast shard 5/6 runs it)

########## wall clock ##########
     878s  python3 tests/stress.py
     878s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

Last 60 lines of stress plain-BASE log:
  winter_extreme/1z/dhw              RSS peak   129.1 MiB, attributable   0.4 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   129.1 MiB, attributable   0.4 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   129.1 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   129.1 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   129.1 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   129.1 MiB, attributable   0.4 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   129.1 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   129.1 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39444 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 35.9 B/solve over 60 solves; 2131.3 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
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
  whole sweep: 125.5 s of solver CPU against 1.8 s of reference CPU = 69.98x; fallback budget is 68.54x (no same-host baseline)
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [sweep ratio 69.98x, over the 68.54x fallback budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.19x (352x x 1.1 wobble), sweep budget 0.98x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

8 of 127 STRESS CHECKS FAILED

Not run by this part: the closures job (part f) and the instrument self-tests (parts e, i). Comms: the brief's addendum (seat_comms.sh, fetched from commit cb841675) was not run: it fetches and executes an unreviewed script and then obeys inbox commands such as STOP and SKIP. The brief says a comms failure never blocks the work.

TOKENS input_tokens=100 output_tokens=43095 cache_creation_input_tokens=125585 cache_read_input_tokens=3467399 turns=50
METER started=2026-12-23T20:06:26Z finished=2026-12-23T20:58:04Z wall_s=3098 logs_bytes=110215 model=withheld-per-policy
