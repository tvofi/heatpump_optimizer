# design/r13-quick-solve: an answer from the plan in hand, and when it is not sure (R13-QUICK-SOLVE)

Findings #5433, #5435, #5438, #5503; ADR-R13-007. Base: design/r13-speed at 8b92cfbe50e8 (its `round2.patch` on 7cff53f5ae), not merged. Prototype: `prototype/quick.patch` on top of it.
Every time here is CPU for a **full day of 96 quarters**, in seconds on a Pi 4 (CPU over `reference_solve` times 0.115 s, good to about 10 %). The two small-tank rows of `tests/stress.py` are six-hour days, about 1/18 of a day; no limit is read on them.

## In short

- **A quick solve takes a fifth to a half of a whole one.** It starts from today's plan and from the one usual start that scores best under the new wish.
- **Its money is right within 2.7 kr a day** in the 31 asks where it could be compared, if the page shows the settled figure. The plain cost can be off by 7.
- **It says when it is not sure**, from its own figures, and the page then waits for the whole solve.
- **The 9 s aim holds without a small tank behind a valve, not with one.**
- **A quick solve meets nobody's 60 s goal for the whole solve.** The table keeps the two apart.

## Shape

1. **The plan in hand is an input.** `SolveInputs.plan`: its heating, its hot water and the instant it starts. `SolvePipeline` and `async_simulate` fill it from the plan the coordinator holds. The solver cuts it to its own first step. The private attribute `_prev_shipped_plan`, set from outside and never cut, goes.
2. **`SolveInputs.quick`** says which solve it is. One function gives the starts of both: the whole solve takes the plan and every usual start, as today; the quick one takes the plan and one usual start.
3. **Which one:** all usual starts and the all-off plan are scored under the new wish in one batch, and the best is kept. No list of houses, no second set of starts.
4. **The rest of the path is the same code.** The step that moves heat between zones stays. A solve after a changed bound (a released pin, a full tank) goes on from the solve before it. A valve the plan sets keeps the targets that follow from today's plan, so no second solve for them. A priced stop gets one descent, not three.
5. **The result says `sure` or not** (below). It is a field of the result, set by the solver, read by the page. Nobody works it out again.
6. **Who uses it:** the what-if page, the answer to a wish, the room ceilings, the price tiles and the fuse question. The plan that runs the pump is always a whole solve.
7. **Background solves take their turn by what they cost.** `solve_gate` holds the measured seconds of each. One may start when 60 times its last length has passed since a background solve ended: one minute of work an hour. That replaces "one after each main solve" (#5503).

| fact | owner |
|---|---|
| the plan in hand, and its instant | `SolveInputs.plan` |
| the starts of a solve | one function in `optimizer.py` |
| whether an answer is sure | the solver's result |
| when a background solve may run | `solve_gate.admit_background` |

**Deleted:** `_prev_shipped_plan` and its setter; the cold what-if solve.

## When the answer is not sure

The rule reads only what the solve has in its hands, so it is the same in every kind of house:

- **The plan did not move:** heat bought within 2 % of today's plan and the coldest room within 0.1 K.
- **The starts disagree:** two descents end within 3 % of the best score, but buy amounts of heat more than 5 % apart. The answer then hangs on where the search began.
- **The wish is not met:** a room stays under the floor asked for. Not tried in the prototype.

Tried on 31 asks in nine kinds of house: 16 would wait, 15 would be called sure. Of the sure ones two are off by more than 0.3 K in the coldest room (0.32 and 0.34 K), none by more than 1.2 kr a day. Of those that wait, 14 were right all the same. HEAVY

The limits were set after seeing some of these asks. The builder tests them on the kinds not run here, and may only tighten them.

## Every kind, quick and whole apart

TABLE

**What would lower the kinds above 60 s next:** fewer sub-steps for a small tank moves plans and is refused (ADR-R13-007). Left are the second source's own steps folded into the sub-step, which the speed design did not try, and the wood coil's pricing rounds.

**Not run, for the builder's list:** NOTRUN

## What a person sees when they ask "what if"

OWNERPAGE

## Under a budget, and threads

- A quick solve gets 0.41 to 0.67 of a whole solve's work done per second, because fewer starts share a batch. A budget from the whole solve's pace would be twice too long. So a quick solve's budget is **two fifths** of the whole one's, and its own speed is never stored in `Pace`. Not tried on a shortened solve.
- Starts side by side must be held to one BLAS thread in the quick solve as in the whole one. All figures here are with one.

## Findings

- **#5503:** the tiles' solves become quick ones and wait their turn by cost. The finder's 177 s cycle was 116 without tiles; the main solve alone stays above 60 there. Not run again.
- **#5438:** REPAIR
- **#5435, #5433:** not helped. They are about the whole solve; its later pricing rounds already start from the plan before them.

## Evidence, by file

Failing first: (1) `tests/stress.py`: one full-day row per kind of house for the quick solve and one for the whole, apart. Under the limit it may not rise above it; over it, a listed figure may only fall. (2) `tests/features_plan.py`: the second-source house asked for 2.5 K less is not called sure while its plan stands still. (3) the same file: a plan an hour old is cut by four steps before it is a start. (4) `tests/features_cycle.py`: two background solves of 60 s do not run within the same hour.
Null control: no wish gives today's plan back, at no cost, in every kind. A quick solve never replaces the plan in force.
Mutation targets: the cut off by one step; the worst start kept for the best; each half of the rule dropped; the budget's two fifths.
Pins that change by name: `tests/guard_pins.py`, `tests/features_cycle.py`, `tests/features.py`, `tests/optimality.py` and `tests/stress.py` set or read `_prev_shipped_plan`.

## Order, updates, neighbours

After R13-SEAM-SPEED and R13-HOT-WATER-STEP. When their heads change, read again: `_solve_space_only`, `_solve_space`, `_lowest_arm`, `run_together`, and the table's times. R13-WHAT-IF-PAGE shows `sure`. **A home updating from v12.0.0:** nothing new is stored. After a restart there is no plan in hand, and a what-if answers `no_plan` until the first one, as today.
Not measured: the held-start pair behind the monthly figure, a shortened quick solve, a real Pi.
