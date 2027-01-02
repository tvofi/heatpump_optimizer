# design/r13-quick-solve: an answer from the plan in hand, and when it is not sure (R13-QUICK-SOLVE)

Findings #5433, #5435, #5438, #5503; ADR-R13-007. Base: design/r13-speed at 8b92cfbe50e8 (its `round2.patch` on 7cff53f5ae), not merged. Prototype: `prototype/quick.patch` on top of it; every solve is in `prototype/solves.jsonl`, and `prototype/table.py` makes the table from it.
Every time is CPU for a **full day of 96 quarters**, in seconds on a Pi 4 (CPU over `reference_solve` times 0.115 s, good to about 10 %). The two small-tank rows of `tests/stress.py` are six-hour days, about 1/18 of a day; no limit is read on them.

## In short

- **A quick solve takes about half of a whole one**; a fifth at best, and in one ask as long. It starts from today's plan and from the one usual start that scores best under the new wish.
- **Its money is right within 2.7 kr a day** in 58 asks with a settled figure, in the homes of the table. In 17 other homes one answer was off by 12.9 kr (second source, 750 l), and the rule held it back. The plain cost was off by up to 22 kr, so the page shows the settled one.
- **It says when it is not sure**, from its own figures: 44 of 77 asks, and 35 of 70 on new ones. Of those it calls sure, 6 of 68 are off by more than 5 % or 0.3 K. The whole solve always follows and replaces the estimate; not sure means no figure is shown until then.
- **Without a small tank behind a valve it stays near 9 s** (9.9 at most). Nine kinds with a small or joined tank pass 60 s even quick.
- **The 60 s goal for the whole solve is not met by this.** The table keeps the two apart.

## Shape

1. **The plan in hand is an input.** `SolveInputs.plan`: its heating and its valve targets (both read by the starts) and the instant it starts (read by the cut). Hot water is not a field until something reads it. `SolvePipeline` and `async_simulate` hand it over uncut; **only the solver cuts it**, to its own first step. The page design's own `cut` goes. The private `_prev_shipped_plan`, set from outside and never cut, goes.
2. **The cut is its own commit**, for it changes the whole solve too, in every home. The live reviewer measured it an hour on: two zones 1.25 kr a day better settled, one zone with radiators the same; 15 minutes on, no difference. The uncut plan gave what no plan gives. The builder shows plan, money and time over the kinds before that commit is handed in.
3. **`SolveInputs.quick`** says which solve it is. One function gives the starts of both: the whole solve takes the plan and every usual start, as today; the quick one takes the plan and the one usual start (all-off included) that scores best under the new wish, scored in one batch. No list of houses.
4. **The rest of the path is the same code.** The step that moves heat between zones stays. A valve the plan sets keeps the targets that follow from today's plan. A priced stop gets one descent, not three (not measured).
5. **The result says `sure` or not.** The solver sets it. The page shows the figure as "estimate" when sure and "not sure yet" when not; **the whole solve follows either way**, and takes the quick answer as its plan in hand. The page design has no reader for this yet and must get one.
6. **Who uses it:** the what-if page only. The answer to a wish asks the other way round, with the wish already in the plan, and the live reviewer measured a quick solve there saying "costs nothing" in three homes of four (0.00 against 3.21 kr plain with two zones). It takes a whole solve, or the plan that ran before the wish. The plan that runs the pump is always a whole solve. **The price tiles and the fuse question stay whole:** the live reviewer measured their held-start pair wrong by 9 to 25 % when quick (179 kr a month read as 224 with two zones). So do the room ceilings, and the price of a hot-water wish until it is measured: it is 0 to 9 kr, close to the error here.
7. **`solve_gate` keeps its present rule for background solves.** An earlier text of this note had a second one; it is withdrawn.

| fact | owner |
|---|---|
| the plan in hand, and its instant | `SolveInputs.plan` |
| the starts of a solve | one function in `optimizer.py` |
| whether an answer is sure | the solver's result |
| when a background solve may run | `solve_gate`, unchanged |

**Deleted:** `_prev_shipped_plan` and its setter; the cold what-if solve; the page's `cut`.

## When the answer is not sure

Three signs, the same in every kind of house:

- **The plan did not move:** electricity bought within 2 % of today's plan, and the coldest room within 0.1 K. The prototype counts room heat only; the builder counts hot water too.
- **The starts disagree:** two descents end within 3 % of the best score, but buy amounts more than 5 % apart (the prototype compares every descent of the solve, and caps the 3 % at a score of 150). The answer then hangs on where the search began.
- **The wish is not met:** a room stays under the floor asked for. Not tried in the prototype.

Tried on 77 asks in 21 kinds: **44 would wait, 33 would be called sure.** Of the 44, 33 were right all the same: a target one degree up often changes nothing in the plan, and the rule cannot tell that from a search that got stuck. Of the 33 sure ones, **four are off** by more than 5 % of the day or 0.3 K:

