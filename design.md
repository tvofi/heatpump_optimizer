# design/r13-speed: the valved walk (R13-SEAM-SPEED)

Findings D9-s1-02 (#5434), D14-s3-06 (#5432), D9-s3-04 (#5508); ADR-R13-007. Base `handoff-wip/r13-hotfix-joined` d162a52a6. Predecessor measured at `handoff-wip/r13-step-kernel-wip` 4e0551214; its newest head fb00892a5 leaves `zone_physics.py` and `thermal_model.py` as they were and changes only `series_lift` in `valve_store.py`, which the free walk never uses. All times are process CPU on one box core times 5 (F of `dev/governance/dimensions/criteria/D9-criteria.md`, an assumption), called Pi s, and vary by about 10 % between runs.

## In short

- **The walk gets faster without moving a plan.** One tank: 2.3 to 2.5 times per solve up to 60 l, 1.7 to 1.8 above. Two tanks: 1.1 to 1.7 times. Every field of every plan compared is equal to the bit, the clock aside.
- **It is not the five times the brief names, and two kinds of house stay over 60 Pi s**: 372 (two tanks, 35 l) and 228 (two tanks, 100 l). The 35 l one-tank house lands on the limit, at 63 to 66.
- What is left is the number of sub-steps. Fewer sub-steps move those houses' plans, which ADR-R13-007 refuses; see the questions.

| golden house (buffer) | sub-steps | predecessor | prototype | |
|---|---|---|---|---|
| one tank, 35 l | 9 | 166 | 66 | 2.5 |
| one tank, 60 l | 6 | 112 | 48 | 2.3 |
| one tank, 100 l | 4 | 61 | 34 | 1.8 |
| one tank, 750 l | 1 | 19 | 11 | 1.7 |
| upper floor valved, slab direct, 60 l | 6 | 121 | 49 | 2.5 |
| two tanks, 750 l | 1 | 40 | 32 | 1.3 |
| two tanks, 100 l | 4 | 250 | 228 | 1.1 |
| two tanks, 35 l | 9 | 626 | 372 | 1.7 |

Re-measured first, as the brief asks, on one box: 162 Pi s for the 35 l house at the audit baseline 9b111749ab, 162 at the base, 155 to 171 at the predecessor, with 925 gradients each time. The cheaper step of #5045 and #5058 did not reach the valved walk.

## Why it is slow

A gradient walks 96 steps times the sub-steps. Each sub-step is about 50 small array operations on at most 97 rows, and nearly all the time is the cost of starting an operation, not of its numbers. Half of them ask whether a tank's bound binds (its ceiling, the pump's outlet, what it holds above the coldest zone). It seldom does: an earlier form of the prototype walked 550 of 90,896 steps again over the 35 l solve.

## Owners

| fact | owner |
|---|---|
| what a circuit draws, what a tank can back, what a ceiling refuses, standing loss | `valve_store.py`, unchanged law |
| the whole law of a valved sub-step | `_valved_flows` in `zone_physics.py`, unchanged; the single step keeps using it |
| the order in which a span's sub-steps are walked and when the bounds are asked | new: one walk class, in a module of its own beside `zone_physics.py` |
| the pump's heat as a function of the tank | `_nzone_pump_heat` in `thermal_model.py`, as an object, not a function with attributes set on it |
| whether a prepared plant still fits its parameters | `_prepared_plant`, by comparing the fields |
| one limit for a solve | `tests/stress.py`, derived from B1 |

## Shape

