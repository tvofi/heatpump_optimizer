COMPLETE

# combi-stop-rule: what limits the written supply temperature on a shared tank

Code: refs/heads/handoff-wip/r12-combi-stop-rule, 49f6d69ba0059c176f0db00ffd9d8c0c870d50bf, one commit on 8cf2c9488e.

## Decision

**Keep the batch's rule (the store maximum), add one bound inside the power-feedback loop, and do not let the migration carry the old hot-water limit over.**

The bound removes heat nobody asked for. It does not save money: against the join it is neutral with one zone and costs about 4 % in a mixed store with two zones. Against v11.3.5 it is even.

**Fix before the release: `tests/features.py` does not compile on 8cf2c9488e.** Both parents compile; the merge left `params=None` twice in one call (line 77302, SyntaxError). It is not in my commit. `repro/features_syntax.patch` removes the second one. With it the script stops further on, after 748 passing checks: the stand-in config is a plain dict, and `thermal_learning.py` 802 (`_load_folds`) reads `heat_pump_power_entity` from it. That second stop is not repaired, so everything behind it is unread on the join.

## For the release notes

On a tank shared by heating and hot water, the pump stores heat up to the tank's own maximum, but only when the plan asks for it. Otherwise power feedback no longer raises the supply temperature once the tank is as warm as the hot water, the heating and the plan need.

## 1. Fault or plan?

Both occur; they are told apart by what the plan has the store do.

- **Most writes over 45 are neither.** The set-point is the pump's outlet, which stands 5 to 8 K over the store at power. In the layered one-zone house in cold weather the loop writes up to 51 while the store never passes 44.
- **The fault.** The loop writes the measured supply plus 1 K for each kW the draw is under the level, and never less than 0.3 K under that supply. A pump that draws more than planned carries the target up with its own water. Mixed store, one zone, mild: plan 1.4 kW with the store falling to 30, draw 2.9 kW, written 53 to 55; the store gains up to 6.5 K before the next solve.
- **Where it shows.** Of the 32 houses, the store passes 45 while the loop writes only in mixed stores in mild weather, and in one house with separate tanks (two zones, mild, 49).
- **How far it goes.** The next solve reads the hot store and corrects it. The highest store was 50.7 on the join; with the change 45.6 to 49.1 in the same house over three starts. In the one cell run with a solve each 30 minutes instead of 60, the fault did not appear.

## 2. The bound

`flow_limit.store_over_need_k`, read in `_feedback_running`. Asked of the store: the hot-water set-point, the emitters' curve, and the plan's own store from the solve to the end of this step, whichever is highest. Past that, the target falls under the supply by the excess. One rule for layered, mixed and tank in tank, no new threshold.

Hot-water set-point 45, store maximum 70, supply 45 / 47 / 49 / 52 / 54.5:

| | written |
|---|---|
| join, any plan | 46, 48, 50, 53, 55 |
| change, plan lets the store cool | 45, 44.5, 44.5, 44.5, 44.5 |
| change, plan charges to 55 | 46, 48, 50, 53, 55 |
| change, plan charges, store maximum 50 | 46, 48, 50, 49.5, 49.5 |
| separate tanks, before and after | 46, 48, 50, 53, 55 |

Two forms were tried and rejected on the one-zone houses: they also acted below the hot-water set-point, separate tanks included, and made cold houses colder. Their sources are `repro/cand1_pump_arbiter.py` and `repro/cand2_pump_arbiter.py`. The second: 39.8 K·h too cold against 29.9 over 16 house-days, at the same cost.

**Separate tanks keep the fault.** Bounding them cost comfort in the cold (1.9 to 4.9 K·h in a day), so they are left as in v11.3.5.

## 3. The migration: no

Layered store, one zone, seven days, cheap nights. "45" is the old hot-water limit carried over as store maximum.

| week | store maximum | cost | electricity kWh | K·h under 20.5 | store at most |
|---|---|---|---|---|---|
| cold | 70 | 370.4 | 370.9 | 27.2 | 44.0 |
| cold | 45 | 394.2 | 343.4 | 59.1 | 39.9 |
| mild | 70 | 146.8 | 136.9 | 34.1 | 44.1 |
| mild | 45 | 147.8 | 133.7 | 32.4 | 39.9 |

