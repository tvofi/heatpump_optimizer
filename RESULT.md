INCOMPLETE
# Second reader from the home's side: R13-SEAM-READINGS at b2d985776f4c (main 33fe6194ce6a)

No blocking finding, two notes. What was run is named as run; the rest was read line by line. No solve, no suite, no mutation.

## Findings, by weight
1. Note; main has it too (the file is the same on both); proven by a probe. A left-over price entity still prices the scenario savings. Who: a home on Tibber that kept the price entity it had before, with a scenario price made from the spot price. scenario_offer.py:457 hands on `cfg.price_entity` without asking `price_source`; :593-598 fills each hour in which the integration's own price sensor has no statistics with that entity's number, times VAT plus surcharge, with no look at its currency and an unknown unit taken as it stands; scenario_savings.py:518-521 makes the hour's price of it. Run (`_build_hourly_maps`, Tibber, own price 1.0 SEK for the first hour alone, the left entity at 0.08 EUR/kWh, VAT 1.25, surcharge 0.1): hours two and three are priced 0.2. It should be read only where `price_feed(cfg)` names an entity; an hour without a price is skipped already (:519-520). D12-s2-71 asks for it itself: "review scenario_offer.py:457,474 for the same gating". New with the branch: the slot table says nothing stands on the slot, so the notice about that entity's unit is gone while the backfill still reads it. The other line named, :474 (the fee entity), is harmless: `current_fee` takes its value in the entity mode alone (grid_fee.py:350-355).
2. Note; new with the branch, asked for by D1-s2-03; seen in the walk. A home whose valve target comes from an entity and that typed no number: in each cycle the entity is away the target goes from 21.0 to 0.0 (`DEFAULT_MIXING_VALVE_TARGET`), which every reader takes as the comfort ceiling (valve_store.py:974, 1243, 1263; optimizer.py:4990); main kept 21.0. That cycle plans a valve open to the ceiling. With no number typed the last one read is the better stand-in. How far the plan moves was not run. With a number typed (22.5) it goes 21.0 to 22.5, as the finding asks.

## The walk: nine homes, 21 half hours each, on main and on the branch, no solve
Homes: a flat without hot water; two floors with a floor return; three zone groups read by thermostats, one without heat; a mixed tank with hot water off; two tanks with a furnace; a valve with a typed target, and one without; a heat meter that does not see hot water; panels with house meter, speed sensor and number, fee and export price. Events: three hot-water cycles, every sensor but the indoor one away for an hour, the indoor one away for a cycle, all back, a restart just before a hot-water cycle, a person's own valve target. Nothing raised. All that differs from main:
- A lost tank probe: main keeps 47.9, the branch holds no reading and the view follows the model (47.7, 47.5). The entity's availability asks the reading, not the table, so nothing frozen is shown.
- Hot water off: the dead probe is not named. It moves no store there: all four kinds of mixed tank, with and without a valve, probe at 35 and at 60 C, give the same tank.
- A later zone follows its two rooms (20.25 to 20.55 C); main's model let it run down to 17.5. With the indoor sensor away the first zone is its own room's 20.5, and the sensor's again the cycle after.
- The slab takes the return in the first heating cycle after hot water. The speed sensor is named beside its number. The valve: note 2.
- b2d985776f4c against 044abdd3fafb: only the cycle's mean. A meter away with no change heard now leaves none, as on main. Over both clock changes a mean metered for 20 of 30 minutes is kept (run).

## The 14 findings: the check of each in tests/features_inputs.py, read and not run (lines at 044abdd3fafb)
- D1-s2-02 :6403, :7637; D1-s3-75 :7609; D12-s2-71 :7452, its scenario half is note 1; D12-s2-73 :7465; D14-s3-02 :7555; D17-s1-03 :7708; D17-s1-72 :7755; D2-s1-73 :7693; D2-s2-78 :7596; D1-s2-03 and D7-s3-79 beside these. By the values they assert each would fail on main's behaviour.
- D7-s3-10 :7741 pins what was right before too: a duplicate taken away. D12-s2-72 :7413 and D17-s1-73 :7578: seen by name only. The roster gives the group no carry.

## Followed and found right, by reading
- The learners' freeze, the measured entities and the watch for a returning sensor ask `health.readings`, not the table: a wrong row can hide a notice, nothing else.
- The later slab seed changes only the signals it asks: it uses the return, the slab's own estimate and the room temperature set earlier in the cycle.
- An empty rating of a stove stays 0 in every stored kind's preset, so its own release bounds the heat. The cap taken from instant sources was never below the release.
- Zone ratios and house loss learn only from groups read at both ends, so the first day's step to a measured temperature is not taught.
- A known zero for the store learner in a hot-water run is safe in a mixed tank: `_cycle_stop_and_refused` refuses there.
- A row of 150 Wh must last under 3.6 s to pass the 150 kW limit. `InputReader(` is built only inside `entry_reader`, and every production caller hands a clock.

Left: the first day after v12.0.0 with its stored data (the walk's restart loads none); a solve for note 2; whether the duty switch reads a tank probe with hot water off (pump_arbiter.py:1822, duty_switch.py:924); a zone with neither thermometer nor rooms starts at the living room's temperature after a restart (17.5 to 21.2 C in the walk, main the same), not followed; the direct state reads, listed and not followed.
