run1 BASE rc=1 solver=113.9 ref=1.7 ratio=68.98x
run2 HEAD rc=1 solver=115.2 ref=1.7 ratio=68.89x
run3 BASE rc=1 solver=112.8 ref=1.6 ratio=69.69x
run4 HEAD rc=1 solver=112.3 ref=1.6 ratio=69.93x

BASE mean ratio=69.335x HEAD mean ratio=69.41x delta=+0.075x (+0.11%)
(BASE min-max 68.98-69.69, BASE-to-BASE spread 0.71, widened 68.27-70.40; both HEAD ratios inside)

VERDICT: NOISE

Budget line: whole sweep: <solver> of solver CPU against <ref> of reference CPU = <ratio>; budget is 68.54x
FAIL lines (all four runs, BASE and HEAD alike; stress.py exits 1, "1 of 123 STRESS CHECKS FAILED"):
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [113.9 s of solver CPU vs 1.7 s of reference CPU = 68.98x, over the 68.54x budget]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [115.2 s of solver CPU vs 1.7 s of reference CPU = 68.89x, over the 68.54x budget]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [112.8 s of solver CPU vs 1.6 s of reference CPU = 69.69x, over the 68.54x budget]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [112.3 s of solver CPU vs 1.6 s of reference CPU = 69.93x, over the 68.54x budget]
Note: the merge base itself exceeds the budget on this box, so the over-budget ratio is not attributable to #4349.
METER started=2026-12-19T02:43:34Z finished=2026-12-19T03:31:43Z model=claude-sonnet-5-5
