INCOMPLETE (the reading is done; runs of the update with stored data are still waiting for a free server)
# Deep reading of v12.0.1 over v12.0.0, by release path

State read: main 33fe6194ce with tibber-home 156367a436, store-save f18e685fe3, loop-reading c626824436, block-floor c4e55564b1 and freq-split ba491cec00 merged.
The join now on handoff-wip/r13-repairs-joined (c30f79a4c5) is, in the product, the same state without freq-split: all below but F1 holds for it too.

No blocking finding.

## Findings

**F1, low to medium. It comes with freq-split (#5209) where that meets the minimum legs (#5079); v12.0.0 and main do not have it.**
While the pump is kept in a duty other than the plan's step, the compressor frequency is written for the duty the plan asks for, not for the one that runs.
Needs pump control, a mode entity the optimizer writes, and frequency control. Proven by a probe on the joined state, a and b; c by reading.
- a. Plan: heating. Minute 8: a new plan charges the tank, 2.0 kW, mode to hot water, 50 Hz. Minute 15: the plan's next step is heating, the charge is kept to minute 18 by its minimum leg, and 45 Hz is written for the heating's 1.5 kW while the mode still reads hot water.
- b. Plan: hot water. Minute 8: a new plan heats, mode to heating at minute 10. Minute 15: the plan's next step is hot water, heating is kept to minute 20 with the water set-point at its lowest level (38 to 35 degC), and 50 Hz is written for the hot water's 2.0 kW. docs/configuration.md says of this heating that it "is asked for at its lowest level". The set-point is, the frequency is not, so the pump may reach its set-point and stop inside the leg.
- c. The same under a disinfection cycle held on over a heating step, until the next solve, and where a power sweep stands down for a cold tank.
In v12.0.0 the split is (0, 0) in these minutes, nothing is written, and the leg keeps the frequency it has. It lasts at most ten minutes by default, longer where the minimum legs are set longer.
Lines: coordinator.py 7722 (the write), 7682 (the watchdog) and 7762 (the card) read `PumpSignals.plan_split` through pump_arbiter.py 1841-1851 `_served_split_kw`, which knows a refused run and a shared step, but not a leg `duty_switch._kept_leg` keeps, `cycle_duty` or `_experiment_duty`.
Should be: no write while the duty served is not the plan's, as in v12.0.0, or the level of the leg that runs (kept heating: `flow_anchor.asked_kw`; a kept charge: `rec.charge_kw`). The repair's own test pins both values only without a kept leg.

**N1, minor, heals itself; by reading. The first hours after the update, loop-reading (#5176).**
A house with a slab only upstairs, radiators downstairs and a floor-return sensor starts from the slab temperature v12.0.0 took from the radiators' return, up to about 13 K over the room (slab_seed.py `recorded`, `kept`). The plan counts on that heat upstairs until the slab's own time constant has taken it away, some 6 to 12 hours. v12.0.0 does so all the time.
The house loss v12.0.0 learned against that slab comes along, and is then too high: heat that was never there had to be lost. It moves 2 % of the way per dark interval (fabric_learning.py 77), two an hour at the default cycle, so the error about halves each winter night. Until then the plan books more heat than the house needs; each new plan starts from the room as measured, so the room itself stays near its floor.

**N2, low; proven by a probe with 75 stored records each way. Only v12.0.1 -> v12.0.0 -> v12.0.1.**
v12.0.0 refuses an emitter record whose start lies outside 0.1 to 5.0 and learns that house afresh, without an error; what v12.0.1 had learned of the emitters is then gone (every house tried but the leaky one). Where the record survives, the second update reads it within 11 % at one sample and 5 % from three.

**Smaller still, by reading; none needs a change now.**
- Only where a solve takes a minute or more: one that lands early can end a charge the minimum leg carries through an idle step, as `solve_lead.held_kw` does not see that charge; and in the autumn night's first 02:45 quarter it reads the next held step one hour off (wall-clock addition).
- The duty step sensor can file a step as `dhw-instead` though the optimizer itself kept the charge: duty_ledger.py `observe` takes a new plan object for a new plan, `duty_switch.carried` makes one on every pass, and once the leg is over the plan in hand says idle again. No notice reads it.
- A mode chosen while a slow Off restore still runs wins, but the older restore can write a baseline value once over it; the next tick puts it right.
- A heating block in force at the update is judged at once by the new, higher floor (#5108's purpose), so it can end at that moment.

## Followed to the end and found right

- The five merges: every line of each repair is in the joined state; 71 merges on main since the tag, none differs from the automatic merge in product or documents; 2382 translation keys in each of six languages with the same placeholders.
- All 220 changed functions, each with its callers and readers, to the pump, the store or the page.
- #5792 with #5079: the coarse set-point step, the last planned value and kept heating; a stop on a kept value, stored and read back; a controller's cut; a restart.
- #5079, #5065: a charge carried through an idle step, seen alike by mode, set-points, supply and ledger; limits, pins, blocks, boosts; the step a slow solve lands in.
- #5068 tank recovery on return; #5071/#4742 ended forecast, also on days of 23 and 25 hours; #5057/#4751 mode choice against Off; #5072; #5045 and #5138 the prepared plant and the steady house by circuits, one and two floors, zone groups.
- #5066 the floor's reason from the solve to the card; #5108 both callers of the block's floor with away, holiday, mold guard, economy, no outdoor reading, an unheated first group.
- #5143: every saver, every loader, the startup gate; no wait on itself, none left hanging by an unload. #5188: every reader of the Tibber answer; no address in any text.
- #5067, #5070 with v12.0.0's stored data: emitters, buffer, COP and solar ratios, a seeded record, zone groups, a heat-metered house. Back to v12.0.0: unknown keys are ignored, no error.
- The changed Home Assistant imports against its releases 2025.6 to 2026.12.

## Not read, not run

Tests beyond what the probes use, tools and development files, the wording of the five translations. Not run: the whole coordinator over hours with v12.0.0's data, forward and back; only its v12.0.0 part ran (two houses, 24 hours, no warning).
