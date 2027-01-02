# State of fix-r13-notices

Code: handoff-wip/r13-notices-wip at 13510d0c5160811f62a87c6b6cb771abec006c4c (main 054dccdb97 merged). handoff-wip/r13-notices still points at 8199faf10d: do not hand that one in.
The first commit of the group, 4feb0aa9b3, holds D12-s2-78 alone and must stay its own commit.

Done since 1583977787
- N13 checked with the review's p_adopt5.py and the second reader's p_restart.py: no notice left at either.
- H1 refused with a measurement: through whole cycles with every solve, or every price fetch, failing, the plan is called stale after 120 minutes with the clock left alone and after 150 with it set back 1, 3 or 12 hours. Every cycle's first step stamps the plan anew; the probe runs no cycle. A check holds it.
- H2 built: the six one-sided limits. H3 built: an override set again is told. H4 built: no window needed now without hot water. H6 built: the set-up marks what a late write said. T1 checks added, T2 corrected.
- H5 and T3 are limits for the body.
- Four reds of tests/entities.py and two of tests/features_plan.py, features_actuation.py, all from before, corrected.
- Gate at 6505f5e023: all scripts green but entities.py (those four) and an unrecorded improvement of structure.py.
- Null control: 36 houses with hot water, nothing moved; 12 without, the named fields only.
- Architecture score: dS +1.0042.

Running: pins (base origin/main), the whole gate at this head.
Next: pins in, squash the wip commits over the merge, BODY.md, prepr scoped, push handoff-wip/r13-notices, Fix done.
