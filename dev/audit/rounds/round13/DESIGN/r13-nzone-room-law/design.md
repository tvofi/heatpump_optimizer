# R13-NZONE-ROOM-LAW: one law for every room, in the shadow

Fills in Part 1 of `design/r13-per-room-r5` (50a1936267); fills ADR-R13-013 in and reverses nothing. Owning seam: solver, `room_alloc.py` (new, pure). Base read and measured: `handoff-wip/r13-chain-trial` 1813587dc4 (kernel, solve record, engine, speed joined); `emitters.nzone_start_uas` read at `handoff-wip/r13-emitter-known-wip` 1c7a20ded4. None is merged: the fixer reads the merged diff first. Paths without a folder are in `custom_components/heatpump_optimizer/`. A name marked (new) does not exist yet.

**In short.** Build it, with five changes to Part 1. The law, the ceilings and the walk stand as approved. As written it makes some homes worse. It plans in the background, writes nothing, and no home gets another plan from this group.

## Owner of each fact

| fact | owner | read by |
|---|---|---|
| how open a room is: heat part and flow count, a kind per room | `openings(...)` (new, `room_alloc.py`), callable outside the solver | walk, ceilings, judge; later actuation, valve houses, bare valves |
| what a closed room does to water and heat | `_open_span` (new, `zone_physics.py`), a third span of the one walk | every objective of the law |
| the water a set of circuits needs | `circuit_supply` (new, `valve_store.py`) | `_open_span`, `command_shift` (new) |
| a circuit's conductance in that water | `emitters.nzone_start_uas`, the weaker of nameplate and first figure | the law only; an uncontrolled house goes on splitting by share |
| the setpoint a thermostat reports | `inputs.read_setpoints` (new), once a cycle, beside `read_groups` | `solve_record.py`, which puts it in `SolveInputs.rooms` (new) |
| which ceilings are taken | `take` (new, `room_alloc.py`), the one judge | nobody else |
| the last law plan and its ceilings | `RoomShadow` (new, `room_alloc.py`), in memory | the next run's starts |

## The five changes

1. **The water's figure.** Part 1 names no owner; the nameplate is 2.8 to 12 times too strong for radiators. The law takes `nzone_start_uas`, and splits heat by water, not by share. "Ceilings far above change nothing" is then true against the first plan, not today's.
2. **The judge asks for 1 % of the plan's objective.** Without it two houses short of heat were worse, by 1.7 and 2.1.
3. **The judge prices tonight's heat at tomorrow's worth.** Part 1 counts heat left at midnight at the price of electricity. In a house short of heat it is worth far more: the law took heat out of a sunny slab and lost by it on every later day. `worth` (new): `lam = a + M'lam`, where `a` is the day's cost by each node's start temperature, `M` the end by the start, heat held. One linear solve over 2 walks a node, 0.3 to 0.6 s on a Pi 4. A candidate is taken only if it wins both by the day's own objective and with `lam` in place of the end credit. No constant, no branch.
4. **The starts.** Each run starts from the last law plan, its heat and its ceilings, moved on. The first of a day, or one without a last plan, is a whole solve; all others are quick. Part 1's second start is dropped: it brings 0.1 of 49 a day, and no house is worse without it (`second.txt`, 132 rows, thermostats found at the wanted temperature or 1 K over).
5. **After the live plan, never before it.** The run is an entry of `solve_gate` `extras`, between the fuse question and the price tile, once per six-hour block: a cycle admits one such solve (`admit_background`), so behind the tile it would never run, and the tile waits one cycle in twelve. It uses `SolveInputs.instead`, the door `whatif.reference_cost` already has, so `optimize` gains no stage.

```mermaid
sequenceDiagram
  participant C as cycle
  participant O as optimizer
  participant R as room_alloc
  C->>O: live solve, without rooms
  O-->>C: today's plan, published and run
  C->>R: once a block: record, today's plan, last law plan
  R->>O: first plan: the law, thermostats as found
  R->>R: ceilings, heat held
  R->>O: pump again, ceilings fixed
  R->>R: take or keep
  R-->>C: RoomPlan, diagnostics only
```

**Interfaces.** `SolveInputs.rooms`, `_Horizon.rooms` and `rooms=` of `simulate_trajectory_batch` and `simulate_nzone`, all None by default. `RoomPlan`: `ceilings`, `gain`, `command_shift`, `reason`. Hot water: the live plan's charges stand, and the pump is solved by `_solve_space` beside them. **Invariants:** pump and free heat equal delivered plus refused heat to 1e-9 kWh; each row of a batch equals itself alone, so `parted` must read the ceilings as well as the powers; a room's lower bound is its wanted temperature plus half the band.

