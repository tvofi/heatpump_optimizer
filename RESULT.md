INCOMPLETE
Design review: revise 9d9f0261843a11cb3bf8daab4f6ce03448d680bd class-open
Live design review of R13-INPUT-RANKING, at the note as handed in on design/r13-input-ranking. It answers no point: it was handed in before FOUND.md arrived. The branch has moved since to 93c0c40511ccb078b4b4c4313657ef9f2d61b205; the verdict is for 9d9f026184 only. Prototype applied to b98e37619a and run; "read" marks what was only read. The smallest change for each point is in FOUND.md, same numbers. Brackets: lines of design.md.
The core holds: one ordered table, one function, no invented money, 560 lines fewer. What is open is that the one list still says untrue things to some homes and that two pages can disagree.

## Revise points, heaviest first
1. Everyone in the first setup (10, 37, 80). The sensors page puts the power meter second of seven: "How fast the house loses heat is not learned." The last page of the same setup puts it last: "The pump's efficiency is not learned, and no saving can be measured." The first is true only with a switch and a set-point, or a pump declared on/off; the first setup asks for neither. Fix: drop `offered`, ask `missing` with what the home has answered; give question 2 to the owner on that ground. Run.
2. A pump with switch and set-point that publishes its frequency (14, 44). Today it is offered the frequency sensor beside the meter; the new list names the meter alone, a purchase it does not need. Fix: a row for `compressor_freq_sensor` under the same gate. Run.
3. A home that switched on a feature and lacks its sensor (6 to 11, 49). Wood furnace, no throttling valve: the buffer probe is gone from the list, today it is there. Fuse guard, no house meter: no row, and the plan gives the pump the whole fuse. Peak tariff: seventh. Hybrid source's design counts on such a place. Fix: a gain `needed`, first in the order, gate = the feature is on. Run; the fuse and hybrid parts read.
4. Homes with zone groups (75). A thermometer in every zone: told "The plan cannot see whether the house is warm or cold." None in a zone: not told. Fix: decide how a row names a zone's sensor, and let the indoor row see the zones' own. Run.
10. Homes with a COP sensor, or with heat and electricity counters (the meter's last row). Told that the efficiency is not learned though it is measured. Fix: where `cop_measured(False)` is true the sentence loses that half. Run.
9. The zone editor (38). Four fields hold a value and keep the star; one is empty and required and is not in the note's list. Fix: name them, and let the test walk every form. Read.
6. Every home (45). The old ranking ran off the event loop, the new one runs on it at each state write: entity 0.05 to 2.3 ms, `describe_setup` 0.78 to 2.22 ms, same server. Fix: work it out once per configuration and let every surface read that. Run.
8. Gain and basis reach no person (40). The brief asks for both; only the payload has them, as English codes. Fix: headings by gain, one sentence for the basis. Read.
14. Homes with floor heating (33, 74). The floor return sensor is asked for as "some"; the design's own runs with half the error give -28 to 117 a month. The meter of a pump that learns anyway, called `little`, stays above zero (+360 in the mild home and +497 in the one-zone home with the crossed error, run). Fix: `little`, after the meter.

## Notes for the fixer
5. No list says that nothing steers the pump (37). One sentence above the list, from R13-HELP-PAGE's own answer. Carry: R13-HELP-PAGE (`help_page.paths`).
7. R13-FIRST-HOUR takes the list out of the text this group puts it into (39). Its own placeholder now. Carry: R13-FIRST-HOUR (`best_first`, `first_steps`).
11. 88 of 120 rows that start empty have no text beginning with "Optional"; the note says 42 of 72 (38). Run.
12. The typed "recommended" is counted as a fault and deleted nowhere (14, 44, 75). Read.
13. R13-ALL-WELL moves helpers this group deletes (68). Carry: R13-ALL-WELL (its item 4). Read.

## Followed and found right
- The patch applies to b98e37619a and to the settings table at 9f84a6059e; 14 files, 152 lines in, 718 out.
- The gates for hot water, two floors, a store, a layered combi tank, radiators below, peak tariff, a list of room sensors and empty values hold both ways. Run.
- #5183: °F, K, W and MW are converted once; frequency and scaled registers are left alone. Run.
- #5506: the offer stops at the first device and runs off the event loop. Read.
- Payload: `sensor_gaps` grows from 298 to 1,041 bytes, the `sensor_advisor` that goes was 801. Run, English only.
- The statistics notice for the entity's new unit is described correctly: it keeps its state class. Read.
- No money a month: the sums behind #5207, #5466 and #5488 are gone, not repaired. Read.
- The score, +0.2280 against the plan's +0.3219, is stated openly with its reason.

## Unread
The card after CARD-HOUSE-ZONES, the five other languages, and the null control over 57 fixtures: taken from the note, not run again.

Left: the delta from 9d9f026184 to 93c0c40511 (changed: design.md) is not read against the points above.
