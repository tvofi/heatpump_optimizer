COMPLETE

VERDICT: the seven checks are back, each red on a mutant of the product line it guards and green without it.

Commit 543e81aec6 on base a1f13adfa9 (refs/heads/handoff-wip/r12-brc-seven-checks); only tests/features_dhw.py and tests/features_plan.py. No PR.

## Files whole
| script | rc | last line | checks before -> after |
|---|---|---|---|
| features_dhw.py | 0 | ALL 220 FEATURE CHECKS (DHW SEAM) PASSED | 214 (run at base, rc 0) -> 220 |
| features_plan.py | 0 | ALL 690 FEATURE CHECKS (PLAN SEAM) PASSED | 689 (derived: one R.check added, not re-run at base) -> 690 |

## Ratchets (output at the commit's tree identical to the base's; red at the base already, not from this change)
| script | rc | last line / cause |
|---|---|---|
| comment_ratchet.py | 1 | `comment_ratchet: FAIL` (REFUSE long units in tests/guard_pins.py 0->1 and tests/harness.py 1->2) |
| structure.py | 1 | last line: `message: main's history keeps it and never a pull-request body.` (FAIL module_excess_loc 16696 > 16693) |
| class_ratchet.py | 0 | `RESULT classes=27 controls_run=25 void=1 failed=0` |
These three were not given a before/after count of checks: their output is identical at both trees.

## Mutants (harness/mutants.py)
| check | mutant | result |
|---|---|---|
| separate tank's charge, 60 C beside a 4 kW draw | store_step caps the charge before netting the draw (thermal_model) | red (55.57 C); 11 other dhw checks red too |
| #4437 coordinator solve copy takes the away values | `**dhw_bands` dropped from _solve_hubs' params (coordinator) | only this check red |
| #4437 null control, at home | dhw_ready_margin_c fed 0.0 in _dhw_plan_fields | only this check red |
| refused raise walked back | the _dhw_extend_temps after a zeroed slot dropped (dhw_planner) | only this check red (worst 0.393 K) |
| unbanded solve copy | `dhw_bands` initialisation dropped (coordinator) | only this check red (UnboundLocalError) |
| walk taken up at the first changed step | WalkTrail.taken_up takes one step later (zone_physics) | only this check red |
| buffer of a house with its own hot-water tank | valve hold candidate skipped when dhw_enabled (optimizer) | red; also 3 other plan checks, one of them "separate store under a smart-write valve: the hold candidate ranks with each side's breach cost ..." |
Base tree = green control (both files passed whole with the checks in).

## What differs from the old text
- Walk check: the old one drove optimizer._joint_walk, which is gone. It now drives ThermalModel.simulate_trajectory_with_dhw(trail=) on a coupled combi store (dhw_charge_below 0.7), same five houses, compares every track, and also requires all 30 walks to have taken up the trail. A combi store with dhw_charge_below 0 is uncoupled today and walks as a batch with nothing to take up, so it is not covered. "A cycle due" is now the legionella parameters, not an optimizer day.
- Buffer check: _bp_hold no longer exists at the base; restored for the separate tank only, without the at_exo switch the old helper had for its other rows.
- The plan-side buffer check overlaps the breach-cost check named above but asserts a different thing (cheaper hold, no added miss), so it was restored.
