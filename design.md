# R12-OWNER-SLOW-DEVICE-FALLBACK: after a timeout the next solve gets a budget of counted work, where that is proven no worse than today

Third round, after the verdict `0652a2ee50a1` on `a951c0ef3532`; then one point re-cut after the verdict `0049f53747f4` on `fe38e2ad21a9`: a power cap under the pump's lowest level is refused by name (sections 4, 5 and 10), and silent windows get their row. Read and measured at batch D's solver head 6664c6cbdda3778e01beb44e56353c5b0ec9466f, with `proto/spike.patch` and `proto/cure.patch` on it. A path without a directory is under `custom_components/heatpump_optimizer/`; a name said to be new is not in the tree. `proto/` holds the spike, the harnesses and every table. No finder harness: owner report (tvofi, the brief): "on a machine that always needs longer no new plan ever comes".

**In short**

- Kept, as the verdict asks: the counted unit, a solver without a clock, the drop order, the lift by expected time, the charge for `linprog`, and no budget at all until a solve has been killed.
- **The harness now plays the house each row names.** It unwraps the config and stops on one it cannot read. 93 supposed admissions of the extras become 70.
- **Every row the last round admitted was played at half-hour cycles** (318 of 352; the other 34 are of a layout now refused). The worse rows have three causes, each found and refused by name: a four-way valve, two zones without a store, and a day that house and tank coast through; quiet hours are a fourth, found on the crossed rows.
- **206 rows stay admitted, and all 206 are better than today** by the one number; so are 160 of 161 admitted rows of a cross made to test the refusals, the other being equal. With the weather 2 K colder than forecast no row is shorter of hot water than the pump alone.
- **A refused house behaves exactly as today**: a full solve every cycle, always.
- **What this does not solve:** in a refused case a machine that never finishes still gets no new plan, as today. That is 979 of the 1185 rows with a house. The two lines that hold most of them, the store that makes hot water (373) and two zones without a store (238), are the first to reopen.

## 1. Shape

**Owner: a new module `work.py`**, pure: no clock, no Home Assistant. It holds the meter, the rule for the next budget and the list of refusals. `optimizer.py`, `dhw_planner.py` and `dhw_charges.py` charge and ask it; `coordinator.py` hands the budget in and the outcome back.

