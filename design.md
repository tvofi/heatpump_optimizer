# R13-COMFORT-MONEY: comfort priced on the currency's own level

Base `handoff-wip/r13-hotfix-joined` d162a52a6a (main 080843615d holds the emitter part). Finding D2-s3-01, #5184; decision ADR-R13-005. Predecessor: none; the group rebases on the three hotfixes.
Evidence beside this note: `prototype.patch`, `comfort_money.py` with `table.txt`, `money_exact.py`, `money_house.py` with `houses.txt`.

**Owner of each fact.** `currency.py`: what a SEK-sized unit of money is in each currency. `optimizer.py`: what comfort and an unpriced start cost, in that unit. `comfort_learning.py`: the weight, and whether it is on the new scale. `coordinator.py` joins them where the solve's configuration is built, `_solve_hubs`, which the plan and the what-if share.

```
feed's code, else Home Assistant's --figure_currency--> coordinator.currency --price_level--> OptimizationConfig.money_level
    comfort price = comfort_weight x money_level x constants        default start price = 0.1 x money_level
```

## The three questions

1. **Which figure.** The ECB's reference rate to the krona, 15 December 2026: EUR 1/11.3465 = 0.088, NOK 0.96, DKK 0.66, PLN 0.39, JPY 15.3, HUF 32.5. One dated table, renewed at a release, never at run time. SEK is exactly 1. An exchange rate, not each country's electricity price: a currency has many countries (EUR 0.11 to 0.39 per kWh for households, Eurostat, first half of 2026), and comfort should be worth the same money in each. The dearest still holds: at 4 times the tested SEK prices the breach grows by at most 0.06 K h a day (0.09 K). The figure need not be exact: a comfort price 15 to 40 % off adds at most 0.02 K h (`error` rows).
2. **An unknown currency** stays at 1, so its plan does not change. Eleven codes the ECB does not quote (ARS, CLP, COP, KZT, NGN, PKR, RSD, RUB, TWD, UAH, VND) take the round number `money_scale` already has, at most about 2.5 times too high: a little too warm, never too cold.
3. **A weight already turned down.** Left alone it would be scaled down twice, and rooms go up to 0.9 K further under the floor at 0.5 and 1.3 K at 0.25 (the two `low` rows, `table.txt`). So the first cycle that holds prices restates each weight once: the weight that costs the same as before, **no further from the one set than the default 5**. `median(w, w / level, 5)`. In EUR 0.2 becomes 2.3 and the plan stays as it was; 0.5 and 3 become 5; 5 and 10 stay. In JPY 20 becomes 5. The learned weight follows the same rule. The new figure is written to the entry, so form, sensor and plan agree. SEK: only the mark is stored.

## Shape

- `currency.py`: `_PER_EURO` and `price_level(currency) -> float`. `_UNITS_PER_SEK` and `money_scale` stay: they bound forms, rounded up.
- `OptimizationConfig.money_level: float = 1.0`, read in two places: the weight in `_comfort_terms_batch` (`optimizer.py:3645`) and `start_price` (`optimizer.py:2764`). A start price the user typed is already in their currency and is not scaled.
- `ComfortLearner.per_currency` (default true; false for a stored record of the same weight without the key), `restate(level)`, `weight_in_force(learning)`. New stored key `comfort/per_currency` in `store_schema.py`, a file the roster entry does not name.
- `_async_save_accuracy` calls `restate` after the store is read and only while prices are held, because only then is the feed up and its currency certain. It saves the mark first and then writes the entry, which reloads it. If the write is lost the record differs from the entry and nothing is restated twice.
- **Removed:** the method `_comfort_weight` and its second reading in `_solve_hubs`: `_apply_comfort_weight` already publishes the weight in force at every move. This pays the structure lines. The docstring claim "every term but the comfort penalties is in currency" goes here and in `docs/how-it-works.md`.
- No new parameter, no copy: `duplication_copies` and `params_over_10` do not move. Structure ratchet passes without a raise. Archscore dS -0.0028, all of it `coord_footprint` 2070 to 2074: the fixer pays it or explains it in the body.

## What it rests on, measured

All 50 scenarios of `tests/golden.py`, every money input times k, against the same house in SEK (`table.txt`):

| k | today: cost ratio min, median, max | today: room, median | with the level: cost ratio | deepest further under the floor, today / level |
|---|---|---|---|---|
| 0.09 (EUR) | 0.42, **1.61**, 2.13 | +0.89 K | 0.92, **1.00**, 1.01 | 0.01 / 0.00 K |
| 0.65 (DKK) | 0.89, 1.03, 1.21 | +0.05 K | 0.96, 1.00, 1.05 | 0.00 / 0.01 K |
| 15 (JPY) | 0.70, 1.00, 1.22 | 0.00 K | 0.90, 1.00, 1.22 | 0.21 / 0.00 K |
| 35 (HUF) | 0.76, 0.99, 1.22 | 0.00 K | 0.91, 1.00, 1.18 | 0.40 / 0.01 K |

