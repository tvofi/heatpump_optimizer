Design review: revise cdc513e366bc86ca4176dfcdc96c822a3f54b2b4 class-open

Reviewed from a detached worktree at cdc513e366 (design.md only); code read at base 17e6fb1fbbdddbabda1e9af9da61ba3a9fbcc85e. Rulings applied: the orchestrator decisions of 2026-12-04 ~16:07Z on refs/heads/inbox/r11-owner-heat-block (805af5ecac), quoted below.

## Revise points

1. class-open. design.md:80 (section 6, row "setpoint / ECL displace") says displace_value and setpoint "follow the zeroed plan action". They do not. `_zero_blocked` (boost.py:564-579) writes only power, power_normalized, dhw_power and dhw_heating_active. The ECL publish reads the plan's own value: `async_publish_ecl110_command(displace_value=float(action.get("displace_value", 0.0)) - nudge` (coordinator.py, in async_publish_current_action, about line 7478). `heat_pump_on` is kept by design, so on an ECL-displace setup a space block today suppresses no write at all. Fix wanted: name this write path as a site the block must reach. State the value a blocked step publishes (the idle step's displace, or the displace clamp minimum), say who owns that rule (`_zero_blocked`, not a fixer "pin"), and give it a failing test. Then re-derive every row of the section 6 matrix from the action key its writer actually reads (frequency reads `_commanded_power()`, which is zeroed; duty-control setpoint reads `action["setpoint"]` only when boosted, pump_arbiter.py:569), not from "follows the zeroed action".

2. architecture-unsound. design.md:39 says the hold-off verdict has hysteresis because "each floor carries its own (room floor at ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C, cold lease at COLD_RAIL_C against the plan's room)". At the base, neither one has hysteresis:
   - `_space_floor` (boost.py:907) is a bare `room <= floor + margin`.
   - `block_cold_lease` (pump_arbiter.py:1447) is a bare `outdoor < COLD_RAIL_C` and `room < planned`.
   
   Release semantics hid this, because a block ended once. Under the ruled resume semantics, the test is re-run every cycle. The solve does not see the block (A2), so the plan's room assumes heat that the block withholds. Below -10 °C the room falls under the plan within cycles. Each cycle then holds the block off, the room recovers to the plan, and the block resumes: space heat toggles every 15 min. On non-arbiter paths the supply minimum run/pause does not damp this, because the block never touches the supply switch. Fix wanted: specify a resume condition with its own hysteresis, for example resume only when the floor clears by a stated margin or after a stated minimum hold-off. Name its owner (boost.py beside `block_release_reason`) and give a failing test that drives a room oscillating at the plan line during a cold block. Section 3's sentence calling this "the hold doing its job" goes.

3. Rulings not absorbed. The inbox note says "Update the note and hand off again", and the note still routes settled points:
   - design.md:71 (section 5): replace "decision: owner" with ruling 3, quoted: "The block is open to all users like boost/set_boost; WITHDRAW brief item (e) admin-only service registration". `set_boost` stays registered open, and the counts in tests/features_surface.py do not change. Drop A3 (design.md:98) as an option.
   - design.md:16 and :22: ruling 2 reads "The block covers space heating only, not DHW." The note still lets `set_boost {channel: dhw, block: true, duration}` give the DHW block a chosen length up to 8 h. No finding asks for that new behaviour. Fix wanted: the service refuses `block: true` with a duration or extend on the DHW channel (translated error), or it accepts DHW only at the switch's 2 h. Say which, and name its test. Replace the "decision: owner" on the DHW row with the ruling.
   - design.md:39: quote ruling 1 ("A hold or protection, frost hold included, overrides the block only while it acts; the block resumes afterwards if its period has not expired") as the authority for the section 3 ruling, in place of the note's own reading of the owner's words.

## Checked and accepted (no change wanted)

- Owning seam: boost.py owns BoostState.blocked, and the callers are as named (switch.py:171/178/184, pump_arbiter.py:1426-1427/1887/1972, store.py:547, card BOOST_ROWS). No parallel state, store key or service. The slot helpers are generalised, not copied.
- Frost hold under ruling 1: `_served` returns space under `frost_holding` (pump_arbiter.py:1925-1928), and `frost_hold.gate` keeps the supply on past the overlay. Not being a hold-off reason is correct.
- `heat_pump_on` invariant kept. Learner freeze is justified as a behaviour that must move with an 8 h block.
- Serial position on the card file (this group first) is fine.

## Still decision: owner (not a revise point)

- Cooling (design.md:24): `_zero_blocked` zeroes space power whatever its sign, so a block in cooling season stops cooling. The design is not safe on this as written, so the point stays routed to the owner. No fixer is dispatched on the cooling half before the ruling is quoted on a later verdict.

## Notes for the fixer (carried, not revise points)

- design.md:26: `action["mode"]` set to "idle" under a block. The fixer traces every reader of action mode (the supply `_cycle_on`, the sysid test at boost.py `block_release_reason` via snap.action, climate attributes) and shows that none switches the supply. Carry: R11-OWNER-HEAT-BLOCK (item mode-idle-readers)
- design.md:56: the circulation.py write under a blocked space step is still "expected". Trace it before tests are written. Carry: R11-OWNER-HEAT-BLOCK (item circulation-trace)
