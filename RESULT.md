INCOMPLETE: pins joined and green at 30185083e6121b7f974ceee2dee00add83ac1c1d; hot water joined at 23c0c84286dc706cd092f9ef904ef04083988cd7 with 1 red check.
Branches: handoff-wip/r13-seam-pins-2, handoff-wip/r13-hot-water-step-2. pins/ and hw/ hold BODY.md (lint 0 errors; red history not read in this box; licence box ticked by me) and TITLE.txt.
Pins resolutions: merged with base e3455b4659 (the solve record those commits had merged); a plain merge conflicted in optimizer.py, tariff.py, the harness, features*.py, guard_pins.py and the ledger.
- Every file but structure_budgets.json carries each parent's added and removed lines unchanged (read back against both).
- structure_budgets.json: summed, then recorded down to class_excess_loc 13545, module_excess_loc 16289.
- Test-only commit on top: the 400-point sensor_trajectory stub stopped features.py; a792550547a6 alone stops the same way.
Hot water: no conflict; same read-back, budgets summed.
Pins, exit 0 each: entities 3535, features 6452, features_model 1231, features_dhw 226, features_plan 726, doc_claims 493, structure passed (middle three one commit earlier; only features.py differs).
Hot water, exit and count: entities 0 (3535), features 0 (6452), features_model 0 (1234), features_dhw 0 (240), features_plan 1 (1 of 726 failed), doc_claims 0 (493), structure 0 (passed).
Red: "five billed hours ... (#5259)", hot-water arm: kept = winner, 2 starts, 520.036. At 393 alone: 1 start 508.464 vs 519.82. No-hot-water arm unchanged.
Why: the level re-solve of the 520.911 one-start end stops at nit 8 (true 523.626); at 393 it ran 140 iterations to 508.464.
For the lead: the solve record's starts and gain are lost in this house with hot water; the review's "restate the margin, keep the starts" was for another join, where starts were 1 and 1. Decide: fix the re-solve, or restate.
Figures in both bodies were not re-measured at the joined heads.
