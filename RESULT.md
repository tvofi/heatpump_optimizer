INCOMPLETE

R13-HONEST-SAVING, second reader from the home's side. Read at 13a949ad933225ae8087d3ebfe8305271449060c against origin/main 33fe6194ce.
I have no run of my own to show: each finding rests on the lines named, with figures worked out by hand or taken from the design review. No blocking finding is proven.

## Findings, by weight
1. **An open month multiplies the heat line to a whole month, though it is a level and not a flow.** origin/main has it in the total; this change gives it a line on the card.
   - Who: every home in the first days of a month, most after a change of set-point or weather.
   - Lines: ledger.py:979 takes coverage_factor for the open month, 983 and 985 scale stored_sek by it. The line is the store's change since the month began (optimizer.py, _settlement_schedule: "the steps telescope to the store's change over the row"). The factor is month hours over settled hours, 31 after the first day.
   - Example: the design review's small pump has -291.85 of heat taken after 5 days and -312.66 after 30, saving -217.69 and 132.27. I read those figures as unscaled, since the heat hardly moves. On day 5 of an open 30-day month the factor is 6: the card would say "Heat taken from the house -1751.10" and a saving of -1306.14.
   - Should: count the change once. That moves today's total, so it belongs to whoever owns the total. In this group: docs/dashboard-card.md:624 "added up over the month" is not what an open month shows, and the parts table has no "estimated" mark of its own.
2. **"More electricity" can stand for a house that bought less.** ledger.py:944 lets cooler rooms reach kWh not bought plus heat kept, 947 takes it from the kWh not bought alone.
   - Example by hand: kWh not bought 5, heat kept 20, comfort 22 gives cooler rooms 22 and the fourth line -17, shown as "More electricity". The sum is right (25).
   - docs/dashboard-card.md:622 "Below zero the house bought more than the thermostat would have" is false there. Should: say that below zero it bought more for the same warmth, the heat kept included.
3. **A wrong clock: #5490 is closed for a clock that reads one other month and returns.** Three cases remain, all on origin/main too:
   - Clock ahead into a later month for two cycles: ledger.py:1217 freezes the receipt of the month still open, and a month freezes once. The receipt stays half a month for good, with or without a peak tariff. The design tried "400 days ahead" on the peaks only.
   - Two other months in a row (December, January, February, December): tariff.py:286-289 holds one earlier month, so December's peaks are lost as before.
   - A clock reading a month older than the held one: book_capacity sets the line, so that old month's booked fee in the ledger is replaced by the one reading. Its frozen receipt stands. I did not follow who reads the ledger line.
4. Notes
   - Trap for a re-check: hourly_plans.py and summer_month.py of the first review book no "space" line. Since b4597e8f5f the warmer side reads that line (_room_share), so on this head both scripts show cooler rooms at 0 or above in any house. A 0 there proves nothing until the script books "space".
   - With "Show scenario" on, the note on the scenario column now stands below the parts table, away from its own table.

## Suspicion, not settled: "Warmer rooms" in spring and autumn
- zone_solver.py:539-541 charges a room above its target at its steady need there, whatever warmed it. A room at 23 after a sunny April day, target 21, books two degrees of loss all night.
- The new floor (ledger.py:946, no more than the room heat bought) binds only where little room heat was bought. H1 of the first review would then be closed for summer and open for spring and autumn, with "Less electricity" too high by the same amount.
- Not measured. To settle it: a pump that does exactly what the thermostat does, its own house carried from day to day, spring weather with and without sun, "space" booked. I wrote that control and have seen no output from it.

## The roster's findings and carries, by reading; no test was run
- D2-s3-77 (#5260, fee): closed by ledger.py:919-920. import_margin is signed, so spot plus fee still equals the total where the spot is known. Its checks in features_surface.py are unread.
- D14-s1-73 (#5490): closed as far as point 3 says, by tariff.py:286-289 and the stored closed_days. The checks in features_plan.py need both.
- D14-s3-71 (#5492): closed by close_ended in _roll_month. The month-end check in features_cycle.py would read 200 on the receipt and 1000 in the ledger without the call.
- One month length: no other 30 or 30.4 day month found in the package or the card; HORIZON_DAYS is a span of days.
- The roster group has no carry. Both notes of the design review are built: the month's figures in the docs, "More electricity" in six languages.

## Followed and found right, by reading
- close_ended: a window still open, one opened later, a clock set back, the repeated autumn hour, a window length changed by the person, masked hours.
- A restart over the month end: nothing settles until the second cycle, and by then the month has rolled with its last window.
- The parts come from rounded figures and sum to the cent, fuel included; the card writes minus zero as zero; "wood" and "hybrid" have their words.
- Scenario rows copy named keys, so their parts never replace the month's. In a month's first 24 hours the card shows the month before.
- After the update: stored peaks without closed_days load as undated. Until the restart a newer card shows no amount for the hot-water advice and no parts.

## Not read, not settled
- By a count of characters, 24 months with wood and the scenario columns come to about 15 kB of recorded attributes, limit 16,384 bytes. Not measured.
- Unread: features_surface.py, entities.py, the card's tests, the harness, the pictures.
Left: run the spring control; measure point 1 on a real open month; read the unread tests; walk the eight homes; going back to v12.0.0 with peaks/closed_days stored; whether a compressor start in a month's last interval is booked after its receipt froze.
