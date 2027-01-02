INCOMPLETE

# par c-card-house: second reading of R13-CARD-HOUSE from the home's side

Head read: 76c4a1b83316f6823c54e91357a2fca7423f3d7b (step 2; steps 1, 3, 4, 6 and 7 are not built there).
Base: 4fca91e5d5025e455d6a15dc4378147d3332b0b3. Lines are in www/heatpump-optimizer-card.js at that head unless another file is named.

## Findings, by weight

1. Away: the return-time field shows UTC and saves the wrong hour. Line 11429 (`iso.replace("Z", "").slice(0, 16)`). Main and v12.0.0 have it too.
   Who: every home outside UTC that is away with a return time set.
   What happens: Home Assistant publishes a datetime entity's state in UTC. The card cuts the offset off and shows the rest as the home's time.
   Set 18:00 and the field shows 17:00 in Stockholm in January, 15:00 in Helsinki in June, 23:00 in New York in January.
   Moving only the date one day on sends `set_away return_time=2027-01-06T17:00` (New York T23:00). `away.parse_return_time` reads a time
   without offset as the home's own clock, so the return is planned one hour early in Stockholm and five hours late in New York.
   Should: show the home's own time; `isoToDatetimeLocal` in the same file already converts.
   Proven: browser probe, the display in three zones and the saved value in two. How the service reads it: by the code. That the state is in UTC:
   known behaviour of Home Assistant's datetime entity, its source was not read here.
2. Chart: the "now" label is cut, or gone, when the window is panned back so far that "now" stands near the right edge. Line 13064 (`nx + 3`, not clamped).
   Who: anyone who pans back about 22 hours. Visual only. Worse than the base, because the plot now ends at VIEW_W - 1.
   Enlarged view, 375 px, clip edge 340.5: the label spans 331.1 to 345.1 at -22 h and 340.5 to 354.5 at -22.7 h (gone). German is cut from -21.5 h.
   At 1100 px, edge 1047: 1047.1 to 1079.1 (gone). On the dashboard it crosses the card's border by 2 to 12 px.
   The base cut 1 to 7 px at 375 px and up to 15 px at 1100 px, and never crossed the dashboard card's border.
   Should: stay inside the plot, as the hour labels do. The step promises "no label is cut". Its own check runs on the live window only.
   Proven: browser probe at head and base.
3. Savings table: a sideways scroll and the keyboard's place are lost at every plan update. Line 16764 keeps only scrollTop, and the box is rebuilt at 0.
   Who: a phone or keyboard reader in that table when a plan arrives. The base loses it too (there the page body scrolls), so it is no regression.
   scrollLeft 98 (de, 320 px), 125 (fi, 320), 56 (en, 320) and 45 (de, 375) all return to 0; focus moves from the box to the first tab.
   Should: keep both, as the process card keeps its scrollLeft (line 24061). Proven: browser probe at head and base.
4. Before the first plan, and after a restart, the empty line starts 12.0 px in from the page's left edge on Setup and Advisor, after a restart on Savings too.
   Visual, low. At 320 and 1100 px. The step's own grid check names it, but its one home never draws that state.
   Before the first plan the chart's numbers also start 15.0 px in at 320 px and 26.5 to 34.5 px in at 1100 px.
   Proven: the step's own check run on those homes at head. Not traced to its rule, and these two states were not run on the base.

## The group's carries at this head

- `_resolve` with an unavailable sensor: closed for configured and remembered ids, and two checks in tests/card.mjs cover it. By reading.
- Refused diagnostics download: closed. A non-administrator gets the text and no button; one button, one caller. By reading.
- Readings in Fahrenheit: closed in the base (`absorb` converts by unit). By reading; no test for it was looked for.
- Reason shown for disinfection: unbuilt. manual_plan.py 272 and 302 still give `safety`, and the card's texts are unchanged in six languages.
- Combined store drawn as one tank: unbuilt (step 7). Diagnostics download on an iPhone: open, needs a phone.

## Would the step's checks fail without the change

The step's grid check run on the base's card (one home, non-administrator, German, 320 and 1100 px): red in all six views; at head none for the same home.
- 5290 red: the receipt's bars start at 120.6, 126.6 and 134.6. 5286 red: a table has no scroll box of its own, and the page is 188 px too wide.
- Lane names on their bars, the plot's end 10.7 and 23.6 px short, and the left edge 4.0 px off: all red on the base.
- 5284: the advisor page is 322 px too wide on the base for a row's value; not traced to the unpriced row.
- 5285, 5287, 5293, 5306: not among the faults printed (seven a view at most), so not confirmed. Each has its rule at this head, by reading.

## Followed and found right

- The same check on homes the fixture leaves out, six views, German, 320 and 1100 px: one window of each kind, no hot water, prices a hundred times
  larger, a non-administrator. No fault beyond rows such a home does not have. No page error.
- The zoom buttons cover no chart label on a touch screen: seven widths from 320 to 1100 px, en, sv, de, fi, head and base.
- All three tables use the scrolling box. Hour labels are clamped at both edges. No sideways page scroll at 375 or 1100 px.

Left: nothing here has been sent to the builder; the four checks not confirmed on the base; finding 4's cause; duplicates in the neighbouring reviews; zoom buttons under a mouse; a what-if draft during an update; a quarter without a price in the replay bars; the first day after v12.0.0.
