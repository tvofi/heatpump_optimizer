INCOMPLETE

R13-HELP-PAGE, second reader from the home's side. Head read: c226d3c9c0c14913df58b544f203c3144fc1ae93, step 1 of 4, 13 of 28 rows.
The 15 points on probe/pre-t-review-r13-help-page-live are not repeated; where a point below settles or extends one of them it says so.
"Probe" means run at this head through the product's own update cycle with real solves, only the network reads replaced. Cases in mine.py, output in OUTPUT.txt on this ref; mine.py needs probe.py and houses.py of the first reviewer's ref beside it.
Note to the builder's topic with points 1 to 6: not found on origin; the send was cut off, so take it as not received.

## Blocking
1. A failed update is shown as the present. help_page.py:145 and :103 take the coordinator's last payload, and a failed update leaves the old one in place.
   Who: a house whose price source goes silent until the last known price is over. Six hours on no command had gone out, the coordinator's own plan age was 405 min and stale. For "There is no plan, or an old one" the page says Fine "Yes, through power_switch." and Fine "Made 45.0 min ago, full length."
   Should: age and staleness measured when asked, as diagnostics.py _plan_summary does; while the last update has failed, say that first and let nothing from the payload be Fine. Probe: outage.
   Same root on an ordinary day: 29 min after a plan (interval 30) and 59 min after (interval 60) it says "Made 0.0 min ago". Probe: between.
2. Two floors, a false Fine. help_checks.py:351. power_cap_breach_c is judged on the indoor sensor's floor alone, the upper one (optimizer.py, _judged).
   Fuse guard on, lowest 20 (19.5 at night), upper 21.5, lower 16.5: Fine "Yes, at every step, though a limit is in force.", while the plan has the lower floor at 16.7 and the rooms row of the same page says it is below the lowest allowed.
   The design has the same gap: its section 2 asks that both sensors were read, as if the figure covered both floors. Should: judge the lower floor too, or never Fine with two floors. Probe: lower_cold.
3. A limit is blamed that held nothing back. help_checks.py:353, and :347 by reading. The causes are absent when no limit was binding (plan_breach.py, FloorBreach).
   Fuse guard on, room 17.0 when the plan starts: Look here "No: up to 2.55 °C below it, because of -."; at 18.9 the same with 0.67. The house started cold. Should: say that and name no limit. Probe: no_cause. Settles a point the first reviewer left open.
4. A need from a plan nobody follows. help_checks.py:312. Comfort for five hours, 11:15, outside the hot water hours, tank 44: Look here "44.0 °C, below the 45.0 °C the plan needs now.", beside "No plan is made in mode comfort."
   Mode Off keeps the old figure in the payload too; the sentence was only seen in Comfort. Should: the rule of plan_breach.breach_of, no figure in a mode that makes no plan. Probes: old_need, stopped_plan.
5. Zone groups. help_page.py:89 with help_checks.py:280: one lowest for the house, though a group may have its own (comfort_min_c). House sensor in a cellar at 16.0 whose own lowest is 12: Look here "house: 16.0 °C, below the lowest allowed at this hour, 16.5 °C."
   The bath, 20.0 with a lowest of 22, is not named, also for "One room is wrong". The sensors row counts 2 of the 5 thermometers set up. Probe: groups.
6. Pump control answers for its first setting alone. help_page.py:59-60. Mode select alive, both set-points unavailable: Fine "Yes, through pump_control." and sensors Fine "No problem seen in 4." Should: ask each setting and name the dead one. Probe: second_setting. Settles a point the first reviewer left open.