1. **Walk free, ask once.** A span's sub-steps are walked without the tanks' bounds, each written into an array `[sub-step, row]`. Then the same functions as today (`tank_bounded_draw`, `tank_charge_rate`) are asked once over the whole array.
2. **Where one binds**, the steps before it stand, that step is walked again by `_valved_flows`, and so are the next ones until a step in which nothing bound. Then the walk is free again, four steps first and doubling.
3. **Why it is exact.** A minimum or maximum that does not bind returns its argument, so leaving it out changes no float. The decision depends on the whole batch, the floats of a row do not: a row alone equals the row in a batch.
4. **Two tanks.** The share from the wood tank is fixed for a step only where it opens at exactly 0 or 1 for every row; the check recomputes it over the array. Otherwise it is computed per sub-step together with what each tank can give, because with an idle pump a small tank beside a warmer wood tank sits at its floor for hours, and the bound then binds in every sub-step.
5. **`wood_share` skips branches no row is in.** Same values.
6. **Always by the whole law:** a step with a second source on the flow.
7. **The pump's law is prepared per step.** Weather, derate and plan are folded once. `where(tank > ref, ratio, 1)` becomes the ratio at `max(tank, ref)`, which is exactly 1 at the reference. The two floors are left out only where the ratio at the hottest tank clears them. A COP map or a replaced COP method takes today's path. The ratio itself must stay spelled in `cop_law.py`; the prototype spells it in `thermal_model.py`, which the fixer must not copy.
8. **The stamp goes** (`assign_dropping_stamp`, `_stamp`): reading all 116 fields and comparing them takes 1.3 µs on a step of 19 to 89 µs. This removes both reflective writes of `zone_physics.py`. It also removes 91,584 calls, the largest growth of the replayed day. The pump-heat object removes one more in `thermal_model.py`.
9. **The standing tank** of a house without a valve is one function beside `buffer_loss_kw`, with the plant's constants read once for the horizon.

Kept: `ThermalModel.simulate_trajectory_batch`'s contract, payloads, entities, `Work`'s units (they are paced by measured speed per entry, so a dearer unit corrects itself). `work.py` and `solve_gate.py` need no change, so the roster's `files` can shrink by those two.

**Removed:** the throttled branch of `_run_span`, the closure's per-sub-step row index, `assign_dropping_stamp`, `_stamp`, the `stamp` slot, `_stood`'s horizon loop.

## One limit

60 s on a Pi 4. `reference_solve` takes about 0.023 s on this box, so 0.115 s on the assumed Pi, and the limit is about 520 reference solves on any machine. The fixer measures the unit once on the runner that records `tests/stress_budgets.json`. The check is per kind of house, in R13-STRESS-GUARD's rows: a kind under the limit may not rise above it, and a kind above stands in a list with its figure, which may only fall. The older "30-second" update survives only as a comment in `optimizer.py` (the cycling-cost paragraph); I found no check that enforces it. The comment goes.

- **#5508.** The row `summer/1z/space/valve` is recorded at 1.54 and costs 4.40 at the predecessor, 4.02 with the prototype, against a budget of 4.62. Its valve passes nothing all day, so there is little to win: re-record it with that reason, and print every row that has drifted from its record by more than the per-merge factor. Which merge made it dearer is not traced.
- **#5432.** Calls on the replayed day: 4,049,228 (23 December), 4,707,413 (audit baseline), 4,875,765 (predecessor), 4,602,588 (prototype). Gate the exact count as a ratchet in `tests/replay.py`. The prototype does not get back to December's count; the remaining 553,000 calls are spread over many modules. Whether the day's `cpu_ratio` is under 2.7082 again was not measured.

## Alternatives refused

- **One matrix per sub-step** (nodes, tanks and draws in one product), the literal "one array operation": prototyped (`mat.py`). 2.9 times per gradient for 35 l, little more than the exact walk. It adds in another order, so the descent ends elsewhere: `valve_storage` 40.35 to 40.36 in cost, with other schedules.
- **A step without subdivision, or coarser ones:** moves the plans of every small tank; refused by the ADR. Not prototyped.
- **The starts' gradients in one batch** (a higher `MAX_BATCH_ROWS`): no time won in three houses.
- **Longer spans** (`_SPAN_STEPS`): 16 to 96 win up to 28 % at 750 l, nothing at 35 l, and cost two-tank houses up to 2.3 times. Stays 8.
- **Moving the stamp into the class's own `__setattr__`:** the counter would fall and the mechanism would stay.

## Sites and null control

`git grep -nE 'simulate_nzone|_valved_flows|_run_span|nzone_valve_delivery|_nzone_pump_heat' -- custom_components` names the callers: the batch (through the free walk), the single step (unchanged, whole law), and the thermostat reference and learners (through the single step).

