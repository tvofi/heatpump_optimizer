Design review: revise 145b8381b58768e201271032be136190009c581c architecture-unsound

R13-SENSOR-PLACEMENT. The test itself is sound at the default interval. What is built around it is not yet: the path that drops the teaching, the heat given to a floor, the long intervals, and what one false warning costs. Product lines are those of learn-evidence's head `41318d0ff5`.

## Revise

1. `design.md:28`, `thermal_learning.py:839`: `_void` starts 1 of the sensor's 11 learned rows again. With teaching planted on five of them, it resets the loss ratio and leaves the gains profile, the solar aperture, the curve correction and the evidence date behind the refit offer. **Fix:** use the way a copy from another sensor already takes, `coordinator.py:6583` `_apply_learner_payloads`, with the live document and that sensor's id changed. Tried: loss ratio, gains, aperture, curve correction and evidence date start again, and no other key moves. Say how `vent_cusum` and the accuracy store's `lead_sigma`, `lead_counts`, `lead_pending` and `drift_days` follow, which that way leaves alone. Test: plant all 11, begin a verdict, read all 11.
2. `design.md:23`, `coordinator.py:3505`: `_commanded_split` divides the heat between rooms and hot water, not between floors. The upper floor is charged with the whole house's heat, the lower one with the hot water's. On the note's two-floor rig (`zones_restart.py`) a bad upper sensor of 10 K jumps .057 and one of 15 K .081, no verdict. With `emitters.py:357` `heat_shares` they jump .142 and .201, verdict on day 3, and a good sensor .022. **Fix:** take a floor's share from `heat_shares`, and measure line 58 again with the one-floor row's fault of 15 K (it now rests on 30 K and does not say so). That share is a setting, not a measurement: entered 0.4 and truly 0.6, 5 of 40 good houses are warned; truly 0.7, 23 to 26. Say when a floor is judged on it and when not.
3. `design.md:34` and `:42`, `spike/room_trust.py:62`: from 45 to 62 minutes the hour is one interval, so the test that the heat stood still compares a value with itself. That is the variant `design.md:67` refuses. The note's own harness at 60 minutes, 640 true houses: 114 warned with readings 12 minutes off the step, 38 at 24 minutes, 85 at 36. Of 120 bad sensors none was warned at 24 minutes. **Fix:** judge only where the hour holds two intervals or more (up to 31 minutes), silent with its reason above that, and add 30 minutes, the default, and 60 to the table.
4. `design.md:28` and `:32`: one false verdict can throw away a winter. A good sensor, 21 days learned: the loss goes from 1.34 (true 1.35) to 1.0 and nothing is learned while the verdict stands, a median of 94 to 98 days for the false ones in a 120-day winter. After 9 days `snapshots.py:237` already offers an emptied copy; after eight weeks all eight are emptied. An ended notice is deleted and its Ignore forgotten, so the next beginning warns and drops again. **Fix, the bound:** the `room_trust` record keeps what the first beginning took out, and no later beginning overwrites it. Ignore puts it back, and the record remembers Ignore until the sensor is replaced. Read Ignore from the registry's own row: message-path's `up_now` leaves ignored notices out, and the `standing` its design promises is not built. Test: verdict, 60 days, Ignore, each row as before; a second beginning changes nothing.
5. `design.md:34`, `config_flow.py:1150`, `quick_setup.py:300`: "the floor area is not entered" cannot be seen, because both ways of setting up store 140 when nobody types an area. Left at 140 and truly 60 to 100 m², 19 of 40 good houses are warned; 90 to 130 m², 3 of 40. **Fix:** treat 140 as not entered, or store that the question was answered. Null: a stored 140 gives no verdict.
6. `design.md:10`, `presets.py:132`, `strings.json:2656` (class-open): 0.21 applies only if the owner picked an optional kind. Setup offers floor or radiators, and the radiator choice reads "Radiators or fan coils". The note's own fan houses held to 0.14 at 24 minutes: 13 of the 16 judged are warned, light ones 18 of 18. Mine, with slower air: 0 of 40 evenly heated, up to 11 where the room gets 1.3 times the mean heat and 37 at 1.6. **Fix:** 0.21 unless the kind is known to be radiators or floor, and a row "kind not entered" in the table.
7. `design.md:78` (class-open): the setup matrix of `designer.md` step 5 is missing. Buffer, extra heat, mixing valve, hot water and its diverter, each optional sensor present and absent: one row each with what the judgement does there, and its null.

## The questions asked

