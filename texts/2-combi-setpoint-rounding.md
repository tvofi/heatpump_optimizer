# Carry: the set-point written for a combi store is rounded up to what the tap needs
Group: R13-HOT-WATER-STEP. No live group holds it (roster read at 9ad6e2e294).
Carry: R13-HOT-WATER-STEP

What is missing: where the tap takes more of a combi store than the user's limit, 723f289adb (in main's history) wrote that need rounded UP onto the set-point entity's step, inside its range. The two lines went when the one-node store was replaced (merge fe5bc6d3ee, again 7b86f1bdf1); neither message names them. The docstring of `thermal_model.dhw_step_target_c` on main still says "that need is rounded up instead: a step under it is a charge the pump ends before the plan's floor is met". The code returns `grid.bounded(value, hi=limit)`, which rounds down.

Evidence, main 1a7fac2950 (probes/round_probe.py, round_probe.txt), layered store, limit 50:
tap 45, the plan's tank target 55.88: written 55.5 on a 0.5 K step, 55.0 on 1 K and on 5 K.
tap 50, target 61.76: written 61.5, 61.0 and 60.0.
So the pump's thermostat ends the charge up to 1.76 K under the plan's target. What that costs in hot water was not measured; part of the target is a margin.

Null controls: a separate tank writes 50.0 at limit 50 on every step; a user's own limit is still rounded down (limit 58, step 5: 55). In the layered store `dhw_max_temp` is already raised to the need, so the old condition (`dhw_everyday_max_c <= dhw_max_temp`) no longer tells the two apart: compare the need with the user's `dhw_setpoint`. An entity maximum under the need still wins, and nothing over 70 C.
Failing test first: the branch's check "where the tap takes more of a combi store than the user's limit the written set-point is that need rounded up onto the entity's step ..." (tests/features_dhw.py). Only the cycle value is pinned on main (guard_pins.py:13088). If it is not wanted, correct the docstring.
Source: tag `archive/handoff/r12-owner-disinfection-cycle-ready` (or the branch), d95d8286f6.
