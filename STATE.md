# R13-SEAM-READINGS, state

Code: refs/heads/handoff-wip/r13-seam-readings (two commits on the merge of the base and main, coordinator.py last); working twin refs/heads/handoff-wip/r13-seam-readings-wip. Base: r13-replay-home-wip 08c11494b81c (rewritten since 397aae14c6e3) and main 33fe6194ce6a.
Measured again after that move: the null control over 73 houses, the D1-s2 energy harness, the scoped scripts, pins, closures, archscore. The other finders' harnesses ran at the same product code but cycle_draw.py, on the old base.

Done
- All 14 findings in code with a check each (tests/features_inputs.py, last sections); finders' harnesses at both ends.
- slot_use.py: one table of when anything stands on a slot. inputs.py: one reader with the caller's clock; a house meter that never repeats is held to its own record.
- Null control: dev/audit/harnesses/r13_seam_readings.py houses, 73 installs, 0 plan inputs moved.
- prework rows 3 (house meter), 8 and 9.
- Live review, notes 1 to 12, and the second reader's two notes: all settled; those on behaviour have a check in the tree, note 8 (files) and 11 (wording) none.

Next
- nothing of this group; the base branch has to merge first. A second reader found faults in that base's own change (probe/pre-t-par-c-replay-home); they are repaired there, and this branch takes them by a merge.

Ruled out
- an age limit for what one machine shows (pump, flow, COP, frequency): a live one that runs steadily looks the same as a dead one.
- answering `not_configured` for a slot not in use: the reading still feeds a shown value, so only its problem is silenced.
- an age limit for a fan's flag (row 11): a flag is pushed on change and rests for months; `unavailable` says it is gone.
- taking the mode before the seed but keeping two verdicts on the slab: one verdict, on this cycle's signals.
