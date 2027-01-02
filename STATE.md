# State of R13-CAPS-AND-FLOORS

Head: refs/heads/handoff-wip/r13-caps-and-floors at 3bcb846946e032bc865ab5e4a869f553d39e9653, on origin/main 307d9a2dff98. Four commits: tests, production, texts and docs, ledger and records.

## Done
- The approved design a2e3bc40d3fd with the eight notes of its third review.
- New modules: `ceilings.py` (one fold of every ceiling, the relief, the fuse's room), `power_limit.py` (the other automation's limit: source, memory, new plans, notice), `moisture.py` (the slow mean).
- The bundle merged as #5822 and the loop-cost repair as #5824 while this was built; both are in the base.

## Edits in coordinator.py (handoff-wip/r13-batch-c-on-bundle edits this file too)
- imports: `ceilings, moisture, power_limit` in, `CONF_INDOOR_HUMIDITY_ENTITY` out
- `_with_sensor_advisor`: one call, `issues.note_power_limit`
- `_event_memory`, `_load_event_memory`: the key `moisture_mean`
- `__init__`: `power_limit.source_for(self).follow(...)` after `InputReturnWatch`, whose request it shares
- `_fixed_mode_action`: `boost.within_fuse` on the row
- `arbiter_inputs`: `fuse_kw=`, and one read of the boost state for both its uses
- `_actuate_plan`: `power_limit.source_for(self).landed()` before the return
- `_update_current_state`: the fuse's room after the house power; the mean after `record_secondary`
- `_build_data_dict`: `**power_limit.published(...)` last in the spread
- `_indoor_humidity_value` removed, `_mold_floor_series` rewritten
- `_run_system_identification`: one argument to the hold reason, `fuse_left_kw` to the step
- `_solve_readings`: `user_blocked`, `outside_kw`, `plan_life_min`

## Next
- Review. The joint check with a held level belongs to R13-SEAM-POWER-LOOP.

## Ruled out
- `SolveReadings.fuse_kw`: no reader; the fuse is read each cycle into `BoostState.fuse`.
- The mean and the limit as CoordinatorContext fields: side tables per coordinator keep the class budgets falling.
- Comparing matrix houses by row number across the trees: two more options re-deal the covering array, so the base's rows are used on both.
