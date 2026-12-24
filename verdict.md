Fix review: blocked 89a40b4efec6f4cb71b4e53bd469406c3abdf657 copy-claimed: tests/closure.py no-copies refuses this head: the new zone_solver._bounds has the name of a function in tests/entities.py

pending-ci: gate

Read against the design approved at 3dad8dc1cabb and the ruling that groups settle too. One name blocks. The solver change itself holds everywhere it was measured. Its own diff was isolated on a base built from tank-credit eacf481480c9, physics 11c74a8bf6 and the stack 740a5e5f5e57.

## Blocking

`python3 tests/closure.py no-copies` prints `COPY-CLAIMED: tests/entities.py defines '_bounds', which is production's zone_solver._bounds`, and the workflow runs that scan. The body does not name this red. Rename the production helper. Carry: dismissed: owed in the next head of this group

## Measured, all on the head

| Point | Result |
|---|---|
| 14 stock plants (one and two floors, with and without hot water, valve none, manual, write; two with a maximum outlet of 45 C), 48 steps, every result field hashed | the same on base and head |
| The booked opening of 72 stock houses over valve, outlet limit (none, 65, 50, 40) and weather | the same to the last bit. So the cap in `settled_floors`, now the lower of the tank's rating and the pump's outlet, moved none of them |
| 20 solves of 2 and 4 groups, valve none and write, with and without hot water, free, under a fuse ceiling of 1.2 then 2.5 kW, and under a capacity price | published cost is power times price to 1e-9; the comfort cost equals my own sum over the groups; no step passes the ceiling; `power_cap_breach_c` is the worst group's gap to its own floor |
| The 8 of them without hot water, walked again with the scalar step | the published temperatures, difference 0 |
| The capacity price, 60 per kW over 1.5 kW | the projected peak falls from 5.59 and 5.76 to 1.78 kW, where the stock two floors land too |
| A day of the reference at steady weather, 2 and 4 groups at -18, -5 and 7 C | settled: no drift behind a valve, -0.9 kWh without one, as the stock house. Opened level: up to 38.4 kWh |

`tests/structure.py` and `tests/typing_ruler.py` with the pinned checker pass. Every budget row goes down.

## Findings that do not block alone

- Finding: a house with a group that has no emitter opens level, and that brings the drift back. A store room that states no target follows the house's 21 C: at -5 C the reference buys 47.9 kWh a day and books 14.4 kWh of drift, 48.7 and 17.3 behind a valve; one per cent of emitter in the same room gives 41.6 and none. With a target of 17 C or lower it is 1.0 and 1.8 kWh. I took the exception out of `_thermostat_held_state` in a copy: all eight cells settle (41.9 and 42.2 kWh at 21 C), drift -0.9 without a valve and 0 with one. So the exception can go, with the check that pins it. Carry: dismissed: asked for in the next head of this group, which moves anyway
- Finding: the body gives solve time against the stock one zone alone. Against the stock two floors, 48 steps at -8 C, CPU seconds: two floors 0.2 to 0.7, 2 groups 0.8 to 3.8, 4 groups 4.7 to 6.8; under a capacity price 4.0, 6.9 and 6.7. The cause is stated in the body: every start descends twice, once at 1/K of the floor's price and once at the full price. No form stores groups yet, so no installation pays it today. State the two-floor figure in the body. Carry: dismissed: the time on the smallest supported machine is to be measured by the group that first lets a user store groups
- Note: `docs/architecture.md` names the new module; no user page describes groups yet, which fits a part no form reaches. Carry: dismissed: nothing owed
- Note: it conflicts with batch B f452357c7f in `tests/features_plan.py`, `tests/features_surface.py` and `tests/features_frozen_budgets.json`, no production file. Carry: dismissed: its author merges it before the next head
- Note: not run by me: the goldens, every whole suite, the mutation sites and the gate; the split-house table of the body is not repeated. Carry: dismissed: owed by the cloud test, see `pending-ci`
