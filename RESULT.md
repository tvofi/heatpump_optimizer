Done

# Trial for R13-CARD-HOUSE-ZONES: does the published shape carry the house, and does the drawing hold

For the reader who takes the group up. A throwaway trial, no production code. It stood on: zones `handoff-wip/r13-nzone-publish-wip` a74a6be3df (row read again at 92b07e15ad, unchanged), card `handoff-wip/r13-card-helpers` 4fca91e5d5, main 33fe6194ce, plan/r13 c789cdac7b, the approved house design. R13-CARD-HOUSE (76c4a1b833) draws no house yet.

## Findings, heaviest first

**1. The published row does not carry the drawing: two keys are missing. Every home with zone groups meets it.**
- No highest temperature. The row (`ZoneView`, payload.py) has `target_c` and `min_c` only, and the design's rule is "both ends or no scale". So no zone gets a scale, a warning ring or a place in "5 of 5 within limits". The solve holds the value (22.0 and 23.0 °C measured); `rooms.zones_published` has it as `limits.max_temp`, and `_comfort_at` drops it.
- A silent thermometer looks like none. Last report 9 h old, `unavailable`, entity gone, no thermometer at all: four identical rows, `measured: false, age_minutes: null, temperature: 21.25`. The design wants "–" and a word for the first three, "≈" only for the last.
- The design's own source for that word does not have it. It reads "missing or old" from the input-problem sensor's `problems`, and that list never names a zone's own thermometer: dead or 9 h old it stays empty, also after a whole cycle with a solve (problems.py). Control: in the same set-up a dead outdoor sensor and a dead or 9 h old indoor sensor are named. So a home gets no notice either when a room's own thermometer dies; main 33fe6194ce does the same today (same script), and one search of the plan's findings did not show it. `read_groups` has the reading's problem word in hand and drops it.
- Proven by limits.py (1, 2, 3, 8 zones), silent.py (five states) and problems.py, the real coordinator over the test stubs. Controls: `min_c` and `target_c` equal the solve's in every row; a reading 4 minutes old gives `measured: true, age 4.0`.
- Smallest change: `max_c: float` beside `min_c`, and `problem: str | null` from that word; 1,280 bytes more at 32 zones. Sent to the publishing group's builder; not in at 92b07e15ad.

**2. At another hour (steps 8 and 9) the wanted mark would be wrong.** `target_c` and `min_c` are those of now. Five zones with a night figure: 180 of 480 zone-steps want another value than the row when looked at by day, 300 of 480 by night (alarms.py). Control: eight zones without one, 0 of 768 (steps.py). The lowest moves too, by 0.5 K, but gave no false "too cold" at either hour. Smallest change: publish only the changes, `[[step, wanted, lowest, highest], ...]`: 2.9 kB at 32 zones for 24 h and 4.3 for 48 h, against 53 and 105 for every step.

**3. The plan's order has three holes.**
- Step 10 (takes heat per zone and step, second source per step) has no owner for its Python: this group's files are the card and tests/card.mjs. Heat per zone is not in the result either: the walk has it (`_Flows.emitter_kw`, zone_physics.py:264, one row per group), but `_zone_walk` returns air and slab only. Two searches of the hybrid-source design (be62aabff7) found no value per step for the second source.
- In a house made on the options page every zone after the first is published as modelled though its own thermometer works (known, R13-SEAM-READINGS). The house would show "≈" for all rooms but one. This group comes after R13-CARD-HOUSE and R13-NZONE-PUBLISH only.
- Step 5 stands in this brief and is R13-NZONE-PUBLISH's work.

**4. Four places where the drawing does not hold** (layout.mjs, see the limits below).
- Long names that differ only at the end: at 390 px with 8 zones, 6 of 8 boxes read the same. With the shared beginning cut from the front instead: 0 of 8.
- Text enlarged by itself while the layout stays in px: at 1.15 the longest German line is 4 px outside its box, at 1.3 name and number all but touch (0.8 px), at 1.5 they overlap.
- The design keeps `textWidth` (0.55 em a letter) as the only measure. At 390 with 8 zones it cuts 4 German names where the font needs 1, and at 250 px lets a Finnish one run 5 px into the margin. `setupTextW`, already in the card, cuts 2 and lets none run over.
- The fold line with all its counts is 360 to 440 px. On one line, beside its title and the play button, a phone has room for 1 to 3 of the five.

## Followed and found right

- **Size.** 24 h, `zones` and `zone_forecast` together: 810 bytes at 1 zone, 1,598 at 2, 2,408 at 3, 6,308 at 8, 25,224 at 32, 27,552 at 32 with names of 40 characters. Over 16,384, yet it fits: the recorder counts recorded attributes only, both are listed as unrecorded, and the largest recorded set at 32 zones is 2,872. New values must go inside these two or onto that list.
- **Layout, 320 to 1920 px, six languages.** Most zones that keep a box with a name: 6 at 320 and 360, 9 at 390, 12 at 520 and from 700 to 1920 (there the house stays 520 wide), 12 and 16 enlarged. The same by three text measures, with and without a tank; it agrees with the design's 6, 8 or 9, and 12. 1, 2 and 3 zones always have named boxes; at 320 one long German name is cut. 8 zones: named at 390 and wider, numbered tiles at 320 and 360. 32 zones: tiles, 448 px high at 320, 336 at 390, 224 from 520.
- **Page zoom.** 390 px at 130 % keeps 6 named boxes, at 150 and 200 % 3; nothing breaks.
- Limits of both layout parts: arithmetic, no pictures, as no browser would start. Roboto's letter widths are typed from memory, not read from a font file; the house's width at 320 and 360 is assumed from the margins at 390; room names are invented.

## What the design must still decide

1. Another hour for zone groups: publish the changes (finding 2), or draw no mark and no scale there.
2. Step 10: who writes its Python, or cut it from this group. And R13-SEAM-READINGS before this group, or accept "≈".
3. Two names that read the same once cut: `pickerLabelIds` in the card already strips a shared beginning. And `setupTextW` as the measure.
4. Enlarged text: scale the layout by a measured string, or state the limit. Fold line: which count comes first when not all fit.
5. What a tap on a zone opens, now that the thermostat design (112e855c47) gives each heated group two buttons and the per-room design (50a1936267) gives a room a `control` state.
6. A zone added or renamed between two plans has no row or its old name until the next plan: what is drawn then.

## First failing tests, and traps

- Python: `max_c` equals the solve's highest for every zone; `problem` has a word for an old, an unavailable and a missing thermometer, and is null for none and for a good one.
- Card: no `max_c`, no scale and no count; `problem` set, "–" and the word, never `temperature`; not measured and no problem, "≈"; 8 zones named at 340 px and tiles at 310; two long names stay apart; another hour without published changes, no mark.
- Trap: `temperature` is always a number, also for a dead thermometer; the design's page expected null. Trap: once `max_c` is there an unheated zone has both limits, so `heated` must keep it out of the scale and the count. Trap: `zoneTraces` drops a series whose length differs from the forecast's.
- The Python scripts need lib.py from `probe/pre-t-review-r13-nzone-publish`, with `tests/hastub`, `tests` and `custom_components` on the path; layout.mjs takes the card file as its argument.

Left: pictures in a real browser with real fonts; redraw time at 32 zones against the 250 ms limit; homes in °F; whether the publishing builder takes the two keys.
