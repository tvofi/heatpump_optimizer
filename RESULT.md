Done. Design review: revise 260f032b892325d48deb5b06300f98a10ddfcc68 harness, for one point: the rendered previews, which the note itself calls owed
The frozen note takes the rest. A push of this file at 01:49Z said `class-open` for two other findings: that was read off the prototype, not the note, and is withdrawn.

## What keeps it from an approve

1. **No rendered previews.** design.md, section 8: "none exists yet". `design-review.md` step 4 wants them before an approve: light and dark, desktop and mobile, each supported setup. Wanted: the bar, Today with its empty quarters, the empty day, the day with a hole, the note for saving.

## For the orchestrator

2. **The `sun` column has to go into R13-DAY-RECORD while that group is open.** The note asks for it under "Needs, now". If it comes with this group, every home opens the page on two weeks without sun. A file without the column loads whole, 288 of 288 quarters (`old_file.py`). decision: orchestrator.
3. **The order of the hot files the note names** (`strings.json`, `services.yaml`, `icons.json`, `const.py`, `tests/features_surface.py`; after R13-WHAT-IF-PAGE, before R13-FIRST-HOUR). decision: orchestrator.

## What I found, by weight, and where it stands in the frozen note

4. **Planned heating was drawn as if it had happened.** Every house, from the last settled interval to the clock. Settled 14:07, clock 15:55, pump still all day, plan asked 3 kW: all eight quarters from 14:00 drawn at 3 kW, and the hover gives it as heating. At the usual 30 min it is one or two quarters. Proven: probe A, `usual.mjs`. Taken: rule 3 (empty quarters, "not known yet", the plan from the clock's own quarter) and a test at `through` + 110 min.
5. **After an outage the last quarter's power was drawn over all of it.** Every house, until the first interval is settled. Stopped 11:07, back 14:00, clock 14:20: 2 kW from 10:45 to 14:00, six curves straight across. Proven: probe C. Taken: rule 3, and a test with the hole at the record's end.
   Both are still met in the frozen prototype, as the note says (A, C and `usual.mjs` rerun there). The five lines of `remedy.py` cured both on the prototype at 4900f51b2f.
6. **Each new plan opened a hole for up to 15 min.** Proven: probe B, 120 min interval. Taken, and cured in the prototype.
7. **Today was counted as a finished day**: "recorded for 14 of 24 hours" at 14:07 with every quarter recorded. Proven: probe E. Taken: rule 6.
8. **The cost did not say which hours it rests on**: 18 of 24 hours priced, "7.20 SEK" alone. Proven: probe E. Taken: rule 6.
9. **A record that was not read answered as an empty one**, with two sentences at once. The card: proven (`unread.mjs`); the service: by reading. Taken: `read` in the answer.
10. No switch and no room sensor in the table of houses: taken, section 4. The carry to R13-WHAT-IF-PAGE: turned round. Record and plan joined by the integration: refused, with a reason that holds.

Nobody has run these parts of the frozen note, and it says so: the debounced quarter of rule 3, `read`, the hours of rule 6, the prototype on a day record newer than 3ee691acdd.

## Notes for the fixer

- Carry: R13-LOOK-BACK (item N1): after midnight, until the day's first interval is settled, Today says "Nothing was recorded on this day." (probe F, 00:20). It should say that nothing is recorded yet. Found after the designer's last reading, so the note does not answer it.
- Carry: R13-LOOK-BACK (item N2): the accepted card's own test needs a day. The record's writer can make a made-up one; its preview is what a stranger would read.
- Carry: R13-LOOK-BACK (item N3): `look_back.cells` and `_codes` decode the ring by hand; the reader belongs in `day_record.py`, which owns the form.
- Carry: R13-LOOK-BACK (item N4): `every` is the present interval, used for days recorded at another one. By reading.
- Carry: R13-LOOK-BACK (item N5): 30 s in a quarter draws the whole quarter as running: 390 min ran, 450 drawn (probe D). The hover has the right minutes.
- Carry: R13-LOOK-BACK (item N6): two pumps and a card that cannot tell which is its own: "Try again in a minute" after 0, 5 and 60 min (`two.mjs`), where trying again never helps.

## Followed and found right

- The design's `measure.py` runs clean (at d0806b57d0): at most 0.0001 kWh and 0.0 in cost from the ledger over 30 runs; the drawn temperature 7 minutes off in place of 36 at 30 min, 20 in place of 84 at 120 min.
- A clock change in the card: days of 24, 25 and 24 hours, back and forward, each once (`clock.mjs`). The large plan opened and nothing pressed: nothing asked.
- Price is spot plus fee on both sides of the seam; the first day stays inside two weeks; yesterday's cost on the Savings tab and here is one figure for the same hours. By reading.
- No other open design names this seam: the notes on the `design/r13-*` branches searched for the record, the day bar and the history source.

## Unread or not run

`tests/card_drift.mjs` (the null control, 51 states), `card_browser.mjs`, zone curves on real rooms, a screen reader on the bar, the frozen prototype line by line (probed only), the day record's head 14226b3ab2.

Left: the previews, then a review of the change from 260f032b89 to the head that carries them. The ruling on the `sun` column cannot wait for that.
