Boost, block and Away each kept their own idea of when they end, whether they act and what they owe. They are now rows of one record, `custom_components/heatpump_optimizer/wishes.py`, with one door that ends them, one timer, one reader and one answer to what runs. R13-PAUSE, R13-THERMOSTAT and R13-HOT-WATER-WISH add a row each; none is built here.

Design: `design/r13-timed-wish` at 1bbc86ef015c, approved in `probe/pre-t-review-design-r13-timed-wish-2`. Its second part (#5167, Away in the record) is in this pull request too, as its verdict measured the two together.

Closes #5100
Closes #5102
Closes #5109
Closes #5110
Closes #5124
Closes #5167
Closes #5277

## What changes for a house

- Away lowers the house with Comfort or Boost selected too: an empty house is planned as Auto plans it, and the selected mode is back when somebody is. This also holds where a presence sensor says nobody is home and nobody pressed anything (#5167).
- A boost ends on its minute, with the plan in hand, and not at the next cycle (#5100).
- A boost pressed in Off stays pressed, writes nothing and says what it waits for in `boost_waits`; the same while the pump's own mode does not make that heat (#5109, #5124). A block says it in `block_waits`.
- Two boosts share what the pump can draw, hot water first, and `power_normalized` says the share given (#5277).
- A space block ends at each heated zone's own floor; a hot-water block is lifted for a cold tank only where a thermometer reads the tank (#5110).
- A boost sends the full-power target also where the flow entity's maximum is above 70 °C (#5102).
- An Away that ends, or Comfort, Boost or Auto chosen, while no price can be had: the plan made for what is over is dropped at that cycle and the pump gets its own settings back. A reload in that state is set up at once.
- Tibber refuses the sign-in: Home Assistant then starts no cycle until a person signs in. A pump the plan held off is given back by the minute tick once the plan is too old; after a crash, by one more try of the setup at that time. Before, nothing gave it back.
- With nothing pressed and nobody away, nothing moves but two stored documents (the Away file gets a mark, the boost file is written once), and the payload gains `mode_in_force`, which then equals `mode`.

Going back to v12.0.0: boosts and blocks are kept, Away is off there; what v12.0.0 then writes is the newer word on the way forward.

## Head

398e8a0072990a190b066073cb9b76f2d8335a6f, with `origin/main` at 463533c559bf. Base of every comparison: the release bundle of #5822, `handoff-wip/r13-release-bundle` at 3b8949d5fea4, which holds that main, the crash hand-back (#5805) and the frost release (#5816, #5817). This branch stands on it; it is on main since 8cc5845e0b15.

## Mutation proof

Each line is one edit in a copy of the head, and what went red:

- `boost.py`, a plan still owed when its cycle is past is not let go: "an Away over while no plan can be made gives the pump back within the hour", "a mode chosen while no plan can be made runs its own action" and "a reload after an Away ended in an outage is set up at once" (`tests/features_actuation.py`).
- `wishes.py`, `waits_for` answers nothing: "a wish waits for the first word of its row that holds, on its own duty" (`tests/boost_duration.py`).
- `coordinator.py`, `plan_mode` answers the chosen mode: "an Away over while no plan can be made" and "a wish that sets a mode leaves the chosen one as it was" (`tests/features_actuation.py`).
- `coordinator.py`, Comfort and Boost never let an owed plan go: "Comfort or Boost stored and never carried out is handed back the same" and "an overdue plan lets go in a plan mode and in Comfort or Boost no cycle has carried out" (`tests/features_actuation.py`).
- `__init__.py`, a refused setup is not tried again: six checks, the first "a crash while the plan held the pump off, then no plan" (`tests/features_actuation.py`).
- `coordinator.py`, the minute tick does not hear a refused sign-in: "a refused sign-in, after which Home Assistant starts no cycle" (`tests/features_cycle.py`).

- `tests/mutation_table.py --scope changed --max 0`: passes, nothing unpinned.
- `--pin-killed`: every added site pinned; the last run 2 of 2, nothing left.

## Null control

Nothing pressed, base against this branch, every published value, entity, attribute, write and stored document compared step by step, the new key `mode_in_force` left out:

| what | cells | what differs |
|---|---|---|
| the design's 168 houses (one and two floors, slab, combi, valve, two tanks, wood, solar, duty modes, no probe) | 168 | `block_release` on the hot-water block of a house whose tank nobody reads, 8 cells, which is #5110 |
| 31 houses and days of the review (cooling, two zones, presence, stove, frequency, displace, no tank, no switch, modes in turn, reload, restart, failing solver) | 31 | the two stored documents |
| 9 more (zone groups with modes, reload, restart and a failing solver; slab; combi; two tanks; cooling in Comfort; switch only, with and without a tank) | 9 | the two stored documents |

Run on the bundle at 1903c2109ea4; since then the bundle changed one argument of the solve's readings, and this branch only the tick that waits after a refused sign-in.

Combination matrix (kinds by faults): boost, block and Away, and three rows laid on in the harness in the place of a pause, a room's wish and hot water by a time. Every ordered pair, plain, over a restart, over a reload, with no price and with a failing solver: 150 cells, 0 broken. Read per cell: what is held and what is on the disk agree; a boost does not act under a pause or a block; a pause books nothing; the pump's power is never exceeded; every wish is over at its end and the chosen mode is back. Run on the bundle at 1903c2109ea4. With `waits_for` switched off the same harness reports broken cells. It does not tell a plan dropped at once from one dropped for its age; the scenes of an Away that ends in an outage do.

v12.0.0: its own disks (Auto, Comfort and Off by nothing, boost, block, Away, Away with an end, started 5 and 240 minutes later) read the same at 34 of 60 readings; the others are the changes listed above and the learners' rest after a block that ended while Home Assistant was down. Seven asks carried v12.0.0, here, v12.0.0, here again, with the pump's state: as the base does, but for Away being off on v12.0.0, known in Off here, and two boosts' shared power.

## Figures

- Away ends with no price, or with every solve failing, in Auto, Comfort and Boost, by the clock, by hand and by presence, at -15 °C: the pump heats again within 60 minutes in 18 of 18 (base of the design's review: until prices return).
- An idle plan under the frost hold that goes stale: released at 120 minutes and on the pump's own settings at the next pass, with no price and with a failing solver; the room fell to 13.7 °C in both.
- A refused sign-in after a crash: the switch off at minute 89 from the start and on at 91, by one write and one more setup; no second try after it. A switch a person put off stays off, and an entry disabled since is not set up (`python3 tests/features_actuation.py`).
- Python calls in one cycle (`python3 tests/cycle_lane.py`, `loop_calls` of winter/1z/space): 12712 (base 12824), limit 12932.
- `python3 tests/structure.py`: passes, no raise; `class_excess_loc`, `max_class_loc` and `module_excess_loc` are recorded lower.
- `python3 dev/audit/harnesses/features_freeze.py --check`: holds.
- `python3 tests/env_drift.py --all origin/main`: nothing unclaimed, nothing stale. Six coordinator scenarios are claimed, each for the one new key `mode_in_force`; no value moves.

## Architecture score

Architecture score: dS +0.5630 WORSENS (inadmissible: coord_footprint 2085->2117)

- `coordinator_private_reach` 2 -> 1.
- `coord_footprint` 2085 -> 2117: the new functions that end, time and store a wish are handed the coordinator, as every function of `boost.py` is. Tried: the plan's debt, the reload's handover and the setup in an outage as methods of `BoostState` instead (taken, 9 less); the mode change's steps and `standing` handed values (taken); the two saves handed a store instead of the coordinator (not taken: every other saver of the package takes it).

## Red checks

`none`

## Forward-carry

- R13-PAUSE, R13-THERMOSTAT and R13-HOT-WATER-WISH each add a row to `wishes.KINDS` and the design names, on its branch, what of their notes it replaces. A later kind's end is stored in seconds since the epoch, not as a date. Carry: R13-PAUSE
- `plan_mode` is the mode that runs; a new reader of `_mode` is refused by the `chosen_mode_read` rule of `tests/entities.py`. Carry: R13-PAUSE
- The switch of a boost that waits stays on and says so in `boost_waits`. Carry: R13-CARD-HOUSE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
