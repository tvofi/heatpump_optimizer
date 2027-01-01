# State, fix-r13-solve-record
Base: refs/heads/handoff-wip/r13-comfort-money-wip at 7d8f81fc2e75 (main 4989674191). Code: refs/heads/handoff-wip/r13-solve-record-wip.
Done: harness dev/audit/harnesses/r13_solve_record.py (base against base: 0 of 106 houses, 0 of 50 goldens moved); the scalar objective is row 0 of the batch and the tariff has one form with the tie gap of #5259; the frozen record `_PlanRecord`/`_PlayedPlan` in place of `_space_avail` and `_dhw_requirement`; the space path's walk, end state and zone tracks from one batch row.
Measured at 12 h, 30-minute steps: 10 of 106 houses move, all expected: 4 with a heated upper slab (#5348), 4 with peaks that are not by day (#5259), 2 with a learned approach (#5119, the saving alone).
Next: the tests onto the record; companions to the finders' harnesses; GapTerms and make_sample (#5408); P08/P09 rest (_Descents, _cop_column, walk_to_shortfall); CPU; gate; pins.
Ruled out: the second continuation (`_with_group_continuation`): the plan gives it to R13-SEAM-OBJECTIVE alone.
Edits coordinator.py: none.
