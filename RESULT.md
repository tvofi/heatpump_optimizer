INCOMPLETE: live review of R13-LOOK-BACK, read at design/r13-look-back-wip 4900f51b2f1753eb50613bc86e260a7386ccaca4; the note is not frozen
No verdict yet. As the note stands it would be `revise` (`class-open`), for 1 and 2; 3 was cured at this head. FOUND.md has each finding with its wanted change.

## Findings by weight

1. **Planned heating is drawn as if it had happened.** Every house, on Today and in the chart panned back, for the time since the last settled interval: 30 min as a rule, 120 at most. Note, rule 1; `joined` in the prototype.
   Last settled 14:07, clock 15:55, pump still all day, plan asked 3 kW: 3 kW drawn for all eight quarters from 14:00, and the hover at 15:00 gives it as heating with a house temperature. Today's card cuts the plan at the clock and draws recorded states up to it: for the temperatures this is worse than now, for the power (there the commanded draw) it is not; that comparison is by reading. Proven: probe A.
2. **After an outage the last quarter's power is drawn over all of it**, until the first interval is settled. Stopped 11:07, back 14:00, clock 14:20: 2 kW from 10:45 to 14:00 and six curves straight across. Proven: probe C.
3. **Cured at 4900f51b2f: each new plan opened a hole for up to 15 min.** All 8 quarters are there at 16:08 now, asked once per plan. Before: the plan starts at the new cycle, the answer the card holds ends at the old one. 0 of 8 quarters at 16:08, 16:10 and 16:12, all 8 at 16:14. Proven with a 120 min interval: probe B. With 30 min it follows from the same rule, not run.
   A remedy of five lines in `joined` (`remedy.py`: empty rows from `through` to the clock, the plan from the clock's quarter) was run: it cures 1 and 2.
4. **A day still running is judged as a finished one.** Every house, every day: "recorded for 14 of 24 hours" at 14:07 with every quarter recorded; "Nothing was recorded on this day." at 00:20. Proven: probes E and F.
5. **The cost does not say which hours it rests on**, against rule 6: 18 of 24 hours priced shows "7.20 SEK" alone; `priced_h` is never read by the card. Proven: probe E.
6. **The `sun` column sits in this group, two releases after the record**, so every home opens the page with two weeks and no sun, and the store changes shape twice (a file without the column does load whole: 288 of 288 quarters). R13-DAY-RECORD is still being built. With the column there, this group leaves `store_schema.py`, `coordinator.py` and `day_record.py` alone; the designs for comfort-money, honest-saving and learn-evidence name the first two as hot files as well. By reading. decision: orchestrator.
7. **No rendered previews** on the branch; `design-review.md` step 4 wants them before an approve. By listing the branch.
8. **The table of houses lacks no switch and no room sensor.** Without the sensor the record writes no room value and the curve is absent, which is right. By reading.
9. **A record that was not read answers as an empty one**: `handle_get_day` does not ask `loaded`, so the card would say that nothing has been recorded yet. By reading, not run.
10. **The carry to R13-WHAT-IF-PAGE goes backwards**: it lands in v12.2.0, this group in v12.3.0. By reading. decision: orchestrator.
11. **A simpler shape to weigh**: 1 to 3 have one root, two answers taken at two instants and joined in the card. The integration holds both at one instant and could join them.

## Notes for the fixer

- Carry: `look_back.cells` and `_codes` decode the ring by hand (`cells`, `NONE`, `QUARTERS`); the reader belongs in `day_record.py`, which owns the form.
- Carry: `every` is the present interval, used for days recorded at another one. By reading.
- Carry: 30 s in a quarter draws the whole quarter as running: 390 min ran, 450 drawn (probe D). The hover has the right minutes.
- Carry: two pumps and a card that cannot tell which is its own: "Try again in a minute" after 0, 5 and 60 min (`two.mjs`). Trying again never helps there; the sentence should say that the pump is not known.

## Followed and found right

- The day record (3ee691acdd) and the prototype apply on the card helpers (4fca91e5d5) without a reject. The record's newest head d7448ece2b leaves what `look_back.py` reads in place.
- Price is spot plus fee on both sides of the seam; `readings` puts a reading at the quarter it was taken, also over midnight; the first day stays inside two weeks. All by reading.
- The design's `measure.py` runs clean here (at d0806b57d0): 0.0001 kWh and 0.0 in cost at the most over 30 runs; the drawn temperature 7 minutes off in place of 36 at 30 min, 20 in place of 84 at 120 min.
- Yesterday's cost on the Savings tab and here: the note measures one figure for the same hours and says why the spans differ.
- A clock change in the card: days of 24, 25 and 24 hours, stepped back and forward, each once (`clock.mjs`).
- No other open design names this seam: every note on a `design/r13-*` branch searched for the record, the day bar and the history source.

## Unread or not run

`card_drift.mjs` (the null control, 51 states), `card_browser.mjs`, zone curves on real rooms, a screen reader on the bar.

Left: the design's own measurements at the new head, the frozen note if it comes, then the verdict.
