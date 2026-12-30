Design review: revise ed4b7e498a13fed5646e0c23c9915923cfd92c78 architecture-unsound

Group R13-PLAN-one-date. Read at ed4b7e498a13fed5646e0c23c9915923cfd92c78, base dfbf802919299ce411797f86236c64797bddbb83. Two rounds are two, whatever the number of points.
The idea holds: part 2 is the best rule in the middle of both rounds. The facts it is fed, the carry refusal and the end of a round need another pass.

## Revise points

1. **The carry refusal can stay on until the round closes** (`architecture-unsound`; design.md, "No date"; one_date.py `reasons`). Round 10 was tagged with 61 unmarked carries on closed groups, so the refusal was on at all 20 points of its last five days. The text still promises a next attempt in 6 h. Wanted: a refusal that can lift, with a table for it (section 4 has a measured candidate).
   Carry: R13-PLAN-one-date (item carry-refusal)
2. **"Groups not checked" has no end date and no test** (`architecture-unsound`; design.md, "Two have no marker"). `resume.checked` holds a main SHA, but the note never says when that SHA is too old, so a group checked once stays checked. It is also the only listed refusal that could have fired on 29 December (section 4). Wanted: the age or the event that ends a check, and a self-test case for it.
   Carry: R13-PLAN-one-date (item checked-expiry)
3. **The closing rate counts exits that are not closing work** (`architecture-unsound`; one_date.py `rate`, extract.py `gone`). Of the 80 exits at 30 December 18:00 UTC, 26 are one roster commit (5d6f3f166d) that moved groups to round 13, and 33 are "done" records written within ten minutes on 29 December (21:02 and 21:12). Without the 26, the queue goes from 17 h to 31 h; the date stays only because the chain (71 h) is longer. Wanted: a move out of the round shrinks the list but does not raise the rate.
   Carry: R13-PLAN-one-date (item exits-that-close)
4. **A false reason is printed** (`harness`; one_date.py `date_of`). When as much came in as went out, part 2 has no value and the text says "nothing went out over 72 hours". At 28 December 00:00 UTC, 52 came in and 52 went out. Eight points in the three rounds have this tie. The self-test stops at 29 against 30 and misses it. Wanted: refuse at `in72 >= out72` under the inflow reason, with 30 against 30 as a case.
   Carry: R13-PLAN-one-date (item tie-reason)
5. **main's success rate would be old, and nothing notices** (`architecture-unsound`; design.md, `closing_facts`). The note reads a 72 h figure from `tools/plan/durations.json`, which only a hand-run `--measure-ci` writes; its last commit is from 11 November. The back-test used fresh runs at each point. Wanted: keep the 3 h and drop the run term, or refuse on the figure's age. Dropping it costs one or two of round 11's 28 middle points (section 6).
   Carry: R13-PLAN-one-date (item main-ok-age)
6. **The evidence plan does not test the fact reader** (`harness`; design.md, Evidence plan 2). Running the production function on `points.json` skips `closing_facts`. In and out counts depend on how often the roster is read: hourly gives 63 in and 53 out at 3 November 00:00 UTC, every commit gives 109 and 99. Part 2 is not affected, because in minus out is always the change in the open count (true at every point of the three rounds). Wanted: part 2 written as the fall of the open count over 72 h, and a fixture that runs `closing_facts` on a small roster history.
   Carry: R13-PLAN-one-date (item fact-reader)
7. **A sibling site is missing** (`class-open`; design.md, Sibling sites). `dev/governance/decisions/0018-objective-function.md` defines the `closure_slip` term, which the note moves to D1. A series that has days with no date needs its definition changed there, and that file is policy. `plan_page.py:1470` (the "projected programme close" tile), `plan_page.py:1406` (closure with pauses) and `replan.py:4964` (prints `expected_arrivals`) also need a named fate; the note says only "header, stamp line and next-round pane".
   Carry: R13-PLAN-one-date (item sibling-sites)

## Decisions, not revise points

- decision: owner. Part 2 alone, or the later of both? Part 2 alone is as good or better in every cell of the tables (section 6). The brief asked for two parts.
  Carry: R13-PLAN-one-date (item one-part)
- decision: owner. The brief lists seven refusals. "Fewer than five batches" and "passed twice" fired at none of the 217 points of rounds 10 and 11. Keep or drop?
  Carry: R13-PLAN-one-date (item idle-refusals)

