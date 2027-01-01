# State, fix-r13-solve-record
Base: refs/heads/handoff-wip/r13-comfort-money-wip, merged at 28f623414d (main 4989674191). Code: refs/heads/handoff-wip/r13-solve-record-wip.
Done: the scalar objective is row 0 of the batch; one tariff form with the tie gap of #5259; the frozen record `_PlanRecord`/`_PlayedPlan` in place of `_space_avail` and `_dhw_requirement`; walk, end state and zone tracks of the space path from one batch row; GapTerms, make_sample gone (#5408); P08/P09 rest (`_Descents`, `_cop_column`, `walk_to_shortfall`, `held`, in-order runs) removed; finders' figures read at both ends by dev/audit/harnesses/r13_solve_record_findings.py; archscore dS +0.8074 IMPROVES; mypy clean.
Measured: 10 of 106 houses move at 12 h, all expected (4 heated upper slab #5348, 4 peaks not by day #5259, 2 learned approach #5119). Goldens: 1 of 50 moves, cool_rainy_summer, cost 3.4e-6 lower, objective equal to 1e-12.
Run again after the base moved to 9942c8099f: houses null, goldens, guard_pins, features_surface. 28f623414d added pins and one test line alone: nothing measured again for it.
Next: full scripts on the final tree; houses on the final tree and CPU; structure record; pins; golden claim; body; clean commits; prepr scoped; handoff.
Ruled out: the second continuation (`_with_group_continuation`): R13-SEAM-OBJECTIVE alone. params_over_10 rest (3) is R13-STEP-INPUT's.
Edits coordinator.py: none.
