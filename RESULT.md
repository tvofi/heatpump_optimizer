# Deep reading of v12.0.1 over v12.0.0, by release path

State read: handoff-wip/r13-repairs-joined c30f79a4c5 (main 33fe6194ce with tibber-home 156367a436, store-save f18e685fe3, loop-reading c626824436, block-floor c4e55564b1), and freq-split ba491cec00 with its repairs cfa21d5cc9 and a205e0a20c joined to it. The two merge without a conflict in product and documents; tests/closures.json and tests/structure_budgets.json conflict.

No blocking finding. Nothing I saw speaks against v12.0.1, with one condition: freq-split goes in with its repairs (a205e0a20c, or 38e8ece3d6, which only changes two tests on top of it), not at ba491cec00.

## Findings

**F1, low to medium, found here and repaired in cfa21d5cc9 and a205e0a20c.** It came with freq-split (#5209) where that meets the minimum legs (#5079); v12.0.0 and main do not have it. While the pump is kept in another duty than the plan's step, the compressor frequency was written for the duty the plan asks for. Needs pump control, a mode entity the optimizer writes, and frequency control. Proven by a probe:
- Plan: heating. Minute 8: a new plan charges the tank, 50 Hz. Minute 15: the next step is heating, the charge is kept to minute 18, and 45 Hz was written for the heating while the mode read hot water.
- Plan: hot water. Minute 10: a new plan heats. Minute 15: the next step is hot water, the heating is kept to minute 20 at its lowest set-point, and 50 Hz was written for the hot water.
- By reading, the same under a disinfection cycle held on over a heating step, and where a power sweep stands down for a cold tank.
The repair, read once and probed in the joined state at both heads: nothing is written at minute 15, and the step's own frequency goes out with the change of mode, at minute 18 and 20. The duty served is compared with the split of the action, decided by the rule for now on copies of the latches, and the write stays owed. So the step tail runs every minute while the leg is kept; its writers bear that (displace only on a change, valve and pumps against their last command, the disinfection follower's stall rule by minutes and not by calls). Off, Observe, no mode entity, a boost, a shared step, a lapsed lease and a frost hold are as before. a205e0a20c only drops an exception for a shared step, so a sweep that stands down for a cold tank writes no frequency there either (by reading); a shared step's own action books both duties and is written as before.

