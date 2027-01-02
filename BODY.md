Some rooms have a valve and a sensor but no thermostat. Such a valve stays where it was put, so if Home Assistant stops while it is turned down, nobody opens it. This change says how far each may close in which weather, how many at once, when one is proven to open by itself, and what a person is told first. Nothing writes to a valve: the plan that runs is the one it was, and the answer is shown in diagnostics. No form stores such a room yet, so no home runs it. Design: design/r13-nzone-bare-valves-3 at 3285ed1a4c, with row B of its review (seven days ahead) and the owner's limits. It stands on R13-NZONE-ROOM-LAW.

- **How far** (`rooms.may`). Not proven: an open-or-shut valve is shut only from +5 °C outdoors; one that takes a position goes to 25 % from +2 °C and otherwise stays at 75 % or more. Both by the lower of the reading and the coldest hour of the next seven days. No reading, or a forecast that is short, stale or holed, counts as cold.
- **How many** (`room_law.lowered`, one loop for the plan and for the house). At most half of the radiators shut by unproven valves. Below -5 °C, or in weather nobody knows, at most half of the rooms turned down, the proven ones too. What stands open carries the pump's least flow. The room coolest against its ceiling opens first.
- **Proven** (`bare_valves.proven`). Left alone it opened by itself within two hours to three quarters, and again after its power was cut, each time with a warm pipe and no order meanwhile. The evidence is kept and judged anew each time. A battery must report 20 %; once in thirty days the valve has to show it again.
- **The judgement** (`bare_valves.judge`): the house and its rooms in, one order a room out, with its reason. Open without news from the room for two hours, without a ceiling, when off, cooling, on a stale plan or on free heat, and for the whole house when a room is under its minimum behind a valve that reads open.
- **The warnings.** No order without a person's yes to these words for this valve. The words read the limits, so a moved limit asks again. Room control starts after 7 good days of 10, or earlier after a warning of its own, which lifts no limit.
- **The plan** gives such a room a ceiling like any other and reckons with 0, 70 or 90 % of its heat behind the lowered valve, step by step under the same limits.

## Where this departs from the design

- Half of the rooms in very cold weather is back (round 4 had dropped it), at round 3's -5 °C and without its way back at -4 °C.
- Seven days ahead instead of one. The figures in the words are those of the review's own run at seven days, from October to April: one room in three behind a shut valve and one in six at 25 % under 5 °C within two weeks, the coldest at 3 and 0 °C.
- In the plan a lowered valve passes what the thermostat's band says, never under its share, and not a step from open to lowered: the search for ceilings follows a slope, and a step has none.
- A proof keeps what was seen, not a verdict.
- `docs/configuration.md` is not touched: nobody can turn this on yet. The words live in `bare_valves.warning`.

## Head

ab2f7f9fb7d033abf16570716f346369f947886a, on handoff-wip/r13-nzone-room-law at 74b85c5292a3d18e67468c6443d2d9a08a99917f, merged in.

## Mutation proof

Each limit was taken out or moved by one step, 36 in all, and a check of its own went red each time: 5, 2 and -5 °C, seven days by an hour, 25, 75, 70 and 90 %, both halves and their rounding, the least flow, the order of opening, each "as if cold", the two hours, every part of the proof, the yes, the good days, the early start, swapped valves. With the limit by weather out, "null: without the limit by weather the same twelve hours take a room under 10 C" holds what it is for. The ratchet's new sites are in `tests/mutation_ledger/`; four are equivalent, with the reason.

## Null control

Of 50 golden scenarios and 134 houses no published field moves. Without such a valve the law of the thermostats is the same to the last bit in 400 random houses. A house with such valves runs to the bit the plan of the same house with none chosen. No golden moves and nothing is claimed.

## Figures

- Null control: 0 of 50 and 0 of 134. Rests on r13_solve_record.py, at commit d1bcadedf4, run on both trees.
- Home Assistant gone for twelve hours, four rooms with their doors shut, the pump left 6 K low, outdoors from -25 to +8 °C: no room under 10 °C; for a week, none under 5 °C. From +6 to -10 °C after the stop, with a forecast 3 K too warm: none under 5 °C within a week; looking one day ahead, one is. Held by tests/features_inputs.py.
- The limits against the same rule written room by room: 3200 houses of up to five rooms, 0 apart. Held by tests/features_inputs.py.
- 96 ways to wire a valve: 3 are proven, and each of them lets water through by itself. Held by tests/features_inputs.py.

## Architecture score

- Against 74b85c5292: dS +0.0014, `coord_footprint` 2099 -> 2097; no other metric moves. `python3 tools/audit/archscore/score.py --diff 74b85c5292`

## Red checks

- `budget-raise-gate`: the raises are the solver chain's this branch stands on; this group raises none. No cheaper detector: the gate reads the base, and the red goes when the chain is on main.
- `class_ratchet`: N-silent-zero 53 over 52 and N-untracked-task 3 over 2, both the same at b868bcf976 without this change. `python3 tests/class_ratchet.py` sees them in two minutes. Carry: R13-NZONE-ROOM-LAW
- `typing`: four errors, in room_law.py, room_alloc.py and solve_gate.py, all there at 74b85c5292 without this change, which adds none. `python3 tests/typing_ruler.py` sees them in a minute. Carry: R13-NZONE-ROOM-LAW

## Forward-carry

- A daily forecast: the cycle asks for hourly rows only, and a service that gives two days of them counts as cold, so there an unproven open-or-shut valve never closes. `rooms.Outlook` needs the daily lows from the fetch. Carry: R13-NZONE-ACTUATION
- What the judge asks and no one keeps yet: yeses, proofs, the last order, a room held open by a limit in this block, a person's move, the good days across a restart; and its two timers, the silence of a test and the monthly repeat. Carry: R13-NZONE-ACTUATION
- The pump's order before the valves' at a stop, and the position found given back. Carry: R13-NZONE-ACTUATION
- A thermostat counts nothing towards the least flow, so one such valve beside thermostats closes only if the other such valves carry the whole flow. Carry: R13-NZONE-ACTUATION
- The words in form, card and docs; the test first for open-or-shut valves; which way a relay opens its valve (on is taken as open). Carry: R13-NZONE-BARE-FORM

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
