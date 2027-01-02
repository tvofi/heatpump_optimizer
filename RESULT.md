Done
Design review: revise 36f520844f9d8ce816ba9de266c50a15032f9581 product-tradeoff-regression
Group R13-QUICK-SOLVE, `design.md` on design/r13-quick-solve. Numbers in brackets are the points of FOUND.md beside this file, each with its fix. The note froze before the objections reached origin: none is answered in it.

## To settle before approval, by weight
1. **Holding the figure back until the solver is "sure" gains nobody time** (Shape 4, "When the answer is not sure", the owner's page) [1, 10, 24, 25]. Everyone who asks "what if". Over the note's own 77 asks a figure that stands comes after 6958 s in all, against 7077 s when the page solves whole at once, as today; in 44 of them the person waits longer than today. The page's design takes every answer as a difference to the present settings solved quick: the ask with nothing asked, which this rule held back in 4 of 4 houses run, so that page would never show a quick figure. Wanted: no `sure`; the quick figure at once as "first estimate", the whole one after it, as `design/r13-what-if-page` points 2, 3 and 5 have it. Proven by the rows, by a run and by both texts.
2. **A turn of the thermostat reads as free** (Shape 5, "the answer to a wish") [15, 21, 27]. That answer is asked without the wish from the plan that holds it, which no row tries. Run: "a degree warmer" costs 3.21 a day whole and 0.00 quick in two zones, 0.00 in three of four houses. And under Shape 6 the person waits for it behind a tile, up to 60 times its length. Wanted: the price from the plan that ran before the turn, or a whole solve; a person's ask never under the background rule.
3. **Cap tile and fuse question on quick solves** (Shape 5) [4, 9]. Every home with either. Their figure is the difference of two held-start solves times a month: quick it reads 224.0 for 179.4, 95.8 for 106.1, 39.5 for 43.2. Wanted: they stay whole; the degree tiles need no solve at all. Proven by a run in three houses.
4. **The whole solve changes in every home, under the words "as today"** (Shape 1 and 2) [6, 11]. The cut moves whole plans: one hour on, two zones, settled 80.48 to 79.23. It is for the better, so keep it, as its own commit with its own table over the kinds and a sentence in the note. Proven by a run in two houses.
5. **Two owners, twice** (architecture-unsound) [2, 8]. The plan is cut by the solver here and by `whatif.cut` in the page's design. And "60 times the last one's length" stands beside `slow`, `Turn`, `took`, `too_slow`, `tile_status` and `STEADY_REFRESH_HOURS`, none of which the note deletes. Wanted: one owner each, the other named as gone, in both notes.
6. **The second start buys neither right answers nor time** (Shape 2, last paragraph; ADR-R13-007 "one start") [31; 14 and 26 corrected there]. Over 75 asks of the note's own rows, wrong by its own measure (5 % of the day or 0.3 K): 15 with one start, 15 with two, for 1962 s against 3047 s. What it does is let the rule see more (4 wrong answers called sure instead of 8), and then holding back saves nothing: 6549 s until a figure stands, 6570 s with whole solves alone. Wanted: one descent from the plan in hand, as the ADR has it.
7. **The money promise is in the figure the page refuses** ("In short", the owner's table) [3]. "Within 2.7 a day" is each plan's spend plus its own deferred cost; the page shows `more` against a quick `now`. Wanted: the error of that difference.
8. **Two of the four findings are left, and three finders' harnesses not run** (class-open, harness) [12]: #5433, #5435 "not helped"; #5503 not run. Wanted: a change, or the group that takes them (`decision: orchestrator`).
9. **Not measured for what its users ask** [5, 13, 22]: none of the page's six sliders, no hot-water ask, no priced start or stop, no held valve asked for a floor. The price of a hot-water wish, handed here by its design, is not in the note; run, its plain price changes sign in one house (+0.44 whole, -0.06 quick) and is seven times too high in another.
10. **Roster carries missing** [17]: the same house with six and with 24 hours side by side; per kind which part of the whole solve takes the time; structure budgets and architecture score.

## Notes for the fixer
The null control "within 0.1 of its score" fails already (0.14, to the better) [28]. The first sign was tried on the rooms' heating only, and is written as all electricity [29]. Say what fills the end of a cut plan and how old a plan in hand may be [30]. Order without R13-SEAM-SOLVE-RECORD [18]. The whole solve after a quick one should go on from its answer [20]. `SolveInputs.plan` lists the hot water nobody reads and leaves out what the valve rule reads [7].

## Followed and found right
- The rows give the note's numbers back: 77 asks, 44 held back, the 2.7, the nine kinds above 60 s, 9.9 s at most without a small tank.
- Today's start, uncut, is dead weight: the whole solve gives the same plan with and without it, 15 and 60 minutes on, in two houses.
- The five test files named for the old field are all that set or read it; after its starts a quick solve runs the whole solve's own code.
- The comfort and cap sliders come out the same quick as whole in most of the four light houses run.

## Unread
The finders' harnesses; R13-SEAM-SPEED's build after 9a5637f84f; the room ceilings' extra solves in their own design; the cap repair of #5438 outside its one house.
