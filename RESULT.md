INCOMPLETE
Live design review of R13-SEAM-OBJECTIVE. Read: the draft a38709f9a2 (not frozen), its prototype 63118c3f11 with the open changes, and the ground it stacks on, R13-SEAM-SOLVE-RECORD 80fbac41a8. Every finding in full, with its smallest change: FOUND.md on this branch.

## Findings, by weight
1. F1 blocking, class open (read, and the designer's own reading). Who: every house of zone groups with a peak tariff and no start price. Two continuations stay two: `_with_continuation` becomes `_smoothed`, `_with_group_continuation` is kept, though the brief removes the second one here and nowhere else. The peak smoothing moves 31 of 32 tariff cells; the one left is `3 groups|tariff`, so #5088 stays open there. Should: one stage, what it smooths is a value.
2. F6 blocking, class open (measured). Who: every valved house under 100 l, the default 35 l among them, and two zones without a valve. A buffer 5 K colder at the end costs 0 in the objective and 0.10 (35 l), 0.26 (90 l) or 1.43 SEK (500 l, no valve) in the settlement, also after commit 5. At 500 l behind a valve both say 2.15: the change is right there. Should: one list of stores, read by both; say which side moves.
3. F2 blocking, evidence (the designer's rows, peak charge added here). Who: houses with a peak tariff. The first plan's score falls 2.7 to 3.6 in four houses, the lived day gives -3.23, +0.90, -0.81 and +3.52 SEK: no gain in sum. Commit 3 is not carried by a lived day yet. The loop also raises the month's threshold where the product raises today's alone.
4. F11 blocking, carries without an owner (read). Seven carries handed over by HOT-WATER-STEP's design are refused in `carries.txt`.
5. F4, F12 blocking, ground (read). The shape and the peak's figures belong to the tree before SOLVE-RECORD, whose `_descent_pair` already answers which terms a descent takes smooth.
6. F10 (read). Commit 6 moves plans too: the reference's power is an anchor and sets the energy of starts.
7. F7 evidence (read). 48 half hours are measured, a home runs 96 quarters, and from 64 unknowns the multi-start takes another path.
8. F5, F3(a), F8, F9: the walk needs the hour of day; one function for the reference tank's flat kW; #4932 has no disposition; `2z gas|tariff` gains 0.104 K h above the ceiling, unnamed.

## Withdrawn
F3(b), the reference's start at the full pump: measured, it moves the saving by 0.06 SEK at most.

## Followed and found right
- The reference walked from both starts: a house run by the reference's own thermostat shows a saving of 0.00 wherever the pump is at its limit (36 cases, two small-pump houses with hot water), else at most 0.22 SEK of 68 (one zone) and 0.95 of 62 (two zones behind a valve). Commit 6's test needs that tolerance.
- The source's price is never negative (`hybrid_source.cost_per_kwh`), so the floor at 0 needs no twin there.
- The month row's stored heat is uncapped on purpose and must not get the surviving share.
- The clip sits at the head of `_multi_start_minimize`, so every caller passes it.

## Unread
The designs of CAPS-AND-FLOORS and of the what-if page beyond their mentions of this seam; the finders' harnesses; `#4658` (not run by the designer yet).

Left: the frozen design and its verdict; the rest of the lived days; the two readings marked raw in FOUND.md.
