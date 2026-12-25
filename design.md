# R12-OWNER-SLOW-DEVICE-FALLBACK: after a timeout the next solve gets a budget of counted work, where that is proven no worse than today

Second round, after the verdict `0310f481e813` on `a3d9d10caa2e`. Read and measured at batch D's solver head 6664c6cbdda3778e01beb44e56353c5b0ec9466f, which holds solver-tank-credit and lockstep merged and whole (the broken merge of the first round is gone). A path without a directory is under `custom_components/heatpump_optimizer/`; a name said to be new is not in the tree. `proto/` holds the spike, the harnesses and every table. No finder harness: owner report (tvofi, the brief): "on a machine that always needs longer no new plan ever comes".

**In short**

- Kept, as the verdict asks: the counted unit, a solver without a clock, the drop order, and no budget at all until a solve has been killed.
- **The lift is now decided by the expected time of a full solve.** One kill costs one shortened plan, then the full solve is back. The first round's rule left such a machine on 330 shortened plans in a week.
- **The 0.4 K of missed hot water is explained and cured** (`proto/cure.patch`, 45 lines). It is a fault of today's full plan as well, so it is a fix of its own, landing first.
- **A shortened plan is put in force only where it was not worse than today in an independent plant.** 112 admitted rows were played: 110 better, 2 the same, none worse, no hot water missed.
- **Five named cases stay as today:** a store that also makes hot water, nearly flat prices, a negative price, a day with nothing to heat, a pump too small for the day. In the plant the plan itself loses there, the full one too where it was tried, so a shortened one may not enter.
- **What this does not solve:** in a refused case a machine that never finishes still gets no new plan, as today. That is 810 of the 1185 rows with a house: 343 of them for the store, the other 467 only on such a day. The store's line reopens when carry osd-1 is cured.

## 1. Shape

**Owner: a new module `work.py`**, pure: no clock, no Home Assistant. It holds the meter, the rule for the next budget and the list of refusals. `optimizer.py`, `dhw_planner.py` and `dhw_charges.py` charge and ask it; `coordinator.py` hands the budget in and the outcome back.

```python
# work.py (new)
class Work: budget; spent; dropped        charge(units); affords(stage, estimate); descents(wanted, n); cap(n)
class Pace(NamedTuple): need; speed; kills; row; waited                       # one per entry, on SolveGate
def budget(pace) -> float | None          def after_solve(pace, was, spent, seconds) -> Pace     def after_timeout(pace, was) -> Pace
def refusal(params, prices, outdoor) -> str                                   # "" or the named reason of section 4
# optimizer.py
SolveLimits.work_budget: float | None = None                                  # an input like any other: recorded, replayed
OptimizationResult.work_budget, .work_spent, .work_dropped
```

```
SolveGate.pace -> budget() + refusal() -> _solve_record -> SolveLimits.work_budget -> worker: optimize() under Work(budget)
  result -> after_solve(spent, solve_time_ms) -> pace            read_reply's timeout, main solve only -> after_timeout -> pace
```

**The unit** is one horizon step of one objective batch (`nfev` times the number of variables). Four tank steps count one unit; one `linprog` call counts one unit per step of the horizon. Between installs a unit's cost still differs widely, so the speed is always the entry's own.

**Invariants.** The solver reads no clock for a decision. `work_budget=None` passes no `maxfun` and refuses no stage: today's plan, bit for bit. Same inputs and budget, same plan. A budget changes how long the solver searches, never a floor, pin, cap or legionella cycle.

## 2. What is dropped, in order

An optional stage starts only if what is left covers what a like stage cost earlier in the same solve; a descent takes at most its share of half of what is left.

| # | dropped | cost |
|---|---|---|
| 1 | cap-repair rounds 2 and 3; round 1 only below a fifth of the budget, and only when a round is really due | heat stays in dear hours |
| 2 | the `_OPERAND` and `_UNPRICED` arms of a branched solve | a slightly dearer plan where a start costs |
| 3 | starts; the best-ranked stay, 40 evaluations each | most of the loss at the smallest budget |
| 4 | evaluations per descent (`maxfun`); a descent that ends on it is recorded in `dropped` | the descent stops early on a complete plan |
| never | the first hot-water build, both passes of `_served_arm`, pin-safety re-solves, the final walk | hot water |

