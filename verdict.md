Fix review: blocked 35de7ae6a52ac79cf4faa6b6037e1ff094347100 score-regression: a pump that shifts nothing goes from operation score 0 to 87.5 once PV covers midday, and the card's manual-plan total is an open seam of the same class

Round 1, group R12-SEAM-money-settlement, read as `git diff b78926586b..35de7ae6a5`. Body head equals the measured head.

## Blocking

1. **`score-regression`: the operation score now compares a PV-discounted cost with an undiscounted flat buyer.** `coordinator.py:9996-9997` folds `paid_sek` (covered kWh at the export price) into the score day, while `_close_score_day` still prices the flat consumer at the day's mean spot. The savings lines give the thermostat its own cover; the score's flat consumer gets none. The house is graded for having panels, not for shifting.
   - Measured by the reviewer's own probe (the finders have none for this): constant 1 kW all day, 3 kW surplus 10-16 h, export 0.30, driven through `_accumulate_energy` with a snapshot built by `price_steps` and `pv.step_snapshot`.

     | day | base b7892658 | head 35de7ae6 |
     |---|---|---|
     | spot 1.00 flat, surplus 3 kW | paid 1.0000, flat 1.0000, score 0 | paid 0.8250, flat 1.0000, score 87.5 |
     | spot 1.00, noon 0.60, surplus 3 kW | paid 0.9000, flat 0.9000, score 0 | paid 0.8250, flat 0.9000, score 41.7 |
     | null: spot 1.00 flat, surplus 0 | score 0 | score 0 |

     The base column used the scalar snapshot; at the head the scalar and the production snapshot read the same.
   - The body does not name the score, and the matrix check that reads `_score_day["sek"]` pins the discounted sum, so the suites pass on it.
   - To clear it: give the flat consumer the same surplus at its own constant draw, or keep both sides at spot. Add a check that a constant draw scores 0 with and without surplus.
   Carry: R12-SEAM-money-settlement

2. **`class-open: axis plan cost unenumerated (e.g. www/heatpump-optimizer-card.js:7744 SlotModel.cost)`.** The body says a covered kWh costs the export compensation in the plan cost, and that `plan_slots.spend` prices the plan once. The manual-plan editor prices the plan a second time: `powerKw * dtHours * price` on the raw forecast price, shown as "planned -> edited" with a cheaper/pricier verdict (`costDelta`, lines 16170-16181). The body neither changes nor dispositions it.
   - Measured on the head's own `SlotModel` in node: 2 kW for 2 h dragged from night (0.50) to noon (0.60, 3 kW surplus, export 0.10). Card: 2.00 -> 2.40, "pricier" by 0.40. At the paid price: 2.00 -> 0.40, cheaper by 1.60. The sign is wrong.
   - The code is unchanged from the base. At the base the plan-cost tile was wrong the same way; now the tile is right and the editor is not.
   - `pv_surplus` is already in the forecast rows. The export price is not, nor the other channel's draw in the same row.
   - To clear it: price the editor by the same rule, or disposition the seam in the body with a carry to the stage that will.
   Carry: R12-SEAM-money-settlement

## Notes

- Note: receipt-solar-cost: `ledger.book_metered` books every reason line at the blended price, so on a partly covered step the receipt charges bought money to solar. 2 kW with 1.2 kW surplus, spot 1.00, export 0.10: receipt solar 1.2 kWh = 0.552, narrative solar 1.2 kWh = 0.12. Both sum correctly; the two views disagree on the split. Best fixed with item 1.
  Carry: R12-SEAM-money-settlement
- Note: estimates-at-import: the hot-water setpoint sweep (`coordinator.py:4566`) and the COP notice (`coordinator.py:9183-9194`) price kWh at the import price on a PV house. Both are labelled estimates; the body does not disposition them.
  Carry: #4664
- Note: log-format: the two "Optimization completed" lines and the coordinator's "Optimization complete" line changed `%.1f%%` to `%s%%`, so the percentage logs at full float precision.
  Carry: R12-SEAM-money-settlement
- Note: conflicts-with-main: `git merge-tree` against the fetched `origin/main` exits 1, with `coordinator.py` and `tests/features_model.py` among the conflicting paths, and the claim driver refuses `card_claimed_drift.txt` (`savings_page`). Not blocked here, because the dispatch says the stack-next merge follows and is read as a delta.
  Carry: R12-SEAM-money-settlement
- Note: no-ci: no check run exists at this head, so no CI result is cited.
  Carry: dismissed: handoff branch without a pull request

## What was run

Finders' harnesses, unmodified unless marked, base -> head:

| item | reading |
|---|---|
| #4662 `dst_days.py`, kWh in the wrong month | 0.7333 -> 0.0000 |
| #4662 `price_settle.py` unported | flat by design at both ends (hand-made snapshot), responsive mean +0.00633 |
| #4571 `scenario_meter_floor.py`, misjudged | 2 -> 0; nulls 1 and 0 at both |
| #4552 `N-partial-window-extrapolation/detect.py`, instances | 1 -> 0 |
| #4559 `P8/detect.py`, instances | 15 -> 2 |
| D6 `narrative_claims.py` | solar overstated 17.10 -> 0.00 kWh, weather false 6.00 -> 0.00 kWh |
| D6 `pv_plan_cost.py`, tile | 50.00 -> 5.00 (planned 5.00); part cover 39.85 -> 18.25 (18.26); null 33.74 at both |
| #4707 `M8-C`, plan cost disagreements | 8 -> 0 |
| #4709 `M8-C`, percentage disagreements | 22 -> 0 |

The `M8-C` head readings are from the reviewer's one-line port (`_savings_percentage` no longer exists).

Not reproduced: `pv_settle.py` exits 1 on this box at both ends (its fixed day is outside "now"), and `P8/probe.py` exits 1 at both ends (the `owner` argument is missing). The body's ported figures for these two, and for `price_settle.py`, are the fixer's and are not verified here. For #4664 and #4662 the reviewer's own fuzz stands in: 4000 random intervals over month ends and both clock changes, with random prices, fees, surplus and export price. Cost, bill, kWh, reason and month laws had 0 violations, and the worst cost error was 7.1e-15.

Mutation proof, one line at a time on a copy:
- `ledger.py:960` floor put back on the primary lines: `features_surface.py` fails 1 of 970.
- `ledger.py:692` actual line priced at plain spot: `features_surface.py` fails 6 of 970.
- `optimizer.py` `_start_gap_cost` without `given_up`: `physics_metamorphic.py` fails 1 of 29.

The body's 118-site drive was not re-run.

Suites at the head: `features_surface.py` (970), `features_plan.py` (412), `features_model.py` (458), `features_cycle.py` (23), `physics_metamorphic.py` (29), `edge.py` and `structure.py` pass. `features.py` and `entities.py` were still running when this was published, with no failure line so far; neither is claimed as passed.

`VERSION`, the manifest and the notes heading are untouched. No structure budget is raised. Golden drift: `GOLDEN_MODE=drift env_drift.py --all b78926586b` reports no unclaimed drift and no stale fixture over 57 scenarios. `card_drift.mjs` was not run.

RESULT blocking=2 notes=5
RESULT unshifting_pv_house_score base=0.0 head=87.5 null=0.0
RESULT manual_plan_delta card=+0.40 paid=-1.60
