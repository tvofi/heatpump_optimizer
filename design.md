# design/r13-per-room: one zone per room, the umbrella

Umbrella for R13-PER-ROOM-SOLVER-ALLOC, R13-PER-ROOM-ACTUATION-CLIMATE and R13-PER-ROOM-FLOW-CARD (ADR-R12-036, with 032 to 035). Read against batch D, 4a44a6f34277cbe03b5208247b718418bf136c6e. Built in round 13; this ref holds no production code. Parts: `part-1-solver.md`, `part-2-actuation.md`, `part-3-flow-card.md`; each has its own design review. This file wins where they differ. A name marked (new) does not exist yet.

## Where the code stands

- `zone_groups.py` holds up to `ZONE_GROUPS_MAX` groups, each with an optional `ZoneActuationSlot` (`climate_entities`, `valve_entities`, `control_mode`, `min_flow_share`) that nothing acts on. No form writes a group at this commit: R12-NZONE-CONFIG-FLOW does, and must have merged first.
- The physics shares one series of pump heat by `emitter_share`. There is no decision per room, and no term that makes a closed emitter raise the water temperature or lower the COP.
- `off_restore.py` restores one entity per consumer key; `register_release` serves a consumer with its own map. The adopt and hold rules in `pump_arbiter.py` are tied to the pump's slots.
- **A trap in today's readers:** `rooms.py` `largest_shortfall` reads a thermostat's setpoint as what the person wants and lifts the comfort floor of that room's group by it. Once the integration writes that setpoint it would follow its own command.

## What the spike shows (`spike.py`, `spike.txt`)

An own plant with four rooms on one circuit without a tank, no product import. J is the bill with end heat priced, plus comfort.