**N1, minor. The first hours after the update, loop-reading (#5176).**
A house with a slab only upstairs, radiators downstairs and a floor-return sensor starts from the slab temperature v12.0.0 took from the radiators' return (slab_seed.py `recorded`, `kept`). In a simulated house of that kind v12.0.0 held the slab at 22.5 to 28.0 degC over a day in which it was at 22.5 to 23.2. For the first six hours the new release then plans 20.9 kWh from a stored 23.7, 16.5 from a stored 28.0 and 21.6 with no record; v12.0.0 plans 16.2. The worst start is thus where v12.0.0 always stands, and it goes with the slab's own time constant, six hours there. Over the next eight hours the new release stayed within 1.3 K of the true slab; v12.0.0 was up to 5.7 K over it within the first.
By reading only: the house loss v12.0.0 learned against such a slab comes along and is then too high, so the plan books more heat than needed until the learner has taken it back. It moves 2 % of the way per interval it accepts (fabric_learning.py 77), in the simulated house one in 32 hours. The room itself is measured at every plan and stays in its band.

**N2, low; proven by a probe with 75 stored records each way. Only v12.0.1 -> v12.0.0 -> v12.0.1.**
v12.0.0 refuses an emitter record whose start lies outside 0.1 to 5.0 and learns that house afresh, without an error; what v12.0.1 had learned of the emitters is then gone. Where the record survives, the second update reads it within 11 % at one sample and 5 % from three.

**Smaller still, by reading; none needs a change now.**
- Only where a solve takes a minute or more: one that lands early can end a charge the minimum leg carries through an idle step, as `solve_lead.held_kw` does not see that charge; and in the autumn night's first 02:45 quarter it reads the next held step one hour off (wall-clock addition).
- A mode chosen while a slow Off restore still runs wins, but the older restore can write a baseline value once over it; the next tick puts it right.
- A heating block in force at the update is judged at once by the new, higher floor (#5108's purpose), so it can end at that moment. In the houses below it did not.

## Texts of the release, read last

**Translations: right.** 15 texts of the integration and 3 of the card are new or changed in each of the five languages. Each says what the English says, with the same placeholders; no English is left, and no changed English text lacks its translation. freq-split brings no text.

**Release notes (NOTES.md on probe/pre-t-join-r13-repairs): one thing is missing, one sentence is partly wrong, two need to be more exact. The code stays as it is.**
- **#5067 is not said at all.** Proposed: "What the integration had learned about how strongly your radiators or floor heating give off heat is read anew or starts afresh. If it had learned such a figure, the first plans can be clearly smaller than before, because v12.0.0 could plan too much heat there. In one simulated house the coming day went from 34 to 23 kWh, and the upper floor stayed just under its 21 degree target instead of rising 1.3 degrees above it."
- **The zone sentence is wrong for the block.** It compares the house thermometer with the first zone's floor only (boost.py `block_release_reason`, `comfort_floors_c(now)[0]`); another zone can fall under its own without ending the block, as in v12.0.0. For the other three it is true of every zone the pump heats. Proposed: "With zone groups the block looks at the first zone only, at that zone's own lowest temperature. The heating circulation pump, the peak power guard and fixed plans hold each zone at its own."
- "Reaches the economy floor (less 1.5 degrees, never below 15)": it lets go 0.3 degrees above that, at 18.8 for a lowest of 20, never below 15.3; with Away, or a holiday with its own target, it counts from that lower floor. Proposed: "about 1.2 degrees below your lowest comfort temperature, never below about 15".
- Tibber: true where one other home has a subscription. To add: with several, none is chosen and the message names them; and if the first home's subscription ends later, the only other home with one is used, at its prices and without a notice.
- The save while starting: true. The loop sensor: true, and the hours fit my runs; by reading, too much heat can last longer, until the learned house loss is down again (N1).
- The draft covers the four joined repairs only. Nothing is said of freq-split (#5209) or of what else on main a person can notice: #5792, #5077, #5075, #5068, #5072, #5071, #5063, #5057.

## Run: the coordinator on v12.0.0's stored data

v12.0.0 first ran each simulated house for 8 or 24 hours from nothing. Then both releases made their first plan from the same stores, about 700 numbers each of plan, state, parameters and published data.
- Without v12.0.0's emitter record, which #5067 drops or reads anew, they are equal but for the solve time and the new fields. Houses: pump control with one zone and with two, zone groups, a slab downstairs with a heat meter, a mixed tank, a wood stove, radiators, one floor, one without hot water, a plain one. Orders in force at the update: heating blocked, hot water blocked, both blocked, either boosted, away by day and over night, Off, a manual plan.
- With the record the plan shrinks as #5067 means it, and a person will see that: for the coming day 39.9 to 27.5 kWh (slab and heat meter), 34.2 to 23.4 (pump control), 76.0 to 10.5 (zone groups, on a tank v12.0.0 had driven to 69 degC). Over the next four hours with pump control v12.0.0 took 12.4 kWh and drove the upper floor from 20.8 to 22.3 degC at a target of 21; the new release took 6.2 kWh and held it at 20.4 to 20.9.
- Hours on the new release, one back on v12.0.0, one on the new release again: pump control (4, 1, 1), zone groups (1, 1, 1), slab downstairs (1, 1, 1), slab upstairs (2, 1, 1; and 8 in a row). Every store was read each time; no warning, no failed task, no repair notice.
- Pump control with an order of a person given under v12.0.0 (heating boosted, heating blocked, both blocked, away, a manual plan, Off), carried into the new release, back and forward again over 3.5 hours: each order stood in every release, and the boost ended at its own minute. Over 2.5 of these hours v12.0.0 was run from the same stores beside the new release: the same 41 writes to the pump, in the same minutes and with the same values, and the same plans.
These runs were made on c30f79a4c5; the frequency repair was checked by the probe and by reading only.

## Followed to the end and found right

- The five merges, every line of each repair; 71 merges on main since the tag, none differs from the automatic merge in product or documents; 2382 translation keys in each of six languages with the same placeholders.
- All 220 changed functions, each with its callers and readers, to the pump, the store or the page.
- #5792 with #5079: the coarse set-point step, the last planned value, kept heating; a stop on a kept value, stored and read back; a controller's cut; a restart. #5079 and #5065: a charge carried through an idle step, seen alike by mode, set-points, supply and ledger; limits, pins, blocks, boosts; the step a slow solve lands in.
- #5068 tank recovery on return; #5071 and #4742 ended forecast, also on days of 23 and 25 hours; #5057 and #4751 mode choice against Off; #5072; #5045 and #5138 the prepared plant and the steady house by circuits. #5066 the floor's reason from the solve to the card; #5108 both callers of the block's floor with away, holiday, mold guard, economy, no outdoor reading, an unheated first group.
- #5143: every saver, every loader, the startup gate; no wait on itself, none left hanging by an unload. #5188: every reader of the Tibber answer; no address in any text. #5067 and #5070 with v12.0.0's stored data, and back: unknown keys are ignored.
- The changed Home Assistant imports against its releases 2025.6 to 2026.12.

## Not read, not run

Tests beyond what the probes use, tools and development files. Not run: more than eight hours in a row after the update, and a real Home Assistant; the harness is the tests' own, with its tasks and timers made to run.
