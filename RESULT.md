head=752b46c2ccbba75713a57d595ad6432c6f52a9a8
main=9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
stress-head rc=0
stress-main rc=1
VERDICT: PASS (stress-head rc=0)

Note: stress-main failed 7 checks only because origin/main IS the baseline ref (a tree compared against itself; "no worktree to re-solve", run with GOLDEN_REF=HEAD^1) -- an artifact of the null control, not a main defect. Head passed all 123 checks.

## stress-head: FAIL/assert/Traceback lines
## stress-head: last 80 lines
  summer/1z/space/valve              RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.1 MiB (recorded 76 / 0 / 0.8)
  summer/2z/dhw                      RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.8 MiB (recorded 84 / 8 / 1.8)
  summer/2z/dhw/pin-off              RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.8 MiB (recorded 82 / 6 / 1.8)
  summer/2z/space                    RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.3 MiB (recorded 77 / 1 / 1.3)
  summer/2z/space/valve-direct-slab  RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.3 MiB (recorded 80 / 3 / 1.3)
  summer/2z/space/wood-two-tank      RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.4 MiB (recorded 78 / 2 / 1.4)
  summer_negative/1z/dhw             RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.8 MiB (recorded 81 / 6 / 1.8)
  summer_negative/1z/space           RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.1 MiB (recorded 76 / 0 / 0.9)
  summer_negative/2z/dhw             RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.8 MiB (recorded 84 / 8 / 1.8)
  summer_negative/2z/space           RSS peak   112.3 MiB, attributable   0.2 MiB, traced   1.3 MiB (recorded 79 / 3 / 1.3)
  typical_slab/shoulder              RSS peak   112.3 MiB, attributable   0.2 MiB, traced   2.1 MiB (recorded 85 / 9 / 1.8)
  typical_slab/winter                RSS peak   112.3 MiB, attributable   0.2 MiB, traced   3.3 MiB (recorded 92 / 14 / 3.4)
  winter/1z/dhw                      RSS peak   112.5 MiB, attributable   0.4 MiB, traced   3.3 MiB (recorded 84 / 12 / 3.4)
  winter/1z/space                    RSS peak   112.5 MiB, attributable   0.4 MiB, traced   1.1 MiB (recorded 78 / 2 / 0.9)
  winter/1z/space/pin-off            RSS peak   112.6 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 78 / 2 / 0.9)
  winter/2z/dhw                      RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter/2z/space                    RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 79 / 3 / 2.0)
  winter/cycle                       RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 84 / 9 / 3.5)
  winter/pv                          RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 8 / 3.5)
  winter/pv+cycle                    RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 82 / 13 / 3.5)
  winter/tariff                      RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 83 / 8 / 1.8)
  winter/tariff+cycle                RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   112.6 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   112.6 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   112.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   112.6 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39882 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 97.5 s of solver CPU against 1.5 s of reference CPU = 63.48x; budget is 68.54x
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.21x (352x x 1.1 wobble), sweep budget 1.08x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

ALL 123 STRESS CHECKS PASSED

## stress-main: FAIL/assert/Traceback lines
69:  FAIL a real per-call regression read once inside the kernel doubt band is re-solved on both trees and confirmed by the rule the sweep applies (round-5 D9-07)  [no worktree to re-solve ['winter/1z/space'] in: origin/main IS this commit (9c6f6d93eb5e). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.; per-call-cost fired []]
70:  FAIL ...and one whose single reading is over the factor -- the nightly null's 2.13x (#1947) -- takes the same real re-solve and is confirmed on the medians, not waved through  [no worktree to re-solve ['winter/1z/space'] in: origin/main IS this commit (9c6f6d93eb5e). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.; per-call-cost fired []]
146:  FAIL this tree's solver work has a baseline to be judged against  [no baseline was captured, so the checks below compared nothing: origin/main IS this commit (9c6f6d93eb5e). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
147:  FAIL the baseline capture carries simulate counts, kernel seconds and solve CPU this meter can read (#1229, round-5 D9-07, R10 D9-s3-01)  [no baseline was captured (origin/main IS this commit (9c6f6d93eb5e). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.)]
152:  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
154:  FAIL production calls were captured on this tree and the baseline  [no capture, so the production-call check compared nothing: origin/main IS this commit (9c6f6d93eb5e). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
155:  FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: there was no baseline at all, so nothing could be judged: origin/main IS this commit (9c6f6d93eb5e). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.. The check above says the same thing; this one is here because a comparison that did not happen must not read as a comparison that agreed]
263:7 of 120 STRESS CHECKS FAILED
## stress-main: last 80 lines
  summer/1z/space/valve              RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.1 MiB (recorded 76 / 0 / 0.8)
  summer/2z/dhw                      RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 84 / 8 / 1.8)
  summer/2z/dhw/pin-off              RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 82 / 6 / 1.8)
  summer/2z/space                    RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.3 MiB (recorded 77 / 1 / 1.3)
  summer/2z/space/valve-direct-slab  RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.3 MiB (recorded 80 / 3 / 1.3)
  summer/2z/space/wood-two-tank      RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.4 MiB (recorded 78 / 2 / 1.4)
  summer_negative/1z/dhw             RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 81 / 6 / 1.8)
  summer_negative/1z/space           RSS peak   112.2 MiB, attributable   0.3 MiB, traced   1.1 MiB (recorded 76 / 0 / 0.9)
  summer_negative/2z/dhw             RSS peak   112.3 MiB, attributable   0.4 MiB, traced   1.8 MiB (recorded 84 / 8 / 1.8)
  summer_negative/2z/space           RSS peak   112.4 MiB, attributable   0.5 MiB, traced   1.3 MiB (recorded 79 / 3 / 1.3)
  typical_slab/shoulder              RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.1 MiB (recorded 85 / 9 / 1.8)
  typical_slab/winter                RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 92 / 14 / 3.4)
  winter/1z/dhw                      RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 84 / 12 / 3.4)
  winter/1z/space                    RSS peak   112.4 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 78 / 2 / 0.9)
  winter/1z/space/pin-off            RSS peak   112.4 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 78 / 2 / 0.9)
  winter/2z/dhw                      RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter/2z/space                    RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 79 / 3 / 2.0)
  winter/cycle                       RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 84 / 9 / 3.5)
  winter/pv                          RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 8 / 3.5)
  winter/pv+cycle                    RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 82 / 13 / 3.5)
  winter/tariff                      RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 83 / 8 / 1.8)
  winter/tariff+cycle                RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   112.4 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   112.4 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   112.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   112.4 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39890 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 94.0 s of solver CPU against 1.5 s of reference CPU = 62.76x; budget is 68.54x
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.24x (352x x 1.1 wobble), sweep budget 1.09x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

7 of 120 STRESS CHECKS FAILED

TOKENS input_tokens=61 output_tokens=9222 cache_creation_input_tokens=66844 cache_read_input_tokens=1728051 turns=31
METER started=2026-12-16T16:08:43Z finished=2026-12-16T16:32:12Z wall_s=1409 logs_bytes=50450 model=claude-sonnet-5-5
