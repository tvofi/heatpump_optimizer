# R13-SEAM-READINGS, state

Code: refs/heads/handoff-wip/r13-seam-readings-wip. Base: r13-replay-home-wip 397aae14c6e3 and main 33fe6194ce6a, both merged.

Done
- All 14 findings in code with a check each (tests/features_inputs.py, last sections); finders' harnesses at both ends.
- slot_use.py: one table of when anything stands on a slot. inputs.py: one reader with the caller's clock; a source that never repeats is held to its own longest silence.
- Null control: dev/audit/harnesses/r13_seam_readings.py houses, 73 installs, 0 plan inputs moved.
- prework rows 3, 8 and 9.

Next
- the rest of the scoped gate, mutation pins, closures, structure re-record (three rows down), body, the squash with coordinator.py last, handoff.

Ruled out
- answering `not_configured` for a slot not in use: the reading still feeds a shown value, so only its problem is silenced.
- an age limit for a fan's flag (row 11): a flag is pushed on change and rests for months; `unavailable` says it is gone.
- taking the mode before the seed but keeping two verdicts on the slab: one verdict, on this cycle's signals.
