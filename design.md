DRAFT, not handed in.

# R13-SEAM-OBJECTIVE: one descent stage, one price for stored heat, one reference house

Measured on 7d8f81fc2e (`handoff-wip/r13-comfort-money-wip`), against a prototype with one switch per change (`design/r13-seam-objective-wip`). Decisions ADR-R13-005 and -007. Evidence beside this note: `kinds.py` (32 kinds of house), `show.py`, `lshow.py`, `plans.txt`, `loops.txt`, `carries.txt` (every finding and carry with its disposition).

**Owner of each fact.** `optimizer.py`: where a descent starts, what it is smoothed by and which ends it keeps (`_descend`). `heat_price.py`: what heat left in a store is worth. `optimizer.py` `_compute_baseline_power`: the reference house, under the pump's own limit, hot water included.

```
starts, inside the pins -> ranked -> moved on the smoothed objective -> best 2 + the best start as it stood
  -> descended on the exact one -> on/off plans: the 4 cheapest refined, not 2 -> the cheapest by the exact objective
```

## Shape

- `_smoothed(opt, true, pair, bounds, cands, maxiter, args, descent)` replaces `_with_continuation`, for the room path and the hot-water path alike. It rounds the comfort corners in a house of several zones, and the peak threshold (`DESCENT_HINGE_KW`) wherever a peak has a price; where neither applies it is not called and the plan is unchanged. **The second continuation is deleted here.** `_with_group_continuation` stays: zone groups smooth another thing (their floor price), and a three-group house is not moved by commit 2.
- **The exact objective always judges.** A smoothed plan ships only if it costs no more by the unsmoothed score than the other ends. The best start goes on beside the moved ones: replacing it made one-zone plans worse for the finder (#5086).
- `_in_box`: every start is clipped to its bounds before ranking. No pins: no start moves.
- `_RESOLVED_CANDIDATES` 2 -> 4, still under the work meter.
- `_refill_price` is never under zero.
- One price of stored heat: `_deferred_energy_cost` counts a buffer tank's heat at the share that survives to be used (`_buffer_survival`), as the objective does. Plans do not move; the published saving does.
- The reference house: its start is settled by walking it from both starts (held, and measured) and pricing the energy they differ by, in place of `_start_gap_cost`'s three caps and `EndGap`, which are deleted. Its room heat gets what the pump has left beside hot water, in `_compute_baseline_power`, so the plan, the what-if and the reference day share it.

No stored data, no new option, no new text: after an update from v12.0.0 or a restart the first solve makes the new plan.

## What it rests on

One day's plan, the optimizer's own score, before and after (`plans.txt`; lower is better):

| change | house-days | better / worse | score | cold, hot water missed | CPU, all / worst |
|---|---|---|---|---|---|
| second descent, two zones with hot water | 20 | 17 / 1 (+0.013 of 159) | -7.0 | none | +5 % / x1.40 |
| peak smoothing, tariff day | 32 | 29 / 2 (at most +0.003) | -105.1 | at most +0.001 K h | +7 % / x2.39 |
| four on/off plans refined, a start costs | 32 | 14 / 0 | -13.0 | none | +1 % / x1.26 |
| all switches off | 4 | identical | 0 | | |

**The deciding reading is running:** 17 kinds of house, one day replanned every 4 h, both trees, tariff and cold day, in money paid (electricity, gas, the day's own peak) and heat left at the end. Until it is in, the table above is only the optimizer's own score.

## Alternatives refused

- **Every start kept after smoothing:** twice the descents; the best two and the best start already win 17 of 20.
- **Only the smoothed ends:** loses the finder's one-zone cells.
- **The descent in SEK-sized money:** see `carries.txt`.
- **The floor-zeroed on/off plan (#5332), the price-only tank hold (#5331):** built as switches. One house in 32 and one cell in 7 moved. Not in the set until their readings beside the set are complete.

## The end of the plan (#4658)

One attempt, a commit of its own: the house's own heat under its floor plus 1 K is bought back at the day's median price, the rest as today; the tank is not in that term, and a flat price keeps today's price. Not run yet: its reading is `tests/backtest.py` with and without the commit.

## Commits and evidence, failing test first

1. Starts inside the pins; refill price at least 0. Finder's `f3_unclipped_pin_start_ranking.py` (24 starts outside, 3 rank inversions) and `finding_neg_refill_price.py` read 0.
2. The one stage, hot-water path. Test: a two-zone hot-water day whose plan scores no more than the finder's challenger (`f1_dhw_twozone_continuation.py`, mean gap 0.69 before).
3. Peak smoothing where no start is priced (`f4_peak_tariff_hinge.py`, mean gap 1.27 before).
4. Four refined (`f2_resolved_candidates_cap.py`, mean gap 0.52 before).
5. One stored-heat price (`finding_deferred_survival.py`). Test: objective and settlement price the same end state alike, per kind of tank.
6. The reference. Test: equal schedules publish a saving of 0 on a house the pump cannot hold (`saturated.py`, -27.91 % in the issue); reference space and hot water never pass the pump.
7. #4658, or nothing.

Commits 1 to 4 move plans, 5 and 6 only the saving. Mutants: each clip, each smoothing width, the kept count, the kept best start, `max(0, ...)`, the survival factor, the pump limit. Golden: two-zone hot-water, tariff and start-cost scenarios move; the fixer claims them with direction in `tests/golden/claimed_drift.txt`, and one-zone days without a tariff, start price or pins are the null: they must not drift.

**Kinds of house.** 1 and 2 zones, no tank, 500 l with no valve, hand-set, read and written valve, hot water or not, small pump, wood tank, gas beside the pump, direct slab, combi store, three groups. Not run here: PV, away with pins, EUR prices, a 35 l tank; the fixer adds these four as rows.

**Hot files.** `optimizer.py` after COMFORT-MONEY, ONE-ENGINE-END, SOLVE-RECORD, SPEED, HOT-WATER-STEP and QUICK-SOLVE; `dhw_planner.py` after HOT-WATER-STEP. None of these but COMFORT-MONEY was in the measured head. Before commit 2 the fixer reads what SPEED did to `_descend` and re-runs `kinds.py` on the new base: the CPU columns are only valid here. SOLVE-RECORD: read how it carries the smoothing (`_breach_width_k` is a mutable field today).

## Owed before this note is done

The replanned loop, the backtest, the reference house on its harness, the regret grid on both trees, structure and archscore at both ends, and the 60 s rule of ADR-R13-007 per kind of house.