- **The physics, derived again.** An hour after a step of 1 W/m² the room has risen by about .039 (the share given to the air, over the air's exchange with the surfaces) + .044 (the surface film) + .051 (one hour into 50 kJ/m²K) = .134 K. So 0.14 holds for an evenly heated house, down to about 45 kJ/m²K of floor. Nearly 40 % of it is the house's weight, so "whatever the house weighs" (line 7) is too strong.
- **False warnings in houses of my own**, 30-minute interval as Home Assistant runs it, 21 days, 40 of each: table below. None warned in 20 kinds of true house (800). The false warnings are where the sensor's room gets 1.6 times the mean heat or more, and where the floor area is wrong. Of each 40, 26 to 40 were judged.
- **A bad sensor that is missed** learns exactly as today, row for row, so the check makes it no worse. That holds only while nothing calls the sensor good: see the carry `not-judged`.
- **The day after the drop** the plan stands on the entered loss. With a true loss of 1.35 times that, a plan followed blindly for a day at -10 °C leaves the room at 18.6 instead of 20.4 °C; with 0.7 times, 23.9 instead of 22.2.
- **Learn-evidence since then:** the prototype still applies, each anchor once. The indoor sensor still has 11 rows.
- **Null control: passes.** Eight kinds of house with a good sensor, 14 days, with and without the prototype: all stored documents and some 14 800 held values equal. Six whole-cycle scenarios of `tests/golden.py`, plan and sensors included: equal. Repeated at the new head for the plain and the two-floor house and all six scenarios: equal.
- **One judge:** none of the 50 other open round-13 design branches has a second one. R13-NZONE-VALVE-HOUSES names this one and reads it.

| kind of house | warned of 40 | highest jump |
|---|---|---|
| true, any weight / light / light with finned panels | 0 / 0 / 0 | .107 / .105 / .110 |
| fan convectors, kind entered / not entered (any weight and light) | 0 and 0 / 0 and 0 | .117 / .118 |
| whole degrees, any weight / light | 0 / 0 | .099 / .102 |
| a value each half hour, any weight / light / light and whole degrees | 0 / 0 / 0 | .086 / .097 / .086 |
| fireplace, any weight / light / light and in time with the heat | 0 / 0 / 0 | .097 / .097 / .099 |
| open plan, any weight / light | 0 / 0 | .122 / .117 |
| airing twice a day / strong sun, light | 0 / 0 | .102 / .096 |
| the sensor's room gets 1.3 / 1.6 / 2 times the mean heat | 0 / 2 / **25** | .116 / .141 / .190 |
| area left at 140, truly 90-130 / 60-100 m² | 3 / **19** | .155 / .216 |
| bad by .02 / .04 / .06 / .08 / .1 / .15 K per W/m² (true units) | 0 / 24 / 31 / 31 / 38 / 36 | |
| a radiator thermostat as room sensor (0.5 K, on change), .06 / .1 / .15 | 28 / 36 / 34 | |

## Notes for the fixer

- Carry: R13-SENSOR-PLACEMENT (item units): the table's 0.05 to 0.2 are shares of the emitter's excess. In K per W/m² their medians are .022, .045, .092 and .104.
- Carry: R13-SENSOR-PLACEMENT (item area-direction): line 62 says "too small", but `final.py` multiplies the jump, which is an area entered too large. Too small hides a bad sensor.
- Carry: R13-SENSOR-PLACEMENT (item stale-reading): a sensor stuck at its last value for 6 days ends the verdict, which then begins again (80 beginnings in 40 houses). A stale reading must give no look.
- Carry: R13-SENSOR-PLACEMENT (item drift-check): line 24 is half right. Snapshots go on, the drift check gets no samples (`coordinator.py:6992`).
- Carry: R13-SENSOR-PLACEMENT (item curve): line 26 is not so where the program sets the supply: dropping the curve correction moves the set-point in the same cycle (`coordinator.py:5172`).
- Carry: R13-SENSOR-PLACEMENT (item card): the card would say "Paused until its inputs are usable again." (`heatpump-optimizer-card.js:294`), not the reason.
- Carry: R13-SENSOR-PLACEMENT (item not-judged): diagnostics and docs must tell "not judged" from "judged, no swing found", and neither may say the sensor hangs right.
- Carry: R13-SENSOR-PLACEMENT (item room-heat): in a room with twice the mean heat the reading is true. The notice's "probably" needs that second cause.
- Carry: R13-SENSOR-PLACEMENT (item wait): at the default interval the first verdict takes a median of 11 to 14 days, not 4 to 12, and near the ceiling it comes and goes (.04: up to 16 times in one winter).

No decision is open. The three answers given in the owner's place stand, the first with the bound in point 4.
