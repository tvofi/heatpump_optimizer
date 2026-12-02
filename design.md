# R11-SEAM-combi-split: design note (architect note, decision 0014)

Base 4a08b5f060f92ac203d9de0300dcf4c541545906 (origin/main at dispatch; no predecessor handoff head, `after: none`). Finding: R11-INTAKE-R10-RESIDUE item 5a1ba9c2, carried verbatim in the brief.

## 0. The measurement (the brief's first step)

`PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange split_attrs` at the base:

| row | rounds | dhw kWh_e | dhw_heating_cost | tap kWh_th | worst shortfall K |
|---|---|---|---|---|---|
| combi, exchange | 3 | 23.492 | 66.175 | 7.830 | -1.030 |
| combi, null (0 rounds) | 0 | 5.327 | 7.304 | 7.830 | 29.401 |

`split_attrs`: the four hot-water readers publish `dhw_split` on combi (1 each), the space reader and every separate-tank reader do not (0).

A spike (scratch, not committed: it wraps the optimizer's DHW build to capture the settled hand-in series, the space side's net flux the exchange hands hot water, and solves the same day with combi on and off at the exchange's rounds and at 0) gives the recount's input and both conditions:

| row | space heat drawn from store kWh_th | hot-water fraction | dhw kWh_e recounted | predicted_savings |
|---|---|---|---|---|
| combi, exchange | 55.297 | 0.1240 | 2.914 | -22.6584539668547 |
| combi, null | none (series absent) | 1 (no recount) | 5.327 | 28.481298803128247 |
| separate, exchange | none | 1 | 4.216 | 25.887829501774718 |
| separate, 0 rounds | none | 1 | 4.216 | 25.887829501774718 |

The exchange books 23.492 kWh_e to hot water for a 7.830 kWh_th tap: 87.6 % of the store's outflow over the day is space heat. **Both conditions hold at the base**: the separate-tank install and the combi null row carry no space-flux series, so the recount has no input there and returns its argument unchanged; savings is `baseline_cost - predicted_cost - deferred_cost` in `HeatPumpOptimizer.optimize`, priced on the total of the two channels and never on the split. The recount is built.

## 1. The owning seam

**Owner: `heat_energy.py`.** It already holds "the one owner of the choice" of the split (`attribution`) and the money booking's share (`HeatEnergyMeter.booked_dhw_share`), imports only `const`, `drift` and `pump_mode`, and is free of Home Assistant, so the optimizer and the DHW planner can call it without a cycle. Callers only:

- `optimizer.py`: produces the input (the settled space-flux series inside `_combi_flux_exchange`, today a local discarded at return) and hands the fraction to the forecast and to the result.
- `dhw_planner.py`: `_baseline_dhw_economics` calls the owner's recount for `dhw_cost`; the rule is not restated there.
- `coordinator.py`: carries the fraction from the result into the action and the pending interval, and passes it to `booked_dhw_share` at the settlement; `_planned_split` itself does not change (it is the commanded split, which the learners read).

`tests/seam_map.json` maps none of these symbols, so no seam entry moves. One concern, one owner: no split is needed, so step 2 does not stop.

## 2. The shape

Rule (new, in `heat_energy.py`, named in prose until it exists): **the combi hot-water fraction** = tap kWh_th / (tap kWh_th + space kWh_th drawn from the store), over the solve's horizon, where space drawn = sum of max(-space net flux, 0) * dt over the exchange's settled series. `None` when no series exists (separate tank, combi with zero rounds, exchange not run). A horizon fraction, not per step: the store time-shifts heat, so a step that charges has no draw to apportion against.

Recount: hot-water kW' = hot-water kW * fraction; space' = total - hot-water'. With `None`, the caller's existing expression runs unchanged (not multiplied by 1.0), which is what keeps the null rows bitwise.

Interfaces that change:
- `_combi_flux_exchange` returns the settled series beside the plan (or the optimizer keeps it on the solve); one new field on `OptimizationResult` carrying the fraction, `None` off combi.
- `_baseline_dhw_economics` takes the fraction; with it, `dhw_cost = predicted_cost - cost(total - recounted hot water)`. `predicted_cost` and `baseline_cost` stay priced on the unrecounted total, so savings is untouched by construction.
- `booked_dhw_share(plan_split)` takes the fraction and scales its result, the unplanned-charge branch included (1.0 * fraction).
- The action and pending dicts gain one key carrying the fraction (`optimizer.py:6766`'s action build, `coordinator.py:9863`'s pending).
- `entity.COMBI_DHW_SPLIT` is re-pointed: the hot-water figures count hot water's share of the store's outflow; space heat drawn from the store books as space. The attribute name `dhw_split` and its readers stay.

```
optimize ─ _combi_flux_exchange ─(plan, space-net series)─▶ heat_energy fraction
   │                                                           │
   ├─ _baseline_dhw_economics(…, fraction) ─ heat_energy recount ─▶ result.dhw_heating_cost (forecast)
   └─ result.fraction ─▶ action ─▶ coordinator pending ─▶ settle: meter.booked_dhw_share(split, fraction)
                                                                 ─▶ dhw_energy_kwh / dhw_cost / ledger "dhw" (settled)
```

Invariants: total power, `predicted_cost`, `baseline_cost`, `predicted_savings` and every energy total's sum are unchanged on every install; separate tank and combi null bitwise on all published figures; the actuator's commanded `dhw_power` is unchanged (the pump really runs in hot-water mode).

## 3. Alternatives

- **Recount inside `attribution`.** Lost: `attribution` also feeds the learners (`cop_duty`, `ran_hot_water`, `space_heat_kw`, `unplanned_charge`; callers at `coordinator.py:980`, `:1012`, `:1106`, `:1314`, `:5235`, `:9764`), whose question is which duty the compressor ran, not who consumed the heat; recounting there would mis-file DHW-mode COP samples as space.
- **Recount the plan arrays in the optimizer** (publish a recounted dhw schedule). Lost: `dhw_power_schedule` drives the actuator and the forecast rows (`coordinator.py:4800`); a second schedule doubles the state the result owns, and the settlement still needs the rule for the observed dwell, so the rule would live in two modules.
- **Per-step fraction.** Lost: undefined on charge-only steps, and it makes the forecast's split depend on step alignment the store does not have.

## 4. Sibling sites

`git grep -n "_planned_split(\|\.attribution(\|_baseline_dhw_economics(\|dhw_cost\b" -- custom_components/` at the base. Covered: `coordinator.py:10087` (`booked_dhw_share`, settled energy, cost and ledger), `dhw_planner.py:454` (forecast), `optimizer.py:5992` (its caller). Out of scope, with reason: every `attribution(`/`_commanded_split` reader in `coordinator.py` and `heat_energy.py:452`/`:467`/`:596` (learners, section 3); `coordinator.py:1314` (the diagnosis record compares the space model against space power, a physics figure); `coordinator.py:3989`/`:2365` and `sensor.py:1990` (payload plumbing that reads the totals the settlement books).

## 5. Evidence, by file

- Failing tests first, one per figure, in `tests/features.py`'s R10-COMBI-TANK-STORE block: (a) forecast: the exchange row's `dhw_heating_cost` equals predicted minus the cost of the recounted space and is below the unrecounted 66.175 at the base; (b) settled: on a combi pending interval with a fraction, `booked_dhw_share` books hot water times the fraction, observed dwell and unplanned charge each; (c) the fraction itself from a hand-built series (draw 1, space drawn 3, gives 0.25).
- Null controls (bitwise, `==` on floats, printed by the harness): separate tank and combi zero-rounds rows of `exchange` give identical `dhw_kwh`, `published_dhw_heating_cost`; `predicted_savings` and `predicted_cost` identical before and after on all four spike rows. The fixer adds the spike as an `exchange` arm output (fraction, recounted kWh, savings) so the finder's harness prints both ends.
- Goldens: no value golden carries a combi install (`git grep -il combi -- tests/golden` lists only `claimed_drift.txt` and `config_flow.json`); none should move. A moving separate-tank golden is a defect, never a claim.
- Mutation proof targets: the fraction's numerator/denominator and its `None` guard; the multiplication in `booked_dhw_share` and its unplanned-charge branch; the `None` branch in `_baseline_dhw_economics` (mutating it to always recount must break the separate-tank bitwise control).
- Docs in the same pull request: `entity.COMBI_DHW_SPLIT`, README.md rows at 600, 604, 630, docs/configuration.md row at 1079, and `check_combi_dhw_split` in tests/doc_claims.py re-pointed to the new sentence, never deleted.

## 6. Hot files, order, carries

Hot: `coordinator.py`, `optimizer.py`, `dhw_planner.py`, `heat_energy.py`, `entity.py`. `dhw_planner.py` is shared with R11-OUTSIDE-DHW-SHORT-CHARGE and R11-OUTSIDE-HYBRID-SOURCE: an outside group lands first when both are ready; rebase and re-measure section 0. R11-SEAM-docs follows this group. Carries owed: none; received: R11-INTAKE-R10-RESIDUE item 5a1ba9c2. The coordinator change is a pass-through (one pending key, one argument); a `coordinator_loc` budget at zero headroom is paid inside the coordinator, not raised.

## Notes for the fixer

- The exchange's settled series is the last hand-in before the commit build; when the committed plan is kept, the fraction still uses that series (the commit is judged against it). Re-measure the spike after any rebase. Carry: R11-SEAM-combi-split
- A forecast day with no tap draw and no space draw has a zero denominator: the fraction is `None`, not 0 or 1. Carry: R11-SEAM-combi-split
