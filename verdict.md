Fix review: blocked e64103d88f29936b6a38277cd098c95ca15f44a7 score-regression: the operation score compares a cost with solar cover against a flat buyer without it, so a house that shifts nothing scores 87.5 instead of 0

pending-ci: gate

This replaces my earlier "merge" on the same head (509198f3), which was wrong. I had read the changed fold and not followed its number into the score. The cloud verdict on 35de7ae6 (`probe/pre-money-settlement-35de7ae6`) found both points below. The code they name is unchanged at this head, so both stand here.

## Blocking

1. **The operation score.** `_accumulate_energy` now folds `paid_sek` into the score day, and that figure prices covered kWh at the export price. `_close_score_day` still compares it with the same kWh at the day's mean spot price, without any cover. With 1 kW all day, spot 1.00, a 3 kW surplus from 10 to 16 and export 0.30, the day's mean paid price is 0.825. That is 17.5 % below the mean, and 20 % scores 100, so the house scores 87.5 for shifting nothing. The base folds energy times spot and scores 0. To clear it: give the flat buyer the same surplus at its own constant draw, or keep both sides at spot, and add a check that a constant draw scores 0 with and without surplus.
   Carry: R12-SEAM-money-settlement
2. **The card's plan editor prices the plan a second time.** `SlotModel.cost` (card line 7744) still multiplies power by the raw price, so its "planned to edited" amount can have the wrong sign on a solar house. The branch did not change it, but it now disagrees with the corrected plan cost beside it, and the body does not mention it. To clear it: price it by the same rule, or state it in the body with a carry to the group that will.
   Carry: R12-SEAM-money-settlement

Everything below is what I read and measured in the rest of the change. I found no other blocking defect there.

I read the whole production, card, text and catalogue diff `b7892658..53844e90`, the merge `e5dce2d8` through `git show --remerge-diff`, and the closure commit.

**It also conflicts.** Against batch B (f563ce82) it conflicts in `README.md`, `docs/how-it-works.md`, `coordinator.py`, `strings.json` and the six translations, `tests/features.py` and `tests/features_surface.py`; against main 5d92b1e5 only in `tests/features_surface.py`. It is stacked on an earlier head of #4809. I read the merged head's resolutions as a delta.

## What I measured at this head

- **#4664**: my own port of the finder's `pv_settle.py`, with the pending snapshot built by production's own `pv.step_snapshot` line. Booked cost over planned cost, two price sources and eight price shapes:

| surplus | cells off by more than 1e-9 |
|---|---|
| 3 kW, whole draw covered | 0 of 16 |
| 1 kW, half covered | 0 of 16 |
| 0 kW, null control | 0 of 16 |

- **#4662**: the finder's `dst_days.py`, unchanged. kWh booked in the wrong month 0.0000. Plan entries, fee steps and tracker windows not counted once: 0 on the 23 h day, the 25 h day and the month boundary.
- **D6-s6-05**: the finder's `narrative_claims.py`, unchanged. Solar overstated 0.00 kWh, weather told falsely 0.00 kWh.

## What I read

- **The ledger**: `interval_parts` cuts at the price rows and the local month start; each part books in its own month before `_roll_month` closes the last one. The bill lines come from one closed list, `BILLED_LINES`, so the memo `surplus_covered` and the `_covered` lines enter no total. The branch's 16-cell matrix checks kWh, cost, bill, reason and month laws through `_record_accuracy`, with a null control and a planted fault. Those are the laws I would have asked for.
- **The stored-heat settlement**: a warmer start is now debited only the heat the plan gave up plus the credit the end already granted. The uncapped end gap is the right measure of heat still held, and the old limit (what the heat could displace) still applies.
- **The savings percentage**: `None` near a zero thermostat cost reaches the sensor, the climate attribute, the what-if reply and the two log lines without a format error.
- **Currency**: every page and the three scenario paths pass the adopted code; `_shown` is used for rendering only, and no save reads its extra key.
- **The surplus series** has one new shape, (first step, values). Its only reader in the coordinator is the snapshot.
- **The merge of the stack**: `_record_accuracy` keeps the branch's side with #4845's store capacity argument, and four test files keep both appended sections. Right.
- **Budgets**: four rows down, none up. No file of the branch gains a comment sentence over 40 words.

## Notes, none blocking

- The settlement prices covered kWh by the surplus the plan was solved with, a forecast, not a measured surplus. The card and the docs say "covered", without "forecast". The basis is right, because it is the one the plan was charged on. Carry: dismissed: the words are true to the plan's own accounting, and the forecast's source is described where the PV settings are.
- The body's Head section names 35de7ae6, not this head. Carry: dismissed: paperwork, rewritten with the merged head.
- `_raise_cop_issue` is fixed here and in batch A. Batch A's version already scales by `coverage_factor` and uses the per-entry issue helper. Carry: dismissed: settled in the merge, which I read.

## Not run by me

The score figures above are arithmetic on the two functions as they read here; the cloud reviewer measured the same 0 and 87.5 by a probe at 35de7ae6. Every test script, `tests/env_drift.py` and so the three solver claims and the card claim, `tests/structure.py`, `tests/entities.py`, the closures, the mutants, the architecture score and the gate. `price_settle.py`, `pv_plan_cost.py` and the money agreement harness were not run either; those figures in the body are the author's.