| house | today | every thermostat at its wanted temperature | planned ceilings |
|---|---|---|---|
| equal rooms | 62.0 | 72.0 | 62.0 (today's plan kept) |
| sun in one room | 67.9 | 68.7 | 57.3 |
| one room wanted at 17 | 100.2 | 66.3 | 55.2 |
| one small emitter | 246.1 | 93.0 | 77.3 |
| one leaky room | 377.7 | 279.7 | 230.2 |

Four things follow, and the contract rests on them.
1. Rooms that are alike gain nothing. Controlling them can only cost.
2. Writing the wanted temperature to each thermostat is worse than today in two of five houses: closing emitters raises the water temperature. So the command is planned, never copied from the wanted temperature.
3. With 60 % of the emitters held open, the small-emitter house has no plan better than today's: minimum flow can take the whole gain. The plan must then be today's.
4. In a plant 15 % leakier and lighter the leaky house's plan with 60 % open is worse than today (1003.96 against 1000.24), though the model said better. A gain in the model alone is not enough; the plan is judged in shifted models too.

It is a spike: one day, open loop, invented houses. It picks the shape and proves no gain in a real house.

## The shared contract

**C1. A controlled room** is a zone group with exactly one room and a slot with `control_mode` "climate" and exactly one climate entity. Every other group (several rooms, no slot, "monitor", "valve") is uncontrolled: modelled as today, never written.

**C2. Three figures per room, each with one writer.**

| figure | meaning | writer |
|---|---|---|
| wanted | what the person wants now: the group's comfort day, night, minimum, maximum through `zone_configs`, away included; or a change in the room (C6) | the person: options, or the thermostat |
| ceiling | the temperature above which the plan lets the room take no more heat | the solver, part 1 |
| command | the setpoint on the thermostat: the ceiling in the thermostat's own scale, rounded up to its step | `room_actuation.py` (new), part 2, and nothing else |

A ceiling is a limit on heat, never a request: the pump's plan decides how much heat there is. No reader takes the command for the wanted figure.

**C3. Bounds.** At every hour the ceiling lies between the room's own bounds as `get_temp_bounds` gives them (at night the lower one is 0.5 K under the minimum, as today). The command is written before the plan needs it and stays on the thermostat if Home Assistant stops, so each command alone must be safe: the room is still held at its lower bound by its own thermostat, as far as the pump's heat allows. This is why only a device with its own thermostat is controlled.

**C4. Hold.** A command stands until the ceiling moves by at least one step of the thermostat. At least 60 minutes between writes to one room and at most 8 a day, for battery devices; a rise for a room under its minimum passes both, and so does a restore (C11). The two figures are assumptions, constants with that note.

**C5. Read-back.** A write is landed when the entity reads it back (ADR-R12-008). Battery thermostats answer slowly, so for 15 minutes a reading still at the value before the write is waiting, not lost (the pump's `ECHO_GRACE_S` is too short here). After that it is a lost write: sent again, at most four times a day (the wear bound of the actuation-release design), then the room is let go with reason `ignored`.

**C6. A manual change in the room** is a reading that is neither our command nor the value before it, also while a write is waiting; the waiting write is then dropped, never sent again. It is the person's, and it wins at once.
- It becomes the room's wanted figure until the room's next day or night boundary, and for at least 2 hours. Until then nothing is written to that thermostat, and the solver plans with ceiling = that figure, even outside minimum and maximum.
- Thermostat set to off: the room is let go until someone turns it on. The integration never changes a mode.
- Four changes not ours within 24 hours mean another controller, such as the thermostat's own schedule: let go with reason `other_controller` and a repair notice. It ends when the person selects "Show only" and then control again, or by itself after 7 days without such a change.
- A change made while Home Assistant was stopped counts as manual.

**C7. A thermostat that does not answer** (`delivers_to` false, or no fresh temperature): nothing is sent, the last command stays owed. The room plans as uncontrolled and counts as closed for minimum flow. The other rooms go on if C9 still holds without it. After 60 minutes it is let go; it returns by C10's live conditions once it has answered for 60 minutes. A room let go as `ignored` is tried again once after 24 hours.

**C8. A room without a thermostat** (no climate entity in its slot or its room list) is uncontrolled and always open. It keeps its comfort terms, so its need still sets the pump's heat, and it is never starved by the others: the ceilings only return heat to it.

**C9. Minimum flow.** `min_flow_share` is, from here on, the share of the pump's minimum flow that the room's circuit carries while open. At every step the shares of the open rooms sum to at least 1. An unstored share counts as 0. A controlled room is open when its ceiling is at least 0.5 K over its planned temperature. A room with a thermostat we do not set is open when that thermostat's own setpoint is; a group of several rooms needs that of all its thermostats. A room without a thermostat is open. A thermostat that is off, does not answer or ignores us counts as closed, let go or not.
- The rule is met by a tank between pump and rooms (`buffer_is_store` and `mixing_valve.is_throttling`, groups with `bypasses_valve` apart). There one room must still be open, for the circulation pump. The tree has no key that tells a parallel tank from one in series, so no other tank counts.
- When the plan cannot hold it, the cheapest controlled room is opened first, never one under a person's change; when all of them are open and it still fails, the plan has no ceilings, and C11's second paragraph applies.
- While the product sees a fire heating a wood tank, every ceiling is the room's maximum: that heat needs somewhere to go.
- With no tank and no shares stored, no room is controlled. A default of 0 therefore fails safe.

**C10. Entry evidence, per house and room.** All must hold before the first write; the first that fails is the published reason.

| | evidence | from | reason |
|---|---|---|---|
| E1 | the person chose control for the room | `control_mode` | `not_selected` |
| E2 | the thermostat takes one target temperature, its range covers minimum to maximum, step at most 1 K, and it reports `hvac_action` | its state | `unsuitable` |
| E3 | the room answers its own heat: verdict `separable` in `group_identifiability_report`, over rows with no command of ours | room history, 3 days at least | that verdict's code |
| E4 | thermostat and room sensor agree within 3 K (24 h median, then used as the scale's offset) | room history | `sensor_disagrees` |
| E5 | C9 can hold | slot, layout | `minimum_flow` |
| E6 | the plan reaches the pump (duty mode control), and the pump does not regulate on a room (a space setpoint entity is set and `space_setpoint_unit` is indoor; indoor alone is only the default) | options | `pump_not_driven` |
| E7 | the plan with ceilings beats today's by the margin, in the nominal and both shifted models, in 7 of the last 10 days without any write | part 1, shadow | `no_gain` |

E1 to E4 belong to the room, E5 to E7 to the house. E3 and E7 are stored with the bindings they were taken for and lapse when these change. After entry, E2, E4, E5 and E6 are checked each cycle; E7 is judged at each solve and decides whether that plan has ceilings; three days in a row without a gain and it is lost, and the 7 of 10 days start again. Rooms that follow each other read `collinear` in E3 and stay as today, which matches point 1 of the spike.

**C11. Restore.** At the first write the setpoint found is stored. It is written back, through `off_restore`, when control ends: not selected, off, cooling, stale plan (not while a fault hold stands), evidence lost, unload after its grace. A manual change in force at that moment stays, and nothing is written.

A single plan without ceilings (no gain, or C9 fails) does not end control: the command is then the found setpoint, which is today's house, under the hold and the write limits of C4. The stored value stays the first one found. A restore is recorded as our own command, so its echo is never read as a person's change. Home Assistant stopping writes nothing (C3) and the stored set survives the restart.

**C12. Who rules, highest first:** a person's change in the room; off and cooling; fault hold (commands stand, no new ones); away; the plan. Boost, manual plan and hot-water runs change the pump alone; ceilings stay.

## The null control

A house with no group whose slot says "climate" is byte-identical in options, payload, stored records, service calls and all golden fixtures. Three sets prove it: every golden fixture unchanged; a house with groups but no slots; a house with slots in "monitor" (the check in `tests/features_actuation.py` that such a house writes to the pump alone stays as it is). Forms add the pickers only on the page of a one-room group.

## Combination matrix (D12)

Axes from `check_scopes.py --population` and `enumerate.py d12-cells --pairs` (both under `tools/audit/`). R = rooms may be controlled after C10; T = stays as today, with the reason. Both arms of every row run in the plant (Evidence).

| row | outcome |
|---|---|
| no groups: one zone; upper and lower zone (`two_zone_mode` auto, on, off) | T: no room to name |
| groups of several rooms, or mixed with one-room groups | the several-room group T, `not_selected`; one-room groups R |
| `no_valve` | R with shares (E5), else T `minimum_flow` |
| `single_tank_valve`, `two_tank_4way` (joined and separate) | throttling valve and store tank: R; other valve modes: as `no_valve` |
| `valve_upper_direct_slab`, `slab_shunt` | group past the valve counts as in `no_valve`; the others by the tank |
| mixing valve none, manual, smart_read, smart_write; write kind indoor or flow | manual: R, valve position fixed in the model; smart_write: R, one valve target for the house as today; none: as `no_valve` |
| buffer absent, small, store size; tank and house size at minimum, default, maximum | under store size: as `no_valve` |
| emitter direct, slab, mixed in one house | R; a slab room's ceilings change at day and night boundaries only, because the slab answers over many hours |
| pump modulating, on/off; duty mode control, observe, off | control: R, judged with starts; observe or off: T `pump_not_driven`, its ceilings would mean nothing |
| pump surfaces climate, number, switch, heat-curve offset, frequency | R; the pump's own setpoint entity is refused as a room's thermostat |
| a space setpoint entity with unit indoor | T `pump_not_driven`: the pump regulates on a room that the ceilings move |
| hot water: none, station, coil, tank in tank | R; a hot-water run gives the rooms no heat, as today; hot-water plan unchanged |
| wood tank (always so in `two_tank_4way`) | R, with C9's rule while a fire burns; a group that `bypasses_valve` beside a wood tank is refused at setup already (`validate_zone_groups_payload`) |
| solar gain, PV, grid fee, every price shape | R; through the objective |
| cooling | T while cooling: found setpoints restored |
| away, holiday, boost, operation modes, manual plan | by C12 |
| each optional sensor absent | only the room thermostat, room temperature and `hvac_action` matter: T with E2 to E4's reason. The rest as today |
| every room controlled; some; one | R; C8 and C9 |
| wireless loss of one, half, all thermostats | C7 |

**No row may get worse.** One number per row, in the independent plant: the bill plus the comfort terms with the product's own weights, end heat priced by what it costs to make again. Worse means above the paired null's noise. Missed hot water, a room under its minimum beyond today's, or flow under the minimum fails the row whatever the number says. A row that fails has its cells set to T in this table, by a change to C10, before the part merges.

## Evidence all parts share

- `tests/room_plant.py` (new, part 1 builds it): the spike's plant with tank, layouts, slab, hot water, on/off pump with starts, thermostats with own schedule, loss of contact, and a person. It imports nothing from the product. No plant with several independent zones exists in the tree today.
- Rows: the pairwise rows of `tests/generality_matrix.py`, whose axes come from the population, times the slot axes above. That script solves without a plant and compares nothing; its rows are reused, not its verdict. It is red on two rows at this commit (`savings_oob`), which part 1 must not count as its own.
- Paired runs: same weather, prices and seeds, 14 days closed loop, with and without slots. Noise: the spread of the null pair over seeds.

## Order and budgets

R12-NZONE-CONFIG-FLOW and R12-NZONE-CARD-DOCS, then part 1 (plans in shadow, writes nothing), part 2 (writes, reachable by stored options only), part 3 (the form that lets a person select it). So no install can turn control on before all three are in. Part 2 alone touches `coordinator.py`. Every budget row stands at its cap, so each part pays for its lines, and part 2 says with what.

## Alternatives that lost

- **Every thermostat at its wanted temperature.** Point 2 of the spike: worse than today in two of five houses.
- **Heat per room as the outer solver's variables.** Rooms times steps, by finite differences; refused by ADR-R12-033.
- **Control valves without a thermostat.** When Home Assistant stops, a closed valve stays closed and nothing holds the room's minimum (C3). "valve" stays stored and is read as "monitor".
- **Control all rooms once one passes.** Equal rooms gain nothing, and E3 cannot be read for them.
- **A new house key for minimum flow.** `min_flow_share` is stored already and has no reader.

## Decisions pending owner confirmation

1. "valve" mode stays without control in round 13. ADR-R12-036 names valves beside climates; C3 is the reason. Adding it needs a valve that opens by itself when it loses contact.
2. A manual change ends at the room's next day or night boundary, after 2 hours at least.
3. Minimum flow without a store tank needs shares the person types in; without them no room is controlled.
4. E7 asks for 7 of 10 days in shadow before the first write.

## Carries

- R12-NZONE-CONFIG-FLOW: an options save must keep a stored slot whole; the slot's meaning is C1 and C9.
- R13-PER-ROOM-ACTUATION-CLIMATE: the trap in `largest_shortfall`, and rows with a command of ours marked in the room history.