**The minimum is 18750 units, not zero**: at 1 unit a light house went 1.57 K colder. **Refused:** a coarser grid or shorter horizon (both change the slots that actuators, pins, tariff windows and the card read), and dropping whole running levels: by the coordinator's measurement that gives 10 starts instead of 3.

**Kronor.** Against the full plan, in the plant, same cadence: 75000 is the same in 46 of 59 rows, better in 5, dearer in 8; 18750 the same in 36, better in 9, dearer in 14; the bill over all 59 rises from 2446 to 2463 and 2473. No row misses more hot water.

## 3. Setting and lifting the budget

`Pace` counts solves and holds `need` (units of the last finished full solve) and `speed` (units per second of the last finished solve, full or short). A machine that has ever finished has both.

| state | next solve |
|---|---|
| never killed, or a full solve finished since | full, as today |
| the last one was killed | the smallest of: half of `need` (75000 where unknown), and what the known speed does in 1200 s, rounded down to a power of two; never the killed size |
| two killed in a row | the minimum, 18750 |
| a short one finished, and `need / speed` is within 1800 s | **full again at once**; trusted four kills running |
| a short one finished, and the full one is not expected to finish, or that is unknown | short, by speed; the full one is tried again after 4, 8, 16, then every 48 shortened plans, counted from the first kill |

A week of half-hour cycles (`proto/pace.py`; "gap" is the longest time without a new plan, and a plan is let go at 90 min):

| a full solve takes | today: full / short / killed | without a valid plan | the rule: full / short / killed | without | longest gap |
|---|---|---|---|---|---|
| 700 s, killed once | 335 / 0 / 1 | 0.0 h | 334 / 1 / 1 | 0.0 h | 53 min |
| 1300 s, killed once | 335 / 0 / 1 | 0.0 h | 334 / 1 / 1 | 0.0 h | 47 min |
| 1500 s, spread 1.36 | 265 / 0 / 71 | 2.8 h | 218 / 70 / 48 | 0.0 h | 68 min |
| 1700 s, spread 1.36 | 213 / 0 / 123 | 10.3 h | 144 / 122 / 70 | 0.0 h | 69 min |
| 2000 s, spread 1.36 | 117 / 0 / 219 | 50.7 h | 29 / 268 / 39 | 0.0 h | 69 min |
| 2600 s, never measured | 0 / 0 / 336 | 166.5 h | 0 / 326 / 10 | 0.0 h | 70 min |
| 5000 s, never measured | 0 / 0 / 336 | 166.5 h | 0 / 325 / 11 | 0.0 h | 71 min |
| 20000 s, never measured | 0 / 0 / 336 | 166.5 h | 0 / 0 / 336 | 166.5 h | - min |

