# Design: R13-HOT-WATER-STEP, one hot-water charge and one settling pass

Base: `origin/main` at `4989674191b5` (the three hotfixes). Group entry: `plan/r13` at `e4dd4e526652`, ADR-R13-005. Predecessor R13-SEAM-SOLVE-RECORD is
not built: section 7 says what to re-read. `spike/` holds the prototypes and every measurement; it never merges.
Findings: #5115 (D2-s1-72), #5327 (D0-s1-01), #5330 (D0-s2-01), #5333 (D0-s3-01), #5437 (D9-s1-76). All five reproduce on the base.

## 1. Who owns which fact

| fact | owner | who reads it |
|---|---|---|
| the heat one charge step puts in the tank: COP, taper, outlet limit, the share left below | `dhw_charge_kw` in `thermal_model.py` | the three walks, `_with_dhw_power` in `optimizer.py` |
| the tank under a plan, and each step's charge | one walk in `thermal_model.py`, behind `simulate_dhw_only` | planner, objective, published walk |
| which charge steps ship | `ship_charges` in `dhw_charges.py`; its last act is the new pass `settle` | `dhw_planner.py` |
| what the pump did in a step | `duty_ledger.py` | sensor, diagnostics |

One seam, hot water. `optimizer.py` is only a caller: it stops computing a charge of its own.

## 2. Shape

1. **One charge.** `dhw_charge_kw` applies `outlet_bounded_kw` itself. Today the joint walk adds the bound by hand, the others get it inside
   `simulate_dhw_step`, and `_with_dhw_power` has none. The bound in that step stays for callers that hand it bare heat; applied twice it changes nothing.
2. **The objective walks the tank.** `_with_dhw_power` takes the tank's start and its draws as one pair and walks it once per hot-water plan, at the first
   row's compressor level; each row's heat is then taken at its own level on that tank. Its fixed mid temperature goes.
3. **`settle`, the last act of `ship_charges`.** Rounds over whole steps; each tries to drop a charge, move one of the four dearest to one of the eight
   cheapest free steps, or add one where the tank is short. The best trial is kept when the plan then misses no more in total, every charge still runs and
   can start, no ceiling breaks, and energy plus priced shortfall (`hot_water_breach_cost`) falls. At most 24 rounds.
