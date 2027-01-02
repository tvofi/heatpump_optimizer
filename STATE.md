# STATE
Done at b868bcf9760e39277469836d94acd20fa51f7f03. Left: nothing of the build.

When the chain or the quick solve moves, merge and rerun the whole scripts. Conflicts were read with `git merge-tree` at 12:15 UTC on 2 January:
- handoff-wip/r13-batch-chain 0f4d31d26edf: none.
- handoff-wip/r13-quick-solve-d 122b46b23370: none beyond the ten files it has with the base alone (translations, closures, guard_pins, work_budgets).
- handoff-wip/r13-emitter-known-2 ac48ebb63f27: tests/structure_budgets.json. Retake with `tests/structure.py --record`.
- handoff-wip/r13-emitter-known: the two ledger rows of `nzone_start_uas`. Take either side.

Where a later edit is most likely to meet this one:
- optimizer.py: one import, one field of `_Horizon` (`rooms`), the docstring of `_gil_yield`. `room_alloc.Day` calls `_solve_space` (positions as in `solve_space`), `_solve_objectives`, `_zone_walk` and `_space_avail`: a changed signature there breaks it without a conflict.
- zone_physics.py: `simulate_nzone` (sub-steps, `apart`, the curve), `_standing_span`, one field of `_SpanPlan`.
- thermal_model.py: one field of `WeatherSeries`, the unpacking in `simulate_trajectory_with_dhw`, and `nzone_pump_heat`, which lost its underscore.
- solve_gate.py: `_take_background`, `give_way` in `begin_solve` and `user_slot`. coordinator.py: `_plan_rooms` and one line of `_solve_tail`.
- tests/closures.json: rows added by hand by the import rule; CI records them anew.
