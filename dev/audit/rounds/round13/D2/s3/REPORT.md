# D2-s3, round 13: objective (M3) and tariff and prices (M4)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Exposure: none: no earlier report, docs/ or GitHub read; the task itself named D2-s3-06.

## Method

Each harness runs production's own solve, coordinator booking or price assembly and compares it with an oracle that shares no production code. The 50 golden scenarios are captured by wrapping `optimize`, not by rebuilding them. The terminal credit is held against a true next window: 48 h re-solved from the plan's end and from the same end with every credited store at its cap.

## Coverage

- D2.M3: 260 of 260 cells. m3_identities.py (150 cells: predicted-cost-sum, penalty-scaling, gradient-fd), m3_terminal.py (50, true next window), m3_savings.py (60). slab_shunt is not selectable, and a stored layout the valve mode contradicts resolves to a derived one: each CELL line prints the layout modelled. C2 answered by running the whole step afresh.
- D2.M4: 32 of 32 cells. m4_tariff.py (32 cells) and m4_money.py (money scale, signed prices). Met known open D2-s3-06 at capacity-peak-once: not reproduced. C3 answered by running the whole step afresh.

## Finding

### D2-s3-01 (medium, bug, N-missing-unit-scale): The solver's comfort price is a fixed number of money units, so the same day plans differently per currency

With every money input multiplied by 0.1 (EUR-sized prices) and nothing else changed, the plan costs 9.3 % to 87.3 % more of the same money on 16 of 16 days; at 20 times (JPY-sized) it goes up to 0.40 K under the comfort floor where the unscaled plan holds it.

Mechanism: comfort_terms prices the breach and the pull at comfort_weight x fixed constants (_COMFORT_FLOOR_L1 2.0, _COMFORT_PULL 0.025, 10 and 5 per K^2) while energy, peak, start and end-heat terms are in the installation's currency. comfort_weight defaults to 5 and the coordinator passes 5 in SEK, EUR and JPY alike; currency.money_scale widens the money inputs' ranges but is not applied here. The same holds for CLAMPED_DEFAULT_START_PRICE (0.1 of any currency): over 8 days a clamped install plans 20 fewer starts at 0.1x and 15 more at 20x (comfort already scaled), against +3 and +4 when that constant is scaled too.

Perturbation: scale config.comfort_weight by the same factor as the prices (m4_money.py --scale --perturb): max ratio 1.0273, min 0.9766; added breach 0.000 K h, worst margin -0.000 K.

Leave-one-out over 16 days: 1.0931 to 1.8731, mean 1.2580 without the top day.

Property: Multiplying every money input of a solve by one factor changes neither the plan's power nor its temperatures, beyond solver tolerance: no objective term holds an absolute money amount.

Seams: `grep -nE '_COMFORT_FLOOR_L1|_COMFORT_PULL|CLAMPED_DEFAULT_START_PRICE|comfort_weight' custom_components/heatpump_optimizer/*.py`

Limit: the factors 0.1 and 20 stand for EUR- and JPY-sized prices; no real market series was used. The 0.1x plan also keeps the house about 1 K warmer, so the extra cost buys comfort nobody asked for. A user can compensate by hand through `comfort_weight` and `price_weight`, hence medium.

## Non-findings

