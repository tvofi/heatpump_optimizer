INCOMPLETE
Review of R13-HONEST-SAVING while it is built, at `13a949ad933225ae8087d3ebfe8305271449060c` against origin/main `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65`. The head is not frozen, so there is no verdict.

- Read: every changed line of production code and of docs/dashboard-card.md up to this head. The tests of its two newest commits are unread.
- H1, blocking, is closed: the warmer-rooms line no longer exceeds the room heat bought (own run, 0.0 and 68.45 against 68.46).
- No open finding against this branch.
- Two faults of the month's total that main and v12.0.0 have as well, proven in H2.md: H2, the sun's heat counted as saved (78 a month too high in July with open windows); H3, the heat-up after a cooler night missing from the thermostat's bill (270 to 460 a month too low in winter). They wait for a ruling on which group takes them.
- This branch splits that total, so its parts carry both errors: H2 stands in "Heat left in the house", H3 mostly in "Cheaper hours", which is priced at the thermostat's mean (1.44 a kWh as booked, 2.01 left running).
- Unsettled, not proven: on two floors without zone groups only the slab-fed floor may count for "Cooler rooms"; an open month multiplies the stored heat by the month's factor; a clock that runs ahead may close a month's receipt early.

Left: the parts added up over a month with a clock change, a restart and a price gap; an update in the middle of a month; the page rendered with a negative and an unknown month; the finders' harnesses at both ends; own mutants; the scoped gate and closures once the head is frozen.
