# Design: R11-SEAM-combi-split — a combi store's hot-water figures, recounted once

Base `4a08b5f060f92ac203d9de0300dcf4c541545906` (origin/main at read time; no predecessor, `After: none`, so no handoff head). Size L, decision 0014. Seat: designer-R11-SEAM-combi-split.

## 1. The measurement (the brief's first step), at the base

`PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange off_identity split_attrs`:

| row | rounds | DHW channel kWh_el | `dhw_heating_cost` | tap draw kWh_th | worst shortfall K |
|---|---|---|---|---|---|
| exchange | 3 | 23.492 | 66.175 | 7.830 | -1.030 |
| null (0 rounds) | 0 | 5.327 | 7.304 | 7.830 | 29.401 |

`off_store_bitwise=1`; `dhw_split` is published by the four hot-water readers on combi and by none on the separate install. The finding stands at this base: on the exchange row the hot-water channel is 4.41x the null row's for the same tap draw.

The two conditions were tested with a throwaway spike (scratch, not committed) that applies the recount below over the same day and also solves the separate install (`params(combi=False)`):

| row | R | recounted kWh_el | channel bitwise | `predicted_savings` |
|---|---|---|---|---|
| exchange | 0.2267700002581081 | 5.327 | 0 (moves, the point) | -22.6584539668547, unread by the recount |
| null | 1.0 | 5.327 | **1** | 28.481298803128247, unread |
| separate | 1.0 (no exchange) | 4.216 | **1** | 25.887829501774718, unread |

At zero rounds `_combi_flux_exchange` is called and returns its input array unchanged, so R is `sum(x)/sum(x)` = 1.0 exactly and `x * 1.0` is `x` bitwise. Savings (`optimizer.py:6015`, `baseline_cost - predicted_cost - deferred_cost`; the settled side books `ledger.observe_spot_and_settle_savings` on the total `energy` before any split, `coordinator.py:10066`) reads total power, never the split. **Both conditions hold; the recount is legitimate and is built.** On the exchange row the recounted forecast, priced linearly as the harness day has no PV, is 15.007 against 66.175; the build measures it through `paid_cost_of`.

## 2. The owning seam

One owner: `optimizer.py`'s `_combi_flux_exchange`. It is the one place that holds both the hot-water-only plan (its `dhw_power` argument, built with no space flux) and the plan the store executes (its return). It defines the **hot-water ratio** R = min(1, sum(input plan) / sum(returned plan)), 1.0 when the returned plan sums to zero, and publishes it once per solve. Every other module only reads R and never derives it:

- `dhw_planner.py` `_baseline_dhw_economics` (forecast): takes R as an argument;
- `coordinator.py`: carries R from the result into the action and the pending interval, and passes it on; `_planned_split` is **unchanged**;
- `heat_energy.py` `HeatEnergyMeter.booked_dhw_share` (settled): takes R and scales the hot-water share. `attribution` is **unchanged**.

Why the attribution and `_planned_split` stay on the mode split: their other readers want pump-mode time, not use. `_settle_interval_diag` (`coordinator.py:1314`) compares the model's space channel, whose input excludes the space heat the hot-water mode bought (that heat reaches the space model as `buffer_exo_kw`); `cop_duty`, `space_heat_kw`, `ran_hot_water` and `unplanned_charge` judge the pump's duty. Recounting there would make the diagnosis compare unlike quantities. The figure a user sees is the booking, and `booked_dhw_share` is its one reader on the settled side (`coordinator.py:10087`).

## 3. The shape

- `_combi_flux_exchange` returns (plan, R) instead of plan; its one call (`optimizer.py:4140`) threads R to the result builder. A new result field (prose name: the combi hot-water ratio, default 1.0) carries it; off combi it is 1.0 and never computed.
- `_baseline_dhw_economics` gains a ratio argument, default 1.0. `predicted_cost` stays `energy_cost_of(optimal_space + optimal_dhw)` from the **unrecounted** arrays (savings bitwise). Hot water's cost becomes `predicted_cost - energy_cost_of(optimal_space + optimal_dhw * (1 - R))`. At R = 1.0 the added term is `optimal_dhw * 0.0`, all zeros, and `optimal_space + 0.0` is `optimal_space` bitwise, so the null and separate rows keep their figure exactly.
- The coordinator writes R into the current action beside `dhw_power` and the pending interval beside `space_power`/`dhw_power` (`coordinator.py:9862`-`9863`); a pending interval without the key reads 1.0 (stored state from before the change).
- `booked_dhw_share(plan_split, ratio=1.0)`: an unplanned charge stays 1.0 (the whole-unit rule); otherwise `dhw_share(attribution) * ratio`. The space line takes the rest, so the two lines still sum to the metered energy.

```
solve:  space solve -> dhw plan P0 -> _combi_flux_exchange(P0) -> (P, R) -> result{dhw_power_schedule=P, ratio=R}
                                                                     |-> _baseline_dhw_economics(..., P, R) -> dhw_heating_cost
cycle:  result -> _current_action{dhw_power=P[0], ratio=R} -> pending -> settle: booked_dhw_share(split, R) -> DHW Energy/Cost
```

