Design review: approve c8db65340e2fa46c722bba6a703e0992735446c3

Delta review of revision 1 (c8db6534) against the revise verdict 5b542fcc, from a detached worktree at c8db6534 (design.md only). Code was read at base 17e6fb1fbbdddbabda1e9af9da61ba3a9fbcc85e. Owner decisions applied as binding: (1) holds and protections override the block while they act, and the block resumes; (2) tvofi 2026-12-04, "It should block cooling and dhw as well"; (3) open to all users, like set_boost.

## Prior revise points

1. Resolved. ECL setpoint/displace now follow the zeroed action. design.md section 2 ("Full block") has `_zero_blocked` write the MODE_OFF row's values (coordinator.py:4071-4073: min temp, `_ecl110_displace_min`, `heat_pump_on` false). The single-channel space block writes the off row's `setpoint` and `displace_value`. I checked the ECL/heat-curve path at the base: coordinator.py:7478 reads `action["displace_value"]` and `heat_pump_on=self._cycle_on()`. `cycle_supply` (pump_arbiter.py:2071) defers to `step_supply`, which the full block makes false. The heat-curve arm derives its target from the same `displace_value` (heat_curve.py `_send` via coordinator.py:7451-7456). The rule is owned by `_zero_blocked`, and evidence item 7 fails on today's code. The `heat_pump_on` move is limited to the full block, and the note justifies it.
2. Resolved. Hysteresis now lives in the hold-off verdict beside `block_release_reason`, computed once per cycle in `boost.apply` and not persisted. It has a 60 min minimum hold-off and per-reason resume margins (room floor / cold lease +0.5 K or outdoor +1 K, tank +2 K, flags clear). Failing test: evidence item 9 (room oscillating at the plan line for 4 h, at most one resume per 60 min). The section 3 sentence ("the hold doing its job") is gone.
3. (Rulings) Superseded by the owner decisions above. All three are quoted verbatim in the note header (R-A, R-B, R-C). The admin-only option A3 is withdrawn, and `tests/features_surface.py` counts are unchanged. The single-channel chosen length is refused (evidence item 2). The prior "decision: owner" on cooling is closed by R-A, and the cooling arm (supply link plus persisted marker, A3 mode-select write lost) is the design's answer.

## Delta checked and accepted

- Cooling arm: `supply_hold.supply_write` (supply_hold.py:185-200) does yield None in either direction while the mode reads cooling, so a link after it in `_write_supply` (coordinator.py:7605-7612) is the only write that stops cooling. Placing it inside `hold_supply`, `frost_hold.gate` and `fault_hold.gate` keeps decision (1). No supply switch means no cooling write; the note says so and the card states it.
- Full-block predicate covers the panel, both switches on, and a tankless space switch. This is one mechanism, justified in section 2.
- Sibling designs: the open design/R11-ARBITER-PLANT (45d7bfe4) touches pump_arbiter.py test plants only, not `_without_block`, `step_supply` or the supply chain. No seam claimed twice.
- Cost: the scope grew with R-A (cooling link, marker, DHW arm), but the files stay within the seams the brief named plus payload.py and store.py. Fits the L group as one owner (boost.py).

## Decisions

None open. The rulings are quoted in the note header and above.

## Notes for the fixer (carried, not revise points)

- design.md section 5 row "setpoint writers": at the base no actuator writes `action["setpoint"]` outside `pump_arbiter.py:569` (boosted only). The only other readers are attributes (climate.py:221, sensor.py:655/976) and coordinator.py:10694. Under a block, the off-row setpoint changes published attributes only. The fixer either names the writer the row means or rewrites the row as "attributes only", and keeps `record_setpoint_override` (coordinator.py:10694) from booking a block-time min-temp setpoint as a user override delta. Carry: R11-OWNER-HEAT-BLOCK (item setpoint-row)
- design.md section 5 row "buffer, mixing valve": the smart-write valve target reads `action["valve_target"]` (coordinator.py:7532), which `_zero_blocked` leaves. The fixer states whether a blocked step keeps the planned valve target and pins it in the D12 parametrised check. Carry: R11-OWNER-HEAT-BLOCK (item valve-target)
- Cooling marker: set it only when the switch read ON before the link's OFF landed. If it is set otherwise, the ON-once at block end turns on a supply the user had off in cooling season. Add the switch-already-off case to evidence item 4. Carry: R11-OWNER-HEAT-BLOCK (item marker-only-if-on)
- A DHW hold-off (legionella, disinfection, tank) during a full block in cooling ends the full block. The link's ON-once then resumes cooling for the hold's duration. The fixer pins this as intended per decision (1) and pins the marker re-arm when the block resumes. Carry: R11-OWNER-HEAT-BLOCK (item cooling-holdoff-resume)
- circulation.py `command` reads no action key, only its caller's `on` (circulation.py:49-68). The carried circulation-trace item stands: trace the `pump_schedule` caller. Carry: R11-OWNER-HEAT-BLOCK (item circulation-trace)