```python
# work.py (new)
class Work: budget; spent; dropped        charge(units); affords(stage, estimate); descents(wanted, n); cap(n)
class Pace(NamedTuple): need; speed; kills; row; waited                       # one per entry, on SolveGate
def budget(pace, minutes, refused) -> float | None          def after_solve(pace, was, spent, seconds) -> Pace     def after_timeout(pace, was) -> Pace
def refusal(params, config, inputs) -> str                                    # "" or the named reason of section 4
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

**Kronor.** Against the full plan, in the plant, same cadence (second round, 1 h and 2 h cycles): 75000 is the same in 46 of 59 rows, better in 5, dearer in 8; 18750 the same in 36, better in 9, dearer in 14; the bill over all 59 rises from 2446 to 2463 and 2473. No row misses more hot water.

## 3. Setting and lifting the budget

`Pace` counts solves and holds `need` (units of the last finished full solve) and `speed` (units per second of the last finished solve, full or short). A machine that has ever finished has both.

| state | next solve |
|---|---|
| never killed, or a full solve finished since | full, as today |
| the last one was killed | the smallest of: half of `need` (75000 where unknown), and what the known speed does in 1200 s, rounded down to a power of two; never the killed size |
| two killed in a row | the minimum, 18750 |
| a short one finished, and `need / speed` is within 1800 s | **full again at once**; trusted four kills running |
| a short one finished, and the full one is not expected to finish, or that is unknown | short, by speed; the full one is tried again after 2, 4, 8, then every 24 hours of shortened plans, counted from the first kill |
| **the house is refused (section 4)** | **always full, whatever `Pace` holds, exactly as today**; kills and speed are still noted, for the day the refusal ends |

The waits are hours, turned into a count of plans at the entry's own interval (10 to 120 min, `CONF_OPTIMIZATION_INTERVAL`). Counted in cycles they were 8 hours at one end and 4 days at the other.

A week, mean of 50 draws (`proto/pace.py`, `proto/out/pace.txt`; "gap" is the longest time without a new plan in any draw):

| 30 min interval; a full solve takes | today: full / short / killed | without a valid plan | the rule: full / short / killed | without | longest gap |
|---|---|---|---|---|---|
| 700 s, killed once | 335 / 0 / 1 | 0.0 h | 334 / 1 / 1 | 0.0 h | 57 min |
| 1300 s, killed once | 335 / 0 / 1 | 0.0 h | 334 / 1 / 1 | 0.0 h | 54 min |
| 1500 s, spread 1.36 | 267 / 0 / 69 | 1.9 h | 208 / 75 / 53 | 0.0 h | 69 min |
| 1700 s, spread 1.36 | 200 / 0 / 136 | 11.4 h | 98 / 170 / 68 | 0.0 h | 70 min |
| 1800 s, spread 1.36 | 170 / 0 / 166 | 20.7 h | 58 / 222 / 57 | 0.0 h | 70 min |
| 2000 s, spread 1.36 | 113 / 0 / 223 | 48.5 h | 16 / 290 / 31 | 0.0 h | 69 min |
| 2600 s, never measured | 0 / 0 / 336 | 166.5 h | 0 / 326 / 10 | 0.0 h | 75 min |
| 5000 s, never measured | 0 / 0 / 336 | 166.5 h | 0 / 325 / 11 | 0.0 h | 73 min |
| 20000 s, never measured | 0 / 0 / 336 | 166.5 h | 0 / 0 / 336 | 166.5 h | - |

At 10 and at 120 min the rule leaves no hour without a valid plan either, but for the 20000 s machine; the longest gaps are 72 and 165 min, against limits of 90 and 360. At 2000 s a machine set to 120 min gets 13 full and 71 short plans where today gives 68 full. 

A refused house is in the same script: its week equals today's in every draw, at every interval, asserted. "Spread" is the largest difference between runs seen in the first round. A machine that needs 300 s is never touched. A machine that cannot do the minimum in 1800 s gets `solve_failures`, as today.

- **What one isolated kill costs:** one short plan in force until the next cycle. Played on four admitted houses with hourly solves, the second one killed (`kill`: nothing comes, as today; `once`: half of `need`): 43.73 to 42.85, 52.35 to 49.80, 3.87 to 3.87, and 20.15 to 20.31. The last house reads 20.32 when nothing is killed, so that 0.16 is the solver's path and not a loss.
- **First solve ever:** speed unknown, full as today. Killed with no plan at all: the budgeted one starts at once.
- **Restart:** `Pace` is stored per entry (part 2), one small `Domain` in `store.py` like `hybrid_source`.
- **What counts as a kill:** only `read_reply`'s own timeout on the main solve. `ProcessWorkerTimeout` is also raised by a stalled send and a stalled frame (`worker_pipe.py:80`, `worker_pipe.py:113`) and by what-ifs; those never reach `after_timeout`. Give that raise a subclass.
- **Two entries, one worker.** The wait for another entry's job is not solve time: `solve_time_ms` is taken inside the worker, so `speed` is right. A background job is sized to the nearest due cycle of all entries, not only its own.
- **Memory.** A budget does not lower it. The first round measured 106 MB at the peak for the process, 93 MB before the solve: it fits 1 GB. Part 2 sends a worker killed by the kernel (exit code -9) down the timeout path instead of solving again inside Home Assistant.

## 4. Where a shortened plan may enter, and where the house stays as today

`refusal()` reads only what the solve is given. With a reason there is no shortened solve: the full one is tried every cycle, always; the plan in force stands until it is let go (`plan_stale_limit_minutes`) and the pump then runs alone. The reason is published.

New in this round, each found from the worse rows and then tested on rows that had no part in finding it:

| reason, by name | test | why the plan loses there, in the plant |
|---|---|---|
| four-way valve | `topology_layout == "two_tank_4way"` | 9 of 36 worse, by up to 72197. The plan counts on the valve holding the rooms at its set point while it fills the store. Above its set point this valve passes the stores' bottoms, so a store charged to 55 C heats the house past the top of its band; the pump alone leaves the bottom at 25 to 30 C. The full plan does the same (46312.66 against 46307.47) |
| two zones and no store | zones or zone groups, and not `buffer_is_store` | 3 of 69 worse, by 6.18 to 21.53; crossed with the day types 5 of 16. Heat bunched into cheap hours goes straight to the rooms in a split the plan cannot steer, and one zone passes the top; the full plan does it too (91.19 full, 89.85 short, 68.31 alone). It was first drawn without a valve only; the crossed rows showed a valve does not help, so it was widened |
| quiet hours | any Off step (`off_steps`) in the horizon | crossed: 1 of 11 worse by 46.23, 0.56 K h cold. The product enforces them only through a plan, so the pump alone runs through the night: the baseline stands, and the row is judged by the one number |
| power cap under the lowest level | any step in the horizon whose `power_caps_extra` is under the pump's lowest level, whatever set the cap (fuse guard, capacity curve, silent mode): the mask of `runs.off_under_floor(None, caps, level)`, with `level` the larger of `min_electrical_power` and 0.15 kW, whether or not the install holds its levels to the floor | found and played by the reviewer (`0049f53747f4`), not replayed here. Such a step is an Off step that `off_steps` does not show. 0.5 kW from 22 to 06: hot water 6.01 K-steps short against 2.45 for the pump alone (1.86 when held to the same cap), 3 of 3 houses with their own tank; with a second house seed 6.01 against 1.51 for the pump held to the cap, 2 of 2; the full plan is short by the same 6.01. 0.1 kW from 17 to 21: 8.73 against 2.45 for the pump alone, 8 of 8, and 39.98 against 2.68 in a ninth; a pump held to that cap does worse still (16.67 and 52.22) |
| nothing to heat, widened | under 8 kWh of heat needed, or under 5 kWh beyond what house and tank already hold | 2 of 12 worse, by 0.03 and 0.05 (a tank of 1500 L; a pump that would not have run at all). Rows jump from 1.2 to 6.4 kWh on this measure, so 5 is not a fine line |

**How the cap is read.** The solver widens its own Off mask by the same function (`optimizer.py:4623`), but with the floor of `_duty_floor`, which is `None` where levels are not held to the floor (`clamp_planned_levels` off); there the step stays capped to almost nothing and no mask shows it. So `refusal()` passes the level itself. 0.15 kW is the least level hot water is planned at (`run_levels` in `dhw_charges.py`, which turns a step capped under it off for hot water); the fixer gives that number one name and both read it. The test then holds every step that either mask turns off for its cap. A cap equal to the level is admitted, as in the solver. No row of the population or of the cross carries a cap, so every count in this note stands and `proto/refusal.py` is unchanged.

Kept from the second round, with its numbers, which came from 1 h and 2 h cycles and stay on the side of today:

| reason | test | there |
|---|---|---|
| the store makes hot water | `combi_tank_active`, or the wood-coil option ticked (`dhw_wood_coil_enabled`; the active coil, `dhw_coil_active`, needs the four-way layout) | 8 of 15 worse or short of hot water; `install 69`, the day's bill: 100.93 full, 100.94 short, 82.66 alone |
| nearly flat prices | highest less lowest under half the mean | 10 of 34 worse |
| a negative price | any | 6 of 24 worse |
| pump too small | need over 2 kWh of heat per kWh the pump can draw all day | 1 of 8 worse |

The need is taken at the house's own target, not at 21 C.

**Admitted, the minimum budget against the pump alone, a solve every half hour** (`proto/tables.py`, `proto/out/tables_r3.txt`):

| set | rows | better / same / worse | median | cold, K h | starts | bill |
|---|---|---|---|---|---|---|
| every admitted row | 206 | 206 / 0 / 0 | -6.18 | 0 to 0 | 3870 to 1520 | 4940 to 2689 |
| nine day types crossed with the house classes, and the default house | 161 | 160 / 1 / 0 | -12.02 | 59 to 1 | 4230 to 1060 | 5321 to 2663 |
| the weather 2 K colder than every forecast | 48 | 47 / 1 / 0 | -7.70 | 0 to 0 | 1025 to 344 | 1547 to 694 |
| budget 75000 instead of 18750 | 36 | 36 / 0 / 0 | -5.69 | 0 to 0 | 571 to 276 | 599 to 381 |
| three zone groups behind a valve with a store | 8 | 8 / 0 / 0 | -8.73 | 0 to 1 | 204 to 53 | 241 to 101 |

Over the top of the band: 0 to 0 K h in each. Every play is in `proto/out/half_*.jsonl`. Of the 161 crossed rows, 93 were played after the last change to the refusals.

Every row the second round admitted was played or is now refused by its layout: 318 of 352 played, the other 34 have the four-way valve. A line reopens only when all its rows pass; the two largest wait for a cure of the plan itself.

**The hot-water miss.** All 290 rows of the first round are one event. The tank is filled to its ceiling of 55 C at 04:45, while power is cheap, and stands 0.42 K under it when 55 C is asked for at 05:45. Holding it takes 0.06 kW, less than the pump's lowest level (0.6 kW). `_apply_dhw_min_run` therefore drops the top-up, `_repair_dhw_floor` puts back a whole step, and `_ctx_clamp` removes it, since the tank is full. The thermostat reference only looks better because it may run at 0.23 kW, which that pump cannot do. **Cure:** the charge before gives up what one whole lowest step at the missed hour puts back (2.97 instead of 3.33 kW, then 0.6 kW at the hour). The miss is 0 from 46, 50 and 55 C starts when the weather is as forecast; over 24 installs of the first round's population the rows short of the pump alone go from 22 to 0, the bill by 0.18 a day at the median, starts from 155 to 164. Not on a combi store: there it made 2 of 47 houses miss hot water, so it asks for a tank of its own. It moves plans, so it is its own pull request with its own claims.

**With the weather 2 K colder than forecast.** The walk of one plan with no new solve still misses: 22 of 24 rows of `proto/out/cells_cure.jsonl` (`after_cold`), for example 5765 priced against 0 for the pump alone (8270 before the cure). A plan is not left alone that long: in the closed loop, each solve half an hour after the last and starting from the plant's tank, 36 own-tank rows were played with that colder day, and none is shorter than the pump alone: 35 plans fall short by nothing, the 36th by 2.41 K once where the pump alone falls short by 2.89 K. The measure is the plant's tank at the end of each step against what the product itself asks of it (`_dhw_requirement`), and it does see a miss: the pump alone is short in all 36, by 61.2 K-steps against 2.4 (`proto/out/half_water.jsonl`). Without the cure the same loop is short in none of its 12 rows either (`proto/out/half_water_uncured.jsonl`): new solves repair that miss, so the cure is needed for the plan as it stands and for the hours after a kill, and is not what makes these rows pass.

## 5. The plant, and every install combination

**Plant:** class `Plant` of `proto/loop.py` at 853350e6f2b362047bb14d9a3379c612daa2a6e6 (`design/r12-owner-circulation-planning`), loaded and not copied. No `ThermalModel`; parameters up to 15 % off the plan's; a fire the plan does not know. `proto/cycles.py` adds what its own rows never needed: a house without a store, a second source, three zone groups, the pump's thermostats with 5 K hysteresis, and each household's own draw hours. Two repairs go back to that design: a 4-way return was taken equally from both stores and cooled one far under 0 C, and the draw was fixed at 10 kWh. **Today** is the pump on its own thermostats. Every plan is solved again from the plant's state.

**The one number** (order of 25 December): bill, comfort at the product's weights, less the end heat at what it costs to make again; hot water stands alone. Noise: 0.02, or 0.1 % of the bill; a millionth in the price moves the same plan's number by 0.015 at the median and by up to 190 in rows that break a comfort limit either way.

Population: `check_scopes.py --population` (236 levels, 27477 pairs), as rows.json (1116) and extra.json (120) of `d12_no_worse/` at 48ec9c6198f483ed0fcbad87caa7f5d9d6e9d1f5; the 51 bare tables are all combi stores and refused, which leaves 1185 rows with a house. extra.json wraps each config once more, so the last round played the default house 120 times; `readable()` in `proto/cycles.py` now unwraps it and stops on a config it cannot read. That file has a day type on 12 installs only, none with a valve that is not refused, so the day types were crossed with the 14 house classes left (layout, zones, store, furnace) on a cold and a mild day, and with the default house.

Admitted rows by axis (206 rows, one counts on several lines; the 8 group rows and the cross come on top), each with none worse:

| axis | rows |
|---|---|
| zones | one 182, two 24, three groups 8 more |
| layout | no valve 93, single tank with valve 109, direct slab 4; a store in 75. The refusals are read from what the solve is given, so an install named after a layout it does not reach counts under the one it gets |
| valve mode | by hand 105, read 5, written 3, none 93 |
| hot water | own tank 206; none: the default house of the cross, and 4 group rows |
| wood furnace, with its unknown fire | 74 |
| second heat source; PV production; own-solar day; export price | 7; 10; 5; 10 |
| power tariff; start price; grid fee day; pins; away; pump off its model | 4; 3; 5; 5; 3; 8, and each again in the cross |
| climate | cold 56, mild winter 54, shoulder 49, cool summer 47 |
| price day | winter typical 41, moderate 40, extreme 44, narrow 1, shoulder 36, summer typical 44 |
| house | 0.15 kW/K 203, 1.0 kW/K 3 |

Two days: the closed loop plays one day, so those rows repeat others; they are left out of the cross.


| part of the install | what the budget does | shown by |
|---|---|---|
| combi store of any kind, wood coil | refused | section 4 |
| cooling; hot water off | no cooling plan exists; nothing to protect | no solver input; rows above |
| curve, fixed supply, frequency, on/off, power switch; one pump or one per zone | not read by the search; what reaches it is an input as today | unchanged writes: `tests/entities.py` |
| each optional sensor, meter, thermostat, pump entity | changes inputs, not the search | `tests/generality_matrix.py` |
| fuse cap, capacity curve | any step capped under the pump's lowest level: refused. Every step at or over it: an input to the same descents, never relaxed by a budget | the refusal: section 4. The rest: `proto/setups.py`, first round, 54 setups against the full plan only, not against the pump alone; a cap flat over the horizon was not played against it either |
| silent windows (`quiet_silent_windows`, `silent_mode_windows`) | a cap in the silent steps, through the same `power_caps_extra`: refused where it is under the lowest level, else an input as the fuse cap | played by the reviewer at half power from 22 to 06 on ten admitted houses of the cross: none worse than the pump alone; one is kept as a test (section 10) |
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
| same | **a refused machine that finishes sometimes** (kills and finishes mixed, then five kills in a row): `work_budget` is `None` in every cycle and the solves tried are as many as today; the same history in an admitted house gets a budget |
| same | the waits at an interval of 10 and of 120 min: 12 and 1 plans before the first retry; the plan in force never passes `plan_stale_limit_minutes` while the minimum finishes |
| same | several cycles: a full solve known to fit, killed once: one shortened plan, then `None`. Kills five times running: the schedule. A stalled frame and a killed what-if leave `Pace` alone |
| `tests/features_plan.py` | the minimum budget: complete, finite, equal bytes when repeated, a capped descent reported; each refusal by name, and the same house without the reason admitted |
| same | **the power cap**, on an admitted house with its own tank, with `clamp_planned_levels` on and again off: one step 0.01 kW under the lowest level is refused by that name; every step exactly at the level, and no cap at all, are admitted; with `min_electrical_power` 0.1, a step at 0.12 kW is refused; an Off window without a cap still answers "quiet hours". Mutants: `_duty_floor` as the level (dies with the clamp off), `limits.off_steps` alone (dies in both), the 0.15 left out (dies at 0.12) |
| same | silent windows at half power from 22 to 06, a cap over the lowest level: admitted, and the minimum budget gives a complete plan that keeps the cap in every silent step |
| `tests/features_plan.py` | part 0: 200 L tank, 50 C, ready hour at 05:45: miss 1087 today, 0 after |
| `tests/golden.py`, `tests/stress.py` | part 1 moves no fixture and touches no claim file; part 0 claims its own |
| `tests/entities.py`, `tests/features.py`, `payload.py`, `published_plan.py` | the new attributes, solved and unsolved |
| `proto/cycles.py` to `dev/audit/harnesses/` | the 206 admitted rows and the cross at half-hour cycles, with the shipped `refusal()` in place of `proto/refusal.py`; both must split the rows alike; classified in `tests/closure.py`. Planted controls: with `refusal` off, the row "two tank + tanks 3000/3000/1500 L, pins" must come out worse; a config wrapped twice unread must stop the harness |

**Mutation targets:** `affords`' comparison, the halving and the floor of one start in `descents`, `fits`, the four trusted kills, each wait, each line of `refusal`, `admit_background`'s 60 s and its count.

**Hot files:** `optimizer.py`, `coordinator.py`, `solve_gate.py`, `dhw_planner.py`, `dhw_charges.py`, `store.py`. Part 1 after solver-tank-credit and before M6-SOLVE-FRAME, whose frame then carries the meter.

**Carries**

- Carry: R12-SEAM-solver-tank-credit (osd-1): the 70 C combi store in cold weather. `install 69`, `345`, `391`; full and short alike; 13 to 26 kr a day against the pump alone in the plant.
- Carry: R12-MOVE-M6-SOLVE-FRAME (osd-2): the frame must carry `Work`.
- Carry: R12-OWNER-CIRCULATION-PLANNING (osd-3): the two repairs of the shared plant; extra.json played unread by any group that wraps it (`readable()` is the cure); and `matrix row 2`, a negative price into a tank whose pump never stops.
- Carry: R12-OWNER-SLOW-DEVICE-FALLBACK (osd-5): the full plan too overheats a house behind a four-way valve and bunches heat into two zones without a store; a cure of the plan opens both lines.
- Carry: R12-OWNER-SLOW-DEVICE-FALLBACK (osd-4): on such stores the minimum spent up to 87950 units in the first round, more than the first step; they are refused now. Test two kills in a row before that line opens.

**`decision: owner`:** none open. The written rule on missed hot water stands and is met by the cure; the refusals follow the no-setup-worse rule.

**Limits of the evidence.** Slow machines are small budgets here, not slow hardware. The closed loop is one day a row. The four older refusals rest on 1 h and 2 h cycles; they keep a house as today, so an error there costs a benefit and no harm. Only 4 admitted rows have a direct slab, 3 a house of 1.0 kW/K, 1 a narrow price day. The forecast error played is 2 K in one direction. The 5 kWh line was set on rows with a jump from 1.2 to 6.4 and is not tested between them. The spike has no coordinator half: `Pace` and `refusal` are judged in `proto/`. No product suite was run but the goldens.