## Smaller
7. After a restart, before the first plan, run_pump is Fine "Yes, through power_switch." (help_checks.py:94), also for "Nothing happens after a restart". Its only proof, as the design allows, is that the switch has a state. Sentence: probe restart. That the switch is not written yet: by reading, coordinator.py _apply_action.
8. Weekends. help_checks.py:285 reads the weekday figure. Saturday 10:00, 21 by day and 23 at weekends: "wanted 21.0 °C by day."; the program itself wants 23.0. Probe: weekend.
9. A meter on the heat pump alone. help_checks.py:230 looks only for "planned". 20 A fuse: "11.8 of 13.8 kW are free."; the payload says "heat pump meter only (baseline load invisible)". The test table uses "measured" and "planned load", words the program never writes. Probe: pump_meter.
10. After a reload, until the sensors are read again: "No sensor is set up." in a house with three, and "The tank sensor does not answer." (help_checks.py:140, :311). Probe: restart. By reading this lasts seconds, not measured. The same page says the plan is Fine and that none has been made since the start.
11. Clock-change days. help_page.py:85 adds wall time. On 29 March and 25 October eight steps get a floor an hour off: a plan 0.2 above its floor at every step reads 17.2 °C where 20.0 °C is allowed. Probe: dst2. Extends the first reviewer's note on the page's clock; one fix for both is the plan's own step times and floors.
12. The comment at help_checks.py:318 gives the removal of the known-weakness sentence to R12-OWNER-COMBI-LAYERED; the roster gives it to R13-HOT-WATER-STEP.

## Roster, brief and tests
- The roster gives the group no finding and no carry. Unbuilt: 15 rows, the report, the card tab, and the design's two carries (the card tab's own note; the known weakness tied to the season). Until the tab exists, a member reaches the page through the action only.
- No setting is added and nothing is stored: by the diff.
- By reading, no test covers 1 to 11: the table works on hand-made evidence, and the part with a real coordinator has one house with one zone and one tank. The test script was not run.

## Sibling places (by reading)
- Of point 1: notifier.py:167-173 takes plan_stale from the payload, so the event for a stale plan is not sent while updates fail; after the six hours of probe outage the payload still said not stale. Should: the same measure as the page. Right already: the entities turn unavailable (entity.py:558, :577, :617), and the hand-over at a reload works its age out again (coordinator.py:719-727).
- Of point 4: sensor.py:1283 and :1425 publish the same figure as an attribute in every mode. The card does not read it.
- Of point 8: the card's comfort control shows and writes the weekday figure (www/heatpump-optimizer-card.js:17988, :17889); whether it says so at a weekend was not read.
- Of point 9: the sensor for the free power publishes the same figure (sensor.py:2508).
- Of point 11: sysid.py:1606 adds hours on the wall clock to find the night; the age of a plan is right, it goes by UTC (coordinator.py:731-742).
- Of the first reviewer's point on the configured lowest: no other place in the Python code compares a room with it. Of point 6: no other place asks the first setting alone.

## Followed and found right
- After a restart the plan, both reasons, your_choice, plan_cold and plan_dhw are Cannot tell until the first plan (probe restart).
- The page before the first cycle, open at the first reviewer: by reading, runtime_data is set only after the first refresh has succeeded (__init__.py:316-323), so the page says the integration is not running.
- By reading: the plan's start is asked beside the solve record with no await between, and only commit writes it; a failed solve keeps plan and start together. reading_ok and store_probes moved unchanged, and no reader of the old names is left.
- All ten sensor names met in eight houses have a Swedish label (probe roles).

## Not read or not run
- One home was walked in half hours from midnight to 13:30 (day.py): the tank sensor silent from 10:00, Away by its presence entity from 12:00. The plan, sensors, tank and choice rows followed each change in the same cycle. One fault: "unavailable, last value - min ago." for a sensor that had answered half an hour before, a hole of the kind the first reviewer lists. The other seven were run at single moments only.
- A failed update from other causes than the price: by reading the same path, not run. A zone's own thermometer dying: not tried. Points 1 to 11 in Norwegian, Danish, German and Finnish: not read.
- Changes to tests/entities.py, tests/doc_claims.py and the budgets, and the newer base handoff-wip/r13-assistant-removal-wip at 56c7f9fb1bb0, which this head does not hold.
Left: the rest of that day, the other seven homes hour by hour, a boost or an own plan in the middle of a day, and the first day after the update from v12.0.0 with its stored data.