`prototype/eq2.py` compares 23 houses, each with 5 plans of 97 rows, full and end-only tracks, each plan alone, and 24 single steps: **23 of 23 equal to the bit.** They cover one and two zones; 35 to 750 l; a slab around the valve; two tanks, separate and joined, hot, cool and fired; outlet ceiling with charging offset; part-load derate; curve shift; low tank ceiling; no lift on the tank; COP at its floor; hot-water heat into the buffer; a tank opened below the rooms and above its ceiling. Not in it: three or more zone groups, a bent emitter, a COP map, a learned defrost derate, a second source. The fixer adds those rows from R13-STRESS-GUARD's matrix.

`tests/golden.py`, strict: the prototype's output equals the predecessor's in all 57 scenarios (in both trees 56 differ from the recorded fixtures on this box, which is not the recording environment). So **no golden is claimed**. Houses without a valve: equal there; the batch code they use changes only in point 9.

`tests/features_surface.py` passes, `tests/physics_metamorphic.py` passes. `tests/features_model.py` fails 9: 7 on the hybrid source that fail at 4e0551214 too, and 2 that are ours, the census of who reads the tank's loss and room. The walk must take both constants from `zone_circuits`, so that the census stands unedited. `tests/features.py` passes its 6,453 checks. All of these ran on the final prototype.

## Failing tests first

1. Replayed day: call count at most the new figure (`tests/replay.py`). Red today.
2. Solve of the 35 l house under the limit, and the listed figures of the two-tank kinds (`tests/stress.py`). Red today.
3. Reflective writes at most 13 (`tools/audit/archscore/counters.py`). Red at 15; the prototype reads 14 and the pump-heat object makes it 12.
4. Free walk equals the whole law to the bit over the 23 houses and the missing five (`tests/features_surface.py`, beside the span-scatter check). Green from the start: it is the guard. Its null arm must show that each bound did bind in some row, or it proves nothing.
5. A parameter edited in place, and one assigned, is seen by the next step. Green today, must stay so without the stamp.

Mutation targets: each term of the bounds' check dropped in turn; the re-walk starting one step late; the walk not returning to the whole law after a bound; the share's check; the floors left out without asking; one field left out of the comparison. Harnesses at both ends: `solve_cpu.py`, `valve_drift.py`, `cycle_calls.py` (on the finder refs, under `seats/`).

## Budgets

Architecture score, predecessor to prototype: dS 0, no rise. `tests/structure.py` refuses the prototype: functions over complexity 15 up 4, over 25 up 1, excess module lines up 46. The new module pays the lines; the free step is split into draw, wood side and balance, which costs about 0.1 µs a call. No raise is asked for. The new file is classified in `tests/closures.json`. Peak memory of a solve rises by 0 to 4 MB, to at most 8 (B5 allows 32).

## Order

1. Compare fields, drop the stamp, one standing tank, call ratchet (#5432).
2. The pump's heat as an object.
3. The walk and its equality test (#5434).
4. `wood_share`'s skips and the two-tank part.
5. The limit, its list, the re-recorded row and the drift print (#5508), on top of R13-STRESS-GUARD.

**Needed from the predecessor:** `step_nodes`, `_valved_flows`, `_Flows`, `_Step` and `StepOperators.laws` as they are at fb00892a5. If `_valved_flows` changes its arithmetic, test 4 says so. **Position:** in `optimizer.py` and `zone_physics.py` after R13-ONE-ENGINE-END, as `HOT-FILES.md` has it. In `optimizer.py` only the comment changes. **Five small repairs:** tibber-home and freq-split are not in these files. loop-reading changes the slab reading in `thermal_model.py`, away from these lines. block-floor and store-save were not on origin yet; the fixer reads them first.

**To R13-QUICK-SOLVE:** scaled by the factors above, the plan's estimates become about 6 s (one zone and a tank), 16 s (two zones and a tank) and 20 to 41 s (wood tank). These are not measured quick solves.

**A home sees** the same plan, sooner. No setting, entity or stored value changes.
