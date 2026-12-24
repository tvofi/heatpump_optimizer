# main-47d1ccda-g: stress.py full cloud run

head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
base=v11.0.5 (commit 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62)
golden_ref=957fc661c1dac3969162e424fc1157738c600bd5

## Commands and return codes
stage head-run1 start 2026-12-23T23:44:37Z
published c5a850a0b41d809b81664c7cf8ceada5594dabf1: VERDICT: RUNNING head-run1
run1 (head) rc=0
stage base-run2 start 2026-12-24T00:00:04Z
published 53c0c0062bd4785d174764c9ff6c849f758058ba: VERDICT: RUNNING base-run2
run2 (base v11.0.5) rc=1
stage head-run3 start 2026-12-24T00:13:59Z
published 1c147cdf9c25f1badc861a677b6b263cb56b66f6: VERDICT: RUNNING head-run3
run3 (head again) rc=0

## FAIL lines
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [115.1 s of solver CPU vs 1.5 s of reference CPU = 75.05x, over the 68.54x budget]
1 of 133 STRESS CHECKS FAILED

## Ratios and per-scenario reds
### commands.log
### run1.log
  ok   production calls: a spec the baseline cannot build is new, and a capture that counted nothing is unmetered
  ok   the live ceiling covers the measured CI ruler-vs-real expansion
  ok   a single kernel reading over the factor whose re-measured medians read clean on both trees fails nothing (round-9 #1947: the nightly's 2.13x null)
  ok   ...and a reading over the factor whose re-measured medians sit over it still fails, so a genuinely slower kernel is caught through the same path (round-5 D9-07's intent)
  ok   the basin tolerance sits between float drift and the smallest measured flip
  ok   a simulate allowance excuses its scenario while the baseline predates the change
  ok   ...and the hook is restored, so nothing downstream is left wrapped
  ok   every call-graph leaf of the simulation surface is metered, or reached only through metered seams (round-6 D9-02)
  ok   ...and dropping a metered seam from the hook set moves its leaves to uncovered (green is not unconditional)
  ok   ...and a leaf primitive added to the model is reported even with the DHW seam metered (it is a closure, not one seam)
  solver-work baseline: 54 scenarios from 957fc661c1dac3969162e424fc1157738c600bd5 (957fc661c1da), captured in 114 s on this machine
  calibration overhead: 1.8 s of wall clock for 61 samples
  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
  solver work: 54 of 54 scenarios judged against the baseline captured beside this run, at 1.80x; 0 re-planned by this branch, 0 new here, 0 dropped
  whole-solve CPU: median 1.000x of the baseline beside this run over 54 of 54 covered scenarios, on work the counts vouch for; factor 1.414x
  ok   the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)
  ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
  ok   production calls were captured on this tree and the baseline
  whole sweep: 108.3 s of solver CPU against 1.6 s of reference CPU = 68.23x; same-host sweep CPU: 108.3 s vs baseline 106.9 s = 1.0127x over 54 scenario(s); factor is 1.414x (reference ratio 68.23x vs fallback 68.54x)
  detection on THIS machine: per-scenario ceiling 1.15x (352x x 1.1 wobble), sweep budget 1.00x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   a cycling cost reduces compressor starts
  ok   negative prices are exploited rather than ignored
### run2.log
  ok   production calls: a spec the baseline cannot build is new, and a capture that counted nothing is unmetered
  ok   the live ceiling covers the measured CI ruler-vs-real expansion
  ok   a single kernel reading over the factor whose re-measured medians read clean on both trees fails nothing (round-9 #1947: the nightly's 2.13x null)
  ok   ...and a reading over the factor whose re-measured medians sit over it still fails, so a genuinely slower kernel is caught through the same path (round-5 D9-07's intent)
  ok   the basin tolerance sits between float drift and the smallest measured flip
  ok   a simulate allowance excuses its scenario while the baseline predates the change
  ok   ...and the hook is restored, so nothing downstream is left wrapped
  ok   every call-graph leaf of the simulation surface is metered, or reached only through metered seams (round-6 D9-02)
  ok   ...and dropping a metered seam from the hook set moves its leaves to uncovered (green is not unconditional)
  ok   ...and a leaf primitive added to the model is reported even with the DHW seam metered (it is a closure, not one seam)
  solver-work baseline: 54 scenarios from 957fc661c1dac3969162e424fc1157738c600bd5 (957fc661c1da), captured in 120 s on this machine
  calibration overhead: 1.8 s of wall clock for 61 samples
  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
  solver work: 54 of 54 scenarios judged against the baseline captured beside this run, at 1.80x; 0 re-planned by this branch, 0 new here, 0 dropped
  whole-solve CPU: median 0.955x of the baseline beside this run over 54 of 54 covered scenarios, on work the counts vouch for; factor 1.414x
  ok   the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)
  ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
  ok   production calls were captured on this tree and the baseline
  detection on THIS machine: per-scenario ceiling 1.06x (352x x 1.1 wobble), sweep budget 0.91x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   a cycling cost reduces compressor starts
  ok   negative prices are exploited rather than ignored
### run3.log
  ok   production calls: a spec the baseline cannot build is new, and a capture that counted nothing is unmetered
  ok   the live ceiling covers the measured CI ruler-vs-real expansion
  ok   a single kernel reading over the factor whose re-measured medians read clean on both trees fails nothing (round-9 #1947: the nightly's 2.13x null)
  ok   ...and a reading over the factor whose re-measured medians sit over it still fails, so a genuinely slower kernel is caught through the same path (round-5 D9-07's intent)
  ok   the basin tolerance sits between float drift and the smallest measured flip
  ok   a simulate allowance excuses its scenario while the baseline predates the change
  ok   ...and the hook is restored, so nothing downstream is left wrapped
  ok   every call-graph leaf of the simulation surface is metered, or reached only through metered seams (round-6 D9-02)
  ok   ...and dropping a metered seam from the hook set moves its leaves to uncovered (green is not unconditional)
  ok   ...and a leaf primitive added to the model is reported even with the DHW seam metered (it is a closure, not one seam)
  solver-work baseline: 54 scenarios from 957fc661c1dac3969162e424fc1157738c600bd5 (957fc661c1da), captured in 135 s on this machine
  calibration overhead: 2.0 s of wall clock for 61 samples
  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
  solver work: 54 of 54 scenarios judged against the baseline captured beside this run, at 1.80x; 0 re-planned by this branch, 0 new here, 0 dropped
  whole-solve CPU: median 0.967x of the baseline beside this run over 54 of 54 covered scenarios, on work the counts vouch for; factor 1.414x
  ok   the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)
  ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
  ok   production calls were captured on this tree and the baseline
  whole sweep: 121.5 s of solver CPU against 1.7 s of reference CPU = 70.24x; same-host sweep CPU: 121.5 s vs baseline 127.4 s = 0.9538x over 54 scenario(s); factor is 1.414x (reference ratio 70.24x vs fallback 68.54x)
  detection on THIS machine: per-scenario ceiling 1.20x (352x x 1.1 wobble), sweep budget 0.98x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   a cycling cost reduces compressor starts
  ok   negative prices are exploited rather than ignored

VERDICT: PASS