("Spread" is the first round's largest difference between runs. A machine that needs 300 s is never touched.) A machine that cannot do the minimum in 1800 s gets `solve_failures`, as today.

- **What one isolated kill costs:** one short plan in force until the next cycle. Played on four admitted houses with hourly solves, the second one killed (`kill`: nothing comes, as today; `once`: half of `need`): 43.73 to 42.85, 52.35 to 49.80, 3.87 to 3.87, and 20.15 to 20.31. The last house reads 20.32 when nothing is killed, so that 0.16 is the solver's path and not a loss.
- **First solve ever:** speed unknown, full as today. Killed with no plan at all: the budgeted one starts at once.
- **Restart:** `Pace` is stored per entry (part 2), one small `Domain` in `store.py` like `hybrid_source`.
- **What counts as a kill:** only `read_reply`'s own timeout on the main solve. `ProcessWorkerTimeout` is also raised by a stalled send and a stalled frame (`worker_pipe.py:80`, `worker_pipe.py:113`) and by what-ifs; those never reach `after_timeout`. Give that raise a subclass.
- **Two entries, one worker.** The wait for another entry's job is not solve time: `solve_time_ms` is taken inside the worker, so `speed` is right. A background job is sized to the nearest due cycle of all entries, not only its own.
- **Memory.** A budget does not lower it. The first round measured 106 MB at the peak for the process, 93 MB before the solve: it fits 1 GB. Part 2 sends a worker killed by the kernel (exit code -9) down the timeout path instead of solving again inside Home Assistant.

## 4. Where a shortened plan may enter, and where the house stays as today

`refusal()` reads only what the solve is given. With a reason there is no shortened solve: the full one is tried each cycle as today, and only after four kills running on the schedule above. The plan in force stands until 90 min and the pump then runs alone, exactly as now. The reason is published.

| reason, by name | test | in the plant, plan against pump alone |
|---|---|---|
| the store makes hot water (combi, or a wood coil) | `combi_tank_active`, or the coil | 8 of 15 worse or short of hot water. The plan holds the store at 70 C all day where the pump alone holds 47 to 55; the full plan does the same (`install 69`, the day's bill: 100.93 full, 100.94 short, 82.66 alone) |
| nearly flat prices | highest less lowest under half the mean | 10 of 34 worse, by 0.03 to 45.63: nothing to earn |
| a negative price | any | 6 of 24 worse: the plan fills the house to the top of its band and goes over |
| nothing to heat | under 8 kWh of heat needed that day | 2 of 20 worse, by 0.04 to 0.24 a day over four houses, with half the starts |
| pump too small | need over 2 kWh of heat per kWh the pump can draw all day | 1 of 8 worse, the other 7 much better, so this line is the first to reopen: 0.5 % colder in a house that is cold either way |
| **none of these: admitted** | | **0 of 112 worse; median 7.59 a day better; starts 1751 to 539; hours of cold (K h) 109 to 0; over the top 60 to 46** |

How the list was made, so that it can be judged: the five came out of samples 1 and 2 (171 rows); sample 3 (44 admitted rows, drawn afterwards) had no part in it and gave 43 better, 1 the same, 0 worse. One row of sample 2 (`install 196`) was worse with a solve every 2 h and better at the real half hour (`proto/cycles.py`, `HOURS` 0.5); the table counts it so. `R12-OWNER-CIRCULATION-PLANNING` and a cure of the 70 C fault may each open a line; a line opens only when all its rows pass.

**The hot-water miss.** All 290 rows of the first round are one event. The tank is filled to its ceiling of 55 C at 04:45, while power is cheap, and stands 0.42 K under it when 55 C is asked for at 05:45. Holding it takes 0.06 kW, less than the pump's lowest level (0.6 kW). `_apply_dhw_min_run` therefore drops the top-up, `_repair_dhw_floor` puts back a whole step, and `_ctx_clamp` removes it, since the tank is full. The thermostat reference only looks better because it may run at 0.23 kW, which that pump cannot do. **Cure:** the charge before gives up what one whole lowest step at the missed hour puts back (2.97 instead of 3.33 kW, then 0.6 kW at the hour). The miss is 0 from 46, 50 and 55 C starts; over 24 installs of the first round's population the rows short of the pump alone go from 22 to 0, the bill by 0.18 a day at the median, starts from 155 to 164. Not on a combi store: there it made 2 of 47 houses miss hot water, so it asks for a tank of its own. It moves plans, so it is its own pull request with its own claims.

## 5. The plant, and every install combination

**Plant:** class `Plant` of `proto/loop.py` at 853350e6f2b362047bb14d9a3379c612daa2a6e6 (`design/r12-owner-circulation-planning`), loaded and not copied. No `ThermalModel`; parameters up to 15 % off the plan's; a fire the plan does not know. `proto/cycles.py` adds what its own rows never needed: a house without a store, a second source, three zone groups, the pump's thermostats with 5 K hysteresis, and each household's own draw hours. Two repairs go back to that design: a 4-way return was taken equally from both stores and cooled one far under 0 C, and the draw was fixed at 10 kWh. **Today** is the pump on its own thermostats. Every plan is solved again from the plant's state.

**The one number** (order of 25 December): bill, comfort at the product's weights, less the end heat at what it costs to make again; hot water stands alone. Noise: 0.02, or 0.1 % of the bill; a millionth in the price moves the same plan's number by 0.015 at the median and by up to 190 in rows that break a comfort limit either way.

Population: `check_scopes.py --population` (236 levels, 27477 pairs), as rows.json (1116) and extra.json (120) of `d12_no_worse/` at 48ec9c6198f483ed0fcbad87caa7f5d9d6e9d1f5; the 51 bare tables are all combi stores and refused. Played: every matrix row, and a spread of installs and extras. Of the 1185 rows with a house, 375 are admitted.

Admitted rows by axis, each with none worse (one row counts on several lines; `proto/out/axes.txt`):

| axis | rows |
|---|---|
| zones | one 84, two 28, groups 4 more |
| layout | no valve 61, single tank with valve 37, 4-way 13, direct slab 1; a throttling valve in 51, a store in 35 |
| hot water | own tank 79, none 33 |
| wood furnace, with its unknown fire | 46 |
| second heat source; PV; own solar | 3; 2; 3 |
| power tariff; start price; grid fee | 4; 4; 3 |
| pins; quiet hours; away; two days; pump off its model | 6; 3; 2; 2; 6 |
| climate | cold 27, mild winter 29, shoulder 56, cool summer 21, warm summer 2 |
| price day | winter typical 18, moderate 25, extreme 22, shoulder, summer typical 22 |
| house | 0.15 and 1.0 kW/K; the lightest-loss house has nothing to heat and is refused |

Both budgets: 75000 was played beside the minimum on samples 1 and 2; its worse rows are refused rows as well.

| part of the install | what the budget does | shown by |
|---|---|---|
| combi store of any kind, wood coil | refused | section 4 |
| cooling; hot water off | no cooling plan exists; nothing to protect | no solver input; rows above |
| curve, fixed supply, frequency, on/off, power switch; one pump or one per zone | not read by the search; what reaches it is an input as today | unchanged writes: `tests/entities.py` |
| each optional sensor, meter, thermostat, pump entity | changes inputs, not the search | `tests/generality_matrix.py` |
| fuse cap | an input to the same descents, never relaxed by a budget | `proto/setups.py`, first round, 54 setups against the full plan |
| the 51-house table at 5, 10 and 20 times slower | the heaviest full solve is 410304 units; at 20 times slower than r6's box that is 823 s: it finishes and gets no budget | null control below; at 75000 and 18750: 38 of 47 plans move at 18750 and 6 miss hot water (2 in full). Bad, and refused by name |

**Null control:** with no budget the 51 houses equal the unmodified solver bit for bit (51 of 51), and `tests/golden.py` prints the same bytes with and without the spike.

## 6. Background what-ifs

Counted in the code: a degree tile is one solve; the cap tile and the fuse adviser are three (the what-if and the held pair, `whatif.py` `steady_pair`); none reuses the live plan.

- `admit_background` also asks: the main solve took under 60 s (today's behaviour, untouched), or **the job's own number of solves** times the main solve's time fits before the next cycle. With a 526 s solve 1274 s are left: a degree tile (526 s) runs, a steady job (1578 s) does not.
- A steady job that does not fit carries a smaller budget, the same for all three of its solves, so they compare on equal terms: a third of the time left, less a fifth. Here 340 s a solve. Under 18750 units it is not started.
- A tile that never fits says so: `price_tiles` gains `waiting: "slow_computer"` for it, and the card shows its last figure with its age, or that text where there is none. Today it would stay away in silence.
- A tile's turn is taken only when its job starts; today `price_tiles.take` spends the turn first. On the slow side each tile at most once a day.
- The job's reply timeout is the time left. That is one new argument from `async_simulate` to `read_reply`. Its timeout never changes `Pace`.

## 7. What the user sees

`OptimizationStatusSensor` gains `plan_shortened` and `plan_shortened_refused` (the reason); the three work figures go to diagnostics and the debugger. Repair notice `solve_shortened` after 48 shortened plans in a row, cleared by the first full one; under a refusal today's `solve_failures` notice stands. No new setting.

## 8. Alternatives

- **Lift when a shortened solve drops nothing** (first round): 330 shortened plans after one kill at 1300 s.
- **Ask the model whether the shortened plan beats the thermostat:** tried on nine rows, most of them losers in the plant; the model called all nine better.
- **Hand only hot water back to the pump:** plan and actuators have no such split.
- **A deadline in the solver, or the best plan so far when killed:** the plan would depend on machine load; no replay, no golden.
- **Raising the timeout:** the plan is let go after `PLAN_STALE_FLOOR_MINUTES`, and all solves share one worker.
- **`CAP_REPAIR_WORK` alone:** bounds one stage. It stays, inside the budget.

## 9. Sibling sites

`git grep -nE "_lbfgsb_run\(|_scoped_minimize|linprog\(|_await_process\(|_await_optimize\(|_await_off_loop\(|SolveLimits\(|admit_background\("` over the package.

- **Every scipy descent** passes `_lbfgsb_run`: one cap, one charge.
- **`linprog`** (`dhw_planner.py`, `_plan_dhw_min_cost`) does not, and is now charged. Its share at the minimum is 1 to 18 % over eleven rows (`proto/out/meter.jsonl`), 10 to 28 ms a call here, about the time of 96 units; the spike charges half that, the fix the whole. It is not capped: a stopped linear program has no plan.
- **The store program** (`dhw_charges.py`, `_StoreProgram`) runs only with a learned stop price, once per build; it ran in none of the metered rows, so its share is not known. The fixer charges its steps and measures it in the duty rows.
- **Solve callers** `_solve_record` and `_whatif_solve` both build `SolveLimits`; the in-process fallback carries the same inputs. `_await_off_loop`'s other jobs (`sysid`, replays) and the user's diagnosis stop no plan: out of scope.

## 10. Parts, evidence, order

**Part 0**, first and alone: the hot-water cure, in `dhw_planner.py`. **Part 1**, with batch D's release: the meter, caps and gates, `work_budget` and its result fields, `Pace` in memory, `refusal`, the two attributes, the background question. **Part 2:** the store, the notice in `strings.json` and six translations, the tile text, the exit code -9 route.

| file | evidence |
|---|---|
| `tests/worker_deadlines.py` | failing first: `harness.SleepyOptimizer` sleeps past the timeout on any job over 75000 units. Today the second cycle is killed as well; after, it publishes a plan |
| same | several cycles: a full solve known to fit, killed once: one shortened plan, then `None`. Kills five times running: the schedule. A stalled frame and a killed what-if leave `Pace` alone |
| `tests/features_plan.py` | the minimum budget: complete, finite, equal bytes when repeated, a capped descent reported; each refusal by name, and the same house without the reason admitted |
| `tests/features_plan.py` | part 0: 200 L tank, 50 C, ready hour at 05:45: miss 1087 today, 0 after |
| `tests/golden.py`, `tests/stress.py` | part 1 moves no fixture and touches no claim file; part 0 claims its own |
| `tests/entities.py`, `tests/features.py`, `payload.py`, `published_plan.py` | the new attributes, solved and unsolved |
| `proto/cycles.py` to `dev/audit/harnesses/` | all 375 admitted rows at half-hour cycles, before and after; classified in `tests/closure.py`. Planted control: with `refusal` off, `install 69` must come out worse |

**Mutation targets:** `affords`' comparison, the halving and the floor of one start in `descents`, `fits`, the four trusted kills, each wait, each line of `refusal`, `admit_background`'s 60 s and its count.

**Hot files:** `optimizer.py`, `coordinator.py`, `solve_gate.py`, `dhw_planner.py`, `dhw_charges.py`, `store.py`. Part 1 after solver-tank-credit and before M6-SOLVE-FRAME, whose frame then carries the meter.

**Carries**

- Carry: R12-SEAM-solver-tank-credit (osd-1): the 70 C combi store in cold weather. `install 69`, `345`, `391`; full and short alike; 13 to 26 kr a day against the pump alone in the plant.
- Carry: R12-MOVE-M6-SOLVE-FRAME (osd-2): the frame must carry `Work`.
- Carry: R12-OWNER-CIRCULATION-PLANNING (osd-3): the two repairs of the shared plant; and `matrix row 2`, a negative price into a tank whose pump never stops.
- Carry: R12-OWNER-SLOW-DEVICE-FALLBACK (osd-4): on such stores the minimum spent up to 87950 units in the first round, more than the first step; they are refused now. Test two kills in a row before that line opens.

**`decision: owner`:** none open. The written rule on missed hot water stands and is met by the cure; the refusals follow the no-setup-worse rule.

**Limits of the evidence.** Slow machines are small budgets here, not slow hardware. The closed loop is one day a row. The admitted rows ran at 1 h and 2 h cycles, three at 0.5 h; the fixer runs all at 0.5 h. Only one admitted row has a direct slab and two have a warm summer day. Zone groups: 4 rows with three groups, all better; they carry no reason of section 4 but the same tests hold for them. The spike has no coordinator half: `Pace` and `refusal` are judged in `proto/`. No product suite was run but the goldens.
