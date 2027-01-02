INCOMPLETE

# par c-card-house: second reading of R13-CARD-HOUSE from the home's side

Head read: 76c4a1b83316f6823c54e91357a2fca7423f3d7b (step 2; steps 1, 3, 4, 6 and 7 are not built there).
Base: 4fca91e5d5025e455d6a15dc4378147d3332b0b3. Lines are in www/heatpump-optimizer-card.js at that head unless another file is named.

## Findings, by weight (1 to 3 are sent to the builder)
1. Away: the return-time field shows UTC and saves the wrong hour. Line 11429 (`iso.replace("Z", "").slice(0, 16)`). Main and v12.0.0 have it too.
   Who: every home outside UTC that is away with a return time set. Home Assistant publishes a datetime entity's state in UTC; the card cuts the
   offset off and shows the rest as the home's time. Set 18:00: the field shows 17:00 in Stockholm and 23:00 in New York in January, 15:00 in
   Helsinki in June. Moving only the date one day on sends `set_away return_time=2027-01-06T17:00` (New York T23:00). `away.parse_return_time` reads
   a time without offset as the home's own clock, so the return is planned one hour early in Stockholm and five hours late in New York.
   Should: show the home's own time; `isoToDatetimeLocal` in the same file already converts. The checks in tests/card.mjs look for the field, not its hour.
   Proven: browser probe, the display in three zones, the saved value in two. How the service reads it: by the code. That the state is in UTC: known
   behaviour of Home Assistant's datetime entity, its source was not read here.
2. Chart: the "now" label is cut, or gone, when the window is panned back so far that "now" stands near the right edge. Line 13064 (`nx + 3`, not clamped).
   Who: anyone who pans back about 22 hours. Visual only. Worse than the base, because the plot now ends at VIEW_W - 1.
   Enlarged view, 375 px, clip edge 340.5: 331.1 to 345.1 at -22 h, 340.5 to 354.5 at -22.7 h (gone); German is cut from -21.5 h. At 1100 px, edge 1047:
   1047.1 to 1079.1 (gone). On the dashboard it crosses the card's border by 2 to 12 px. The base cut 1 to 7 px at 375 px and up to 15 px at 1100 px,
   and never crossed the dashboard card's border. Should: stay inside the plot, as the hour labels do; the step promises "no label is cut", and its
   own check runs on the live window only. Proven: browser probe at head and base.
3. Savings table: a sideways scroll and the keyboard's place are lost at every plan update. Line 16764 keeps only scrollTop, and the box is rebuilt at 0.
   Who: a phone or keyboard reader in that table when a plan arrives. The base loses it too (there the page body scrolls), so it is no regression.
   scrollLeft 98 (de, 320 px), 125 (fi, 320), 56 (en, 320) and 45 (de, 375) all return to 0; focus moves from the box to the first tab.
   The same update takes the focus out of a what-if time field while the day window is being set (head and base, events sent by script).
   Should: keep both, as the process card keeps its scrollLeft (line 24061). Proven: browser probe at head and base.

## Would the step's own check fail without the change
Its grid check run on the base's card (one home, non-administrator, German, 320 px): red in all six views; no fault at head for the same home.
- 5285 red: wood fields 21 px and the scenario chip 22 px high, under 24. 5287 red: heating hours start at 81.4 and 49.4, the temperature sliders at
  159.4 and 181.4, and the window rows' days do not span their times. 5290 red: the receipt's bars start at 120.6, 126.6 and 134.6.
- 5286 red: a table has no scroll box of its own, the page is 188 px too wide. 5293 red: the field without a class (by elimination the away time) has
  another font, size and border than the time fields. 5306 red: the scenario notice has other padding, corners and border than the chart's.
- 5284 red by the page's width only: the advisor page is 322 px too wide for a row's value; not traced to the unpriced row.

## The group's carries at this head
- `_resolve` with an unavailable sensor: closed for configured and remembered ids, and two checks in tests/card.mjs cover it. By reading.
  Suspicion, not run: two pumps, nothing configured, the page loaded while the home's own renamed sensor is unavailable: the other pump's sensor
  is picked and remembered (line 11495).
- Refused diagnostics download: closed. A non-administrator gets the text and no button; one button, one caller. By reading.
- Readings in Fahrenheit: closed in the base (`absorb` converts by unit); tests/card.mjs 6878 to 6914 cover it. By reading.
- Reason shown for disinfection: unbuilt. manual_plan.py 272 and 302 still give `safety`, and the card's texts are unchanged in six languages.
- Combined store drawn as one tank: unbuilt (step 7). Diagnostics download on an iPhone: open, needs a phone.

## Followed and found right
- The same check on homes the fixture leaves out, six views, German, 320 and 1100 px: one window of each kind, no hot water, prices a hundred times
  larger, a non-administrator. No fault beyond rows such a home does not have. No page error.
- Before the first plan and after a restart only the empty line stands 12 px in; it is centred text with the same rule as in the base, so no fault.
- The zoom buttons cover no chart label, by touch (320 to 1100 px) or by mouse (430 to 1100 px): they get a row of their own at every width tried.
- A what-if draft of the day window survives a plan update. The field takes whole hours (step 3600), so 05:15 is drawn as 05:00.
- The step changes no backend file and no browser storage, so it brings nothing of its own to the first day after v12.0.0. By the diff.

Left: 5284 traced to its row; controls outside the floor check (process card, slot menu, picker) and fields outside the shared rule (the picker's filter, the assistant's choice); duplicates in the neighbouring reviews beyond a word search; a missing price inside the replay's cost; the same walk in two zones.
