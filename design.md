# R11-SEAM-combi-split: design note (architect note, decision 0014)

Base 4a08b5f060f92ac203d9de0300dcf4c541545906 (origin/main at dispatch; no predecessor handoff head, `after: none`). Finding: R11-INTAKE-R10-RESIDUE item 5a1ba9c2, carried verbatim in the brief.

Revision 3, answering `Design review: revise 82a7906542 class-open` (design-verdict/R11-SEAM-combi-split at 175e3293e3): items 1-4 and the ordering decision are answered in sections 2, 4, 5 and 6. Correction: 89272b3b12, pushed by this seat before it read that verdict, replaced 82a7906542 with an unrevised note and is superseded by this one, which is 82a7906542 revised. Section 0 re-measured at the base by this seat: identical RESULT lines, and the spike's space draw 55.297 kWh_th again (7 hand-in builds on the exchange row, 0 on the null and separate rows).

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

- `optimizer.py`: produces the input (the settled space-flux series inside `_combi_flux_exchange`, today a local discarded at return) and hands the fraction to the forecast and to the result. The series is recorded on the solve inside the exchange's `build` closure, beside the `opt._dhw_requirement` it already writes there, so the exchange's return lines and return shape do not change (section 6's ordering).
- `dhw_planner.py`: `_baseline_dhw_economics` calls the owner's recount for `dhw_cost`; the rule is not restated there.
- `coordinator.py`: carries the fraction from the result into the action and the pending interval, and applies the owner's recount to the settled hot-water energy only; `_planned_split` and `booked_dhw_share` do not change (they are the commanded duty, which the learners and the reason partition read).

`tests/seam_map.json` maps none of these symbols, so no seam entry moves. One concern, one owner: no split is needed, so step 2 does not stop.

## 2. The shape

Rule (new, in `heat_energy.py`, named in prose until it exists): **the combi hot-water fraction** = tap kWh_th / (tap kWh_th + space kWh_th drawn from the store), over the solve's horizon, where space drawn = sum of max(-space net flux, 0) * dt over the exchange's settled series. `None` when no series exists (separate tank, combi with zero rounds, exchange not run). A horizon fraction, not per step: the store time-shifts heat, so a step that charges has no draw to apportion against.

Recount: hot-water kW' = hot-water kW * fraction; space' = total - hot-water'. With `None`, the caller's existing expression runs unchanged (not multiplied by 1.0), which is what keeps the null rows bitwise.

Interfaces that change:
- `_combi_flux_exchange` keeps its return shape and records the settled series on the solve (section 1); one new field on `OptimizationResult` carrying the fraction, `None` off combi.
- `_baseline_dhw_economics` takes the fraction; with it, `dhw_cost = predicted_cost - cost(total - recounted hot water)`. `predicted_cost` and `baseline_cost` stay priced on the unrecounted total, so savings is untouched by construction.
- `booked_dhw_share(plan_split)` is unchanged and still returns the duty share. At the settlement (`coordinator.py:10087-10089`) the hot-water energy becomes `energy * recount(dhw_share, fraction)`, the owner's function (identity on `None`, so the unplanned-charge branch's 1.0 recounts to the fraction on combi and stays 1.0 elsewhere). The local `dhw_share` itself is not reassigned: the T6 reason partition at `:10136` (`metered_dhw = metered * dhw_share`) keeps the duty share (verdict item 1, disposition in section 4).
- The action and pending dicts gain one key carrying the fraction (`optimizer.py:6766`'s action build, `coordinator.py:9863`'s pending).
- `entity.COMBI_DHW_SPLIT` is re-pointed: the hot-water figures count hot water's share of the store's outflow; space heat drawn from the store books as space. The attribute name `dhw_split` and its readers stay.

```
optimize ─ _combi_flux_exchange ─(plan, space-net series)─▶ heat_energy fraction
   │                                                           │
   ├─ _baseline_dhw_economics(…, fraction) ─ heat_energy recount ─▶ result.dhw_heating_cost (forecast)
   └─ result.fraction ─▶ action ─▶ coordinator pending ─▶ settle: heat_energy recount(booked_dhw_share(split), fraction)
                                                                 ─▶ dhw_energy_kwh / dhw_cost / ledger "dhw" (settled)
```

Invariants: total power, `predicted_cost`, `baseline_cost`, `predicted_savings` and every energy total's sum are unchanged on every install; separate tank and combi null bitwise on all published figures; the actuator's commanded `dhw_power` is unchanged (the pump really runs in hot-water mode).

## 3. Alternatives

- **Recount inside `attribution`.** Lost: `attribution` also feeds the learners (`cop_duty`, `ran_hot_water`, `space_heat_kw`, `unplanned_charge`; callers at `coordinator.py:980`, `:1012`, `:1106`, `:1314`, `:5235`, `:9764`), whose question is which duty the compressor ran, not who consumed the heat; recounting there would mis-file DHW-mode COP samples as space.
- **Recount the plan arrays in the optimizer** (publish a recounted dhw schedule). Lost: `dhw_power_schedule` drives the actuator and the forecast rows (`coordinator.py:4800`); a second schedule doubles the state the result owns, and the settlement still needs the rule for the observed dwell, so the rule would live in two modules.
- **Per-step fraction.** Lost: undefined on charge-only steps, and it makes the forecast's split depend on step alignment the store does not have.

## 4. Sibling sites

