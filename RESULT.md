COMPLETE: design/r13-help-page-v2, `design.md`

Job design-r13-help-page-v2. Ground d3371c25c8. No production code, no pull request. Starts from c5546f3d506; answers the review at d3515810e8.
28 rows, 11 symptoms, 149 texts. 18 rows can be Fine, each with a named proof; 10 never are. `python3 spike/test_page.py <ground tree>` is all ok in about 30 s; its three mutants each fail.

## The ten revise points

1. **Plan keeps the lowest temperature.** Changed (`plan_cold`, `plan_dhw`): no figure reads "No limit holds the pump back in this plan" with the point nearest the floor and the floor of that hour, Shown; Fine only at 0.0; Look here above the program's own 0.5 °C, Shown between. Measured: the figure is absent in 17 of 18 solved houses, Shown there; in the one with heating off in the pump's mode it is 0.0, and Fine.
2. **Missing readings shown as fine.** Changed: a Fine part names its proof and the engine refuses it without. 3270 removals over 24 kinds of Fine, none stays Fine; six goldens, no Fine. `tank_now` reads `reading_ok`, `ready` reads `mode_source`, `efficiency` needs value, time and a watched bucket, the power limit says "no peak yet" or "no meter". `water_out` is dropped.
3. **"The pump follows its own controls."** Changed (`run_pump`): it lists seven ways to the device as commanded, watched or absent; `commands` and `obeyed` depend on them. Measured: a house with a power switch and pump control off is Fine here, and 16 of 18 houses with no way to command the pump are Look here.
4. **Frost hold without an outdoor reading.** Changed, but not as asked: it is Look here for "runs when I do not want it", too warm and cost, and only Shown for "stands still". The hold keeps the pump on. Measured: `frost_hold.gate`, asked for OFF without a reading, leaves a running pump on and switches a stopped one on. Version 1 had the same mistake.
5. **False alarms.** Changed: the tank is held to the temperature the plan needs at this step, not to the window's floor; a room above the maximum is Shown; a room is held to the floor of the hour, which is lower at night (the review did not name this one); the room average is used where the sensor is silent; `obeyed` is Look here only after the program's own second miss, with a text of its own for "too warm to start"; the pump's mode is judged by the symptom; a learning pause is Shown. Measured: no false alarm in 18 houses, nor on a summer day, a cool night or between two windows.
6. **Combi stores.** Changed: `water_out`, the row that blamed a sensor that cannot exist, is gone, and the tank requirement is the plan's, converted for the store. Measured: layered, uniform, tank-in-tank and not asked are solved and run, each without a false alarm.
7. **Cost leaves out the likeliest cause.** Changed: `run_pump` (both old rows) is under E. Measured: the #4239 case reaches it as Look here.
8. **Device writes and the per-room design.** Changed: the restorers, the neutral write, the disinfection switch and the cooling return are on the list; steps 3 and 4 never run beside per-room part 2, are recommended before it, and the second to land adds the note for the thermostat writes. Not measured: the walk test is the fixer's.
9. **Step 4 did not stand alone.** Changed: step 1 now ships the action and the options page with 13 rows; each of the five steps puts something before the owner. Line counts are estimates.
10. **The report.** Changed: a list of allowed fields; everything else is left out, the away state and all hours included. Measured: seven planted private values, none printed; the same text whether the house is empty or not.

## The dispatcher's decisions

All taken as given: 28 rows, proof for Fine, reading open to every member and the report for administrators (one function, `help_page.audience`), symptom K, `starts` under G, no threshold of its own.
Complaints: #4242, #3849, its case 4 and #4239 reach their cause; #4438 and #4456 get no Fine. They are planted on solved houses, not replays of the owners' data.

## Not done

- No page drawn, so no pictures; the card step owes them.
- `heat_curve` over MQTT gives no answer that can be read, so that way is Shown and never Fine.
- The body lint and its red history were not run: there is no pull request.
- Facts about the code were read by helper agents at the ground; the frost hold, the solved houses, the payload keys and the notice names were run here. Helper agents used about 530,000 tokens; this seat's own count is not reported.
