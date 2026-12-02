# R11-SEAM-combi-split — architect note (designer)

Base 4a08b5f060f92ac203d9de0300dcf4c541545906 (the brief's head). No predecessor (After: none); code read at
the base, and `git diff --stat 4a08b5f060 379a761d54 --` over every file this note names (origin/main at
writing) prints nothing. Size L, decision 0014.

## 1. The measurement (the brief's first step)

`PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange split_attrs off_identity` at the base:

| row | rounds | dhw_kwh (kWh_el) | published_dhw_heating_cost | tap_draw_kwh_th | worst_shortfall_c |
|---|---|---|---|---|---|
| exchange | 3 | 23.492 | 66.175 | 7.830 | -1.030 |
| null | 0 | 5.327 | 7.304 | 7.830 | 29.401 |

`off_store_bitwise=1`; `split_attrs` reads 1 on the four combi hot-water readers, 0 on `SpaceEnergySensor` and
every `separate_*`. Against #3588's census (a2ef25b4b2: exchange 22.135 / 46.357, null 5.327 / 7.304) the
exchange row moved and the null row did not: the carried figures are superseded by these.

Spike (scratch, not committed: the exchange arm's solve with `DhwPlanner._build_dhw_requirements` wrapped to
record each `tank_exo_kw`, plus the same solve with `dhw_combi_tank_enabled` off):

| row | exo builds | space draw from store (kWh_th, negative part of the last series) | net series sum (kWh_th) | predicted_cost | baseline_cost |
|---|---|---|---|---|---|
| exchange | 7 | 55.297 | -45.652 | 76.152513 | 59.984633 |
| null | 0 | 0 | — | 17.889049 | 59.984633 |
| separate | 0 | 0 | — | 17.179486 | 60.188827 |

**Both conditions hold at the base, and by construction, not by tolerance.** The recount's only input is the
space-net series `_combi_flux_exchange` hands the planner (`thermal_model.combi_space_net_kw`). On the null
row and on the separate install no such series exists (0 builds), so a recount that is the identity when it is
absent leaves both rows bitwise. The savings figures read totals: forecast `predicted_cost`/`baseline_cost`
(above) and settled `Ledger.observe_spot_and_settle_savings`, which takes `energy` before the split
(coordinator.py:10048-10069 "Savings uses the same spot"). A recount that moves energy between the two channels
without changing their sum cannot move either. **The recount is legitimate; the design approves it.**

## 2. The owning seam

The concern is one rule: *what share of the hot-water channel's energy served space through a combi store*.
**Owner: custom_components/heatpump_optimizer/heat_energy.py**, which its docstring already names "the one rule
that splits an interval between space heating and hot water" (`heat_energy.attribution`). It is pure, imports
only const, drift and pump_mode, so dhw_planner.py and optimizer.py may call it with no cycle.

Callers only: optimizer.py (produces the series, calls the owner once per solve), dhw_planner.py (the forecast
applies the share), coordinator.py (carries the share on the pending interval and books by it), entity.py
(states which split is shown). No second owner is needed: the store physics stays in thermal_model.py and is
read, not changed.

## 3. Shape

New pure function in heat_energy.py (named in prose; the fixer names it): **the store's space share**,
`f = clip(D / Q, 0, 1)` over the plan horizon, where D is the space side's net draw from the store
(`max(0, -sum(space_net) * dt)`) and Q the hot-water channel's delivered heat over the same walk
(`sum(dhw_el * cop_dhw) * dt`, the planner's own conversion). `None` series → 0.0 exactly (the identity).

Interfaces that change:
- `_combi_flux_exchange` (optimizer.py:2045) returns the last space-net series with the schedule (it is
  computed and dropped today, :2082-2092); the single caller (:4140) threads it out of `_co_optimize`.
- `_baseline_dhw_economics` (dhw_planner.py:410) takes the share; `dhw_cost = predicted_cost -
  energy_cost_of(optimal_space + f * optimal_dhw)`. `predicted_cost` and `baseline_cost` are untouched.
- The result and the current action carry the share (one float, absent off-combi); the pending dict
  (coordinator.py:9852-9863) records it beside `dhw_power`.
- `HeatEnergyMeter.booked_dhw_share` (heat_energy.py:454) takes the share and returns
  `share_now * (1 - f)`, the unplanned-charge 1.0 included.

```
optimizer.solve ─exchange→ space_net ─heat_energy.share→ f ─┬→ dhw_planner economics → dhw_heating_cost
                                                            └→ result → current_action → pending[f]
coordinator settle: pending ─_planned_split→ meter.booked_dhw_share(split, f) → dhw_energy, dhw_cost, ledger "dhw"
```

Invariants kept: (i) f == 0.0 whenever no exchange series exists → every figure bitwise; (ii) dhw + space
energy equals metered energy, predicted equals cost(space + dhw); (iii) `_planned_split`,
`heat_energy.attribution`, `cop_duty`, `served_space_alone`, `unplanned_charge` and the diagnosis
apportionment (coordinator.py:1314) keep the **mode** split: they feed learners and the model's space
channel, which see the pump's duty, not the heat's use. The recount is applied at booking only.

## 4. Alternatives

- **Recount inside `_planned_split`** (the brief's wording). Lost: `_planned_split` also feeds the diagnosis
  record's space share (:1314) and through `booked_dhw_share` the COP duty and room-history gates; recounting
  there changes model learning inputs on combi, a behaviour no finding names.
- **Per-step share** (space draw over outflows at each step). Lost: the store moves heat across steps (the
  exchange row charges at the 0.8 tier, the space side draws at 4.0), so a per-step ratio books a charge to
  whichever use draws at the charge step; the horizon share is the only ratio the walk conserves.
- **Owner dhw_planner.py** (where `tank_exo_kw` lands). Lost: coordinator.py would then import the planner
  to book a settlement, a second call path into a solver module for one float.

## 5. Sibling sites

`git grep -nE '_planned_split|booked_dhw_share|_baseline_dhw_economics|dhw_split_attributes|COMBI_DHW_SPLIT|"dhw_heating_cost"' -- custom_components/`
(26 lines at the base). Covered: the economics call (optimizer.py:5992), booking (coordinator.py:10087),
the ledger "dhw" line (:10102, same variable), the four `dhw_split` readers (sensor.py, climate.py, via
`entity.dhw_split_attributes`). Out of scope, by invariant (iii): coordinator.py:1314 and every
`attribution` caller listed by `git grep -n 'meter_of(.*attribution' custom_components/`.

## 6. Evidence, by file

- Failing first, one per figure: tests/features.py's R10-COMBI-TANK-STORE block (forecast: the exchange
  row's `dhw_heating_cost` equals `predicted_cost - cost(space + f*dhw)` with f > 0); the heat_energy test
  site (`git grep -l booked_dhw_share tests/`) for the share function and the booked share; tests/entities.py's
  Carry 10 block for the new sentence.
- Finder's harness at both ends: `r10_combi_tank.py exchange` (extend with a `separate` row, the spike's third
  row); exchange row's cost moves down, tap_draw unchanged.
- Null controls (bitwise, diff of RESULT lines less `solve_s`): the null row; the separate row; predicted_cost
  and baseline_cost on all three rows; a settle with f=0.0 against the base's booking.
- Goldens: no combi scenario in tests/golden.py, so `GOLDEN_MODE=drift` must read zero and both claim files
  stay byte-identical.
- Mutation targets: the share's clip and its None branch; the `1 - f` in `booked_dhw_share`; the `f *` in
  the economics; the exchange's returned series.
- Docs: `entity.COMBI_DHW_SPLIT` re-worded to the recounted split; README.md rows 600/604/630 and
  docs/configuration.md:1079 follow; `check_combi_dhw_split` (tests/doc_claims.py:5193) re-pointed, not deleted.

## 7. Hot files and order

coordinator.py (most open groups), dhw_planner.py (R11-OUTSIDE-DHW-SHORT-CHARGE and
R11-OUTSIDE-HYBRID-SOURCE land first when ready; rebase), optimizer.py, heat_energy.py, entity.py,
README.md, docs/configuration.md. R11-SEAM-docs follows this group (after-edge). Carries received: carry 0
(5a1ba9c2). Carries owed: none.

## Notes for the fixer

- When the exchange returns the incoming `dhw_power` (no committed build, :2090) after rounds ran, the share
  still uses the last round's series: that schedule was built under it. Carry: R11-SEAM-combi-split
- The exchange row prices `predicted_cost` 76.152513 over `baseline_cost` 59.984633 on the harness day; the
  recount must leave both bitwise, and this note makes no claim about that gap. Carry: dismissed: a measured
  base figure outside this group's brief, recorded as the savings null control's value
