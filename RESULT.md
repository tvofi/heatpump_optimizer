Fix review: merge a54fecf47e15416b3d46221a2eecbc4867ed33b5

R13-AWAY-TIME, first review. Diff read: c30f79a4c502..a54fecf47e15 (the card and tests/card.mjs). Harness: the reviewer's own, ev/card_end.mjs and ev/ha_end.py: the real card in the repository's Node rig, the real `handle_set_away`, `async_set_away`, override payload and `DateTimeEntity.state` under the real homeassistant package. Two stand-ins: the store file is a JSON round trip, and the coordinator is a bare object around the real method.

RESULT 1, both ends. Typed, sent, stored, published, shown, saved again, shown: 33 times in 9 home zones by 4 browser zones, 132 cases.
- Base: 128 of 132 change (the 4 in UTC hold). Stockholm 18:00 is shown as 17:00, and saving it unchanged gives 16:00, so every save moves it again.
- Head: 24 of 132 change, all of them times that do not exist (RESULT 3). The result does not depend on the browser's zone.

RESULT 2, whose clock. The field uses `hass.config.time_zone`, the home's. That is the right one: it sends a time without offset, and the integration reads that in the home's zone. The field does not say so, and the plan chart, the boost end and the other spoken times use the browser's clock (note 2). The away banner (`away.status_presence`) carries no time.

RESULT 3, edge times.
- 31 October 2027: 02:30 typed is stored as the first pass (+02:00) and shown as 02:30. The second pass also shows as 02:30; saving it again would give the first pass, an hour earlier. The body states this limit.
- 28 March 2027: 02:00 and 02:30 are stored an hour on and shown as 03:00 and 03:30, stable on a second save. The same in New York, St John's, Chatham and Lord Howe (half-hour change).
- Exact: zones of 30 and 45 minutes, +14:00, midnight, 29 February 2028, 2035 and 2099.

RESULT 4, inputs.
- `unknown`, `unavailable`, an empty state and a missing entity give an empty field. Clearing the field sends "" and the time is removed.
- A past time is shown right; saved, it ends the override, as before. Text that is no time is refused by the action.
- Stored values from v12.0.0 carry an offset and read right. An hour saved wrongly before the fix cannot be recognised; NOTES.md tells the user to check it.
- en, sv, de, fi, nb and da (ar and th too) give the same field value: the formatter is fixed to en-US.
- No `time_zone` in the configuration: the browser's clock. A zone name the browser does not know: note 1.

RESULT 5, every place in the card that reads or writes a time (by reading, except the first).
- Away return: repaired.
- Wood-fire start and end: browser's clock both ways, sent as an instant. Right instant.
- Hot-water windows, comfort day start and end: typed hours sent as text, read by the home. Right.
- Pinned runs: instants both ways. Right.
- Chart axis, tooltips, pinned-plan and boost ends, advisor and why-now times, "today" and "tomorrow": correct instants on the browser's clock.
- Shading of the hot-water windows (`clockInDemandWindow`): the home's typed hours compared with the browser's clock. Shifted when the two zones differ; older than this diff (note 2).
- Replay start `slice(11, 16)` and restore date `slice(0, 10)`: cut from text the integration writes in the home's zone, so no fault.
- Ages and countdowns: differences of instants, no zone.
No other place has this fault (a UTC text shown as local).

RESULT 6, checks at the head.
- `node tests/card.mjs`: all pass. `card_drift.mjs` against the base: identical in all 50 states, no claim. `structure.py`: passed. VERSION, manifest and release notes untouched.
- Undoing the fix (zone argument dropped): exactly the two new checks fail, as the body says.
- 13 mutants: 8 caught, 5 survive (note 3). One of the 5 was red only on `layoutArrange`, a check with a time limit that the change cannot reach, so it is not counted as caught.

Notes
1. Note: robustness: a home zone the browser does not know makes `Intl.DateTimeFormat` throw. With a made-up zone name and away on, the base shows a time; at the head the plan dialog does not open, and if it is open when away turns on, the return field does not appear. It needs a browser whose zone data is older than the home's zone name (for example `Europe/Kyiv`, added in 2022); this was not tried in such a browser. No wrong time is saved. Not blocking: narrow, visible, and the switch and datetime entities still work. Repair: catch the error and leave the field empty; the browser's clock would bring the wrong hour back.
   Carry: R13-CARD-HELPERS
2. Note: clock: when the browser's zone is not the home's, the away field is on the home's clock beside a chart on the browser's, and neither says which. `clockInDemandWindow` is shifted in the same case. Should: one clock for the whole card, the home's, or a zone named where the two differ.
   Carry: R13-CARD-HOUSE
3. Note: test gap: surviving mutants.
   - M9: the guard for a missing return entity (`dtId ?`) removed. M10: the "no instant" guard removed, after which `unknown`, the ordinary state with no time set, has no guard. The head handles both (RESULT 4), but the body lists them under Combinations and no check holds them. Two cases in the new block would.
   - M6, M7, M8: the browser-clock branch with UTC hours, UTC day, or minute 0. That behaviour is unchanged by this diff; no check holds the wood-fire fields' value on a browser zone other than UTC, which the test machine uses.
   Carry: R13-CARD-HELPERS
4. Note: merge order: tests/card.mjs conflicts with the R13-CARD-HELPERS head 4fca91e5d5; the card itself merges cleanly. Whichever lands second keeps both blocks.
   Carry: R13-CARD-HELPERS

Not run here: the browser job and the builder's remaining scripts (features, entities, harness_headers); this verdict does not cover them.
