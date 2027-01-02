INCOMPLETE
Live design review of R13-QUICK-SOLVE. Head read: 6f066c4653 of design/r13-quick-solve-wip ("first text, tables to come"); not frozen, so no verdict yet. Numbers in brackets are FOUND.md's, where each has its fix.

## Findings, by weight
1. **Cap tile and fuse question on quick solves** [4, 9]. Every home with price tiles or the fuse advisor on. Shape points 6 and 7. Their figure is the difference of two held-start solves times a month; quick it reads 95.8 for 106.1, 224.0 for 179.4, 39.5 for 43.2. Should stay whole; the degree tiles need no solve at all. Proven: run in three houses.
2. **The whole solve's start changes in every home, and the note says "as today"** [6, 11]. Shape point 1. Cutting the plan moves the plan of a whole solve one hour on (two zones: settled 80.48 to 79.23). For the better, but it needs its own commit, its table over the kinds and a sentence. Proven: run in two houses.
3. **`sure` has no reader and nearly no worth** [1, 10, 16]. The page's design shows the quick figure as "first estimate" and always solves whole after it. By the note's rule 21 of 43 asks wait, and waiting for quick and then whole takes 1727 s against 1851 s for whole solves alone. With nothing asked the answer is "not sure" in 4 of 4 houses. Should go, or skip the whole solve when sure. Proven: the designer's rows, and a run.
4. **The answer to a wish asks the other way round** [15]. Everyone who turns the thermostat. The plan in hand holds the wish, the solve is without it; no row does that, and all of the error lands in the price. Proven by text; a run is under way.
5. **The money promise is in the figure the page refuses** [3]. "Within 2.7 a day" is predicted plus deferred cost of each plan; the page shows `settled_apart` against a quick `now`. Should be given in that figure. Proven by text.
6. **The plan is cut in two places** [2]: by the solver here, by `whatif.cut` in the page's design. Cut twice it is late by the same steps again. One owner. Proven by text.
7. **Not measured for what its users ask** [5, 13]: none of the page's six sliders alone, no hot-water ask, no priced start or stop; the hot-water wish's price (0 to 2 a day in most houses), handed to this group by its design, is not in the note. The rule reads heat bought for rooms only. Proven by the rows.
8. **Two of the group's four findings stay open** [12]: #5433, #5435 "not helped". Needs a change, a group that takes them, or a ruling (`decision: orchestrator`).
9. **"60 times its last length" is a second owner of when background work runs** [8], beside `slow`, `Turn`, `took`, `too_slow`, `tile_status`, `STEADY_REFRESH_HOURS`. Should say which go. Proven by reading `solve_gate.py`, `price_tiles.py`.
10. **Roster carries missing** [17]: six and 24 hours side by side; which part takes the time per kind; budgets and score; the list of kinds.
11. `SolveInputs.plan` lacks the valve schedule the shape reads, and lists the hot water nobody reads [7].
12. **Simpler shape** [14]: one start, as ADR-R13-007 has it; the best usual start only where the plan stood still although the ask binds. The second descent gives the same objective in most kinds at 1.1 to 7 times the time.
13. Notes: order without R13-SEAM-SOLVE-RECORD [18]; 9.9 s in a kind said to hold 9 s [19]; the whole solve after a quick one starts from today's plan again [20].

## Followed and found right
- The rows reproduce the 2.7 (two zones, tank 200 l, "later": 2.73) and the rule's halves.
- Today's warm start, uncut, is dead weight: the whole solve gives exactly the plan it gives without it, 15 and 60 minutes on, in two houses.
- With nothing asked, three of four houses get today's plan back; the fourth moves by 0.10 settled.
- The five test files named for the old field are all that set or read it. After its starts a quick solve runs the whole solve's own code (`quick.patch`).
- Times below 9 s: one zone, two zones, tank 200 l, in all asks run.

## Unread
The frozen text and its tables (not there yet); the room ceilings' extra solves in their own design; R13-SEAM-SPEED's build after 9a5637f84f; the finders' harnesses of the four findings.
Left: run the wish taken away and the six sliders in light houses, read the next head, mark each point settled or open, give the verdict if it freezes.
