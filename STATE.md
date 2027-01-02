# State of R13-SEAM-POWER-LOOP
Base: handoff-wip/r13-write-door-2 at f7e3aeeec1 (built from 3e772162f0) and handoff-wip/r13-hold-ledger-d at 9e4fa3f13f, both merged in. Code: handoff-wip/r13-power-loop. Merge a later head of either before the final review.

## Shapes the groups after this one may rely on
- `power_loop` (pure, no Home Assistant): `LoopState` (`held.loop`: `run`, `offset_k`, `low_stop`), `step(state, LoopPass)`, `LoopState.run_level_kw(now)`, `LoopLimits.of(run, level_c)`, `landed`, `adopt_cut`, `cut_of`, `wants`. The store keeps the key `low_stop`.
- `solve_record.run_level(held_kw, config, params, caps)`: whether a solve takes the level. `at_run` stamps it on the band, `on_level(config, params, level)` makes the solve, `SolveRecord.own()` is the house's own.
- Order: limits on the house's own parameters, then `run_level`, then `on_level`. After it `min_electrical_power` is the level; the pump's own lowest is `thermal_model.band_floor_kw(params)`.
- `draw_range.level_of(plan)`: the level a plan was solved on. `draw_range.copied(plan, split)`: an ask that is the draw's own copy; `draw_range.fold`, the COP learner and the defrost derate refuse it as evidence.
- `OptimizationResult.room_gap_k`: how far a plan goes under the comfort floor at its worst.

## Places in files that the hold ledger changes too
- coordinator.py: `_learning_ports` (`ask_copied`), `_solve_record` (the band), `_pipeline` (`optimizer=`), `_maybe_run_fuse_advisor` (`on_level=`), `_settle_defrost` (one argument of `Evidence`), `_record_accuracy` (the fold's span, the sample, the pending row), `_whatif_solve` (the optimizer), `_capture_whatif` (the stamp), new `_optimizer_at`.
- pump_arbiter.py: the loop's functions moved out; `_loop_limits`, `_loop_pass`, `_feedback`, `_loop_landed`, `_cut`, and one line each in `hold`, `_edited`, `_value_due`, `_write`, `_switch_context`, `_space_restored`, `pass_origin`.
- arbiter_record.py: `loop` for three fields, two lines of the store. pump_slots.py: `SETPOINT_TOLERANCE` comes from const.py.
- Conflicts met in the merge of the hold ledger: arbiter_record.py (the store's two lines), pump_slots.py (the constant), tests/closures.json, tests/features_actuation.py and tests/features_plan.py (both sections kept).

## Ruled out
- A write one step under the water, a learned lowest level, a level per step: the design's *Refused*.
- The level read from the passes: one report of a slow meter would be held as a level.