`git grep -n "_planned_split(\|\.attribution(\|_baseline_dhw_economics(\|dhw_cost\b" -- custom_components/` at the base. Covered: `coordinator.py:10087-10107` (the recount of `booked_dhw_share`'s duty share: settled energy, cost and the ledger `dhw`/`space` lines), `dhw_planner.py:454` (forecast), `optimizer.py:5992` (its caller). Out of scope, with reason: every `attribution(`/`_commanded_split` reader in `coordinator.py` and `heat_energy.py:452`/`:467`/`:596` (learners, section 3); `coordinator.py:1314` (the diagnosis record compares the space model against space power, a physics figure); `coordinator.py:3989`/`:2365` and `sensor.py:1990` (payload plumbing that reads the totals the settlement books).

Second enumeration (verdict item 1), every reader of the settlement's share: `git grep -n "dhw_share" -- custom_components/heatpump_optimizer/coordinator.py`. `:10087-10096` and the ledger `dhw`/`space` lines at `:10102-10107` take the recount. **`:10136` keeps the duty share, deliberately**: a reason names why the plan ran a channel (`explain_metered`'s docstring, `IDLE_REASONS`), and on a combi store the plan ran the hot-water channel, whatever the heat later served; the reason lines must still sum to the spot line, which they do on either share. So on a combi store the ledger's `reason:*` lines partition by duty and its `dhw`/`space` lines by use; the test in section 5 pins that the reason lines are unchanged by the fraction.

Sentences the recount makes false (verdict item 3), rewritten in the same pull request: `_planned_split`'s docstring (`coordinator.py:1288-1289`, "the energy settlement books by it and the diagnosis record apportions the meter by it, so the two agree") and `_settle_interval_diag`'s (`:1306-1307`, "the same split the energy settlement uses"): after the recount both read the duty split, and the settlement's hot-water line alone is recounted on a combi store.

## 5. Evidence, by file

- Failing tests first, one per figure, in `tests/features.py`'s R10-COMBI-TANK-STORE block: (a) forecast: the exchange row's `dhw_heating_cost` equals predicted minus the cost of the recounted space and is below the unrecounted 66.175 at the base; (b) settled: on a combi pending interval with a fraction, the settlement books hot water as the duty share times the fraction, observed dwell and unplanned charge each, with `booked_dhw_share` itself unchanged; (c) the fraction itself from a hand-built series (draw 1, space drawn 3, gives 0.25).
- Null controls (bitwise, `==` on floats, printed by the harness): separate tank and combi zero-rounds rows of `exchange` give identical `dhw_kwh`, `published_dhw_heating_cost`; `predicted_savings` and `predicted_cost` identical before and after on all four spike rows. The fixer adds the spike as an `exchange` arm output (fraction, recounted kWh, savings) so the finder's harness prints both ends.
- Goldens: no value golden carries a combi install (`git grep -il combi -- tests/golden` lists only `claimed_drift.txt` and `config_flow.json`); none should move. A moving separate-tank golden is a defect, never a claim.
- Mutation proof targets: the fraction's numerator/denominator and its `None` guard; the multiplication at the settlement's recount, on the planned, observed and unplanned-charge shares; the `None` branch in `_baseline_dhw_economics` (mutating it to always recount must break the separate-tank bitwise control).
- Settlement null control (verdict item 4), bitwise on floats: a separate-tank pending interval and a combi zero-rounds one (fraction `None`) booked at the base and at the head give identical `_energy_totals` and identical ledger `dhw`, `space`, `spot` and every `reason:*` line; and a combi interval with a fraction gives `reason:*` lines identical to the same interval with `None` (item 1's pin). Mutation: the recount's `None` branch made to return the share times 0.5 must turn this control red; the reason partition reading the recounted share must turn the item-1 pin red.
- Docs and pins in the same pull request: `entity.COMBI_DHW_SPLIT`, README.md rows at 600, 604, 630, docs/configuration.md row at 1079; `check_combi_dhw_split` in tests/doc_claims.py and the Carry 10 check in tests/entities.py:6503-6512 (`"space heat drawn from the store" in _c10_split`, verdict item 2), both re-pointed to the new sentence, never deleted; the two coordinator docstrings above.

## 6. Hot files, order, carries

Hot: `coordinator.py`, `optimizer.py`, `dhw_planner.py`, `heat_energy.py`, `entity.py`. `dhw_planner.py` is shared with R11-OUTSIDE-DHW-SHORT-CHARGE and R11-OUTSIDE-HYBRID-SOURCE: an outside group lands first when both are ready; rebase and re-measure section 0. R11-SEAM-docs follows this group. Carries owed: none; received: R11-INTAKE-R10-RESIDUE item 5a1ba9c2. Ordering (the verdict's orchestrator decision): `heat_energy.py` is also a hot file of design/R11-SEAM-learners (c47e10a137, the evidence `booked_dhw_share` reads); this revision leaves `booked_dhw_share` untouched and adds one free function, so the two diffs share no lines, and whichever merges second rebases and re-runs section 5's settlement control. `_combi_flux_exchange`'s last lines are edited by design/R11-OUTSIDE-HONEST-DHW-RUNS (ce85b10049); this design no longer changes the return shape (section 1), but the series it records must be the one the committed build is judged against, so if both are ready the outside group lands first (the brief's outside-first rule) and the fixer re-measures section 0 on it. The coordinator change is a pass-through (one pending key, one recount call); a `coordinator_loc` budget at zero headroom is paid inside the coordinator, not raised.

## Notes for the fixer

- The exchange's settled series is the last hand-in before the commit build; when the committed plan is kept, the fraction still uses that series (the commit is judged against it). Re-measure the spike after any rebase. Carry: R11-SEAM-combi-split
- A forecast day with no tap draw and no space draw has a zero denominator: the fraction is `None`, not 0 or 1. Carry: R11-SEAM-combi-split
