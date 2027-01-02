INCOMPLETE
Live design review of R13-INPUT-RANKING, read at design/r13-input-ranking-wip a647879b82a925c6f21fe2829c21f45f717e14b7. It is not frozen, so there is no verdict. At this head it would be: revise, class-open, for points 1 to 4 and 9.
Prototype applied to b98e37619a and run; "read" marks what was only read. The smallest change for each point is in FOUND.md, same numbers. Line numbers are those of design.md.

## Findings, heaviest first
1. Everyone in the first setup (10, 37, 81). The sensors page puts the power meter second of seven: "How fast the house loses heat is not learned." The last page of the same setup puts it last: "The pump's efficiency is not learned, and no saving can be measured." The first is true only with a switch and a set-point, or a pump declared on/off; the first setup asks for neither. Should: one function for both pages, asked with what the home has answered so far. Run.
2. A pump with switch and set-point that publishes its frequency (14, 44). Today it is offered the frequency sensor beside the meter; the new list names the meter alone. Should: a row for the frequency sensor under the same gate. Run.
3. A home that switched on a feature and lacks its sensor (6 to 11, 49). Wood furnace, no throttling valve: the buffer probe is gone from the list, today it is there. Fuse guard, no house meter: no row, and the plan gives the pump the whole fuse. Peak tariff: seventh. The hybrid source design counts on such a place. Should: a gain `needed`, first in the order. Run; the fuse and hybrid parts read.
4. Zone groups (76). A thermometer in every zone: told "The plan cannot see whether the house is warm or cold." No thermometer in a zone: not told. Should: decide now how a row names a zone's sensor. Run.
9. The zone editor (38). Four fields hold a value and keep the star, one is empty and required and is not in the note's list. Should: name them, and let the test walk every form. Read.
10. Homes with a COP sensor, or both counters (the meter's last row). Told that the efficiency is not learned though it is measured. Run.
6. Every home (45). The ranking ran off the event loop and now runs on it, at each state write: entity 0.05 to 2.3 ms, `describe_setup` 0.78 to 2.22 ms, same server. Should: worked out once per configuration. Run.
5. A home where nothing steers the pump (37). The page says nothing is required and no list names the switch. Should: one sentence above the list, from the help page's own answer. Read.
7. The last page is built twice (39). R13-FIRST-HOUR takes the list out of the text this group puts it into. Should: its own placeholder now. Read.
8. Gain and basis reach no person (40). The brief asks for them; only the payload has them, as English codes. Should: short headings by gain. Read.
11. The texts (38). 88 of 120 rows that start empty have no text beginning with "Optional"; the note says 42 of 72. Run.
12. The typed "recommended" (14, 44, 76). Counted as a fault, deleted nowhere. Read.
13. R13-ALL-WELL moves helpers this group deletes (70). Read.
14. Homes with floor heating (33, 75). The list asks for a floor return sensor as "some"; the design's own runs give -28 to -23 a month with half the error. Should: `little`. Read.

## Followed and found right
- The patch applies cleanly to b98e37619a and to the settings table at 9f84a6059e; 14 files, 152 lines in, 718 out.
- The gates for hot water, two floors, a store, peak tariff, a list of room sensors and empty or missing values hold both ways. Run.
- #5183: °F, K, W and MW are converted once; frequency and scaled registers are left alone. Run.
- #5506: the offer stops at the first device and runs off the event loop. Read.
- Payload: `sensor_gaps` grows from 298 to 1,041 bytes, the `sensor_advisor` that goes was 801. Run, English only.
- Leaving out money a month is sound: the sums behind #5207, #5466 and #5488 are gone, not repaired. Read.
- The score, +0.2280 against the plan's +0.3219, is stated openly with its reason.

## Unread
The card's own code after CARD-HOUSE-ZONES; the five other languages; the statistics notice after the entity loses its unit.

Left: the layered combi tank gate, the meter runs for pumps that learn without one, and a last reading of the design once it is frozen.