## The six questions

**1. Do the tables reproduce, and are the points right?** `--self-test` passes (13 cases) and `--test` prints tables.txt line for line. I read every roster commit with my own reader and compared ten evenly spaced points of each round.

| fact | points that agree, of 20 |
|---|---|
| open groups, longest chain, unmarked carries, merges, lead, main's success rate | 20 |
| groups in and out over 72 h | 9 |

The 11 differences come from the hourly sampling, which the design names as a limit, and always leave in minus out unchanged. `repair` was not recomputed.

**2. Is it better where it matters, and what should the end use?** In the middle, yes: 126 h against 320 h and 109 h against 321 h. In the last five days, no. The end should show **the list of open batches**, and beside it a range, not one date. Switching to the simple rule fails, because the roster cannot tell the end from the middle: the simple rule's hours went down to 39 (round 10) and 22 (round 11) in the middle, and were up to 52 and 61 in the last five days.

Switch to the simple rule once it says this many hours or fewer (factor from the other round; miss, share held):

| switch at | r10 middle | r10 last 5 d | r11 middle | r11 last 5 d |
|---|---|---|---|---|
| never | 126 h, 0.76 | 166 h, 1.00 | 109 h, 0.73 | 37 h, 1.00 |
| 24 h | 126 h, 0.80 | 166 h, 0.92 | 125 h, 0.75 | 18 h, 0.85 |
| 36 h | 126 h, 1.00 | 34 h, 0.82 | 136 h, 0.67 | 20 h, 0.85 |
| 48 h | 121 h, 1.00 | 22 h, 0.94 | 170 h, 0.53 | 22 h, 0.85 |

The range needs no new constant: from the simple rule's date to D2. In the last five days it held the true close at 11 of 13 points (round 10) and 16 of 20 (round 11); all six misses closed before the range began. In the middle it held 0.76 and 0.75. D2's factor 1.65 is in sample here.

**3. What is fitted on what?** Table H is labelled in sample, correctly. Table D is called the cross-round test, but only its span factor is crossed. The 0.1 floor, and the choice of part 2 with its chain and repair terms, were made with both rounds in view. The floor matters little: at 0.05, 0.2 or 0.33, round 11's middle share is 0.71, 0.68 and 0.68, one point of 28. That point crosses the 0.70 line. Only round 10 to round 11 runs forward in time. Round 10's 15 dated points lie in three short stretches (26 October, 28 to 31 October, 4 November). RESULT.md of the design should say the same beside 0.73 and 0.82.
Carry: R13-PLAN-one-date (item table-d-label)

The note's "161 h against 121 h, 338 h against 57 h" is right for middle points (I get the same), but no table prints it; table G covers all points and shows 166/121 and 338/46.
Carry: R13-PLAN-one-date (item table-g-middle)

**4. Which refusals cost most, and what did they save?** The carry refusal. Points where part 2 has a value and only this refusal applies:

| round | dates lost to carry alone | of these, off by more than 120 h | dates kept | of these, off by more than 120 h |
|---|---|---|---|---|
| 10 | 46 | 26 | 15 | 8 |
| 11 | 25 | 22 | 45 | 6 |

In round 11 it removed mostly bad dates; in round 10 it removed good and bad alike. Also, 39 of round 10's 92 carry refusals fall before 31 October 15:32 UTC, when the mark that lifts them was added. "Stale" alone cost 7 dates, all in round 11. "Inflow" costs none, because part 2 has no value there.

What fires on 28 to 30 December, at the eight points from 28 December 12:00:

| points (UTC) | simple rule says | designed rule | refusal |
|---|---|---|---|
| 28 Dec 12:00, 18:00 | 3 January | none | inflow |
| 29 Dec 00:00 to 18:00 | 4, 8, 12, 20 January | 13, 21, 25, 23 January | **none** |
| 30 Dec 00:00 to 18:00 | 31 December to 1 January | 8, 6, 3, 2 January if not refused | carry |

