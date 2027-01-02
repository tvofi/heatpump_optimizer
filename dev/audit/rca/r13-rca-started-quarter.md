# r13-rca-started-quarter: a quarter that has begun is planned as a whole one (#5065, #5079)

**Cause, shared.** A plan starts at the beginning of the running quarter (`plan_step_start(now)`), and nothing told the planner or the pump control how much of that quarter is left when the plan can act.

- #5065: the planner books hot water in a quarter that is over when the solve is published. The next plan does the same.
- #5079: the quarter still runs, but `duty_switch._kept_leg` compares what is left of it with the shortest run and refuses the switch. The next plan books the running quarter again.

**Process state.** #5065 (a). #5079 (c).
**Countermeasure.** None new: #5540's checks hold both. One line for D16's brief is proposed.

## Reproduction

`dev/audit/harnesses/late_plan_closed_loop.py`, run from the tree to measure, cold tank at minute 5 of the quarter.

| solve, min | minutes under 45 °C, v11.3.2 | v11.3.5 | v12.0.0 | fix, 4989674191 | hot water booked and lost, kWh, v12.0.0 and fix |
|---|---|---|---|---|---|
| 0.3 (null) | not run | not run | 3 | 3 | 0.00 and 0.00 |
| 8 | 31 | 31 | 60 | 13 | 1.25 and 0.00 |
| 14 | not run | not run | 98 | 39 | 2.96 and 0.00 |

Minutes to the first hot water, solve 0.3 min:

| shortest run, min | tank cold at minute | v12.0.0 | fix |
|---|---|---|---|
| 0 (null) | 5 and 8 | 0 and 11 | 0 and 11 |
| 10 | 5 and 8 | 11 and 11 | 6 and 6 |
| 15 | 5 and 8 | 11 and 27 | 11 and 11 |

With no shortest run the two trees are equal, so the refusal is the cause of the second table.

## Which change brought it

- #5065: original. The code starts the plan at the quarter in every release read from v7.1.11 on, and the loss is measured from v11.3.2. An older origin was not bisected.
- #5079: #3869 (`b72e97c8a7`, v10.1.9), where `_kept_leg` and the comparison with the time left begin. #4919 (`63a47e5f97`, v11.1.0) forgave one minute of it.

## Process states

**#5065, (a).** No check existed. D16's oracle builds the solve result itself: "clock at `timestamps[k]` plus an offset". The time a solve takes is never in it. Its step 3 asks that "the write lands in the step its action was cut for", which a plan published too late never reaches. At v12.0.0 no test script lets a solve last: the two that name a solve time check its record. Solve time was known as a cost (`tests/stress.py`), not as a delay.

**#5079, (c).** The rule was designed, tested and worked as written. `tests/features_plan.py`, T1b: "hot water with 4 min left is not written". The check looked at one pass of the control. What the next plan does after a refusal was not asked, so the test held the fault in place.

Found by: a live installation, both; no finder. Owner: D16, step 3.

## Reach

- Heating has the same fault: 1.11 kWh booked and lost with 8-minute solves on v12.0.0, 0.00 at the fix.
- A refused quarter has 0 kW of heating, which the set-point writer read as the ceiling. #5792 repaired it.
- Left by #5540 and named there: the first solve after a start has no estimate, and what-if solves are built without the hold.

## Cost test

Minutes of wall-clock per release. Open from report to fix: 19.6 h and 14.1 h. Chance, an estimate from one escape each: 1 in 82 releases since v7.1.11 and 1 in 62 since v10.1.9. That is 14 and 14 min. One closed-loop cell costs 13 s, 9 min over 42 runs a release. #5540's checks in the gate drive the control and single solves and were not timed apart. Running the whole closed-loop grid in the gate would fail the test.
