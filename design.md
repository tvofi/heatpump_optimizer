# R11-OWNER-WOOD-COST-SAVING: firewood as the second fuel supplier (architect note, round 2)

Designer seat. Code read at origin/main 9ad238f10823b13f1b240be891499732e53b0713; the predecessor R11-OUTSIDE-HYBRID-SOURCE has no handoff head, so its approved design is read instead: design/r11-outside-hybrid-source 4f7c96badd78d77584864c55f7e8119423855337, verdict design-verdict/r11-outside-hybrid-source b1dd93f5df463865efb7c2ad8189a858e6d8fbbf, whose carry for this group is folded here. Evidence: the owner's ruling of 2026-12-02 (tvofi), which reverts the 2026-11-04 rule: firewood cost is subtracted from the saving the way the hybrid group subtracts its source's fuel; the fuel figure is the modelled wood heat delivered times the configured firewood price per kWh, labelled estimated, and that label replaces the "firewood cost not counted" disclaimer. No finder harness: owner ruling.

Round 2 answers design-verdict/r11-owner-wood-cost-saving b39f75c364 (`Design review: revise ed2925cf90 harness`, one point) in sections 3 and 8. Carries w6a, w6, w7 and w8 are folded into sections 3, 5 and 8 and the fixer's notes.

## 1. Facts at the base

- Wood reaches the plan only as `ForecastSeries.external_heat_kw`, which is `ExternalHeatDetector.forecast_free_heat`: the detector's `free_heat_kw` (displacement times modelled space demand), faded over at most two hours, `None` while `extheat.blocking` is false. No objective term prices it, and nothing the plan decides changes it.
- `savings = baseline_cost - predicted_cost - deferred_cost` at two sites in `optimizer.py` (space path and `_optimize_with_dhw`). The reference has no wood; `_sharing_wood_side` gives it the plan's wood tank, so the wood side is never settled.
- The ledger books only a boolean per interval: the pending snapshot's `wood_heated` (`state.heating()`), which selects `SAVINGS_WOOD_FREE_LINES`. `applied_calibration` uses the wood-free ratio and falls back to `max(1.0, measured)` (basis `wood_floor`) when the wood-free plan kWh are under `MIN_CALIBRATION_KWH`.
- `wood_sek_per_kwh` prices useful heat (efficiency applied); `wood_fuel_ready` gates type, packing, price above zero and efficiency. `coord_all_features` has wood on and no price.
- `saving_includes_wood` (`wood_fuel.py`) is the one predicate the sensor attribute, the receipt event (`notifier.py`), the blueprint template and the card's `savings.wood_note` read.

## 2. Owning seam

`wood_fuel.py` owns firewood's fuel supplier: its price per kWh, whether the interval's heat is estimable, and the saving-cost predicate that replaces `saving_includes_wood`. That is the module the hybrid's part 4 already names as the owner of the saving predicate, so one owner holds both suppliers. `optimizer.py`, `ledger.py`, `coordinator.py` (two keys), `sensor.py`, `notifier.py` and the card only call or read it. The roster's file list omits `coordinator.py`, `notifier.py`, `www/heatpump-optimizer-card.js`, `blueprints/automation/notifications.yaml` and the docs pages `docs/how-it-works.md`, `docs/dashboard-card.md` and `docs/automations.md`. It rightly lists `tests/golden/claimed_drift.txt`, for `coord_all_features.json` (section 8), and should add `tests/entities.py`. This is a correction to the file list, not a second owner.

## 3. Shape