Three zone groups (`groups.txt`), cost over k against 69.6 in SEK: EUR 87.7 today, 68.7 with the level. Finder's harness: cost ratio at 0.1 from 1.09..1.87 to 0.98..1.03, added breach at 20 zero; clamped starts -20 and +15 become +3 and +4.
**What is left** is the solver's own tolerance: L-BFGS-B's first stride and stopping rule are in absolute units. For k = 1/16 and 16 the objective changes by -1.1 to +1.5 %, median 0 (`money_exact.py`, `exact.txt`).

## Alternatives refused

- **The factor inside `comfort_weight`.** The what-if writes that field from the user's number (`whatif.py:92`), the sensor shows it, the learner clips it to 1..40. Each would need the factor taken out again.
- **`money_scale` as the factor.** EUR and SEK are both 1 there.
- **The day's or month's own price level.** Comfort would get dearer on dear days; ruled out by the brief.
- **Restating at entry migration.** The feed is often not up then; a Swedish house whose Home Assistant says EUR would be converted for good on the wrong currency.
- **Only a line in the release note for question 3.** Cold rooms until somebody reads it.
- **The descent in SEK-sized money too.** It takes the change of the objective to -0.1 to +0.7 %, median 0, so it buys no bias back. It needs a unit passed to every run. Carry: R13-SEAM-OBJECTIVE, which rebuilds the descent.

## Houses (D12) and null control

- **SEK, and any house without a readable currency code on a SEK instance:** `tests/golden.py` in drift mode against the base: 57 scenarios, coordinator payloads included, no drift.
- One zone, two zones, hot water, buffer, valve, wood, PV, peak tariff, away, 15 and 60 minute steps: the 50 scenarios of `tests/golden.py`, each a row at 0.09, 0.65, 15 and 35.
- Zone groups use the same `_comfort_terms_batch`; one three-group house ran (`groups.txt`), and the fixer adds it as a row.
- Hot water has no fixed money price: `shortfall_price` follows the day's highest price.

## Evidence plan, by file

1. Failing first, `tests/features_plan.py`: prices, start, peak and export price times k with `money_level` k give the k = 1 plan at 1/16 and 16 on a single-zone winter day; and a clamped house's `start_price` is 0.1 x level.
2. `tests/features_model.py`: `restate` for down, up, default, learned, second call, no stored record, entry changed since.
3. `tests/features_surface.py`: `price_level` of SEK is 1.0 exactly, of EUR, a code without a rate and an unknown one; an EUR feed on a SEK instance; `_solve_hubs` and the what-if with `comfort_weight` overridden carry the same level. Its check D7-s2-03 replaces `_comfort_weight` and moves to `weight_in_force`; it is the one of 1479 checks there that fails on the prototype.
4. Finder's harness: `m4_money.py --scale` and `--clamped` build configurations themselves, so the fixed end passes `money_level=k`. Its one print of `c._comfort_weight()` reads `c._opt_config.comfort_weight` instead.
5. Mutants: each `money_level` factor dropped; `/ level` to `* level`; the median's default dropped; the `per_currency` guard; the `_prices` guard.
6. No golden moves and neither claim file is touched: every fixture is SEK.

**Commits.** (1) the two failing tests and the harness; (2) table, field, two reads, wiring; (3) restate, mark, schema, removal of `_comfort_weight`; (4) docs and release note. 2 and 3 never ship apart.

**Hot files.** `optimizer.py`: first. `coordinator.py`: after R13-CALENDAR-AND-SMALL and R13-DAY-RECORD. `comfort_learning.py`: first. `store_schema.py`: one line, after R13-DAY-RECORD. The prototype applies cleanly with `-freq-split` ba491cec00, `-loop-reading` 9a93d4e6fc and `-tibber-home` 156367a436. `-store-save` and `-block-floor` were not on origin: before commit 3 the fixer reads the first for `_async_save_accuracy` and keeps its order of saving.

**On updating.** SEK: nothing. Other currencies: a new plan from the first solve, in EUR about 0.9 K cooler (median) inside the limits set and cheaper; one reload where a weight was restated, after one plan on the old figure. Release note: that, the rule for a changed weight, and "raise the weight if you want the old warmth".

**Left open.** Tibber's answer is read without its currency (`price_model.py:688`), so comfort follows Home Assistant's currency there. Swedish prices on an instance set to EUR would get a weight of 5 that counts as 0.44: at most 0.14 K further under the floor (`weight` 0.5 row). The query can ask for the currency. Carry: R13-PRICE-SOURCES. TRY is worth 4.8 per krona but its form bounds are SEK-sized. Carry: R13-PRICE-SOURCES.
