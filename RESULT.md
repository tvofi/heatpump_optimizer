INCOMPLETE
Second review of R13-WRITE-DOOR, second reviewer. Read and probed at 9ee7ed67e60b and at its repair 55db8fafbc23a02c70c9c196bfca570fa5cab58a; base 4989674191b5. Written before the first reviewer's ref was opened.

## Blocking at 9ee7ed67e60b, sent to the fixer, repaired at 55db8fafbc
1. Heat curve, kind offset (heat_curve.py:466): a call that raised counted against the 24 h write guard. One 16-minute fault at minute 120, then a healthy entity: 360 / 240 / 120 minutes off the plan's offset with cycles of 120 / 60 / 30 minutes; base 0 / 0 / 0. The publisher answered "landed" meanwhile. By probe. At 55db8fafbc: 0 / 0 / 0, and after faults of 2.5, 9 and 21 h the first landed write comes at once (was 1350, 960, 210 minutes).
2. The same function: a lost offset whose one re-send raised was counted as a second miss: a false "does not hold" and the next call six hours on (base too). At 55db8fafbc it is sent in the next minute, as the valve and the pump are.

## Open, not blocking
3. Medium, new with this change, by probe: a change on the valve or a circulation pump that names no user is taken back. That is Apple Home, the button on the device, and a signed-in person whose device answers more than 5 s after the call (Home Assistant drops the caller's context then, helpers/entity.py CONTEXT_RECENT_TIME_SECONDS). Changed at minute 65, undone at minute 75, up to six times a day; base never. The body names only an automation, and promises the signed-in person's change stays; the user's documents say nothing.
4. Low, as base, by probe: the promise "sent when it is back, on the next minute" holds in Auto and Economy only. In Comfort and Boost an owed write waits for the next cycle (devices away in minutes 29-32: minute 60 with a cycle of 30, minute 240 with 120). pump_arbiter.step_gate and _action_supply.
5. Low, new, by probe: nobody is told that the power switch is renamed, removed or away. switch_supply answers "owed" before any log (pump_arbiter.py:1906). Base made the call and Home Assistant warned of it, 77 times in a day. The valve, the frequency, the pumps and the arbiter's slots are silent on base too; the curve alone says it.
6. Low, as base, by path: the peak guard's nudge and its release are published outside run_writers (step_transition), so one that raises waits for the next quarter, not the next minute.
7. Low, as base, by probe: a hot-water set-point call that raises and still arrives while the entry unloads leaves the tank at its 30 °C gate: the release compares with the record, which still says 50.