- predicted_cost, baseline_cost and predicted_savings equal their sums over the published schedules on 50 of 50 golden scenarios, PV priced piecewise. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_identities.py`: max residual 3.6e-15 currency.
- energy, grid (peak, start, switch) and end-heat terms double exactly at price_weight 2; the comfort terms do not move, as their own weight is comfort_weight. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_identities.py`: max residual 0 on 50 scenarios, every currency term live.
- the solver's gradient equals a central difference at random points on 50 of 50. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_identities.py`: max relative error 8.7e-6 (tariff_plus_two_zone, winter_two_zone_dhw).
- at the solved plan 440 steps sit on a corner of the objective and the solver's gradient lies between the slopes on its two sides at each. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_identities.py`: 0 of 440 outside; worst excess 2.0e-7 currency/kW. A first same-side test at a tenth of the step was too crude and is replaced.
- C1: against a true next window (48 h from the plan's end) the terminal cost has the right sign wherever it exceeds 0.2 currency. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_terminal.py`: 1 negative of 48 credited cells: shoulder, T 0.182 against dJ -0.038 on a 7.2 bill, inside solver tolerance; 2 cells have no credit.
- C1: terminal credit on shoulder, shoulder_two_zone, mild_windy_rain, precip_snow, cool_rainy_summer and confidence_margins over-credits by little. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_terminal.py`: T - dJ = 0.22, 0.31, 2.29, 2.27, 0.25, 4.17 currency; dJ/T = -0.21, 0.33, 0.48, 0.48, 0.07, 0.81.
- C1: direct_flow_carnot's 3 kW pump runs flat out from either end state, so stored heat buys comfort there and no money. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_terminal.py`: dMoney 0.000, dComfort 898891 against T 103.6; fuse_guard likewise dMoney 69.8, dComfort 1159 against T 39.1. T is below the value in both.
- terminal credit elsewhere is within a factor of two of the next window's cost, narrow_band apart. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_terminal.py`: dJ/T 0.72 to 1.73; narrow_band 0.055 (T 4.93, dMoney 4.26, offset by comfort -3.39).
- where 8 h or more are priced below zero the refill price and the end-heat term turn negative; the next day decides whether that is right. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_negrefill.py`: T -0.16 to -0.70 on 6 cells. dJ is negative too on 5 of 6 when the same negative hours follow, positive (0.29 to 1.71) on 6 of 6 when a normal day follows. Not claimed as a defect: the credit assumes the window repeats.
- the monthly savings row equals reference less realised cost, stored heat and fuel, booked interval by interval through the coordinator, on 60 of 60 layout, valve and month cells. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_savings.py`: max residual 0.0082 currency, rows rounding to cents; an upgraded month states no saving and keeps its actual cost.
- one plan day booked with a 60 C tank over the curve exceeds the plan's own predicted saving, once, by the drained start heat. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_savings.py`: at most 10.8 currency on a day saving 57; stored heat telescopes over the month, so it is one-off and not claimed.
- 15-minute and hourly prices fold into steps without loss, from midnight and from 09:15. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py`: max residual 1.7e-13 on 16 cells.
- 23 h, 25 h and month-end days price each step once and book each kWh once, in its own month. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py`: 92 and 100 steps for the day itself, residual 2.5e-12; month hours 743 and 745.
- the capacity charge books price times the mean of the three highest days once, however often it is restated. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py`: max residual 5.7e-14 on 8 price shapes.
- known open D2-s3-06 did NOT reproduce here: peak_cost sums the k largest day excesses. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py`: 48 h published path, k=1: 98.0, the largest day (the smallest would give 78.0); five days, k=3: 200.0 against 100.0 for the smallest, on 8 shapes.
- grid-fee windows with half-hour edges, midnight wrap, weekday wrap, month ranges and DST days match a per-minute oracle. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py`: max residual 4.4e-16 in modes none, entity, rules.
- price units (ore, cent, per MWh), VAT, surcharge and the PV export price apply piecewise in solver and ledger, export below zero and above import included. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_tariff.py`: max residual 1.4e-14 on both sources.
- all-zero and all-negative price days solve and bill exactly. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_money.py --signed`: status optimal, residual 0.

## Perturbation controls

Every harness takes `--perturb`: bill residual 0 to 0.03, weight residual 0 to 1, gradient error 1e-7 to 0.05, savings residual 0.008 to 52, all five tariff families from below 3e-12 to at least 6e-3, terminal ratio halved (1.216 to 0.608, 0.859 to 0.430).

## Harnesses

- `dev/audit/rounds/round13/D2/s3/common.py`
- `dev/audit/rounds/round13/D2/s3/m3_identities.py`
- `dev/audit/rounds/round13/D2/s3/m3_terminal.py`
- `dev/audit/rounds/round13/D2/s3/m3_negrefill.py`
- `dev/audit/rounds/round13/D2/s3/m3_savings.py`
- `dev/audit/rounds/round13/D2/s3/m4_tariff.py`
- `dev/audit/rounds/round13/D2/s3/m4_money.py`

## Unfinished

Nothing.
