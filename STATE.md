# State, 1 January 2027

Base read: `d162a52a6ae45f8774d5795d4018bd75d8fc53a0` (handoff-wip/r13-hotfix-joined). Write door read: `8c555d25f0` (its -wip twin).

Done
- The finder's harness at the base: mean error 0.960 kW at a 1 K step, 0.600 at 0.5 K, 0.080 at 0.1 K. The hotfix does not move it, since no hysteresis is read there.
- `draw_range.update_floor` already learns the lowest level a pump draws and `solve_band` books it, but only where the plan's levels are clamped. A home with a flow set-point and no power switch is not clamped.
- There a higher minimum alone changes nothing: with no start price the plan does not commit to runs. Same house, minimum 2.4 kW: 14 of 24 running steps under it; clamped, 0 of 16.

Next
- Closed loop, real solver and arbiter: today, learned floor with committed runs, committed runs alone; then a week, to see whether the floor climbs.

Ruled out
- Raising `min_electrical_power` alone (above).
- A step under the water for pumps whose hysteresis is read: the hotfix's own grid counted 1586 starts against 1070, and no setting gives the stop hysteresis.
