Question: may #4333's structure raise stand under mandate 7761231887 (scope all), with the coord_footprint +3 rise explained in the body's `## Architecture score` section (gate.py's explained-rise path), when score.py still reads WORSENS on this PR's own delta? Or must the fixer first pay coord_footprint back to 2520, and if so, with which change?

Seat fixer-r11-owner-two-tank-coupling-cop-4333-c-1218. Brief step 2 says to stop if score.py still reads WORSENS or inadmissible on this PR's own delta. The refusing command and its last lines, after origin/main 88f91c73 (#4301 merged) was merged into 64588a885df7 with no conflict (head 707b584dbe):

    $ python3 tools/audit/archscore/score.py --diff origin/main
    Architecture score: dS -0.0017 WORSENS (inadmissible: coord_footprint 2520->2523)
      coord_footprint 2520 -> 2523  -0.0017

`python3 tests/structure.py` reads STRUCTURE RATCHET PASSED at that head. The predecessor already re-recorded the head's budgets, so this PR raises module_excess_loc 21508 -> 21603, class_excess_loc 16415 -> 16446 and max_class_loc 7445 -> 7449 over main's caps.

Per function, the change is metrics/footprint.coord_footprint's charged list at the head minus the same list at origin/main 88f91c73. Only two entries differ; at an unchanged tree the two lists are identical and the total stays 2520:
- HeatPumpOptimizerCoordinator._cop_reference_curve 10 -> 12. `observed = ...` is a new BoolOp statement. `at = dhw_reference_temp(..., float(...), ...)` replaces `tank = float(...)`, which counted as plumbing; the nested call now counts.
- coordinator._fold_flow_lift 16 -> 17: the fold_charge and fold_coupling calls, minus the guards it merged.

Payments considered and not taken:
- Move float() into dhw_reference_temp so that `at = ...` reads as delegation (-1). It improves no code: it only changes what the counter sees, which counts as gaming the score (CLAUDE.md rule 2).
- Inline `observed` (-1). This duplicates the expression in two arms.
- Move the reference choice into a pure flow_meter function. Each arm's return stays in the coordinator, so this pays little or nothing, and it reworks reviewed code.
No change found pays 3 and also improves the architecture.

Still owed if the raise stands: `mutation_table.py --pin-killed --base origin/main` (it took over 75 min at 143 sites), the vacuous_probe.py rule-C answers, and scoped prepr. The code is at handoff/r11-owner-two-tank-coupling-cop-4333-c-1218. The body's P3 carry line now matches roster carry 5 of R11-OWNER-TWO-TANK-COUPLING-COP.
