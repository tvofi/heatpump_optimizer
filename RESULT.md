VERDICT: (b) the gain is gone as a general gain. No commit on the head, nothing changed in production or tests, no budget raised.

# brc-softplus-check

Head 948da55b12. Harness: harness/worker.py (table: out/table.txt, rows: out/*.jsonl). One BLAS kernel only (Haswell), one thread; evaluation counts, no times.

**Answer.** 3450 against 3774 is one draw from a spread of 0.59 to 1.25. The softplus threshold saves no evaluations over random houses: at the head it costs 4.4 % more than a hard hinge (160 houses), and it cost 6.6 % more on the tree the check was written against (40 houses). The saving exists near the check's own scenario, and mostly while its prices are exactly tied.

## Arms

| arm | what the descent prices |
|---|---|
| soft | the shipped softplus, 0.002 kW |
| none | `DESCENT_HINGE_KW = None`, the check's own "hard hinge" arm |
| tiny | width 1e-9 kW: the hard hinge, everything else as shipped |
| wide | width 0.02 kW |

The check's arm stopped isolating the hinge at 87e5981ccf (24 December): since then `None` also swaps the descent's smooth top-k for the scored one (`peak_cost_smooth`, `peak_cost_batch`). `tiny` isolates the hinge.

## 1. What the number was, and how wide it is

Written in d443261208 (3 December; it replaced the 1.25x-uncommitted form of df0f2b9bd5). Its text gives 0.57 to 0.76 over four kernels. Scenario shoulder/tariff+pv+cycle:

| tree | soft | none | soft/none | tiny | soft/tiny |
|---|---|---|---|---|---|
| d443261208, written | 1992 | 3172 | 0.628 | 3204 | 0.622 |
| before 87e5981ccf | 3000 | 3744 | 0.801 | 4050 | 0.741 |
| 87e5981ccf | 3194 | 3674 | 0.869 | 4046 | 0.789 |
| 2ac50c3b08 | 3380 | 4328 | 0.781 | 5360 | 0.631 |
| main dfbf802919 | 3436 | 4044 | 0.850 | 4726 | 0.727 |
| f24cf262ab | 3686 | 4912 | 0.750 | 3072 | 1.200 |
| head | 3450 | 3774 | 0.914 | 4900 | 0.704 |

The check's ratio (soft/none), 20 variants each. "Red" counts the variants over 0.9:

| tree | prices, each step by up to a thousandth: total, range, red | start, each temperature by up to 0.01 degree: total, range, red |
|---|---|---|
| d443261208 | 0.924, 0.70 to 1.13, 16 | 0.750, 0.51 to 1.06, 2 |
| 2ac50c3b08 | 0.971, 0.75 to 1.33, 16 | 0.785, 0.59 to 1.00, 4 |
| main | 0.964, 0.68 to 1.40, 14 | 0.752, 0.56 to 0.97, 3 |
| f24cf262ab | 0.949, 0.77 to 1.19, 10 | 0.846, 0.61 to 1.22, 5 |
| head | 0.892, 0.61 to 1.25, 8 | 0.761, 0.59 to 1.09, 3 |

So the check would have been red in 16 of 20 price variants on the tree it was written on, and the head is no worse than main by it.
Tied prices matter: the test's price curve is flat blocks. Scaling the whole curve by up to a thousandth keeps the ties and keeps the gain (0.812 at the head, 0.821 at d443261208); moving each step on its own breaks them and loses most of it.

## 2. Does the softplus pay?

Sweep, all 54 scenarios at the head: 46 have no capacity tariff and are identical on every arm. Of the 8 with one, 4 differ:

| scenario | soft | none | tiny | wide |
|---|---|---|---|---|
| shoulder/tariff+pv+cycle | 3450 | 3774 | 4900 | 2640 |
| shoulder/tariff+cycle | 2280 | 2086 | 2562 | 2392 |
| winter/tariff+cycle, and the same with pv | 2334 | 2098 | 2274 | 2344 |

Total over the 8: soft/none 1.019, soft/tiny 0.918; the second is carried by the check's scenario. Ten price and ten start variants of the others: soft/tiny 1.00 and 1.03 (shoulder), 0.97 and 1.00 (winter); soft/none 1.44 and 1.34 (shoulder), 0.90 and 0.94 (winter).

Random houses, all under a capacity tariff (the 40 ordered, plus 120 because 40 left the interval too wide). The hinge changes the solve in about half. Objective is the scored one; lower is better:

| houses, tree | pair | evaluations, total | objective, mean | better / worse | sign test |
|---|---|---|---|---|---|
| 40, head | soft/tiny | 1.076 | | | |
| 40, head | soft/none | 1.048 | | | |
| 160, head | soft/tiny | 1.044 [1.001, 1.094] | -0.04 % [-0.17, +0.10] | 37 / 26 | 0.21 |
| 160, head | soft/none | 1.055 [1.003, 1.109] | -0.39 % [-0.61, -0.18] | 57 / 12 | 4e-8 |
| 160, head | tiny/none | 1.011 [0.975, 1.048] | -0.36 % [-0.54, -0.18] | 44 / 22 | 0.009 |
| 160, head | wide/soft | 0.935 [0.902, 0.967] | -0.10 % [-0.28, +0.07] | 39 / 23 | 0.06 |
| 40, main | soft/tiny | 1.083 | -0.13 % | 15 / 3 | 0.008 |
| 40, d443261208 | soft/tiny | 1.066 | -0.38 % | 18 / 2 | 0.0004 |

Brackets: 95 % bootstrap over houses. The softplus never paid in evaluations here. It did pay in plan quality on the older trees; at the head that is no longer separable from zero. What pays at the head is the descent's smooth top-k, which the check's arm switches off together with the hinge.

## 3. Why (b) and not (a)

- Over a broad fixed set the gain is not there, so an honest set check would be red.
- A set picked round the check's scenario would pass, but it could not go red on a ten times wider softplus: there wide/tiny is 0.62 on the start variants against 0.77 for the shipped width, and wide/soft is 0.935 over the houses. An evaluation count falls as the width grows.

## What the product should do

1. For this batch: nothing in production. The red shows no loss at the head against main.
2. The check states something that does not hold, so it should be retired, not re-bounded. That is a deletion of a check and is left for the owner. The width check in tests/features_plan.py carries the same claim ("at most 0.76x") in its name and needs the same correction. `_mts_pin_descent_topk` in tests/guard_pins.py already holds the smooth top-k.
3. Later, in a pull request of its own: the softplus can go and the hard hinge return. Expected at the head: about 4 % fewer evaluations, objective unchanged within 0.17 %. Do not do it by setting `DESCENT_HINGE_KW = None`: that drops the smooth top-k too and costs 0.39 % of objective on average (12 better, 57 worse). The two need separate switches first.
4. Widening to 0.02 kW saves 6.5 % evaluations against the shipped width, with no proven change of objective. An alternative to 3, not needed for the batch.

## Seen beside it

At the head the check's scenario commits a plan of objective 17.45, while the same solve reaches 15.33 (tiny) and 14.34 (wide), all under the same scored objective. The solver stops in a poorer basin there. At main all of soft, none and tiny end at 16.40; objectives of different trees are not comparable.

## Not covered

Other BLAS kernels; prices with real (untied) curves in the houses, which use the suite's flat blocks; the houses are my own draw (harness/worker.py), not a field sample. No test suite was run, since nothing was changed.