**Removed from Part 1:** the second start, "solve until nothing is gained" (59 s for 0.09 of 39), the judge's 1e-9, its promise not to touch `coordinator.py` (one entry of `extras`), the restoring of `ZoneActuationSlot` (on main).

## What it rests on

Plant: the approved design's own, eleven houses, six weathers, no valve, each room's loss learned. Figures are a day's bill, comfort and end heat against today's code; below 0 is better. But for the water's table, plan and today's code both hold the true figure. `spike/out/` holds every row.

**The judge** (`judge.txt`, 66 houses and weathers, six days, a plan every 2 h, thermostats found open):

| Part 1 with | mean | worst | worse by over 1 |
|---|---|---|---|
| nothing changed | -24.6 | **+14.2**, thick slab | 5 |
| margin 1 %, last plan as a start | -25.0 | +14.2 | 4 |
| worth, last plan, no margin | -25.6 | +2.1 of 1269 | 2 |
| **all three: this note** | **-25.6** | **0.0** | **0** |
| margin and worth, without the last plan | -25.0 | 0.0 | 0 |

**The water's figure** (`emit.txt`, 132 rows, two days, a pump told a water temperature; today's plan on a nameplate nine times too strong):

| the law's figure over the truth | mean | worst | worse by over 1 |
|---|---|---|---|
| 9, the nameplate | -10.6 | +74.0 of 501 | 10 |
| 3 (`three.txt`) | -20.5 | +35.7 of 299 | 13 |
| 1.5 | -37.9 | +7.0 of 231 | 2 |
| 1.25 (`edge.txt`) | -42.6 | +0.2 of 62 | 0 |
| 1 | -49.7 | +4.2 of 35 | 1 |
| 0.8 | -47.4 | +4.5 of 35 | 1 |
| 0.65 | -39.6 | +17.8 of 149 | 7 |
| 0.5 | -19.5 | +809 of 664 | 14 |

One room off alone (`split.txt`): at 3, 2 and 0.5 times the truth 7, 5 and 3 rows are worse, by up to 12.4, 1.9 and 5.1. A figure too weak is not safe either: the plan then believes the water cannot carry the heat. So the first figure is good enough for a shadow and for nothing more. The one row at 1 and 0.8 is a fire in mild weather; its loss is in the pump's plan, not in the ceilings: today's code on the true figure loses 12.7 there.

**Wrong models** (`wrong.txt`, 792 rows: loss and mass 15 % off either way or right, both kinds of pump, thermostats open or at the wanted temperature, two days): mean -32.0, one row worse by over 1, **+4.6 of 136** (one room at 17, a frost of -10 C, a tighter and heavier house). Part 1 loses 5.7 there. It is lost once, in the first day, 9 to 11 in all (`oneworse.txt`).

**A plan every 30 minutes** (`half.txt`, 88 rows, four weathers, two days): mean -49.1, none worse.

**In the product** (`spike/days.py`: its own physics, objective and solver, four closed days, a plan every 6 h, 3 rooms, bill and comfort without end heat, against the first plan):

| house | first plan | margin only | margin and worth |
|---|---|---|---|
| one cooler room, radiators | 85.8 | -3.1 | 0.0 (none taken) |
| one cooler room, every second a slab | 146.8 | -88.8 | -77.6 |
| the same, half the pump | 180.5 | -100.6 | -95.6 |
| one small emitter | 4889 | -249 | -345 |
| sun and a cooler room, April | 1584 | -1410 | -1410 |
| sun, thick slab, whole, half and a third of the pump | 24 / 74 / 7177 | 0 | 0 |
| rooms alike | 78.1 | -0.5 | -0.5 |
| one cooler room, mild winter | 39.0 | -7.4 | -3.1 |

Worth is strict: it gives a small gain away in radiator houses and has made none worse.

**Quick against whole**, the decision R13-QUICK-SOLVE left open. Pi 4 seconds, from processor time; the product's objective, without worth.

| | first run of a chain | every later run |
|---|---|---|
| houses | 23 of 3 and 8 rooms, 7 of them with hot water | 12 of 3 and 8 rooms, 30 min and 6 h later |
| quick, s | 8 to 40 | 3 to 26 |
| whole, s | 42 to 158 | 48 to 212 |
| quick minus whole | -0.1 to +0.9; **one small emitter +3.0, +8.5 and +15.9 (2.2 %)** | -1.4 to +1.2 (at most +1.7 %) |

So: whole once a day, quick after it. Quick alone starts the house with a small emitter wrong. Over 60 s on a Pi 4: the whole runs, once a day and behind the published plan. With 32 rooms the trial's quick chain took 77 to 124 s; a whole one was not run.

## Every kind of house