Invariants: total power and both savings figures bitwise; separate install and zero-round combi bitwise on every figure; the actuator's `dhw_power` command unchanged (R never reaches a write); the hot-water figure never exceeds the channel (R <= 1).

## 4. Alternatives

- **Net-flux energy ratio** (hot water's heat less the space side's net draw from `combi_space_net_kw` over the horizon): spiked, f = 0.964 on the exchange row, a recounted 0.844 kWh_el for a 7.830 kWh_th tap, below the tap's own floor at any DHW COP in the model. The horizon sum mixes the store's opening heat into the space side's draw. Lost on a wrong figure.
- **A re-build with zero space flux per solve**: the same number as R's numerator, one extra DHW plan build per combi solve; R reuses the plan already built. Lost on call count.
- **Recount inside `heat_energy.attribution` / `_planned_split`**: moves the diagnosis and COP duty off pump-mode time (section 2). Lost on the readers it would break.
- **Per-step pre/post split**: the exchange shifts charges in time, so a step's pre plan can exceed its post plan and the space line goes negative. Lost on sign.

## 5. Sibling sites

`git grep -n "booked_dhw_share\|\.dhw_heating_cost\|_baseline_dhw_economics(\|dhw_split_attributes(\|_planned_split(" -- custom_components`: `_planned_split` at `coordinator.py:1314` and `:10048` (unchanged, section 2); `booked_dhw_share` at `:10087` (changed); `dhw_heating_cost` published at `coordinator.py:3111` (reads the result, changes with it); `_baseline_dhw_economics` at `optimizer.py:5992` (changed); `dhw_split_attributes` at `climate.py:276`, `sensor.py:1371`, `sensor.py:1921` (unchanged callers; the string they publish changes). The space-only path (`optimizer.py:5722`-`5734`) has no hot-water channel: out of scope.

## 6. Evidence, by file

- **Failing tests first**, one per figure, in `tests/features.py`'s R10-COMBI-TANK-STORE block: forecast (exchange row's `dhw_heating_cost` equals the price of R times the channel, through `paid_cost_of`), settled (`booked_dhw_share` with ratio below 1.0 scales; unplanned charge stays 1.0), and the coordinator carrying R from result to pending.
- **Finder's harness, both ends**: `r10_combi_tank.py exchange` before and after; add an arm printing R and the recounted figures per row, as the spike did.
- **Null controls**: the null row (`_COMBI_EXCHANGE_ROUNDS = 0`) and `params(combi=False)` bitwise on `dhw_heating_cost`, DHW channel and `predicted_savings`, compared with `==` on the float, never a tolerance; the settled savings line bitwise across a combi interval with R below 1.0.
- **Goldens**: `tests/golden.py:843` records `dhw_heating_cost`. A combi fixture's value moves and is claimed in `tests/golden/claimed_drift.txt` (direction: down); any non-combi fixture moving is a defect, not a claim.
- **Mutation proof**: the ratio expression in `_combi_flux_exchange`, its min(1, ...) clip, the `(1 - R)` term in `_baseline_dhw_economics`, the ratio multiply and the unplanned-charge guard in `booked_dhw_share` (its ledger entries GUARD_OFF c6189501 and RETURN_DEL c46109ce must still be killed), and the pending default 1.0.
- **The sentence the recount makes false, same pull request**: `COMBI_DHW_SPLIT` in `custom_components/heatpump_optimizer/entity.py` reworded to the recount (the hot-water share, the space heat drawn from the store excluded, by the plan's ratio), the three README.md rows (600, 604, 630) and the combi row of docs/configuration.md (1079), and `check_combi_dhw_split` in `tests/doc_claims.py` re-pointed at the new sentence, never deleted.

## 7. Hot files, order, carries

Hot: `coordinator.py` (the cycle's), `dhw_planner.py` (shared with R11-OUTSIDE-DHW-SHORT-CHARGE and R11-OUTSIDE-HYBRID-SOURCE; an outside group lands first when both are ready, rebase on whichever merged), `optimizer.py`, `heat_energy.py`. R11-SEAM-docs follows this group. Carry received: R11-INTAKE-R10-RESIDUE item 5a1ba9c2 (this group's brief, Carry 0). Carries owed: none. No pinned grader registration, so no p1/p2 split.

## Notes for the fixer

- `coordinator_loc` and the other `tests/structure_budgets.json` metrics may sit at zero headroom: the coordinator change is two dictionary keys; read `python3 tests/structure.py` before committing and pay in the same module before asking for a raise. Carry: R11-SEAM-combi-split
- Never re-sum the recounted pair into a total: `space + dhw*(1-R) + dhw*R` differs from `space + dhw` in the last ulp (spike: 2.22e-16 kW), which would move savings off bitwise. Carry: R11-SEAM-combi-split
- R is one scalar per solve; a settled interval uses the R of the plan in force when it began, as every other pending key does. Carry: R11-SEAM-combi-split
