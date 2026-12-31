Fix review: merge e8abc421c1b92c34d0c03020c4e1b03354bd2833

This is the head named as final. The branch stands there, it merges with main (dfbf802919) without a conflict, and `VERSION`, the manifest and the release notes are untouched. Production code; first verdict of this reviewer on this work.

## Blocks

None.

## What this covers, and by whom

- 948da55b12, production code: the engine review 6f79c7c950, which had one block.
- The late repairs to e1c44daaab: f72a15060f. 36ae0e8c42: 4bdeefb8f5 (probe/pre-t-review-m2-live-read), which had one block. Its cure 91c379088d was read here.
- `git diff 948da55b12 e8abc421c1`, production code: this review. Tests were read only where they pin that code.

## The engine block is cured (9fd6e21e80)

The earlier review's harness (`solves.py`, MODE=hot) and its own houses. 948da55b12 gives its stored figures again.

| house | missed at 948da55b12 | missed at a924c3d201 | money |
|---|---|---|---|
| 111, tank of its own | 4.594 K | 0.355 K | 49.31 to 51.07 |
| 174, layered combi | 57.318 K | 37.677 K | 39.21 to 43.14 |

- All 171 houses of that review: every plan has the same digest as with the cure it tried. Of the 171, 10 miss less, none misses more, none has a cold room; 2302.5 to 2260.6 K missed in all.
- That review left open that several charges could each cost 0.05 K. The merged line closes it: the bound is held against the best plan so far. Letting the losses add up turns one pin red; the old 0.001 K bound turns two red.

## The settled house takes the bend (eba4b396f8)

`settled2.py`, 80 random plants. Heat stated against the circuits' own law, in the 66 cases with a bend: median error 0.24 to 0.77 kW at 948da55b12, 0 in every case at a924c3d201. Straight cases stay at 0. Taking the bend out turns its pin red.

## The join

A mechanical merge of cf0a003d54 and 91c379088d was compared with a924c3d201. The production text differs from it in these places only:
- `arbiter_record.live_state` and its key in `coordinator.arbiter_inputs`: the late side set both tank levels of a combi store from one probe. The batch models two levels, so the live read now uses the cycle's own rule, `tank_memory.probe_readings`. `live_probe.py`: 80 mixes of store, probes and readings, no difference from what the cycle takes.
- `emitter_learning`: the batch's `one_store` and the late side's `store_frozen` stand in the same line. A second admission test in `thermal_learning` is gone; it repeated the first.
- `pump_arbiter`: the batch's `combi_heat_stop_c` replaces the late side's stop, whose functions the batch removed. No reader of the old names is left.
- `valve_store`: the import line, one docstring and an unused variable.
- Unused names removed in `coordinator`, `dhw_planner`, `optimizer` and `thermal_model` (3754bdc440).

`store_schema.py` equals the late side's; the batch did not change it. The call sites of all functions whose signature differs between the sides fit the merged signature.

Each side's pins on the joined tree (`join_pins.py`, 60 pins, all green), then with one meaning taken out:

| taken out | side | pins red |
|---|---|---|
| hold bound, adding up of losses, bend, combi heat stop | batch | 2, 1, 1, 2 |
| frozen store refused, admission passed on, live read, list slot | late | 2, 1, 1, 1 |
| probe rule (two ways), store kind and `read_lower` in the key | join | 1 each |

One change stayed green in these eight functions: `one_store` out of the emitter learner's mixed test. Other checks of guard_pins.py state that case; they were read, not run against it.

The late side's own harness `buffer_rate.py`, store written by v11.3.5: the owner's rate 0.42 is kept at 91c379088d and at a924c3d201, in all 8 cases.

## f9ac98bb04

Six test commits: new checks in guard_pins.py and ledger rows. The reasons of the equivalence rows were read; two of them were measured again (note 2), the others were not.

## The heads after f9ac98bb04

- 916d001f88: one tighter pin and ledger rows.
- 64bcdc9fa2: `LiveRead.read` is now called `kept`; the one caller follows. The 60 pins and every row of the table above come out the same. It also joins the test plant of 7dbfc07429, judged below.
- 3f286166e3: `running_cycle.judge` takes its two limits as one pair, in the order `_cycle_limits_c` returns them. `judge_same.py`: 5760 mixes of arguments, 25 distinct verdicts, none different from before. boost_duration.py: all 75 pass. One structure budget goes down by one.

- e8abc421c1: `LiveRead.kept` is now called `at`; the one caller follows, and the 60 pins and the table come out the same. It also changes the card check below.

## The red card check was the check's fault

"dragging a shared target moves the member under the press, not its first" passed at main and failed at a924c3d201. Card and plan were crossed: main's card fails on the batch's plan, the batch's card passes on main's. In the batch's plan the next slot starts at 16:45 in place of 17:00, so a slot dragged by an hour runs into it and the two merge, as they should. By 15, 30 or 45 minutes only the pressed slot moves, on both plans (`out/card_drag.txt`). e8abc421c1 drags by one plan step and first checks that there is room; both checks pass there.

