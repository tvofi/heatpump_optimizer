# R13-HONEST-SAVING: the saving in parts, one month length, a peak window closed by the clock

Base `origin/main` 4989674191 (the three hotfixes). Findings #5260, #5490, #5492; decision ADR-R13-011. Predecessor R13-CARD-HELPERS has no branch yet: its number formatter and card lines are re-read before commit 4.
Beside this note: `prototype.patch`, `split_plans.py` (`plans.txt`, `week.txt`), `peak_clock.py` (`peak_clock.txt`), `cap_check.py` (`cap_check.txt`), `preview_savings.mjs`, two pictures.

**Owner of each fact.** `ledger.build_savings_row`: the saving and its parts. `tariff.PeakTracker`: when a metering window ends and which month a peak belongs to. `price_tiles.MONTH_DAYS`: the mean month, 30.4 days. `ledger.book_metered`: the grid fee on covered kWh. The card prints; it does no sum and no month arithmetic.

```
settled intervals -> ledger lines (unchanged, nothing new stored) -> build_savings_row -> savings_months[] -> card, Savings page
_roll_month(when) -> PeakTracker.close_ended(tariff, when) -> billing_statements -> book_capacity -> receipt frozen
```

## Shape

**1. Parts.** A row that states `savings_sek` gets three keys; `stored_heat_sek`, `comfort_sek` and `fuel_sek` stay as they are.

| line on the card | key | what it is |
|---|---|---|
| Cheaper hours | `cheaper_hours_sek` | the metered kWh at the thermostat's mean price, less what they cost. Own solar counts here |
| Cooler / Warmer rooms | `cooler_rooms_sek` | `comfort_sek`, but no more than the money of the kWh not bought and the heat kept in the house, together |
| Heat left in / taken from the house | `stored_heat_sek` | as today |
| Less electricity | `less_energy_sek` | the rest: kWh not bought for the same warmth (hot water not kept hot around the clock, milder hours, wood in place of power) |
| Wood, Second heat source | `fuel_sek`, minus | as today |

`cheaper + cooler + stored + less - fuel = savings_sek`, to the cent, because the rest is taken from the rounded figures. A row that states no saving has no parts. The card shows the newest month that has them, under the table.
One rule is added, the cap on cooler rooms: `min(comfort_sek, max(fewer_kwh + stored_sek, 0.0))`. General reason: a cause cannot explain more than the effect, and the effect here is the heat the rooms went without: the kWh not bought, plus the heat that was bought and still lies in the house. `fewer_kwh` alone is net of the stored heat, which has its own line.
Ablation, in the two kinds of house where the cap matters (SEK, `cap_check.py`, `plans.txt`, `week.txt`):

| house | no cap | kWh not bought alone | this cap |
|---|---|---|---|
| pump too small, heat taken from the house (`direct_flow_carnot`, five days, cost 503): cooler / less electricity | 449 / -375 | 74 / 0 | 17 / 58 |
| house warming up, heat stored (`start_below_band`, one day, real prices): cooler / less electricity | 13.05 / -23.35 | 0.00 / -10.30 | 13.05 / -23.35 |

The first house: a thermostat on the same small pump would have been cold as well, so most of that comfort money is not the plan's. Settled day by day some is left once the house has cooled down; settled as one month of 1 to 3 days it reads 0. The second: its rooms were under the target, and the card says so. Over 50 houses for 1 to 3 days (the review's `caps.py`) the cap cuts only the first; in the 600 drawn months of its `hand.py` it cuts 269, none of them only because heat was stored (87 before).

**2. Month.** `MONTH_DAYS = 30.4` beside `MONTH_HOURS`; `sensor._gap_probe_terms` reads both in place of 30 twice; `DhwCandidate` gains `cost_per_month`, and the card's `DAYS_PER_MONTH = 30` goes. `cost_per_day` stays. An open month's estimate keeps the real calendar (`coverage_factor`): that is a month, not a mean one.

**3. Peak.** `close_ended(tariff, when)` closes the open window if it ended by `when`; `_roll_month` calls it before the statements. At a month change `observe` swaps: a month that is the closed one gets its peaks and days back, so a clock that steps back and returns loses nothing. New stored key `peaks/closed_days`.

**4. Fee.** `book_metered` prices the fee with `drawn` over the pieces' own fees and surplus, at an export price of 0. One formula for all cases, in place of two.

**Removed:** the two-armed fee expression; `fuel_factor`; eleven lines that reset the window twice (now `_clear_window`); `DAYS_PER_MONTH`. Structure: no breach, `module_excess_loc` improves and is recorded by the fixer. Architecture score dS 0.0000.

## What it rests on, measured

| | base | prototype |
|---|---|---|
| finders' scripts, unchanged: fee error; peak lost; receipt short by | 0.15; 6.0 kW; 800 | 0; 0; 0 |
| null of each: forward month; calls swapped | 7.0 kW; 0 | 7.0 kW; 0 |
| December's 7.0 kW after 1 or 20 cycles or 3 days in November, a restart each cycle, October, 1970, 400 days ahead | 1.0 in all | 7.0 in all |
| November's booked 5.5 kW after the same | 2.0 where the clock read November | 5.5 |
| receipt over all 6 orders of settling, cycle and meter event; windows of 15, 60, 120 min | 2 or 10 kW, by order | 10 in all 18 |

Parts: 800 drawn months (wood, second source, solar, negative prices, open months, three price levels) and 150 settled plans: largest gap 0.00. 24 months with unpriced wood state no saving and no parts.
**Three named parts are not enough.** The same day seven times over, each day from where the last plan ended, last five counted, eleven houses:

| share of the saving, min to max | real prices | one price all day |
|---|---|---|
| cheaper hours | 12 to 72 % | 0 (5 and 60 % with solar) |
| less electricity | 25 to 91 % | 51 to 109 % |
| cooler rooms | -42 to 17 % | -58 to 20 % |
| stored heat | -1 to 1 % (39 % in summer, hot water only) | -2 to 3 % (47 %) |

Null control: a pump that draws exactly what the thermostat would, 50 houses: every part 0.00.

## Alternatives refused

- **Three lines, the rest inside "cheaper hours".** At one price all day most of the saving would carry that name with no cheaper hour in the house.
- **Parts booked per interval as new ledger lines.** Months already booked would have none, and the sum would drift from the total by rounding.
- **Changing `comfort_sek` itself.** It is published with its own meaning; the cap belongs to the split.
- **Swapping the two calls in the cycle.** The live meter is a third caller and can come first (the table's orders).
- **Ignoring readings from an earlier month.** After a clock that was ahead, the tracker would stand still until that month came.
- **`when` as an argument of `billing_statements`.** It breaks the finder's script and a check in `tests/features.py`, for nothing.
- **The calendar month for estimates.** The same advice would move by 11 % from February to March.

## Siblings, by command

`grep -nE '(month|day|key)[a-z_]* != ' custom_components/heatpump_optimizer/*.py`: `tariff.py` is the one that throws away stored money. `curve_learning.py:89` and the day book in `coordinator.py` close one day early on a wrong clock and lose no record; `power_guard.py:154` lives one window; `dhw_draws.py` gets its windows cut at midnight (`parse_windows`). Month lengths: `grep -nE '30\.4|24\.0 \* 30|\* 30\.0|DAYS_PER_MONTH'`, four places, all covered; `HORIZON_DAYS` is a span of days.

## Houses (D12)

One zone, two zones, no hot water, hot water only, buffer, valve, wood coil and wood tank, solar, peak tariff, away, 15 min steps: rows of `plans.txt`. No house meter: the peak comes from the plan's estimate, same path. No power meter: calibration none, parts from the same lines. No peak tariff: `close_ended` is not called. No fee or no solar: `drawn` gives the plain mean, `tests/golden.py` shows no drift. Scenario savings: `scenario_savings.py` needs no change, its rows do not carry the parts.

## Evidence plan, by file

Failing first: `tests/features.py` (the swap, back and forth, with a restart; `close_ended` in the six orders; the fee without a spot; parts on a hand-made month with wood, one withheld, the cap on both kinds of house, `cap_check.py`: stored heat above zero keeps its cooler rooms, heat taken from the house does not; the null), `tests/entities.py` (the month-end cycle, receipt equals ledger), `tests/card.mjs` (parts table, its absence without the keys, advisor money from `cost_per_month`).
Run on the prototype: `entities.py` passes (3533), `features.py` all but 2 of 6453, `card.mjs` all but 4. On its form before the cap and `close_ended`: `features_surface.py`, `_cycle`, `_dhw`, `_actuation`, `frontend.py`, `layout.py`, `doc_claims.py` pass. Those six are expectations the fixer changes: in `features.py` the exact row of "an interval without either reading settles nothing", and the gap advisor's 30.0 in "D7-s3-04 water"; in `card.mjs` three advisor checks (fixture without `cost_per_month`, 30 days) and "#2492", which reads every cell on the page.
Goldens: `coord_dhw` and `coord_all_features` gain `candidates[].cost_per_month`, nothing else moves in 57: both claimed in `tests/golden/claimed_drift.txt`, re-recorded in the canonical environment. `card_drift.mjs`: claim the Savings page if it reports it.
Mutants: the cap's `min`, `max` and `+ stored_sek`; `> 0` to `>= 0` in `close_ended`; the `month == self.closed_month` guard; `p.surplus` and the 0.0 export price; the sign of `fuel_sek`.

**Commits.** (1) failing tests; (2) fee; (3) peak, with schema and `_roll_month`; (4) month length and parts in the payload, goldens; (5) card, six languages; (6) `docs/dashboard-card.md` (the Savings page), `docs/how-it-works.md`, README's sensor row, release note.

**Hot files.** `payload.py` after R13-NZONE-PUBLISH, `sensor.py` after R13-SEAM-ENTITIES, the card after R13-HELP-PAGE. Files the roster does not name: `coordinator.py` (one call), `store_schema.py` (one key, after R13-DAY-RECORD), `dhw_learning.py`, `price_tiles.py`; `scenario_savings.py` drops out. R13-DAY-RECORD adds a last field to `ledger.Piece`: read by name here, so either order works.
Nothing is taken from r13-notices (2c5945a0f7) or r13-solve-inputs (e34d31235b), nor from the five small repairs: the prototype merges cleanly with each of the seven.

**On updating.** Every month already booked that states a saving shows its parts at once; total, percentage and baseline do not change. Estimates per month of the hot-water and sensor advice rise by 1.3 %. A receipt frozen before the update keeps its capacity line. Going back to the older version works; it ignores the new key.

**Left open.** A clock that leaves a metering window and comes back into it still splits that window in two, as today; the peak can then read high. At 375 px the Savings table is 3 px wider than the page on the base too. Carry: R13-CARD-HELPERS. The electric heater's own line joins as one more part, taken from "Less electricity". Carry: R13-BACKUP-HEATER.