I could not check the wrong dates themselves. The refs searched (#3394, the round 12 roster branch, RULINGS.md, HANDOVER.md, five dispatch refs) record no closing date shown on those days, and the round is still open. The table shows what the rules say at those points, not which shown date was wrong. 28 December 00:00 is the tie of revise point 4; 06:00 is refused for inflow and age.

Smallest set I propose:
- **inflow**, with the tie included;
- **stale**, 6 h;
- **carry, only while a group with unmarked carries is less than 24 h old as such**. The 24 h was chosen with all three rounds in view.
- **not checked**, once it has an end date: nothing else refuses on 29 December.

The first three refuse all points of 28 and 30 December and give more dates:

| | r10 middle | r10 last 5 d | r11 middle | r11 last 5 d |
|---|---|---|---|---|
| as designed: dated, miss | 15, 121 h | 0 | 28, 66 h | 17, 30 h |
| smallest set, part 2: dated, miss | 21, 106 h | 9, 81 h | 53, 136 h | 17, 22 h |
| its share held at 1.65 (in sample) | 0.86 | 1.00 | 0.75 | 1.00 |
| its share held, factor from the other round | 0.86 | 1.00 | **0.49** | 1.00 |

The 0.49 is below the 0.70 needed, so this is a candidate for the designer to table, not a proven rule. Counting groups with unmarked carries as open work instead of refusing is worse: round 10's middle held 0.33.
Carry: R13-PLAN-one-date (item smallest-refusals)

**5. The one unmarked carry on 30 December.** There is not one. At 18:00 UTC (roster 1ae00e7c83) there are **51 unmarked carries on 17 groups**, all at stage done. The text says "a closed group has an unmarked carry" whatever the count. Numbers are the carry's index in the group:

| group | carries | group | carries |
|---|---|---|---|
| R12-TEXT-docs-setup | 0-6 | R12-SIMPLIFY-P16 | 0 |
| R12-TEXT-docs-mechanics | 0-7 | R12-OWNER-EMITTER-P2 | 0 |
| R12-MOVE-M4-OPTIONS-SCHEMA | 0-2 | R12-OWNER-EMITTER-P3 | 0-1 |
| R12-MOVE-M6-SOLVE-FRAME | 0 | R12-OWNER-COMBI-LAYERED-P0 | 0-2 |
| R12-MOVE-M7-STORE-SCHEMA | 0 | R12-ONE-ENGINE-P2 | 0-1 |
| R12-MOVE-M8-LEARNER-STATE | 0 | R12-OWNER-CIRCULATION-PLANNING | 0 |
| R12-OWNER-EMITTER-CONDUCTANCE | 0-6 | R12-OWNER-NIGHT-MINIMUM | 0 |
| R12-OWNER-SLOW-DEVICE-FALLBACK | 0-4 | R12-OWNER-LEARNED-EDITS | 0 |
| R12-OWNER-CARD-MODULES | 0-5 | | |

The refusal text should give the count and name the groups.
Carry: R13-PLAN-one-date (item name-the-carries)

**6. What could go?** Each part removed from part 2, with the designed refusals and the factor from the other round:

| removed | r10 middle (15) | r11 middle (28) | r11 last 5 d (17) |
|---|---|---|---|
| nothing, later of both | 121 h, 0.73 | 66 h, 0.71 | 30 h, 1.00 |
| part 1 | 121 h, 0.73 | 66 h, 0.71 | 22 h, 1.00 |
| part 1, failed runs on main | 121 h, 0.80 | 68 h, 0.64 | 22 h, 1.00 |
| part 1, repair rate | 121 h, 0.80 | 70 h, 0.64 | 19 h, 1.00 |
| part 1, chain | 121 h, 0.80 | 85 h, 0.54 | 18 h, 1.00 |

Part 1 goes at no cost, and with it the "two parts differ" text; the range of section 2 replaces that. "Few" and "passed twice" also change no table. The chain earns its place. The failed-run and repair terms are worth two points of 28 each, in one round.

## Other checks

- Seam: `tools/plan/replan.py` as the one producer fits the tree. It already reads git, `--measure-ci` exists, and `stamp.py` reads no plan today. `resume.checked` and `closure_audit` do not exist yet, as the note says.
- Sibling designs: the notes on the other open `design/r13-*` refs name none of the five hot files. Their code diffs were not read.
- Not run: archscore, the structure ratchet, the gate. No production code changes here.
- Seat token count: not reported by the harness.

Files: `check/` holds the scripts behind every figure above. `facts.py <round> <roster ref>` first, then `an.py`, `an2.py` and `an3.py`, from a full clone, with the design's checkout as `wt-review` in the home folder.