- one tank with hot water 35 l, and three zones 35 l: the coldest room by 0.32 and 0.34 K, money by 1.0 and 0.3 kr;
- the second source asked for 2.5 K less: 31 kWh bought where the whole solve buys 22, room 0.34 K, plain cost 1.8 kr;
- two tanks of 10 l: plain cost 7.4 kr of 47, though its score is better than the whole solve's. Settled figure not compared.

So the rule lowers the risk and does not remove it. Where the second source stood still when asked for 22 degrees, and the plain cost was 22 kr wrong, the rule caught it. With nothing asked the rule is not applied: a plan that stands still is then right.

**On asks the limits had not seen** (17 more homes, and four new asks in two known ones; 70 asks, limits unchanged): 35 would wait, 30 of them right all the same. **Of the 35 sure ones 2 are off**: one zone at a flat price, 0.35 K and 1.1 kr; two zones asked for hotter water, 0.35 K and 0.3 kr. The one large miss, 12.9 kr with a second source and a 750 l tank, was held back. So the rule errs about as often on new homes as on the old ones, 2 in 35 against 4 in 33.

**A cheaper form, tried on the same rows and not chosen:** the second descent only when the first left the plan where it was, and "not sure" only when the two then disagree (the live reviewer's proposal). It waits in 3 of 75 asks instead of 44, and takes 13 % less time. But 15 answers are then off by more than 5 % or 0.3 K and look sure, against 4. The rule that an answer must never mislead decides.

**As a difference from today** (118 asks, 29 kinds; quick minus quick with nothing asked, against whole minus today): off by 0.1 kr in the middle case. In four asks the sign was wrong by more than 0.3 kr each way, so a small difference must not be shown as a gain or a loss. Which of these four the rule holds back was checked for the second source only.

## Budget, threads, findings

- A quick solve gets through 0.41 to 0.67 of a whole solve's work per second, because fewer starts share a batch. So its budget is **two fifths** of the whole one's, and its speed is never stored in `Pace`. Not tried on a shortened solve.
- Starts side by side are held to one BLAS thread, as in the whole solve. All figures here are with one.
- **#5438:** a repair of a full solve starts only from the plan that broke the limit, tightened. The finder's harness (`unreached_solves.py --perturb cap_repair_35l`) at both ends: 47 gradients and 63 s before, 25 and 44 s after. The score is 0.05 worse of 45, the plain cost 0.5 kr of 23 higher.
- **#5503:** not helped by a quick solve, since the tiles stay whole. By reading, the two degree tiles need no solve at all (`whatif.reference_cost`); that change is not measured. `decision: orchestrator`: which group takes it.
- **#5433, #5435:** not helped. They are about the whole solve, whose later pricing rounds already start from the plan before them. The cut of point 2 may save descents there; not measured. `decision: orchestrator`: they belong with R13-SEAM-SPEED.

## Evidence, by file

Failing first: (1) `tests/stress.py`: one full-day row per kind for the quick solve and one for the whole, apart; a listed figure above the limit may only fall. (2) `tests/features_plan.py`: the second-source house asked for 22 degrees stands still and is not called sure. (3) the same file: a plan an hour old is cut by four steps before it is a start. (4) `tests/features_plan.py`: a plan handed over by the page is cut once, not twice.
Null control, run in 30 kinds: with nothing asked, the quick solve gives today's plan back within 0.2 in score and 0.2 kr a day, mostly exactly. In one kind it is 0.06 worse, in eight a little better. The builder keeps it as a test.
Mutation targets: the cut off by one step; the worst start kept for the best; each sign of the rule dropped; the two fifths.
Set or read `_prev_shipped_plan`, so change by name: `tests/guard_pins.py`, `tests/features_cycle.py`, `tests/features.py`, `tests/optimality.py`, `tests/stress.py`.

## Order, updates, what is open

After R13-SEAM-SOLVE-RECORD, R13-SEAM-SPEED and R13-HOT-WATER-STEP. When their heads change, read again what `SolvePipeline` hands over, `_solve_space_only`, `_solve_space`, `_lowest_arm`, `run_together` and the table's times. R13-WHAT-IF-PAGE shows `sure`.
**A home updating from v12.0.0:** nothing new is stored. After a restart there is no plan in hand, and a what-if answers `no_plan` until the first one, as today.
**To lower the nine quick times above 60 s:** drop the second descent once it falls behind the first (not tried). For them and the whole solve alike: fold the second source's own steps into the sub-step, and the wood coil's pricing rounds. Fewer sub-steps for a small tank move plans and are refused (ADR-R13-007).
**No row in the table, for the builder's list:** one tank 20, 60 and 100 l; one zone with 35 l; hot water with 10 and 100 l; two tanks 35, 60 and 200 l and with three zones; joined tanks 200 and 750 l; wood coil with stops; slab shunt; upper floor valved and slab direct; four-way valve; COP map 10 l and with two tanks; bent emitters; second source 60 l; pump on or off only. Also not done: the same home with six and with 24 hours side by side; which part of the whole solve takes the time in each kind; the structure budgets and the architecture score. Also not measured: the page's sliders for the cost of a start, strictness at night and highest charge; the page's own money figure (`settled_apart`); a real Pi.

## What a person sees when they ask "what if"

Quick answer on a Pi 4. "Off by" is the largest difference from the whole solve: settled money a day, and the coldest room.

| home | quick answer | whole solve | off by |
|---|---|---|---|
| floor heating or radiators, no tank; one or two zones | 1 to 2 s | up to 4 s | 1.3 kr, 0.3 degrees |
| the same with a 200 to 300 l tank; with a wood tank; with a combi store; three zones with hot water | 2 to 10 s | 7 to 18 s | 2.7 kr, 0.5 degrees |
| a small tank (35 l) behind a valve, one heat source | 12 to 76 s | 31 to 121 s | 1.6 kr, 0.5 degrees |
| two separate tanks of 100 l | 18 to 56 s | 27 to 80 s | money not compared, under 0.1 degrees |
| one or two tanks of 10 l behind a valve | 58 to 261 s | 104 to 660 s | money not compared, under 0.1 degrees |
| joined tanks of 35 or 100 l behind valves | 112 to 229 s | 220 to 395 s | money not compared, under 0.1 degrees |
| a second heat source with a small tank | 78 to 99 s | 128 to 318 s | money not compared, 1.5 degrees (that answer said "not sure yet") |

- **Always:** the whole solve follows and replaces what is shown. The wait for it is both times together.
- **Sure:** until then the page shows the cost and the temperature, marked as an estimate.
- **Not sure:** the page says "not sure yet, working it out" and shows no figure. That was four answers in seven here.
- **Right after a restart** there is no plan to start from, and the page says so, as today.

**Decided** by the coordinator in the owner's place, for the owner to confirm: a figure at once, marked "estimate" and replaced by the full answer; "not sure yet" in four of seven asks is accepted at first; quick answers also in the nine kinds above 60 s, with the expected time shown.

## Table: every kind, quick and whole apart

These are the kinds the limits were set on. Asks: target one degree up; 2.5 K down; 22 degrees as a floor for four hours; the plan in hand one hour old. "Score lost" is against the whole solve; the score is about the day's cost in kr plus discomfort. Bold passes 60 s quick.

| kind | asks | quick, s | whole, s | worst score lost | would wait |
|---|---|---|---|---|---|
| one zone, floor, tank 300 l (plan only) | 4 | 0.5 to 1.0 | 1.0 to 1.9 | 0.00 | - |
| one zone, floor | 4 | 0.4 to 1.3 | 0.5 to 1.9 | 0.03 | 1 |
| one zone, radiators | 4 | 1.0 to 1.3 | 2.1 to 2.7 | 0.43 | 3 |
| two zones | 4 | 1.1 to 1.8 | 2.2 to 3.7 | 0.23 | 2 |
| one zone, radiators, tank 200 l | 4 | 3.5 to 4.5 | 6.7 to 10 | 0.00 | 2 |
| combi store, layered 300 l | 4 | 4.0 to 4.9 | 7.8 to 14 | 1.71 | 4 |
| two zones, tank 200 l | 4 | 3.0 to 5.4 | 9.2 to 12 | 1.65 | 2 |
| three zones, hot water, no small tank | 4 | 2.3 to 5.7 | 6.6 to 8.1 | 0.65 | 3 |
| two zones, tank 300 l, wood tank | 4 | 3.8 to 9.9 | 13 to 18 | 1.44 | 3 |
| one tank, hot water 35 l | 4 | 12 to 14 | 31 to 35 | 1.28 | 2 |
| valve set by the plan 35 l | 2 | 24 to 33 | 39 to 56 | 0.00 | 1 |
| one tank 35 l | 4 | 18 to 34 | 40 to 56 | 0.16 | 2 |
| two tanks 100 l | 4 | 18 to 56 | 27 to 80 | 0.25 | 2 |
| three zones 35 l | 4 | **34 to 69** | 63 to 104 | 0.15 | 1 |
| wood coil 35 l | 4 | **38 to 72** | 79 to 121 | 0.96 | 3 |
| two tanks, hot water 35 l | 3 | **20 to 74** | 74 to 108 | 1.17 | 2 |
| COP map 35 l | 4 | **30 to 76** | 75 to 116 | 0.02 | 2 |
| second source 35 l | 4 | **78 to 99** | 128 to 318 | 1.86 | 3 |
| joined tanks 100 l | 1 | **112** | 220 | 0.00 | 1 |
| one tank 10 l | 4 | **58 to 119** | 104 to 177 | 0.10 | 2 |
| joined tanks 35 l | 3 | **140 to 229** | 355 to 395 | 0.11 | 2 |
| two tanks 10 l | 4 | **167 to 261** | 396 to 660 | 0.50 | 1 |

"Plan only" was measured without the second start, so the design's own time is longer there. The second start about doubles the quick time in the heavy kinds. It is there because without it the second source lost 14.9 in score and was 2.1 K off; with it, 1.9 and 1.5 K (an answer the rule holds back).
