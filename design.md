# R12-OWNER-SLOW-DEVICE-FALLBACK: after a timeout the next solve gets a budget of counted work, and always ends in a complete plan

Read at batch D 49013a0abf50 (the predecessor's work head) with solver-tank-credit r6 858965462243 merged in, the tree the spike runs on. A path without a directory is under `custom_components/heatpump_optimizer/`; a name said to be new is not in the tree. `proto/` holds the spike, its harnesses and every table. No finder harness: owner report (tvofi, the brief): "on a machine that always needs longer no new plan ever comes". Owner rules of 25 December taken in: every install combination, no setup worse, a smaller budget only where the full solve did not finish, background what-ifs.

**Verdict.** It works, with three corrections to the idea as briefed. The unit is a *horizon step*, not an evaluation. Hot-water service stands outside the budget. No budget exists until a solve has been killed, so a machine that finishes today keeps every plan bit for bit. A coarser grid or shorter horizon is not needed.

**Batch D must know first.** r6 and batch D merge without a conflict into a broken solver: r6's `_multi_start_minimize` reads `descents`, a name lockstep removed. Each hot-water solve catches the `NameError` and ships its first guess (cell 2: 20749 of missed hot water; 0 when repaired). `proto/spike.patch` sums the lanes' own counts instead.

## Shape

**Owner: a new module `work.py`**, pure: no clock, no Home Assistant. It holds the meter and the rule for the next budget. `optimizer.py` charges and asks it; `coordinator.py` hands the budget in and the outcome back.

```python
# work.py (new)
class Work: budget: float | None; spent: float; dropped: dict[str, int]
    charge(units); affords(stage, estimate) -> bool; descents(wanted, n) -> (kept, maxfun); cap(n) -> maxfun
class Pace(NamedTuple): budget: float | None; shortened: int; relapse_h: int      # one per entry
def after_solve(pace, spent, seconds, dropped) -> Pace       def after_timeout(pace) -> Pace
# optimizer.py
SolveLimits.work_budget: float | None = None                   # an input like any other: recorded, replayed
OptimizationResult.work_budget, .work_spent, .work_dropped     # beside solve_time_ms
```

```
SolveGate.pace.budget -> _solve_record -> SolveLimits.work_budget -> worker: optimize() under Work(budget)
  result -> after_solve(spent, solve_time_ms, dropped) -> pace       ProcessWorkerTimeout -> after_timeout -> pace
```

**The unit** is one horizon step of one objective batch (`nfev` times the number of variables); four tank steps of the hot-water planner count as one more. On r6's published rows, seconds per evaluation lie 0.74 to 2.72 times off the fit; seconds per unit 0.79 to 1.20. Between *different* installs a unit still differs by up to 60 times (two zones behind a valve with a wood furnace integrate eight inner steps in Python: 527 units/s here, median 17168), so the speed is always the entry's own and never a table. The meter is a context variable, which `lockstep.py`'s lanes already copy; lanes run one at a time in a fixed order, so the count is deterministic.

**Invariants.** The solver reads no clock for a decision. `work_budget=None` passes no `maxfun` and refuses no stage. Same inputs and budget, same plan. A budget changes how long the solver searches, never a floor, pin, cap or legionella cycle.

## What is dropped, in order

An optional stage starts only if what is left covers what a like stage cost earlier in the same solve. A descent takes at most its share of half of what is left, so no stage can starve the next. A combi store keeps half the budget back for its serving arms.

| # | dropped | cost |
|---|---|---|
| 1 | cap-repair rounds 2 and 3; round 1 only below a fifth of the budget | the most kronor per unit: heat stays in dear hours |
| 2 | the `_OPERAND` and `_UNPRICED` arms of a branched solve | a slightly dearer plan where a start costs |
| 3 | starts; the best-ranked stay, 40 evaluations each | most of the loss at the smallest budgets |
| 4 | evaluations per descent (`maxfun`) | the descent stops early on a complete plan |
| never | the first hot-water build, `_combi_flux_exchange`, both passes of `_served_arm` (40 evaluations a descent), pin-safety re-solves, the final walk | with these droppable, house 15 missed 4.0 million (priced shortfall) at 20000 units |

The valve-hold candidate and the coil's later rounds in `_self_priced_rounds` ask `affords` as well. **A descent that ends on its `maxfun` must also be recorded in `dropped`;** the spike does not, and four table rows moved with nothing recorded.

**The minimum is 18750 units, not zero.** At budget 1 a light house (`light_new/winter`) went 1.57 K colder and its objective rose by 879; at 20000 no setup of that table lost more than 5.9 %. The protected stages may pass the budget: at most 80388 units on the 51 rows, about a quarter of the heaviest full solve (294664). A machine too slow for that in 1800 s does under 45 units/s, some 200 times slower than this box for a combi store; it then gets `solve_failures`, as today.

**Refused: a coarser grid or shorter horizon.** The minimum above already fits, and both change the slot count that actuators, pins, tariff windows and the card read.

## Setting the budget

- **No budget** until a solve is killed at `PROCESS_REPLY_TIMEOUT_S`. That covers the first solve after installation: speed is unknown, so it runs in full as today. If it is killed and there is no plan at all, the budgeted solve starts at once instead of at the next cycle.
- **After a timeout:** 75000 units; after another in a row, the minimum. The first figure is a quarter of the heaviest full solve of the 51 rows, rounded up. A killed job is therefore never repeated at the same size. The slowest install known (178464 units, 339 s here) is killed today on a machine 5.3 times slower than this box; 75000 serves it down to 12 times slower, the minimum down to 50.
- **After a budgeted solve** the speed is known: `work_spent` over `solve_time_ms`, times two thirds of the timeout, rounded down to a power of two. The same house varied by 1.21 times (median) and 1.36 (worst) between runs here, and two thirds times 1.36 still ends inside the timeout. This keeps the plan as near the full one as the machine allows.
- **Lifted** as soon as a budgeted solve drops nothing, since the full one then fits. If the lifted solve is killed again, the next lift waits 24 h, then 48 h.
- **Restart.** `Pace` is stored per entry, one small `Domain` in `store.py` like `hybrid_source`, so a slow machine does not lose half an hour at each restart.
- **Memory.** A budget does not lower it. Solving houses 3 and 6 peaked at 106 and 107 MB for the process, 93 MB before the solve: that fits 1 GB. A worker the kernel kills arrives as `ProcessWorkerUnavailable`, whose in-process rerun needs the same memory inside Home Assistant; part 2 sends exit code -9 down the timeout path.

## Background what-ifs

Callers of `admit_background`: `_maybe_run_fuse_advisor` (weekly or at a month change) and `_maybe_refresh_price_tile` (after each solve). Both are awaited inside the cycle and hold the one worker; a steady what-if is up to four jobs (the scratch solve, `whatif.reference_days`, and a held pair of two solves). User what-ifs, "optimize now" and diagnosis stay as today: a person asked.

- `admit_background` gets one more question: the main solve took under 60 s (a fast machine: today's behaviour exactly), or four times its time fits before the next cycle is due.
- On the slow side a tile is refreshed at most once a day, in the rotation `price_tiles.take` keeps; its age is already shown (`computed_at`).
- A background job's reply timeout is the time left to the next cycle, so it gives way when that is due. It carries the entry's budget, so it is compared with a plan made on equal terms. Its timeout never changes `Pace`.

## What the user sees

`OptimizationStatusSensor` gains `plan_shortened`; `work_budget`, `work_spent`, `work_dropped` go to diagnostics and the debugger row. A repair notice, new key `solve_shortened`, after 48 shortened plans in a row (a day at the default interval): the plan is safe, may cost more, and why. It clears on the first full plan. No new setting.

## Measured: the all-houses table (51 rows)

Rerun: `bash proto/table.sh run.py TREE NAME BUDGET`, then `cmp.py` or `judge.py` beside `proto/out/`. The spike counts tank steps from its harness; the fix charges them in the planner's own walk.

The brief's 5, 10 and 20 times slower are set as a 600 s target at 9700 units/s; under the rule above those machines finish in full (the heaviest row needs 607 s at 20 times) and get no budget at all. The two budgets the rule does use are in bold. Kronor are the plan's bill for its 12 or 24 h, without the heat left in the stores, so a dear row partly holds more heat; the objective prices that.

| budget, units | plans moved | objective dearer, median / worst | kronor, mean / worst | rows missing hot water (priced) | colder at worst | most units spent |
|---|---|---|---|---|---|---|
| 5 times slower (600 s of work) | 0 | 0.0 % / 0 % | 0.00 / 0.0 | 0 (0) | 0.00 K | 325192 |
| 10 times slower | 0 | 0.0 % / 0 % | 0.00 / 0.0 | 0 (0) | 0.00 K | 325192 |
| 20 times slower | 4 | 0.0 % / 1 % | 0.47 / 22.9 | 0 (0) | 0.00 K | 255593 |
| **75000**, first after a timeout | 20 | 0.0 % / 17 % | 0.93 / 20.0 | 1 (482) | 0.00 K | 99654 |
| **18750**, the minimum | 44 | 0.6 % / 94 % | 12.51 / 88.4 | 1 (1590) | 0.00 K | 80388 |
| 1 (not used) | 50 | 1.1 % / 94 % | 13.38 / 88.4 | 1 (1588) | 0.00 K | 80388 |

Null control: with no budget 51 of 51 rows, 54 of 54 stress setups equal the unmodified solver bit for bit, and `tests/golden.py` prints the same result with and without the spike for all 57 scenarios. The same budget run twice gave equal plans (13 rows). Costliest at the minimum: cells 5 to 8 (`wide steps`, prices 0.1 and 6.0), where the bill doubles because heat falls in the dear hours. On the stress sweep (no combi store) 75000 costs at most 0.9 % of the objective and 18750 at most 6.0 %; the hot-water miss rises by 0.2 (priced) over all 54.

## Every install combination

Population: `tests/plant_cells.py`, 992 cells of which 432 differ in what the solver reads; each solved in full and at the minimum budget, 24 h, 0.5 and 1.5 SEK. "Number" is the product's own objective: bill, comfort at its own weights, starts, the stores' end heat. On a machine that needs a budget the *before* is the pump on its own thermostat, since the plan is let go after 90 minutes.

| 432 installs | pump alone (before) | minimum budget (after) | full plan (what a faster machine gets) |
|---|---|---|---|
| number lower than the pump alone | | 414; the other 18 are combi stores where the pump alone misses hot water by over 100000 (priced), the plan far less | the same 18 |
| number against the full plan | | p95 10 %, worst 37 % (combi), 21 % (others) | |
| zone hours under the minimum, sum | 0 | 568 | 732 |
| highest room, C (one row aside, below) | 24.19 | 22.82 | 22.82 |
| starts, sum | 489 | 2019 | 2269 |
| rows with more hot water missed than the full plan | | 0 | |

A further 24 rows pair zone groups, priced stops and manual pins with each kind of store (`EXTRA=1`): worst 38 % above the full plan. One misses more hot water than its full plan (250 priced; combi store, two zones, priced stops), where the pump alone misses 1.4 million.

**One strict breach of the owner's rule, for tvofi's ruling (`decision: owner`).** In 291 of the 432 rows the shortened plan misses a little hot water that the pump alone does not: typically 1087 priced, which is 0.4 K for two quarter-hours in the row opened. The *full* plan of today misses exactly as much in every one of them. It is a property of the plan, not of the budget; so it is listed here and not hidden in the number, and the budget is not switched off for it.

**Two faults seen in today's full plan, not caused here** (carry to the orchestrator): a direct slab with two zones and a combi store plans a room of 30.7 C, and at 50 C start the ordinary tank misses the 0.4 K above.

| part of the install | what the budget does | shown by |
|---|---|---|
| one zone, two zones; radiators, floor, both; no valve, 3-way, 4-way, direct slab; no store, buffer, joined tanks, wood furnace | drop order 1 to 4 | `proto/matrix.py`, population of `tests/plant_cells.py` |
| combi store (four kinds) | as above, exchange and serving arms protected | the 51 rows; `proto/matrix.py` |
| hot water off / separate tank / wood coil | nothing to protect / tank build protected / first priced round protected | `proto/matrix.py` |
| zone groups; priced stops (four arms); manual pins; their pairs with each store | same order; pin safety protected | `proto/matrix.py` with `EXTRA=1` |
| PV, tariff, start cost, fuse cap | same order | `proto/setups.py` (stress sweep, 54 setups) |
| second heat source | priced inside the same objective: same order | the fixer's rows; not in a table here |
| heat curve, fixed supply, frequency, on/off, power switch; one pump or one per zone | not read by the search; what reaches it (`clamp_planned_levels`, duty legs) is an input as today | unchanged writes: `tests/entities.py` |
| cooling | no cooling plan exists: as today | no solver input |
| each optional sensor, meter, thermostat, absent or present | changes inputs, not the search | `tests/generality_matrix.py` |

## Alternatives

- **Evaluations as the unit:** lost on the 0.74 to 2.72 spread, and blind to the greedy planner's tank walks.
- **A target time below the timeout (600 s was tried):** it would shorten plans of machines that finish today; the owner's rule forbids it.
- **A deadline inside the solver, or shipping the best plan so far when killed:** the plan would depend on machine load; no replay, no golden.
- **Raising the timeout:** the plan is let go after `PLAN_STALE_FLOOR_MINUTES`, and all solves share one worker.
- **r6's `_CAP_REPAIR_WORK` alone:** bounds one stage against the first solve, not the solve. It stays, inside the budget.

## Sibling sites

`git grep -nE "_lbfgsb_run\(|_scoped_minimize|_dhw_build\(|_await_process\(|_await_optimize\(|SolveLimits\(|admit_background\("` over the package. Every scipy run passes `_lbfgsb_run`: one cap, one charge. Solve callers: `async_run_optimization` and its rerun, `async_optimize_now`, `async_simulate` with `_whatif_solve`, the held pair; all take the budget through `SolveLimits`, and the in-process fallback carries the same inputs. Out of scope: `_await_off_loop`'s jobs (`sysid`, replays) and the user's diagnosis: a timeout there skips one step and stops no plan.

## Parts and evidence

**Part 1, with batch D** (the spike is 62 new lines and 38 in `optimizer.py`): the meter, caps and gates, `SolveLimits.work_budget`, the three result fields, `after_timeout` and `after_solve` held in memory on `SolveGate`, `plan_shortened`, and the background question. **Part 2:** the store, the notice in all six translation files, the exit code -9 route.

| file | evidence |
|---|---|
| `tests/worker_deadlines.py` | failing first: a worker that sleeps past the timeout on any job over 75000 units. Today the second cycle sends the same job and is killed again; after, the second cycle publishes a plan |
| `tests/features_plan.py` | the minimum budget on cell 2, house 15, `light_new/winter`: complete, finite, no more hot water missed than the full plan; equal bytes when repeated; a capped descent is reported |
| `tests/features_plan.py` | null control: `None` equals the parent's plan. Perturbation: the minimum budget must move house 15, else the check is void |
| `tests/golden.py`, `tests/stress.py` | no fixture moves, no claim file touched |
| `tests/entities.py`, `tests/features.py`, `payload.py`, `published_plan.py` | the new attribute and keys, solved and unsolved halves |
| a before/after walk in an independent plant | **owed by the fixer.** Every plant in `tests/` is `ThermalModel` itself, so the tables here judge search quality, not model error |

Mutation targets: `affords`' comparison, the halving and the floor of one start in `descents`, the protected 40, the lift, `admit_background`'s 60 s.

**Hot files, position:** `optimizer.py`, `coordinator.py`, `solve_gate.py`, `store.py`. Part 1 after r6 is in batch D and before M6-SOLVE-FRAME, whose frame then carries the meter. `Pace` sits on `SolveGate` beside `worker_fallbacks`, so `coordinator_attrs` does not grow. `work.py` needs a closure entry.

**Carries.** Owed: the `descents` fault, to solver-tank-credit. Received: a643808078aa42831's idea, in "Setting the budget".

**`decision: owner`:** the notice after a day; and that on a machine that cannot finish, hot water is protected at the price of dearer heating.

**Limits of the evidence.** Slow machines are represented by small budgets, not slow hardware. On the 51 rows this box did 9971 units/s at the median. The two-zone installs with a valve and no hot water are the ones a slow machine loses first, not the combi stores; their inner loop (`valve_two_zone_batch`, `_wood_share_vec`) is worth its own speed item, which needs no budget.
