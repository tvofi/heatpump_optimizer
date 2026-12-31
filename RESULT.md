HOLD NOT NEEDED

# brc-hygiene-hold: pull request 5033 can merge at e8abc421c1b92c34d0c03020c4e1b03354bd2833 without the disinfection hold

At the head a one-store combi is credited in every house, gives up no attempt and goes at most 7.12 days without a credit; v11.3.5 went up to 7.94. Putting the hold back at the head changes nothing that matters. Nothing is pushed to handoff-wip.

## Main run: 30 houses a kind, 14 days, half of them at -12 C and half at +1.5 C

Credited by the product's own `LegionellaGuard`, free disinfection on (20 minutes held within 0.5 K). "Past due" counts from 7 days after the credit before.

| store | tree | cycles credited | houses with none | attempts given up | boost to credit, h, median / worst | worst h past due | longest time without a credit, d, median / worst | electricity, 14 d, kWh |
|---|---|---|---|---|---|---|---|---|
| layered | v11.3.5 | 85 | 0 | 2 | 0.42 / 0.67 | 13.40 | 6.96 / 7.56 | 571.9 |
| layered | head | 90 | 0 | 0 | 0.47 / 0.73 | 0.43 | 7.01 / 7.02 | 561.3 |
| uniform | v11.3.5 | 79 | 0 | 0 | 0.78 / 3.88 | 22.57 | 6.98 / 7.94 | 595.8 |
| uniform | head | 89 | 0 | 0 | 1.02 / 5.43 | 2.95 | 7.02 / 7.12 | 590.3 |
| uniform | head + hold | 88 | 0 | 2 | 1.07 / 5.43 | 2.95 | 7.02 / 7.12 | 590.2 |
| tank in tank | v11.3.5 | 83 | 0 | 7 | 0.90 / 4.15 | 17.15 | 6.96 / 7.71 | 596.1 |
| tank in tank | head | 88 | 0 | 0 | 1.29 / 6.10 | 3.00 | 7.03 / 7.12 | 589.7 |
| tank in tank | head + hold | 89 | 0 | 0 | 1.28 / 6.10 | 3.00 | 7.03 / 7.12 | 589.9 |
| separate (null) | v11.3.5 | 90 | 0 | 0 | 0.48 / 0.58 | 0.47 | 7.01 / 7.02 | 561.7 |
| separate (null) | head | 90 | 0 | 0 | 0.48 / 0.58 | 0.25 | 7.01 / 7.01 | 561.7 |

- More credits is not better in itself: a cycle run early makes room for one more in 14 days. Read the last three columns.
- The electricity is for the whole house, and the combi stores end 1.6 to 2.4 K cooler at the head. That explains only a small part of the 1 to 2 % less; the rest is not traced, so read it as "not more", not as a saving.
- "head + hold" is `repro/hold.patch`: the store says whether it is one body with the heating's water, and a plan keeps its charge on for two steps more.
- Under the default rule (free disinfection off) the first reading of 59.0 C is the credit and no hold exists. The first such reading in these same lives comes at most 7.11 days after the last, against 7.94.

## Why the plan's hold is not what holds it

A plan that shows the cycle opens a boost, and `LegionellaGuard.holding` then asks the pump for hot water until the credit, a stall or 12 hours (`cycle_duty`, `pump_arbiter`), whatever the plan says next. At the head one step at the temperature is enough to be shown.

What the one-store combis do pay at the head is up to 3 h past the seventh day. My reading, not tested on its own: the plan heats the upper half only, so it starts late for a store that is one body. The hold does not change that figure.

## Smaller runs

| arm | houses | v11.3.5 | head | head + hold |
|---|---|---|---|---|
| Off window 02:00 to 04:00, 14 days | 12 | all credited, longest gap 7.67 d | all credited, 7.22 d | all credited, 7.22 d, 1 attempt given up |
| pump of 3.5 kW at -12 C, 3 days | 4 | all credited, 3 attempts given up | all credited, none given up | the same as the head |
| pump that stops at its target and starts again 5 K lower, 3 days | 4 | none credited, 59.0 C reached in all on the first try | none credited, 59.0 C reached in all on the first try | the same as the head |

## Findings

1. `hold_steps` is a dead branch: no real `DhwStore` has `limited`. To delete in round 13:
   - `dhw_charges.py`: `hold_steps`, its import of `DHW_LEGIONELLA_HOLD_MINUTES`, and the `store` and `dt` arguments of `shows_a_cycle` with its caller `legionella.planned_cycle`. The constant itself stays; the guard uses it.
   - Words that still speak of a planned hold: the `planned_cycle` docstring, `dhw_planner.py` lines 162 and 1006, `features_plan.py` line 11107.
   - Tests that give a made-up store the lost field: `guard_pins.py` "dhw_charges: hold_steps & shows_a_cycle", `features_dhw.py` line 1534.
   - The `hold_steps` file and the four `shows_a_cycle` files under `tests/mutation_ledger/killed_by/dhw_charges.py`.

   Carry: round-13
2. With free disinfection on, a one-body store on a pump that stops at its target and starts again 5 K lower is never credited: the rooms draw it under 59.5 C before the 20 minutes are up. It is the same with and without the hold, so it does not decide this pull request. The default rule is not touched.
   Carry: round-13

## How it was run, and what it does not show

- `repro/houses.py` makes the houses, `repro/replay.py` lives them, `repro/table.py` and `repro/arms.py` print the tables. Each version plans with its own code and settings (the head's by its own migration). One plant, none of either version's model, plays both: a layered store as two parts, uniform and tank in tank as one body of water.
- Solved only from a day before a cycle is due until it is credited: at least every 6 h, at the plan's own cycle start, and every half hour during a boost. Between cycles a thermostat at 50 C runs both alike.
- The guard and the optimizer are the real ones; the coordinator and the arbiter are not run. The held duty is played as full power up to 60 C.
- One zone only, pump of 6 kW, stores of 250, 400 and 700 L, no wood, the same weather and prices every day. Tank in tank has no inner tank of its own here.
- The first answer on this ref used each version's own everyday limit between cycles, which spoiled the electricity. The head's combi houses were lived again; v11.3.5's limit was 50 C already.
- The pump arms are small and short because a house there is solved up to 69 times in 3 days. Houses: 00 and 13 of uniform and tank in tank for the thermostat (`replay.py ... 5` with REPLAY_DAYS=3), 06 and 16 for the weak pump (`heat_pump_max_power` and the plant's `pmax` set to 3.5). The Off window took the first 12 of the one-body list.
- No test script of the repository was run: nothing is changed.
