INCOMPLETE

R13-HONEST-SAVING, second reader from the home's side, at 13a949ad933225ae8087d3ebfe8305271449060c against origin/main 33fe6194ce.
Points 1, 3 and 5 were run through the product's own functions at both commits, 2 and 4 on the branch, where the parts are new. No suite, gate or mutation table was run.

## Findings, by weight
1. **A plain thermostat is paid a saving in sunny spring weather.** origin/main has it in the total; this change names it "Less electricity" and "Cheaper hours".
   - Run: the golden test house follows the product's own thermostat rule from its own room, one April day repeated, fee 0.8, "space" booked. Every part should be 0.00.
   - Shoulder weather, sun to 420 W/m2, re-planned every quarter, 10 days: saving 35.41 of a baseline of 133.67 (cheaper hours 21.45, less electricity 20.17, warmer rooms -6.21).
   - The same re-planned every hour, 30 days: 233.06 of 527.83 (78.25, 173.45, -18.64), the same total on origin/main. So the size follows how often the house re-plans. How often a real home does was not checked.
   - Also hourly, 30 days: half that sun 16.52 of 552.99, no sun 8.92 of 808.54, winter without sun 27.68 of 4386.51.
   - Cause: optimizer.py:5876 seats the reference at the target at every plan (_thermostat_held_state, 1082), so it never keeps the sun's heat. It books 8.02 kWh a day (quarter) or 10.16 (hour) where the same thermostat buys 7.18. Started from the real room, hourly, it books 7.18 and the saving is 0.00.
   - Should: the reference carries its own room from plan to plan. Starting it from the real room is no fix, a preheated house would then hide its own saving. This is a design question beyond this group; until then docs/dashboard-card.md:601 promises more than the number holds.
   - Limits: one test house, one sunny day repeated, one price shape. Correction: the note sent to the builder gives the hourly figures without saying they are hourly; the quarter's are the more careful ones.
2. **"Warmer rooms" is still charged for the sun's heat in spring (H1 of the first review, closed for summer only). New on this branch, blocking in my view.**
   - Run: as above, hourly, with the reference started from the real room, so pump and thermostat are the same to the cent and the saving is 0.00. The parts still read warmer rooms -18.64 and less electricity +18.64. The line does not follow the pace: -6.21 in 10 days by the quarter, -18.64 in 30 by the hour.
   - Lines: zone_solver.py:539-541 charges a room above target at its steady need, whatever warmed it. ledger.py:946 caps that by the room heat bought, here 294.77, so the cap does not bind.
   - Should: both parts 0.00. The new checks cannot see it: they feed the kW in by hand, and none runs a house.
3. **An open month multiplies the stored-heat line to a whole month, though it is a level and not a flow.** In the total on origin/main; a line of its own here.
   - Run: 30 kWh of heat leaves the house on day 1 and nothing after. The open month reads stored heat -300 and saving -156 after day 1, -60 and 84 after day 5; the closed month -10 and 134.
   - Lines: ledger.py:983 and 985 scale stored_sek by the month's factor. Who: every home early in a month, most after a change of set-point or weather.
   - Should: count the change once. docs/dashboard-card.md:624 "added up over the month" is untrue for an open month.
4. **"More electricity" can stand for a house that bought less.** ledger.py:944 lets cooler rooms reach kWh not bought plus heat kept, 947 takes it from the kWh not bought alone.
   - Run: _saving_parts(25, 0, 20, 22, 100) gives cooler rooms 22 and -17, with 5 worth of kWh not bought. The sum is right. docs/dashboard-card.md:622 is false there.
5. **A wrong clock: #5490 is closed for a clock that reads one other month and returns.** Run, three cases remain:
   - One settlement under a clock 400 days ahead: ledger.py:1217 freezes the open month's receipt for good, 100 where the month billed 200. Same on origin/main.
   - Two other months in a row (31 January, 1 February, back in December): December books a peak of 1.0, not 7.0, as before the change. tariff.py:286 holds one month.
   - A clock in October: October's booked fee falls from 7.0 to 2.0, both commits. Its frozen receipt stands (by reading).
6. Notes: hourly_plans.py and summer_month.py of the first review book no "space" line, so at this head they show cooler rooms at 0 or above in any house; a 0 there proves nothing. With "Show scenario" on, the scenario note stands below the parts table.

## The roster's findings and carries
- D2-s3-77 (#5260): closed by ledger.py:919-920. Its check wants 0.10 where the plain mean fee gives 0.25, so it fails without the fix (by reading).
- D14-s1-73 (#5490): closed as far as point 5 says. Run: one month ahead and back books 7.0 here and 1.0 on origin/main.
- D14-s3-71 (#5492): closed by close_ended (tariff.py:377) in _roll_month. Without the call the receipt would read 200, the ledger 1000 (by reading).
- No carry. Both notes of the design review are built. No other 30 or 30.4 day month found.

## Followed and found right, by reading
- close_ended: a window still open, one opened later, a clock set back, the repeated autumn hour, a changed window length, masked hours.
- A restart over the month end: nothing settles until the second cycle, and by then the month has rolled with its last window.
- The parts sum to the cent, fuel included. Scenario rows never replace the month's parts. In a month's first 24 hours the card shows the month before.
- After the update: stored peaks without closed_days load as undated; until the restart a newer card shows no parts.

Not read or settled: entities.py, the card's tests, the harness, the pictures; 24 months of rows against the 16,384 byte limit (about 15 kB by a count of characters).
Left: the eight homes hour by hour (only one house was run, winter and spring); two floors and a real month for points 1 and 2; going back to v12.0.0 with closed_days stored; whether a compressor start in a month's last interval is booked after its receipt froze.