4. **Heat is added only for a need some plan can serve.** One walk at full power in every free step says which needs those are.
5. **The least-run stage walks only as far as it reads** (#5437): `_apply_dhw_min_run` refreshes its reference up to the next slot tested, not to the end.
6. **`no-rise` waits for the heat.** Two conditions join the flat tank: the plan's own `dhw_temp` rises `TANK_RISE_C` in that step, and the tank is still flat one
   step later. Until then the row is held. A step planned to rise less closes on what the pump did. With no plan curve the rule stays today's.

```mermaid
sequenceDiagram
  dhw_planner->>dhw_charges: ship_charges (plan, tank, limits)
  Note over dhw_charges: commit_charges, hold_to_the_hour, settle
  dhw_charges-->>dhw_planner: whole charges
  optimizer->>thermal_model: the plan, the tank's start and draws
  thermal_model-->>optimizer: each step's heat below, per row
```

Rules added, each with its general reason: **dearest first** and **never more missed** are the objective's own order (hot water outranks money). **Only a servable
need** (4): the shortfall price is about a thousand times the power price, so a need no plan can meet would buy power without end. **One step's wait** (6): the
ledger's own grid, no new number. The trial counts (4, 8, 24) bound work only.

Invariants: rooms' objective unchanged; no entity, attribute, setting, service or store key changes; a house without hot water gets the same bits.
`settle` must also obey `ctx.top_kw` (the prototype's added charge does not read it) and leave pins to the overlay after it.

## 3. What goes

The mid temperature in `_with_dhw_power`; the outlet bound written beside `dhw_charge_kw`; `_dhw_raise_fits`, folded into the lazy stage (88 lines to about 36);
`hold_steps` and the `limited` read in `shows_a_cycle`, which no store sets (carries 3 and 23).

## 4. Measured on the prototype (`spike/bench2.py`, arm `rowsw`; `spike/verdict.py`; `spike/live.py`)

| finding, its own harness | base | new |
|---|---|---|
| #5115 largest buffer gap, K (`h72w.py`) | 2.7951 | 0.0000 |
| #5327 dearer than the best plan, SEK a day | 1.2489 | 0.1082 |
| #5330 dearer than after moves, SEK a day | 1.0200 | 0.0000 |
| #5333 surplus over 29 cells, SEK a day; redundant steps | 5.0823; 91 | 1.6609; 0 |
| #5437 tank steps of the stage, 24 h and 48 h; same bits in 16 of 16 houses | 9784; 30444 | 5880; 17618 |

| control, three price seeds | plans | miss more | miss less | bill a day | rooms under 20.5 C |
|---|---|---|---|---|---|
| 1: 68 houses with a tank of their own | 204 | 0 | 0 | -0.07 SEK | -0.02 K h |
| 2: layered, tank in tank, uniform; one and two zones; limit none, 45, 55 C | 162 | 0 | 28 | -0.15 SEK | +0.49 K h |
| extra: uniform at a part-load derate of 0.3, two seeds | 16 | 1 (0.07 K h) | 3 | -0.09 SEK | +0.03 K h |
| extra: a disinfection cycle due, all four stores, one seed | 32 | 0 | 0 | +0.04 SEK | -0.10 K h |
| null: shape 2 alone (arm `walk`) on stores with no share below, one seed | 36 | 0 | 0 | 0 | 0 |

- **Cold two-zone houses: no planner fault.** Driven 24 h at -12 C, four houses a store: tap water under 42 C inside the use windows is 0.00 K h for separate
  and layered stores, before and after. All of the shortage (3.01 layered, 3.11 separate, 2.48 layered with one zone) lies outside the windows, where the plan owes only the
  idle minimum. So the bound of commit `49f6d69ba0` is not taken, and the help page's sentence about running short is not true of the set use hours: it goes.
- **Need above the outlet limit** (layered, limit 50, tap 45): missed 21.11 to 16.74 K h; the least any plan can miss is 16.72. Cost 0.72 SEK a day. With a 45 C limit on the coldest days it pays 2.1 to 2.4 SEK for 0.3 K h, the price of the order water before money.
- **Rooms in uniform stores under a 45 C limit** get colder on cold days: two zones at -12 C, 0.6 K on average, 11.5 SEK a day cheaper. The old plan counted
  heat the pump cannot give. On the solve's own objective with the true heat the new plan scores 2.8 to 4.6 better in the three seeds (`truth.py`). Of 18 cold uniform plans
  four score worse: three by 0.02 to 0.15, one by 5.55, where the rooms' descent ends elsewhere. The fixer re-runs that one after its predecessors.
- **Verdict**, 350 planned steps in 136 charges, a pump that obeys: wrongly `no-rise` 191 today, 0 new; with heat 5 and 10 minutes late 209 and 258 today, 4 and 10 new.
  A pump whose heat never arrives is still named in 100 of the 136 charges (136 today, when nearly everything was named).
- **Work**: own-tank solves +0.10 s of 2.7 s CPU; a 48 h horizon +0.27 s of 2.30 s, before the lazy stage gives some back. Walking every row took 12 s where one walk takes 4 (`eq.py`: 48 times less, 2e-5 apart).

## 5. Refused

- **The store program as a further candidate** (arm `prog`): own-tank houses at a 50 C limit miss 0.14 to 0.24 K h more.
- **Deleting the least-run stage**: 14 of 68 own-tank houses miss up to 0.08 K h more. **Deleting `hold_to_the_hour`**: 38 of 54 stores miss more, up to 1.90.
- **Chasing every need** (arm `settle` without rule 4): in uniform stores under a 45 C limit 10 to 14 SEK a day more than this design, for 2.5 to 3.0 K h less of 33 to 42 missed.
- **A longer fixed wait for the verdict**: 191 of the 350 steps are flat in the plan itself; no wait mends those.

## 6. Sites and setups

`grep -nE "dhw_heat_kw|outlet_bounded_kw|charge_below_kw"` over the package. Covered: the joint walk, `extend_dhw_temps`, `uncoupled_dhw_tracks` in `zone_physics.py`, `_with_dhw_power`.
Left: the store program, `_cycle_run_up`, the cost program and the greedy planner size a charge per unit of COP and are judged on the bounded walk afterwards; `away.py` prices one reheat.

| setup | behaviour |
|---|---|
| no hot water | same bits |
| own tank, with or without a coil in the wood tank | `settle` only; the coil is already in its draws. Controls 1 and 2 hold no coil house: the fixer adds one |
| layered, tank in tank (nothing below) | `settle` only |
| uniform (share below) | `settle` and the walked charge |
| no power meter or tank sensor | verdict as today: `unmeasured`, or the mode decides |
| disinfection due | the run-up is part of the need `settle` holds: nobody misses more (section 4) |

## 7. Evidence, commits, order

Every commit must be green alone, and every new test must fail on the base.
1. `tests/features_model.py`: batch and joint walk give one buffer, uniform store with limit 60 (2.7951 K today); null: share below 0. Then the one charge and the walked tank.
2. `tests/features_dhw.py`: the lazy stage gives the same plan for fewer tank steps; null: the joint raise still walks twice. Then the stage, and `hold_steps` out with its pins in `tests/guard_pins.py`.
3. `tests/features_dhw.py`: #5330's day drops the 17:00 step; a need over the limit buys nothing; a start the pump would refuse is not taken; `top_kw` holds; null: flat price, no move. Then `settle`,
   as three functions, so `functions_cc_over_15` does not rise.
4. `tests/block_duty.py`: a charge two minutes old, a step planned to rise 0.3 K, heat one step late; null: Bankaifan's 21:30 step stays `no-rise`. Then the verdict.
5. The set-point for a combi store rounded up to the tap's need, as `dhw_step_target_c` already says (carry 21): test first, written 55.5 for 55.88.
6. The help page's sentence, its report line and its six texts, if R13-HELP-PAGE is on main.

Mutation targets: the four conditions of `settle`, the servable mask, the bound in `dhw_charge_kw`, both new conditions of the verdict. `spike/bench2.py` becomes the group's harness in `dev/audit/harnesses/`.
Goldens: `tests/golden.py` with the pass moves 18 fixtures outside the may-drift list and 13 inside it (`spike/goldens.txt`).
Claims go in `tests/golden/claimed_drift.txt`, direction: dearest hot-water steps dropped or moved. Houses without hot water do not move.
No budget is raised, `duplication_copies` and `params_over_10` included. The pair in shape 2 is one argument for that reason.

Order in `optimizer.py`: after R13-SEAM-SOLVE-RECORD and R13-SEAM-SPEED. If the solve record already carries a tank walk, `_with_dhw_power` reads that one instead of walking. From R13-SEAM-STEP-KERNEL
(`handoff-wip/r13-step-kernel-wip`, `b8dd30039d`) it needs only that the batch keeps booking `store_below_kw` step by step; that branch leaves it. Of the five small repairs only loop-reading opens
`thermal_model.py`, at the return-temperature reading, not in these lines; the joint repair of store-save, block-floor and freq-split stays in other files.

**Carries** (live roster `29d53588e6ed`, by number). Closed here: 1, 3, 8, 21, 23. Measured, not this group's: 20 (section 8). To R13-SEAM-OBJECTIVE: 5, 6, 9, 12, 13, 14, 17 (the rooms' descents and the one judgement of missed water).
To R13-SEAM-SOLVE-RECORD with the rest of P08 and P09: 15, 16. To R13-SEAM-READINGS: 10, 25. 7: the derate row above; the fixer repeats it. Not measured here, no finding, needs a row of its own: 0 (groups fed straight from
the store), 2, 4, 18, 22, 24 (disinfection in a store the slab draws on), 11, 19 (the 57 C pump).

## 8. What a home sees, and what the owner decides

On updating: one new plan. Hot water is as warm in the use hours; single charges at the dearest hour go. Homes with a mixed combi tank and a low outlet limit save money and have cooler rooms on the coldest days.
"Hot water without a tank rise" shows far less often. Nothing is to be set.

Owner: (a) a home whose pump cannot reach the wanted tap temperature: pay 10 to 14 SEK a day for water 0.1 C warmer on average? This design says no. (b) A mixed combi tank whose owner has not said it is mixed is planned as layered
and is 23 to 24 K h a day short inside the use hours, against 1.1 once answered (`live.py`, arm `aslayered`): ask until it is answered? That belongs to R13-SETTINGS-TABLE.
