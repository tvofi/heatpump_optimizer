# main-47d1ccda-g: stress.py full cloud run

head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
base=v11.0.5 (commit 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62)
golden_ref=957fc661c1dac3969162e424fc1157738c600bd5

## Commands and return codes
stage head-run1 start 2026-12-23T23:42:27Z
published c9be6c74d83712ac3cf0c2cf9e264c3b7da44893: VERDICT: RUNNING base-run2
To https://github.com/tvofi/heatpump_optimizer
 ! [remote rejected]       477e14cdf6abcd1d03f59d31bcf8ae54d0eeec66 -> ciproxy/main-47d1ccda-g (cannot lock ref 'refs/heads/ciproxy/main-47d1ccda-g': is at c9be6c74d83712ac3cf0c2cf9e264c3b7da44893 but expected bf0b1bd5841beb224df002d9fff77f14ed19aa31)
error: failed to push some refs to 'https://github.com/tvofi/heatpump_optimizer'
PUBLISH FAILED for: VERDICT: RUNNING head-run1
EXIT before final publish; finished:; not run: run1 run2 run3
EXIT before final publish; finished: run1; not run: run2 run3
To https://github.com/tvofi/heatpump_optimizer
 ! [rejected]              8621f5539f947f9cb1510d54ada53e1931b9bede -> ciproxy/main-47d1ccda-g (non-fast-forward)
error: failed to push some refs to 'https://github.com/tvofi/heatpump_optimizer'
hint: Updates were rejected because a pushed branch tip is behind its remote
hint: counterpart. If you want to integrate the remote changes, use 'git pull'
hint: before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
PUBLISH FAILED for: main-47d1ccda-g: stress.py partial result
run1 (head) rc=143
stage base-run2 start 2026-12-23T23:42:57Z
To https://github.com/tvofi/heatpump_optimizer
 ! [rejected]              3e355d8ae38868cd5b77b6ff387bfab5d855d864 -> ciproxy/main-47d1ccda-g (non-fast-forward)
error: failed to push some refs to 'https://github.com/tvofi/heatpump_optimizer'
hint: Updates were rejected because a pushed branch tip is behind its remote
hint: counterpart. If you want to integrate the remote changes, use 'git pull'
hint: before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
PUBLISH FAILED for: VERDICT: RUNNING base-run2
published 37fdf193f4a8b0c80b10a22619328e8c06d66705: main-47d1ccda-g: stress.py partial result
run2 (base v11.0.5) rc=143
stage head-run3 start 2026-12-23T23:42:59Z
published 93570817ac5380aa03de06d4d6476433503c1c01: VERDICT: RUNNING head-run3
EXIT before final publish; finished: run1; not run: run2 run3
EXIT before final publish; finished: run1 run2; not run: run3
To https://github.com/tvofi/heatpump_optimizer
 ! [rejected]              e03028e127d7dbfa7cec21d68697a0cb78bee209 -> ciproxy/main-47d1ccda-g (non-fast-forward)
error: failed to push some refs to 'https://github.com/tvofi/heatpump_optimizer'
hint: Updates were rejected because a pushed branch tip is behind its remote
hint: counterpart. If you want to integrate the remote changes, use 'git pull'
hint: before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
PUBLISH FAILED for: main-47d1ccda-g: stress.py partial result
run2 (base v11.0.5) rc=143
stage head-run3 start 2026-12-23T23:44:22Z
To https://github.com/tvofi/heatpump_optimizer
 ! [rejected]              612cc61ee84fe9b627496544402e5e560b1f749f -> ciproxy/main-47d1ccda-g (non-fast-forward)
error: failed to push some refs to 'https://github.com/tvofi/heatpump_optimizer'
hint: Updates were rejected because a pushed branch tip is behind its remote
hint: counterpart. If you want to integrate the remote changes, use 'git pull'
hint: before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
PUBLISH FAILED for: VERDICT: RUNNING head-run3
published 0fcf2a810c31344a280c7db6c78d00f63a1b332d: main-47d1ccda-g: stress.py partial result
run3 (head again) rc=143

## FAIL lines
PUBLISH FAILED for: VERDICT: RUNNING head-run1
PUBLISH FAILED for: main-47d1ccda-g: stress.py partial result
PUBLISH FAILED for: VERDICT: RUNNING base-run2
PUBLISH FAILED for: main-47d1ccda-g: stress.py partial result
PUBLISH FAILED for: VERDICT: RUNNING head-run3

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
### run3.log
  ok   production calls: a spec the baseline cannot build is new, and a capture that counted nothing is unmetered
  ok   the live ceiling covers the measured CI ruler-vs-real expansion
  ok   a single kernel reading over the factor whose re-measured medians read clean on both trees fails nothing (round-9 #1947: the nightly's 2.13x null)
  ok   ...and a reading over the factor whose re-measured medians sit over it still fails, so a genuinely slower kernel is caught through the same path (round-5 D9-07's intent)
  ok   the basin tolerance sits between float drift and the smallest measured flip
  ok   a simulate allowance excuses its scenario while the baseline predates the change

VERDICT: FAIL