## Asked: is the repaired combi plant independent enough? (7dbfc07429)

**Yes for a plan that leaves hot water out, no for a planner that overrates a charge. Not a block.** Nine faults were planted in production code, one tree each; then the four curated combi houses and both self-tests (`plant_faults.py`, `out/plant_faults.txt`).

| fault in production | four houses | self-tests |
|---|---|---|
| none | green | green |
| planner: taps draw half | 3 of 4 red | red |
| planner: hot part never cools, taps draw nothing | 4 of 4 red | red |
| **planner: a charge gives half as much heat again** | **green** | **green** |
| shared: hot part twice as large | green | red |
| shared: no exchanger; exchanger read as 1; tap minimum 8 K lower | green | red, each |
| shared: half of each charge booked to the lower part | green | red |
| shared: set point without its margin | 1 of 4 red | green |

- What the plant shares with the product cannot turn the houses red, as feared. The fixed figures in the plant's self-test do it instead: 50.5 and 52.0 C at the tap, 49 C after a charge.
- Holding the lower part at the plan's own temperature hides no missed charge. Without that hold the check goes blind when the rooms' heat is high, and its own pin turns red.
- The hole is slack, not shared code: that plant's household draws less than the plan reckons with and its pump gives more heat per kWh, as 7dbfc07429's report says itself. See note 3.
- That the plan is right rests on a second plant too: the four-day lives of 6f79c7c950 on a store that takes nothing from the product, at most 0.10 K h under 45 C on the three combi stores.

## Notes

1. **Asked: the bound `direct_limits` over very light air. Carry, not block.** It is new in this batch (e4cb52b381): main takes `sure` by circuit, the batch by zone, so a radiator beside floor heating is judged by the slab's mass.
   - Can a user enter it? Yes. The options form and the service accept 0.5 kWh/K for a house of one zone and 0.25 for a floor, and both emitters in one zone. Stored zone groups have one emitter each and are safe. A learner does not get there: no line found that writes a learned air mass.
   - Size, fixed random power, no valve (`light_air.py`, 24 walks per row; main: 0 walks differ in every row): 0.5 kWh/K at 6 kW 5 walks, at 12 kW 18, up to 9.7 K; 1 kWh/K at 12 kW still 5 walks, up to 2.5 K, so "none at 1" does not hold; from 2 kWh/K none.
   - Does a house notice? Not found. 120 whole solves (`light_air_solve.py`: 0.5 to 3 kWh/K, 6 to 12 kW, steps of 15 to 60 minutes, 48 of them at -14 C behind an outlet of 40 or 45 C): the plans are the same with main's bound, and the exact law refuses none of their heat. The rooms' limits stop a plan before the emitters do.
   - Repair: the least over the circuits, `mass / (share * dt)`, as in main. Tried in the harness only.
   - Carry: R12-ONE-ENGINE
2. The ledger row `_nzone_pump_heat.RETURN_DEL.2d933fc7` says nothing in the package reads the `known` attribute. `zone_physics._direct_span` reads it. The verdict of the row holds all the same: without the attribute the span asks for the same heat step by step. `known_fault.py`, 150 random houses without a valve: every output the same to the bit. Only the sentence is wrong.
   - Carry: R12-ONE-ENGINE
3. The four combi houses stay green when the planner believes a charge gives half as much heat again. The plant's draw and its COP for hot water should be the plan's own, or worse, before this check is relied on for that.
   - Carry: r12-cloud-brc-hotwater
4. Combi rooms are planned cooler than in v11.3.5, inside the set limits and as in a house with separate tanks: the coldest 18.7 C against 19.8 to 20.0. Reported by probe/pre-t-brc-combi-outcomes, not measured here. Users of a combi store will see it, so the release notes should say it.
   - Carry: r12-cloud-brc-hotwater

## Not run here

Whole test files, the mutation table, claims, structure and archscore: other boxes, read at a924c3d201.
- brc-fin-a: seven scripts, all green, among them features.py, guard_pins.py and structure.py.
- brc-fin-c: red. `arch_score_head` on the parameters of `running_cycle.judge`; 3f286166e3 answers that. Its red card check is explained above.
- brc-fin-d: stress.py red in five coverage checks, because the batch plans 54 of 55 scenarios anew; no cost check is red. main is red too, on another check.
- brc-fin-b: no result was published when this was written, so its scripts are unread.
- Reported with the final head, not run here: tmp_paths, `mutation_table.py --max 0` and arch_score_head green at e8abc421c1.
- The pull request's own checks and the body: not seen here.
 Harnesses are the earlier reviews' (`solves.py`, `settled2.py`, `buffer_rate.py`) or this review's (`live_probe.py`, `join_pins.py`).
