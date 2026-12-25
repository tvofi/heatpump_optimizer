Design review: approve 93784b8e92e6c89849fc6802a192e221629a4f0e

Read: the difference from `fe38e2ad21a9` only (`design.md`, no other file), against the one point of the verdict `0049f53747f4`. Code read at the note's base 6664c6cbdda3. Nothing was played or solved in this round. What that verdict checked outside its one point was not checked again.

## The one point of the verdict on fe38e2ad21a9

| asked for | state now |
|---|---|
| a refusal by name in section 4's table | **Resolved.** "power cap under the lowest level", any step of the horizon, whatever set the cap |
| the test list | **Resolved.** Section 10, with the levels held to the floor and not, both edges, the case under 0.15 kW, and three mutants |
| the fuse row of section 5 | **Resolved.** It now says refused under the level, and that the 54 setups were compared with the full plan only |
| the silent-windows row | **Resolved.** Its own row in section 5, and one kept as a test |

## Checked

- The solver's mask is as the note says: `off_under_floor(limits.off_steps, power_caps_extra, _duty_floor(self))` (`optimizer.py:4623`), and `_duty_floor` is `None` with `clamp_planned_levels` off. Passing the level itself is therefore needed.
- The level is high enough. `run_levels` (`dhw_charges.py`) turns a step off for hot water under `p_min` on a clamped install, else under the larger of 0.15 and 0.6 of `p_min`. Counted over `p_min` 0 to 3 kW and caps 0 to 3.99 kW, clamped and not: no step that either mask turns off for its cap is admitted under the larger of `p_min` and 0.15.
- By reading, each of the three mutants gives another answer in the case the note names for it. A cap equal to the level is admitted, as in the solver.
- Every cap reaches the solve through that one field: both places that build `SolveLimits` (`coordinator.py:5607`, `coordinator.py:10138`) pass the composed caps of fuse guard, capacity curve and silent windows.
- "No row carries a cap" holds: `rows.json` and `extra.json` at 48ec9c61 and `proto/crossed.json` hold no cap, and `brought()` there sets pins, Off steps and sun only. So the counts stand, and `proto/refusal.py` and the shipped one still split those rows alike.
- The figures taken over from `0049f53747f4` are copied correctly, and marked as the reviewer's and not replayed.
- `decision: owner`, `decision: orchestrator`: none open.
- Token count: not reported by this harness.

## Notes for the fixer

- Silent windows never cap under 0.6 of nameplate: `held_fraction` (`silent_mode.py`) and `silent_cap_kw` (`quiet_windows.py`) raise a lower share to `CAPACITY_FLOOR_FRACTION`. The half-power test must hand its caps to the solve directly; set through the configuration it would test 0.6. Such a window is refused only where the lowest level lies over that 0.6.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- A fuse cap flat over the whole horizon and just over the lowest level is admitted and, as section 5 says, was never played against the pump alone. Play some in the closed loop with the shipped `refusal()`, on own-tank houses in winter cold, before part 1 is handed off; a worse row needs a wider refusal.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- Say which name wins when a house has both an Off window and a cap under the level, and test it: the reason is published.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- Still open from `0049f53747f4`: `proto/tables.py` stops on the 51 bare tables of `rows.json`. Skip them before the harness moves to `dev/audit/harnesses/`.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- Still open from `0049f53747f4`: a house can become refused while a shortened plan is in force, now also when the fuse guard's cap dips under the level for one step. Say in the code and test what happens to that plan.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
