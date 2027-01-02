INCOMPLETE: live review of R13-LOOK-BACK, read and run at design/r13-look-back-wip 4900f51b2f1753eb50613bc86e260a7386ccaca4; the note was not frozen at 01:45Z
No verdict on a frozen note. As it stands at that head it would be `revise` (`class-open`), for 1 and 2. FOUND.md has each finding with the change wanted.

## Findings by weight

1. **Planned heating is drawn as if it had happened.** Every house, on Today and in the chart panned back, for the time since the last settled interval: 30 min as a rule, 120 at most. Note, rule 1; `joined` in the prototype.
   Last settled 14:07, clock 15:55, pump still all day, plan asked 3 kW: 3 kW drawn for all eight quarters from 14:00, and the hover at 15:00 gives it as heating, with a house temperature. At the usual 30 min it is one or two whole quarters: 14:00 at 14:20, 14:00 and 14:15 at 14:36. Should: said to be planned, or not drawn. Proven: probe A and `usual.mjs`.
   Today's card cuts the plan at the clock and draws recorded states up to it. By reading: for the temperatures this gets worse, for the power (there the commanded draw) it does not.
2. **After an outage the last quarter's power is drawn over all of it**, in every house, until the first interval is settled. Stopped 11:07, back 14:00, clock 14:20: 2 kW from 10:45 to 14:00 and six curves straight across. Should: an empty stretch. Proven: probe C.
   A remedy of five lines in `joined` was run at this head and cures 1 and 2 (`remedy.py`: empty rows from `through` to the clock, the plan from the clock's own quarter). The note's open point, a cycle that ends within a second of a quarter's start, is the same seam.
3. **A day still running is judged as a finished one.** Every house, every day: "recorded for 14 of 24 hours" at 14:07 with every quarter recorded; "Nothing was recorded on this day." at 00:20, until the day's first interval is settled. Should: count up to `through`, and say that nothing is recorded yet. Proven: probes E and F.
4. **The cost does not say which hours it rests on**, against rule 6: a day with 18 of 24 hours priced shows "7.20 SEK" alone, and the card never reads `priced_h`. Proven: probe E.
5. **The `sun` column sits in this group, two releases after the record**, so every home opens the page with two weeks and no sun. It is the only reason the prototype touches `store_schema.py`, `coordinator.py` and `day_record.py`; three other designs name the first two as hot files. R13-DAY-RECORD is still being built and could take it now. By reading the patch. decision: orchestrator.
6. **No rendered previews** on the branch; `design-review.md` step 4 wants them before an approve.
7. **The accepted card's own test has no stand-in** (the note's first open point). The record's writer can make such a day, and its preview is what a stranger would read.
8. **The table of houses lacks no switch and no room sensor.** Without the sensor the record writes no room value and the curve is absent, which is right. By reading.
9. **A record that was not read answers as an empty one.** The page says "Nothing was recorded on this day." and "Nothing has been recorded yet." at once, over a file that may be whole. The card: proven (`unread.mjs`). That neither `get_day` nor `look_back.py` asks `loaded`: by reading.
10. **The carry to R13-WHAT-IF-PAGE goes backwards**: it lands in v12.2.0, this group in v12.3.0, and its design (7c68308c94) has a page and a chart of its own. By reading. decision: orchestrator.
11. **A simpler shape to weigh**: 1 and 2 have one root, two answers taken at two instants and joined in the card. The integration holds both at one instant.

## Notes for the fixer

- Carry: R13-LOOK-BACK (item N1): `look_back.cells` and `_codes` decode the ring by hand (`cells`, `NONE`, `QUARTERS`); the reader belongs in `day_record.py`, which owns the form.
- Carry: R13-LOOK-BACK (item N2): `every` is the present interval, used for days recorded at another one. By reading.
- Carry: R13-LOOK-BACK (item N3): 30 s in a quarter draws the whole quarter as running: 390 min ran, 450 drawn (probe D). The hover has the right minutes.
- Carry: R13-LOOK-BACK (item N4): two pumps and a card that cannot tell which is its own: "Try again in a minute" after 0, 5 and 60 min (`two.mjs`), where trying again never helps.

## Followed and found right

- Cured while I read: each new plan opened a hole for up to 15 min. At this head Today is asked again once per plan, and all 8 quarters are there at once (probe B, 120 min interval).
- The design's `measure.py` runs clean (at d0806b57d0): at most 0.0001 kWh and 0.0 in cost from the ledger over 30 runs; the drawn temperature 7 minutes off in place of 36 at 30 min, 20 in place of 84 at 120 min.
- A clock change in the card: days of 24, 25 and 24 hours, back and forward, each once (`clock.mjs`). The large plan opened and nothing pressed: nothing asked.
- A file without the `sun` column loads whole, 288 of 288 quarters (`old_file.py`). The record's newest head d7448ece2b leaves what `look_back.py` reads in place.
- Price is spot plus fee on both sides of the seam; the first day stays inside two weeks; yesterday's cost on the Savings tab and here is one figure for the same hours. By reading.
- No other open design names this seam: the notes on the `design/r13-*` branches searched for the record, the day bar and the history source.

## Unread or not run

`card_drift.mjs` (the null control, 51 states), `card_browser.mjs`, zone curves on real rooms, a screen reader on the bar.

Left: a verdict on the frozen note. `mk.py <folder>` and `night.py` make the answers, `seam.mjs <tree> <folder>`, `usual.mjs` and `night_run.mjs` then tell whether 1 to 4 are closed.
