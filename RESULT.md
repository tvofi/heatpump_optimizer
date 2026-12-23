# main-47d1ccda-g: stress.py full cloud run

head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
base=v11.0.5 (commit 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62)
golden_ref=957fc661c1dac3969162e424fc1157738c600bd5

## Commands and return codes
stage head-run1 start 2026-12-23T23:36:34Z
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
remote: 
remote: Create a pull request for 'ciproxy/main-47d1ccda-g' on GitHub by visiting:        
remote:      https://github.com/tvofi/heatpump_optimizer/pull/new/ciproxy/main-47d1ccda-g        
remote: 
published 140b73b1d80853af0c32c04e5046513ce2fca905: VERDICT: RUNNING head-run1
EXIT before final publish; finished:; not run: run1 run2 run3
published bf0b1bd5841beb224df002d9fff77f14ed19aa31: main-47d1ccda-g: stress.py partial result
run1 (head) rc=143
stage base-run2 start 2026-12-23T23:42:26Z

## FAIL lines
(none)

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
  solver-work baseline: 54 scenarios from 957fc661c1dac3969162e424fc1157738c600bd5 (957fc661c1da), captured in 141 s on this machine
  calibration overhead: 2.3 s of wall clock for 61 samples

VERDICT: RUNNING base-run2