It would cost 23.9 (6 %) in the cold week with colder rooms, and 1.0 in the mild one. The store stops about 4 K lower, some 1.7 kWh of heat for each full charge: a limit of 45 at the pump's outlet leaves the store near 40.

## 4. Cost and comfort

Cost is corrected for the heat left in the house at the end. One day a cell, currency of the price profile (SEK).

The houses where the change acts (mixed store, mild, cheap nights), mean over the same starts:

| | starts | v11.3.5 | join | change | spread between starts |
|---|---|---|---|---|---|
| one zone | 4 | 33.88 | 33.52 | 33.94 | 2.0 to 4.9 |
| two zones | 3 | 45.32 | 43.26 | 45.06 | 0.7 to 1.7 |

- No room was under 20.5 in any of these. Hot water: 2.1 K·h under 42 in one two-zone start (0 before), otherwise under 0.8.
- **Two zones: the join is cheaper than the change in all three starts, by 1.2 to 2.5.** The unasked heat happened to be stored in cheap hours.
- Elsewhere the change does nothing. Cells run twice with identical figures: layered (cold, and set-point 40 cold and mild), tank in tank (mild), separate (mild), mixed (set-point 40, cold). In the remaining combi cells the store never passes 45, so the bound cannot act; that is inferred, not run.

Join against v11.3.5, 24 house types: sum over 29 cells 1392 against 1520, K·h under 20.5 80.6 against 210.1. The join costs more in two layered one-zone cells at a flat price (cold 58.7 against 55.6, mild 25.4 against 24.2), in both with warmer rooms.
**Worse than v11.3.5, from the batch and not from this change:** hot water in two-zone cold houses, K·h under 42: layered 3.7 against 0.7, tank in tank 2.9 against 0.4, separate 12.2 against 7.2. One start each.

## 5. The pin

In `_r12_safety_s0_pins`: the loop at the five supplies with a plan that cools the store, one that charges it, and one that charges it only in a later step; separate tanks as null control. Red without the change, and with each of four mutants: no plan store, no hot-water need, the whole horizon instead of this step, every store instead of combi.
The older pin at store maximum 45 asked for exactly 45 five times; it now asks for 44 to 45, since the bound can write a step lower.

## Scripts on the change

| script | rc | last line | against 8cf2c9488e |
|---|---|---|---|
| features_actuation | 0 | ALL 739 FEATURE CHECKS (ACTUATION SEAM) PASSED | |
| features_dhw | 0 | ALL 209 FEATURE CHECKS (DHW SEAM) PASSED | |
| guard_pins | 1 | IndexError: tuple index out of range | known stop in `_brc_zero19_pins`. Run past it: 6 of 1105, the same six on both |
| features_model | 1 | 4 of 1187 FEATURE CHECKS (MODEL SEAM) FAILED | the known four |
| structure | 1 | message: main's history keeps it and never a pull-request body. | the known two reds; module_excess_loc 16718, one line over the join's 16717 (budget 16698) |
| entities (extra) | 1 | 2 of 3498 ENTITY CHECKS FAILED | the same two on both |
| features (extra) | 1 | SyntaxError: keyword argument repeated: params | the same on both, see Decision. With the patch: the same 748 checks pass on both, then the same stop |

The one extra line in `pump_arbiter.py` is the call. No budget was raised.

## Limits

- Simulated: plant, pump and store are `repro/combi_loop.py`, not a measured house. The pump is small for the cold cells (4 kW), so rooms run cool there on every tree.
- A solve each 60 minutes; more frequent solves make the fault smaller.
- The charging offset stays at its 5 K prior; nothing is learned during a run.
- v11.3.5 was not run for two zones at a flat price (8 cells): stopped to save machine time.
- The first cells (`logs/m1`, `m2`, `q3`) carry no set-point in their rows; `pair.py` reads it from `dhw_max`.
- The checks of this loop in `features.py` lie behind its stop and were not reached. In their place the tests' own controller simulation (`plants._fb_sim`, separate tanks, four settings) was run on both trees: identical writes.
- No gate run, no prepr.sh, no pull request, and no mutation ledger entries for the new lines.
- The report the brief names, 0633f765af, was read at the ref's later tip 87df06e050.
