Design review: revise ed2925cf9039ec49f6635a40e86a12a268e5364f harness

Round 1. Reviewed `design.md` at ed2925cf90 from a detached worktree; tree read at origin/main 9ad238f108 (the note's base). Design ref unmoved at verdict time. Read beside the approved hybrid design `design/r11-outside-hybrid-source` 4f7c96badd and its verdict b1dd93f5df, whose carry for this group the note folds in (sections 3 and 7). Evidence: owner ruling 2026-12-02 (tvofi), quoted only for what it decides.

## Revise point

1. **harness, goldens and claim file (section 8 "Goldens", invariant 1; `tests/golden/coord_all_features.json:2194-2201`, `tests/golden/coord_dhw.json:2118`, `tests/golden/coord_grid_fee.json:1957`).** The note says every `tests/golden/*.json` stays byte-identical and that `coord_all_features` gains "no new data key". The `coord_*` fixtures record the `monthly_savings` sensor's `extra_state_attributes`, `saving_includes_wood` included (`true` in `coord_all_features`, `false` in the others). Section 3 adds `saving_wood_cost` "beside it on the sensor attribute". On `coord_all_features` (wood on, no price, so not estimable) that key is `"not_counted"`, so the fixture moves. On every no-wood `coord_*` fixture it moves too unless the attribute is absent, not `null`, when the predicate returns `None`. Invariant 1 says "no key" but does not say which surface. `tests/entities.py:13744` pins the `MonthlySavingsSensor` key set and moves with it. Fix wanted: state that `saving_wood_cost` is absent from the sensor attribute, the receipt event and the row when the predicate is `None`, so no no-wood fixture moves. Name `coord_all_features.json` as moving structurally: one added key, no existing value changed. Claim it in `tests/golden/claimed_drift.txt` with that direction, for the version current at build time; the roster's file list was right to name the claim file. Also name the `tests/entities.py` key-set edit. Keep "any other fixture that moves is a stop".

## The three questions asked

- **Does `external_heat_kw` and the detector's `wood_kw_th` price delivered wood heat without double counting? Yes, with the stated biases.**
  - `free_heat_kw` is `displacement × space_demand_kw`, where displacement is the valve's measured mixing fraction (`external_heat.py:326-378`). That is useful heat delivered to the space.
  - `wood_sek_per_kwh` prices useful heat with burner efficiency already applied (`wood_fuel.py:68`), so efficiency is not applied twice.
  - The pump's share is the complement, so pump and wood heat are not both booked.
  - The planned figure reads `external_heat_kw`, which is the same rate faded over at most two hours and budgeted against the tank's energy unless `tank_modelled` (`external_heat.py:380-422`).
  - On the two-tank layout the plan's `ext` enters the wood tank as fire input (the `wood_two_tank` scenario note in `tests/golden.py:564-568`), so the plan prices heat into the tank, not heat delivered from it. The note states this as the tank-boundary bias, bounded by `wood_tank_thermal_mass × |dT_wood|` and printed by the harness. That is sound for a figure labelled estimated.
  - `_sharing_wood_side` leaves the wood side unsettled, so no settlement term counts wood a second time.
  - Wood-coil hot water is understated, and the note says so.
- **Is keeping the calibration floor sound, with its two measurements and stop condition? Yes.**
  - `applied_calibration` (`ledger.py:210-229`) reaches `max(1.0, measured)` only when the month's wood-free intervals have too little plan to calibrate on.
  - The b − u + o decomposition is right. Where unforeseen wood (u) dominates, the measured ratio is a lower bound on b, so the floor is never further from b than the uncalibrated 1.0, and the raw ratio would charge unforeseen wood twice: once through a lower reference, once through the new fuel line.
  - M2 compares the wood-interval ratio with the wood-free ratio on months that have both. That is the only place b is observable, and o > u is exactly when the floor's assumption fails.
  - The trigger stops the fixer and hands back to the designer, with `None` designed as the fallback.
  - The M1 expectation wording needs a correction (carry w6).
- **Does the null hold (no-wood house bit-identical, no golden fixture moves)? The arithmetic does; the fixtures do not.**
  - Arithmetic: with no supplier there is no figure and no line. No golden scenario sets a firewood price (`tests/golden.py` sets only `peak_price_per_kw`), so the four wood solver fixtures keep `predicted_savings`, and the plan sha does not move because nothing enters the objective.
  - Fixtures: the sensor-attribute surface breaks the "no golden fixture moves" claim. That is the revise point.

## Checked and holding

- Seam: `wood_fuel.py` owns the price, estimability and the predicate, as the hybrid's part 4 names it. The other files only call it, with no new write path.
- The three faces of the per-source interface match the hybrid verdict's carry. Section 7 covers each way part 4 can land; the edge flip if part 4 is deferred is correctly the orchestrator's.
- Refill cap: wood declares none. That is consistent with `_terminal_cost` having no wood term, so the reported figure and the objective agree.
- Keeping `saving_includes_wood` with its meaning protects automations that read it (the blueprint template is pinned at `tests/entities.py:13560`).
- Cost: one part, about ten files, size-appropriate.

## Routed decisions

- decision: owner, open. Wood configured without a usable price or estimate. Either answer changes one branch in `savings_months` and nothing in the interface: withhold, as `old_basis` and `below_meter_floor` do, or keep the saving with the reworded note. `coord_all_features` has empty `savings_months`, so neither answer moves a fixture beyond the revise point. Sound under either.
- decision: orchestrator. Section 7's edge flip if hybrid part 4 is deferred, and the roster's file list (being corrected; not a block).

## Notes for the fixer

- Section 3 says "a hybrid house with wood is not estimable" because hybrid D8 disables the detector. Hybrid D7 (4f7c96ba) refuses the mode together with the wood furnace group, so that combination cannot be configured. Drop the sentence or keep it as a defensive branch, and pin the refusal rather than the branch. Carry: R11-OWNER-WOOD-COST-SAVING (item w6a)
- M1's expected outcomes need ≤, not "better" or "worst". At b = 1.2, u = 0.2, o = 0 the raw ratio and the floor both give 1.0, a tie. At b = 1.2, u = 0, o = 0.2 all three give an error of 0.2. Assert floor error ≤ uncalibrated error where o ≤ u, and floor error ≤ raw error where u ≥ |b − 1|, and print ties. Carry: R11-OWNER-WOOD-COST-SAVING (item w6)
- Planned wood reads the faded, budgeted forecast; realised wood reads the instantaneous `free_heat_kw` per interval. The note's "one basis" is the same detector quantity, not the same series. Arm ledger should print plan-versus-ledger wood kWh over a synthetic burn so the gap is measured, not assumed. Carry: R11-OWNER-WOOD-COST-SAVING (item w7)
- M2 reads the owner's ledger locally. Only aggregate ratios and month counts go into the body, as the note says, and no interval data goes into any pushed file or harness output. Carry: R11-OWNER-WOOD-COST-SAVING (item w8)

Seat tokens: the harness reports none for this seat.

Design review: revise ed2925cf9039ec49f6635a40e86a12a268e5364f
