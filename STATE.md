# State of fix-r13-notices: done, see RESULT.md

Code: handoff-wip/r13-notices at e93b801c1f6c0179132ef61c90f14cd5a2c4ff23; its -wip twin is the same commit.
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

Running: nothing.
Next: the review of the head in RESULT.md.