**The interface assumed from hybrid part 4** (the verdict's carry): each of the three subtractions sums a per-source figure, with the hybrid as the first supplier.
- Planned: `OptimizationResult` carries fuel cost per source; both saving sites become `baseline - predicted - deferred - sum(planned fuel)`.
- Refill: `_deferred_energy_cost` caps its refill value at the cheapest cost of the sources that declare one. A source may declare none.
- Realised: the settlement takes per-source (heat kWh, cost per kWh) for the interval; the ledger books one fuel line per source, which `savings_months` subtracts, unscaled by calibration, and rows publish fuel per source and an estimated flag.

**Wood as the second supplier.**
- Planned: `wood_sek_per_kwh * sum(h.external_heat_kw) * dt_h`. It is the horizon's forecast of the same detector quantity the ledger books, so plan and ledger share one basis. It is not added to the objective: the plan cannot move it, so the plan sha is unchanged.
- Refill: none (section 4).
- Realised: the pending snapshot gains `wood_kw_th` (detector `free_heat_kw` when `wood_furnace_on`, else absent) and `wood_sek_per_kwh` (the price in force, else absent). The settlement passes ("wood", `wood_kw_th * dt`, price) to the per-source booking.
- The price reaches the solve beside `external_heat_kw` (`coordinator.py`'s series build), `None` unless `wood_fuel_ready`.
- Estimable, a new predicate in `wood_fuel.py`: `wood_fuel_ready`, plus `CONF_VALVE_OUTLET_TEMP_ENTITY` and `CONF_WOOD_TANK_TOP_ENTITY` set (the inputs `free_heat_kw` needs). Hybrid D7 refuses the hybrid mode together with the wood furnace group, so the two suppliers never coexist on one house; the fixer pins that refusal by test (`tests/config_flow_steps.py`) and builds no branch for the combination. An interval with `wood_heated` true and no estimable figure books one `wood_unpriced_hours` meta.

**Predicate.** `saving_wood_cost(data)` returns `"estimated"`, `"not_counted"` or `None` (no wood). The existing `saving_includes_wood` key stays published with its meaning, since automations read it. `saving_wood_cost` is added beside it on the `MonthlySavingsSensor` attribute, the receipt event and the row, and only when the predicate is not `None`: on a house without wood the key is absent, never `null`, on all three surfaces. The card shows "The saving subtracts an estimated firewood cost" on `"estimated"`. The current note survives only on `"not_counted"`, reworded to name the missing price or sensors.

```
detector --free_heat_kw--> forecast_free_heat --ext--> optimizer: planned wood = p*sum(ext)*dt --> result.fuel[wood]
        \--free_heat_kw--> pending snapshot (wood_kw_th, p) --> ledger settlement --> line fuel[wood] --> row: saving - fuel, estimated
wood_fuel.py: p, estimable, saving_wood_cost  <-- read by optimizer inputs, coordinator snapshot, sensor, notifier, card
```

**Invariants.**
1. A house without wood keeps the saving arithmetic bit for bit: no supplier, no fuel line, and no `saving_wood_cost` key on the sensor attribute, the receipt event or the row.
2. Wood configured with no price, or not estimable, gives today's planned and booked figures plus the unpriced-hours meta. The row's outcome is section 6's decision.
3. The objective and the plan sha are unchanged by the price.
4. Fuel never enters `predicted_cost` (hybrid D4).
5. Planned wood fuel is linear in price and in `sum(ext)`. Planned and realised read the same detector quantity, not the same series: the plan reads the faded, budgeted forecast, the ledger the instantaneous `free_heat_kw` per interval (arm ledger measures the gap).
6. A month's wood line equals the sum of `wood_kw_th * dt * p` over its intervals.

Stated biases:
- Heat burned before the horizon and still in a modelled wood tank is uncharged in the plan, and heat left at the end is charged. The error is bounded by `wood_tank_thermal_mass * |dT_wood|` and printed by the harness.
- Wood-coil hot-water heat is outside `free_heat_kw`, so the estimate understates it.

## 4. Refill cap: wood declares none

The hybrid caps the refill because the next window can buy heat from its source at that cost, and `_terminal_cost` prices the same cap. Wood is not dispatchable: no plan lights a fire, `_terminal_cost` has no wood term, and a wood cap would make the reported figure disagree with what the plan optimises.

## 5. The wood calibration floor: re-justified, kept, with a removal trigger

The old reason ("would cancel wood's heat from the saving") goes. The reason that holds under the new rule is that calibration estimates the pump's power-level error b. On wood-heated intervals the measured ratio is b - u + o, where:
- u is pump energy displaced by heat the forecast did not foresee (detection lags a fire's start, so u is expected);
- o is pump energy drawn where a forecast fire did not come.

Where u dominates, the measured ratio is a lower bound on b. Then `max(1.0, measured)` is never further from b than 1.0, the uncalibrated choice:
- If measured is above 1, b is at least measured.
- Otherwise the floor gives 1.0, which is exactly the uncalibrated choice.

Against the raw measurement the floor loses only where b < 1 and u is small; the raw measurement is the one choice that charges unforeseen wood twice.

Scaling the reference down by a u-contaminated ratio would now charge wood twice: once as a lower reference, and once as the fuel line. The branch fires only on months with under `MIN_CALIBRATION_KWH` of wood-free plan.

Measurement plan:
- **(M1) Synthetic arm "floor".** Ledger only. Each test month is a grid point over b in {0.8, 1.0, 1.2}, u in {0, 0.2} and o in {0, 0.2} (fractions of plan kWh), with every interval wood-heated. For each point, print the saving error of floor, uncalibrated and measured against the true reference b·R. Asserted: floor error ≤ uncalibrated error wherever o ≤ u, and floor error ≤ raw error wherever u ≥ |b - 1|; ties are printed, not counted as wins (b = 1.2, u = 0.2, o = 0 ties floor and raw; b = 1.2, u = 0, o = 0.2 ties all three). Perturbation: o.
- **(M2) The owner's ledger, read locally.** Per month with both lines, compute the wood-interval ratio (A - A_wf)/(P - P_wf) against the wood-free ratio A_wf/P_wf, and count months by basis. Only the aggregate ratios and month counts go into the body; no interval data goes into any pushed file or harness output.
- **Trigger.** If the median wood-interval ratio is above the wood-free ratio (o dominates), the floor's assumption fails. The fixer stops and reports to the designer; the fixer does not choose. The fallback designed now is `None` (uncalibrated, basis `None`).

## 6. Routed decision: wood without a usable price or estimate

decision: owner, open; recommendation (the fixer builds it unless overruled): a month with `wood_unpriced_hours > 0` withholds `savings_sek`, as `old_basis` and `below_meter_floor` do. Its two columns stand, and the card says the firewood price or sensors are missing. The planned saving is published and flagged `"not_counted"`. The alternative is to keep today's saving with the reworded note, which leaves the reverted rule alive on those houses. Either outcome changes one branch in `savings_months` and nothing in the interface.

## 7. What this waits on, and if the interface lands differently

The group waits on hybrid **part 4** merged, and so on parts 1 to 3 by their serial chain. Part 4 is the only part this group reads.
- If part 4 lands hybrid-specific (scalar fuel cost, one fuel line, a refill cap reading the hybrid's cost), this group's first commit generalises the three sites to per-source sums. The hybrid's part-4 tests are its bit-for-bit null. No second copy.
- If part 4 lands per-source under other names or shapes, the supplier adapts. The contract is only the three faces in section 3.
- If part 4 is deferred past this group's dispatch, this group builds the per-source interface with wood as first supplier and hybrid part 4 plugs in later. That flips the roster's `after` edge. decision: orchestrator.

## 8. Evidence, by file

- **Failing tests, `tests/features.py`.**
  - Wood scenario (`wood_two_tank` inputs with price 600/m³ birch packed 80 %): `predicted_savings` equals the base value less `p*sum(ext)*dt`. At base the two are equal.
  - Ledger month with `wood_kw_th` booked: `savings_sek` is reduced by the wood line.
  - `tests/card.mjs`: the estimated label replaces the old note (en, sv).
- **Harness.** `dev/audit/harnesses/` gains one script named for the group, with three arms.
  - Arm plan: price perturbed ×2 doubles the drop; `ext` zero gives no drop.
  - Arm ledger: synthetic detector trace; month wood line against the sum computed in the harness from the trace, not from the ledger; and over a synthetic burn, plan wood kWh (summed `ext` of each cycle's first step and of the horizon) against ledger wood kWh, the gap printed.
  - Arm floor: M1.
- **Nulls.**
  - No wood: planned saving, rows, the sensor's attribute key set and the receipt event's keys byte-identical to base.
  - Wood, no price: the saving is unchanged, and only the meta and the section 6 branch differ.
  - Price set: plan sha unchanged.
  - Hybrid on (no wood, by D7): the hybrid's part-4 figures are unchanged.
- **Mutation targets.**
  - The planned product.
  - The wood term in the per-source sum.
  - The snapshot's `wood_kw_th`.
  - The ledger's wood booking.
  - `saving_wood_cost`'s branch.
  - `max(1.0, ...)` in `applied_calibration`: replacing it with `measured` must fail arm floor's u-dominant row.
- **Goldens.** With no wood, every `tests/golden/*.json` stays byte-identical. The solver fixtures do so because no golden scenario sets a firewood price (`tests/golden.py`), so the four wood fixtures (`external_heat_active`, `wood_coil`, `wood_two_tank`, `wood_two_tank_smart_write`) keep `predicted_savings`. The `coord_*` fixtures record `monthly_savings.extra_state_attributes`, and the no-wood ones stay identical because `saving_wood_cost` is absent there (invariant 1). One fixture moves, structurally: `tests/golden/coord_all_features.json` (wood on, no price) gains `saving_wood_cost: "not_counted"` in that sensor's attributes. That is one added key, no existing value changes, and `savings_months` stays empty, so section 6's answer does not move it. It is claimed in `tests/golden/claimed_drift.txt` with that direction, for the version current at build time. `tests/entities.py:13744`'s `MonthlySavingsSensor` key set gains `saving_wood_cost` in the same commit. `tests/golden/card_claimed_drift.txt` changes only if a card drift state renders the wood note; `tests/card_drift.mjs` lists them, and those are claimed with this direction. Any other fixture that moves is a stop back to the designer.

## 9. Hot files, serial position, carries

- Serial position: after R11-OUTSIDE-HYBRID-SOURCE part 4, one part.
- `optimizer.py` (the two saving sites): after R11-DHW-CANDIDATE-STAGE.
- `coordinator.py`: after R11-SEAM-learners.
- Card strings in other languages: follow R11-OWNER-LANGUAGES.
- `ledger.py` and `wood_fuel.py` grow. Pay inside the part by moving the floor and basis logic into one function, or ask for the raise before push.
- The hybrid verdict's carry for this group is received and folded into sections 3 and 7.
- Carry owed back to the hybrid: section 9's line `decision: owner, open` for D8 is stale (the verdict says so); this note relies on hybrid D7 refusing the mode together with the wood furnace group.

## Notes for the fixer

- Read `ext` after `_padded_nonneg`, the series the kernel saw, never the coordinator's raw list. Carry: R11-OWNER-WOOD-COST-SAVING (item w1)
- The shadow what-if solve (`simulate_wood_slots`, called in `coordinator.py`) injects slots into `ext` at the override price. Assert that its planned wood fuel equals its `wood_sek` for slots inside the horizon, or state the difference. Carry: R11-OWNER-WOOD-COST-SAVING (item w2)
- `wood_heated` and `wood_kw_th` must come from the same detector read in the snapshot, or a fading fire books heat on a wood-free interval. Carry: R11-OWNER-WOOD-COST-SAVING (item w3)
- Rewrite the 2026-11-04 docstrings: `_compute_baseline_power`, `savings_months`, `applied_calibration`, `saving_includes_wood`, payload `calibration_basis` and sensor comment. Rewrite the docs sentences in `docs/how-it-works.md` and `docs/dashboard-card.md` too. Carry: R11-OWNER-WOOD-COST-SAVING (item w4)
- Re-check the per-source interface at part 4's merged head before the first commit, and name the case of section 7 in the body. Carry: R11-OWNER-WOOD-COST-SAVING (item w5)
- Hybrid D7 refuses the mode with the wood furnace group: pin the refusal by test and build no branch for the combination. Carry: R11-OWNER-WOOD-COST-SAVING (item w6a)
- Arm floor asserts ≤ with printed ties, never "better" or "worst". Carry: R11-OWNER-WOOD-COST-SAVING (item w6)
- Arm ledger prints plan-versus-ledger wood kWh over a synthetic burn; the shared basis is the detector quantity, not one series. Carry: R11-OWNER-WOOD-COST-SAVING (item w7)
- M2's owner-ledger read stays local: aggregate ratios and month counts in the body, no interval data in any pushed file or harness output. Carry: R11-OWNER-WOOD-COST-SAVING (item w8)

Seat tokens: the harness reports none for this seat.
