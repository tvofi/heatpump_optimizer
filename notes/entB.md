# entB — D17 slice 3, kind=entity (switches), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Universe: `python3 tools/audit/enumerate.py d17-features --kind entity`, my 9 switch lines. Examined 9/9.
Method: a real `HeatPumpOptimizerCoordinator(FakeHass, FakeEntry)` (the `_honest_coordinator` / `tests/cycle_lane.py` build),
switches collected through the real `switch.async_setup_entry`, each driven by its own `async_turn_on` / `async_turn_off`.
The hass queues the spawned work (`publish_then_refresh`, `boost.press`'s `async_apply_held`, the restore session) and
drains it, so the refresh an action asks for really runs. Service calls change the device state the fake reads back
(select / switch / number). Full `_async_update_data` cycles, about 2 s each. A restart is a new coordinator with the
same entry id over the stub Store's class-level "disk". The clock is frozen with the stub's `dt_util.freeze` for expiry
and settle-tail checks.
Probe scripts (exploration, not finding harnesses): `$S/out/harnesses/entB_probes/` (common.py, probe*.py).

## switch.optimizer_active
- Documented effect: README.md:781/791: "Turns the optimizer on and off. Turning it on only acts from *off* — it never clobbers a comfort or economy mode". With off, the heat-curve offset entity is written 0 (docs/configuration.md:1647); "turn Optimizer Active off first" to change the pump by hand (README.md:1142).
- Oracle: off -> mode off, no pump writes but the restore writes, offset entity 0; on from off -> auto; on while in comfort -> stays comfort; off survives a restart.
- Ran: probe4.py, probe5.py. Off: mode=off, no writes on the cycle; offset entity `number.offset` 2.5 -> set_value 0 at turn-off and again on the cycle. Restart: mode off before and after the first cycle. comfort+on -> comfort; off+on -> auto.
- Verdict: non-finding.

## switch.away
- Documented effect: README.md:782/794 "Turns the away setback on and off"; docs/configuration.md:599 (16 °C setback, hot water held at the 20 °C away minimum); how-it-works.md:1034 (a change of the away switch replans at once); the stored override survives a restart (README store list `_away`); holiday "Away setback still wins" (configuration.md:598).
- Oracle: on -> away_active, min_temperature = away temperature, room plan reaches the setback, DHW plan minimum lowered; off -> back; on survives a restart; with the holiday calendar on, the setback still wins; a presence entity reading away still counts as away with the switch off.
- Ran: probe6.py (with and without away_enabled), probe7.py (holiday on), probe14.py (person entity). On: min_t 19.0->16.0, plan space energy 165.7->34.5 kW·step, DHW plan minimum 41.8->24.7 °C. The refresh the action spawned already carried this, so it replans at once. Restart: is_on True, setback in force. Off: back to 19.0 / 163.0. Holiday plus away: min_t 15.0 (away wins). Person not_home with the switch off: away True from person.me.
- Verdict: non-finding.

## switch.boost_space
- Documented effect: README.md:785/799: nameplate space heat for two hours from the switch; publishes started_at/finishes_at/duration; expires on its own; does not switch the optimizer into global boost mode; the house learners pause for a 12 h settling tail after a two-hour boost.
- Oracle: on -> current_action power = pump max, heat_pump_on; mode stays auto; attributes present; still on after a restart inside the window; off after 2 h; learners frozen until about 12 h after the end and not after.
- Ran: probe3.py, probe8.py, probe9.py. On: action 3.5/0 -> 5.0 kW (max), switch.hp turn_on, coordinator mode auto, attributes duration 2:00:00. Restart at +30 min: is_on True, action 5.0. +125 min: off. Learners frozen (`boost_space`) at +13.5 h, released at +14.5 h.
- Verdict: non-finding. (The plan forecast series `space_plan` does not show the boost, only the actuated action does. No document promises that the chart shows it.)

## switch.dhw_boost
- Documented effect: README.md:784/799: maximum hot-water heat for two hours; unavailable, disabled by default and applying no heat without hot water (README.md:810).
- Oracle: on -> dhw_power > 0, heat_pump_on, mode writes include DHW; expires; restart persists; on a no-DHW entry available=False, registry default False, no DHW power after turn_on.
- Ran: probe8.py, probe9.py, probe10.py. On: dhw_power 0 -> 4.0, select written `Heating + DHW` on a space step. Off: back to `Heating`. Restart: is_on True, dhw 4.0. +125 min: off. No-DHW entry (no DHW keys): available False, registry default False, after turn_on dhw_power None, heat_pump_on False, switch.hp stays off.
- Verdict: non-finding. (Lead below: `dhw_tank_volume: 0.0` counts as hot water present.)

## switch.block_space
- Documented effect: README.md:787 "Holds space heating at zero for two hours"; README.md:813 "the blocked duty is held at zero and the pump arbiter drops it ... A block of one duty does not switch the heat pump's supply off"; safety floors hold it off and the switch says why.
- Oracle: on during a space step -> the pump is no longer heating the house (published space power 0 AND the pump's writes gate space heat off: a non-heating mode on a mode-select install), for 2 h; off -> back; restart keeps it; safety floor -> held off with a `block_release` reason.
- Ran: probe8.py, probe9.py, probe13.py, harness `entB_block_space_gate.py`. Published action power 4.72 -> 0.0, but the pump is left in `Heating` with switch.hp on: the arbiter serves the idle row, which writes no mode. Restart: still blocked. Both blocks together switch the supply off (switch.hp turn_off). Safety floors: room 15.0 -> "the room is at the safety floor"; room 18 at outdoor -12 -> "the house is below its plan while it is cold outside"; the published power stays as planned.
- Verdict: **D17-k3-entB-1** (high). Baseline RESULT space_gate_open_under_block=1; --perturb 0; null 1/1.

## switch.block_dhw
- Documented effect: README.md:786/813: holds hot-water heating at zero for two hours; unavailable without hot water.
- Oracle: on -> dhw_power 0 in the action; restart persists; no-DHW entry unavailable.
- Ran: probe8.py, probe9.py, probe10.py. dhw_power held 0; restart is_on True; no-DHW available False.
- Verdict: non-finding at the action level. The same `_without_block` -> idle mechanism as D17-k3-entB-1 applies to a hot-water-only step (it leaves the `DHW (Hot Water)` mode in place), but no tested price/tank state put hot water on step 0. Folded into finding 1 (one mechanism), not a separate claim.

## switch.external_heat_ignore_block
- Documented effect: README.md:788/828 and how-it-works.md:932: lets the plan heat while external heat is detected (fire stays detected, `block_ignored: true`, hot water planned as if no fire); stays on until turned off, survives a restart, does nothing while detection is off.
- Oracle: detection on, stove on: switch off -> suppressing True and the DHW plan reduced; switch on -> suppressing False, block_ignored True, DHW plan equal to the no-block plan; restart keeps it; detection off -> block_ignored False and no plan change.
- Ran: probe11.py (tank 40 °C). Fire: suppressing True, DHW plan 14.1. Switch on: suppressing False, block_ignored True, external_heat_active True, DHW plan 20.7. Restart: is_on True, DHW 20.7. Detection off: block_ignored False, plan unchanged by the switch.
- Verdict: non-finding.

## switch.hybrid_source
- Documented effect: docs/configuration.md:1283-1292 and strings.json (hybrid_source state `disabled`): the source is planned against its fuel price; off is a definite "not available", so the plan is the heat pump's alone; the switch exists only with the mode configured; the `_hybrid_source` store (README.md:420) holds it across restarts.
- Oracle: on with a cheap source -> pump space energy falls (the source covers); off -> status disabled, pump plan restored; the off state survives a restart; no switch without the mode.
- Ran: probe12.py (valve manual, 750 L buffer, cost 0.1). On: status active, pump space energy 0.0. Off: status disabled, 158.9. Restart after off: is_on False, status disabled. The switches are absent from setup without the mode (probe1: 7 switches).
- Verdict: non-finding.

## switch.hybrid_manual
- Documented effect: strings.json state `manual` "Manual control" and freeze_reason `manual` "Frozen: manual control is on, so source heat is unknown"; switch.py docstring "manual suspends the mode".
- Oracle: on -> status manual, space learning frozen with reason manual, the plan no longer counts on the source; survives a restart.
- Ran: probe12.py. Manual on: status manual, freeze_reason manual, learners frozen (`hybrid_source`), pump space energy 158.9 (the source is not planned). Restart: is_on True, status manual.
- Verdict: non-finding.

## Counts
Examined 9; findings 1; non-findings 8; not reached 0.

## Leads for other dimensions
- D6/D5 (owner: docs seat), README.md:813 and docs/dashboard-card.md:125: "the room at the economy floor" / "the room at its floor". The safety floor is `boost._space_floor`: ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C = 15.3 °C absolute. A room at 17.0 °C, below the 19 °C comfort floor and the 17.5 °C economy floor (comfort floor −1.5), does not hold a block off (probe13.py 17.0 -3: block_release None). The wording reads as the comfort-relative economy floor.
- D17/D2 options seat (holiday-profile calendar, unverified): with `holiday_calendar_entity` on and holiday comfort 23/23, the plan's room maximum stayed 20.96 °C and space energy 154.9 vs 152.8 with the calendar off (probe7.py, forecast −5 °C). The holiday comfort may not reach the plan, or the pump cap may hide it. Needs a non-saturated scenario.
- D12/D1 (config), thermal_model.py:1191 `dhw_enabled_from_config`: `dhw_tank_volume: 0.0` counts as hot water present, so DHW Boost is available and turning it on publishes dhw_power 4.0 and switches the supply on (probe10.py first reading). Reachable only if a flow can store 0.0.
- D16, boost.py:625: the DHW boost's power is `max(0.1, max_power*0.8)` (4.0 of 5.0 kW). Whether that equals "the planner's DHW ceiling" (README.md:800) is D16's value question.
