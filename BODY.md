In a house without a throttling valve a room that is warm enough still takes its part of the pump's heat. This change plans, for each room a person chose for control, a temperature ceiling for each six-hour block that sends that heat to the rooms that need it. Nothing acts on it: the plan that runs is the one it was, and the result is shown in diagnostics. No form lets a person choose a room yet, so no home runs it. Design: design/r13-nzone-room-law at 357080e8c3, ADR-R13-013.

- **The law** (`room_law.py`, new). How open a thermostat is, in one function for the walk, the choice and the judge. Closed rooms make the water hotter: the pump's heat splits by water, costs more, and is refused over the hottest flow.
- **The planner** (`room_alloc.py`, new). The first plan with every thermostat as found; the ceilings that cost least with its heat held; the pump solved again beside them. The last run's ceilings, moved on, are a second candidate.
- **The judge** takes a candidate only if it gains 1 % of the objective twice, the second time with the heat left at the day's end at what it is worth to the next day.
- **The run** stands behind the published plan, between the fuse question and the price tile, once a block. A person's what-if, a second pump's solve or a refresh ends it at once, and it is owed still. Its time never makes the machine count as slow, and a worker that fails counts towards no failure.
- **Who stays out**, with the reason in diagnostics: a throttling valve, too little flow, a pump that does not follow the plan or regulates on a room, cooling, a shortened plan.

## Where this departs from the design

- `SolveInputs.rooms` does not exist. The setpoints are read when a run is due and go to that run alone, so the live solve, the fuse question and the tiles have no field to read.
- The law lives in `room_law.py`, not in `zone_physics.py`, and travels as `WeatherSeries.rooms`, so the kernel and the optimizer change in few lines.
- A later run searches from the plan in hand alone, by the warm-started space solve that exists. It needs nothing of R13-QUICK-SOLVE.
- New in the judge: a candidate's heat that does better than the first plan without its ceilings takes that plan's place. Without it two rooms alike got ceilings that never closed.
- `nzone_start_uas` is used as it is: it does not know an emitter's size, so the design's rows for one small emitter do not hold here (0 in the table below).
- No row in `tests/stress.py`: the times are in the harness, and no budget holds them.

## Head

b868bcf9760e39277469836d94acd20fa51f7f03, on handoff-wip/r13-batch-chain at fefa0e21ea.

## Mutation proof

Each site the diff adds was mutated against this group's sections of tests/features_model.py and tests/features_plan.py and tests/physics_metamorphic.py. All but the equivalent ones die, each in `tests/mutation_ledger/`. The judge by name: with a kelvin left over at the price of electricity the thick slab costs 80.5 more in six days of frost, and "null: with the heat left over at the price of electricity" holds that.

## Null control

Of 50 golden scenarios and 134 houses no published field moves. A house with rooms chosen plans to the bit as the same house with none. No golden moves and nothing is claimed.

## Figures

- Null control: 0 of 50 and 0 of 134. Rests on r13_solve_record.py, at commit d1bcadedf4, run on both trees.
- Plant of another make, nine houses, six weathers, two starts, two days, a plan every six hours: 108 rows, mean -49.4 against today's code, the worst +0.09 of 57.7 (rooms alike, no ceiling taken). Planned every two hours: 54 rows, mean -48.9, the worst 0.00. Command: `python3 tests/room_plant.py`
- The listed loss, two days of sun and then frost without it: thick slab +15.7 of 580; the other eight houses 0 to -542. Held by tests/features_plan.py, which lets it only fall.
- The product's own house, two days, against the first plan: table. Command: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_room_law.py --days 2 --jobs 4`
- Time on a Raspberry Pi 4, behind the published plan: table. Command: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_room_law.py --times --jobs 2`

| house | first plan, bill and comfort | with ceilings | runs of 8 that took some | first run, s | later run, s |
|---|---|---|---|---|---|
| alike | 32.6 | 0.0 | 0 | 51 | 17 |
| one cooler | 58.4 | -6.2 | 3 | 102 | 62 |
| one cooler, sunny | 3277.8 | -3218.0 | 8 | 69 | 54 |
| one cooler, slabs | 10.9 | -2.8 | 8 | 33 | 20 |
| one sunny slab | 2289.1 | -2242.8 | 8 | 114 | 61 |
| one small emitter | 32.6 | 0.0 | 0 | 77 | 19 |
| one cooler, hot water | 3277.8 | -3217.6 | 8 | 84 | 59 |
| eight rooms, two cooler | 103.2 | -48.8 | 7 | 142 | 83 |

The three large figures are rooms over their maximum in strong sun, which the objective prices steeply.

## Architecture score

- `coord_footprint` 2070 -> 2095: the cycle has to hand the run its readings, its publication and the worker; everything else is in the two new modules. Score dS -0.0173; no other metric moves.

## Red checks

- `budget-raise-gate`: the raises are the solver chain's this branch stands on. This group raises none and lowers `class_excess_loc` and `module_excess_loc` by one each. No cheaper detector: the gate reads the base, and the red goes when the chain is on main.

## Forward-carry

Destination: `dev/programme/rosters/wave-r13-groups.json`, the group's `carry`, which the lead writes.

- Turning weather loses on a thick slab, and 7 of 10 days does not catch it. Clear it before the first write. Carry: R13-NZONE-ACTUATION
- The lowest command of a running block is not modelled, as one run a block never meets one. A second run in a block needs it. Carry: R13-NZONE-ACTUATION
- A silent thermostat's last setpoint is kept in memory alone; after a restart it is planned as open. Carry: R13-NZONE-ACTUATION

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
