INCOMPLETE
Live design review of R13-SEAM-OBJECTIVE: the note handed in at 79231c5831f3912708f1d8b1546280e6c0dda4c5, its prototype 63118c3f11 with the open changes, and the ground it stacks on, R13-SEAM-SOLVE-RECORD 80fbac41a8. Each finding in full, with its smallest change: FOUND.md on this branch.
Design review: INCOMPLETE. The note says itself that it is not ready for a fixer. As it stands it would be `revise`, for points 1 to 4.

## Open, by weight
1. The shape is not drawn on SOLVE-RECORD's head [ground, read]. `_descent_pair` there already says which terms a descent takes smooth, and the signature in the note belongs to a tree the builder never sees. The note lists this as still to do.
2. Commit 2 makes a hot-water day with pins dearer, 112.82 to 115.54 [the designer's reading, cause unread by both of us]. If it is dropped, #5086 and #5328 stay open, and this group is their only owner.
3. The replanned loop that decides commits 2 and 3 has no null control [harness, measured]. The base against itself, one house and the same two days, pays 265.13 SEK when re-planned every 6 h and 252.03 every 8 h; the note decides on differences of 0.1 to 8.6. The sign turns with the interval: peak smoothing on `1z no tank dhw`, heat left settled, +9.35 (one day, 4 h), +9.11 (two days, 6 h), -4.15 (two days, 8 h); `1z no tank` -6.89 (8 h). Should: the interval a home plans at (30 minutes, `DEFAULT_OPTIMIZATION_INTERVAL`), and the base's own spread beside every row. Leaving commit 3 out is supported at 4 and 6 h.
4. Three carries without an owner [class open, read]. HOT-WATER-STEP's design hands 5, 6 and 9 to this group; `carries.txt` has no line for them, and its 13 stands "open".
5. "Commits 5 and 6 only the published saving" is wrong for 6 [measured]: the limit beside hot water moves 3 steps of a one-zone and 22 of a two-zone plan, small pump, the cold day 5 K milder. The null control and the golden claim have to name these houses.
6. Evidence at the product's own step is owed before commit 2 [read]: a home runs 96 quarters, 48 half hours are measured, and from 64 unknowns the multi-start takes another path. The note lists it.

## Taken into the note during this review
One smoothed stage for floors and zone groups (F1); one function for the reference tank's power (F3a); the walk takes the hour, and one walk is added, not two (F5); one list of stores, because tanks under 100 l and tanks without a valve cost 0 in the objective and 0.10 to 1.43 SEK per 5 K in the settlement (F6, measured here); #4932 in the table (F8); the gas house over its ceiling (F9).

## Withdrawn
- F3(b), the reference's start at the full pump: measured, it moves the saving by 0.06 SEK at most.
- Rounds 5 and 6, which held that two lived days speak for commit 3: the interval turns the sign, not the second day.

## Followed and found right
- The reference walked from both starts: a house run by the reference's own thermostat shows a saving of 0.00 wherever the pump is at its limit (36 cases, two small-pump houses with hot water), else at most 0.22 SEK of 68 (one zone) and 0.95 of 62 (two zones behind a valve).
- At 500 l behind a valve, objective and settlement price the same end alike after commit 5 (2.15 and 2.16 SEK, both sides).
- The source's price is never negative, so the floor at 0 needs no twin there. The month row's stored heat is uncapped on purpose. The clip sits where every caller passes it.

## Unread
CAPS-AND-FLOORS and the what-if page beyond their mentions of this seam; the finders' harnesses; the cause of point 3.

Left: points 1 to 4 in the note, then a verdict on a note its designer calls ready.