| kind | what it gets |
|---|---|
| one zone, two floors, groups without a room chosen for control, slots in "monitor" or "valve" | `SolveInputs.rooms` is None: bit for bit as today |
| a throttling valve, any tank, wood, a slab before the valve, a series source | the same; reason `throttled_valve` (E8, a call, which R13-NZONE-VALVE-HOUSES replaces) |
| no valve: radiators, floor, mixed; modulating or on/off; with or without hot water, tank, PV, room source | the law in the shadow; today's plan runs |
| free hydronic heat | the same, ceilings at the upper bound in those blocks |
| a pump that regulates on a room, cooling, observe, off | none; the reason of C10 |
| no thermostat, a silent one, one that is off | open, its last setpoint, closed (C7, C8) |

**Null control.** `dev/audit/harnesses/r13_solve_record.py --before <base> --after <head>` over its 50 golden scenarios and 134 houses: 0 plans differ (run so on the spike with the law off, `null.txt`). The same with a room chosen: the live plan is equal to the last bit, only the room diagnostics differ. No golden moves, no claim.

**On updating a home sees nothing.** No form lets a person choose a room yet, so no home runs the law until R13-NZONE-FORM. Nothing is stored.

## Alternatives refused

- **The nameplate, or a figure of the law's own.** The first loses (table); the second is a second owner.
- **Changing the unit of `nzone_first_ua` here** (par-x2, finding 7). It moves live plans behind a valve; this group moves none. It goes to R13-NZONE-VALVE-HOUSES, which proves those houses anew.
- **No ceilings in a house short of heat, or no room colder at midnight.** Either cures the slab and gives away up to 34 a day in the house with two slabs and up to 15 in the one with four.
- **Both plans played on for five days.** In the product the repeated day sinks under the minimum, where the floor's price drowns all else; in the plant it lost up to 7.7 in the leaky house.
- **Worth of one day only.** Leaves the thick slab at +9 to +14.
- **The law inside the live solve.** It holds back a plan the pump waits for.

## Failing tests, in the order of the commits

1. `tests/features_model.py`: direct house, one room closed: the shift is that of the weaker figure. Mutants: the nameplate; the 0.5 of the law.
2. `tests/physics_metamorphic.py`: far ceilings give the first plan to 1e-9; a batch of ceilings equals its rows; two rooms swapped swap the result; a lower ceiling never warms its room. Mutant: `parted` on powers alone.
3. `tests/features_plan.py`: eight rooms alike: no ceilings. Mutant: margin 0.
4. `tests/room_plant.py` (new, the approved plant): thick slab, frost, flat price, six days: no worse than today. Red on Part 1 by 9.5 a day. Mutants: `worth` off; one day only.
5. The same plant: each house, the six weathers, one pump, two days; the 30 minutes by hand before the handoff.
6. `tests/features_plan.py`: the second run starts from the first's heat and ceilings; the first of a day is whole. With hot water the charges do not move.
7. `tests/stress.py`: a row for 3, 8 and 32 rooms.
8. The null control above; the live plan is published before the law starts.

**Commits:** the span, `openings` and `circuit_supply` (1, 2); ceilings and judge (3 to 5); `rooms` in the record and the starts (6); the background run and diagnostics (7, 8); closures, seam map, budgets. Expected to cost: lines in `optimizer.py` and `coordinator.py`, paid by moving `_with_group_continuation` and the group folding to `zone_solver.py`. The architecture score was not run: no code to score.

## Needs, and owes

- **R13-QUICK-SOLVE:** one plan in hand as the only start. Today `_with_group_continuation` reads `cands[first]` and fails on it.
- **R13-EMITTER-KNOWN:** `nzone_start_uas` public; its refusal "no water temperature is modelled there" gains "but by the room law".
- **R13-SEAM-OBJECTIVE:** if its one price for heat left in a store is worth-like, `worth` goes there.
- **The roster:** this group's files lack `zone_physics.py`, `valve_store.py`, `optimizer.py`, `thermal_model.py`, `inputs.py`, `coordinator.py`, `tests/room_plant.py`.
- **R13-NZONE-ACTUATION, owed by this note:** the one wrong-model row above has to be clear before the first write. A new row in C10, `emitter_unread`: before the first write a measured supply temperature has put each room's figure between 0.8 and 1.25 of the truth. It keeps the days of E7, which begin when a person chooses a room. A 1 % margin makes fewer days count, so its rule for staying has to be "none of ten", not "seven of ten".
- **R13-NZONE-VALVE-HOUSES:** gets `openings`, the standing ceilings as a start, E8 as a call. **R13-NZONE-BARE-VALVES:** a bare valve is a kind in `openings`; for the least flow it opens before the common lift.

## Not shown

The first figure against a real house. Thermostats of another band, the minimum flow with a pump told water (Part 1's note 4) and more than one weather a cell in the product were not run again. Plant weathers are shifts of one day.
