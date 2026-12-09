Ruling: decision: owner (verdict d09d3c57b6, "Decisions routed") -- keep today's ScaleProbe.reset rule.

What it does: on a newly measured-heat install, ScaleProbe.reset keeps a stored does_not_follow latch, so the stored COP scale stays until heat-reading folds walk it; the configured scale is not restored on that reset. The approved design 63bfcad54b7d97840add0bd627b1110f56eaddb3 builds as written: P2 changes no accuracy.py line, and a test pins the latch reading.

Authority: decided 2026-12-09T08:35Z under mandate 6893738184 (scope all, in force to 2026-12-15T12:00Z). The owner was asked at 08:29Z and had not answered after 5 minutes. If the owner overrules ("restore the configured scale"), the design's carry-3 section gains an accuracy.py change and goes back to the designer before any build continues.
