Design review: approve c7ec348cd43c21b1e4b161298d618617f43ccb08

Round 2 (delta review: `git diff ed2925cf c7ec348c`). Tree read at origin/main 9ad238f108. Design ref unmoved at verdict time. Prior verdict: b39f75c364 (revise, one point, harness).

## Round-1 point: resolved

- Section 3, the Predicate paragraph, and invariant 1 say `saving_wood_cost` is absent, never `null`, on all three surfaces (the `MonthlySavingsSensor` attribute, the receipt event and the row) when the predicate is `None`. The no-wood `coord_*` fixtures (`saving_includes_wood: false` at `coord_dhw.json:2118`, `coord_grid_fee.json:1957` and the rest) therefore stay byte-identical, and the no-wood null now covers the attribute and event key sets.
- Section 8 names `tests/golden/coord_all_features.json` as moving structurally: one added key, `saving_wood_cost: "not_counted"`, no existing value changed and `savings_months` still empty. It is claimed in `tests/golden/claimed_drift.txt` with that direction. Section 6's open answer cannot move it.
- The key-set edit at `tests/entities.py:13744` is in the same commit, and section 2 adds `tests/entities.py` to the file list.

## Carries: folded

- w6a: the hybrid-with-wood sentence is replaced by hybrid D7's refusal, pinned in `tests/config_flow_steps.py`, with no branch built for the combination. The null reads "Hybrid on (no wood, by D7)", and the carry owed back to the hybrid now names D7.
- w6: M1 asserts ≤ in both directions and prints the two named ties.
- w7: invariant 5 states that the plan and ledger share a basis, not a series, and arm ledger prints the gap between plan and ledger wood kWh over a synthetic burn.
- w8: M2 publishes aggregate ratios and month counts only, with no interval data in any pushed file or harness output.

## Routed decisions (unchanged; the design is sound under either answer)

- decision: owner, open. Wood configured without a usable price or estimate. Either answer changes one branch in `savings_months`, and no fixture moves beyond the claimed key.
- decision: orchestrator. Section 7's order swap if hybrid part 4 is deferred; the roster's file list.

## Notes for the fixer

- The delta dropped "plus the detector enabled" from the estimable predicate along with the hybrid sentence. The detector is built enabled only when `wood_furnace_on` and `external_heat_detection_enabled` are both true (`coordinator.py:5015-5024`). A house with wood, a price and both sensors but detection switched off would read `"estimated"` and book a wood line of zero, because `free_heat_kw` never leaves 0. Restore the condition: detection off means not estimable, so the interval books `wood_unpriced_hours` and the row reads `"not_counted"`. Add a null row: wood with a price and detection off is never `"estimated"`. Carry: R11-OWNER-WOOD-COST-SAVING (item w9)
- The earlier carries w1 to w5 stand as the note lists them. Carry: R11-OWNER-WOOD-COST-SAVING (item w10)

Seat tokens: the harness reports none for this seat.

Design review: approve c7ec348cd43c21b1e4b161298d618617f43ccb08
