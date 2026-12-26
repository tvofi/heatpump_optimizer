R12-SIMPLIFY-P10: the special cases of round 12 in `tariff.py`. One goes. The tie blend was to go as well, but it failed the check set for it, so it stays.

Built on batch D2's candidate `ca2af75a9dacc7068d1746f81383be35eba31db9`, which is not in main yet. After D2 merges, main is merged in and the proof is run again.

| row | rule | outcome | what decided it |
|---|---|---|---|
| n161, M30 | `best > 0.0` in `PeakTracker.today_peak` | **removed** | both readers take the larger of the day's peak and the threshold, so 0 kW and no peak are one answer: 0 differences in 4000 random trackers, tariffs and plans, 2724 of them on a day without a peak |
| n164, n173 to n178, M31 | tie blend in the score | **stays** | the check was a mean under +0.5 % on the exact bill, and it reads +0.95 % |
| n179 to n183, M32 | smooth top-k in the descents, asked again | **stays** | without it the rows with a priced start cost +0.88 % on their mean, one of them +2.2 % |

Each figure is the bill plus comfort at the product's weights, with the stores' end heat priced and the capacity charge as billed (`peak_cost`). Ten price draws a row, change against the tree:

| row | M31 out: exact score | both rules replaced by the descent's |
|---|---|---|
| `capacity_tariff` | +1.92 % | -0.02 % |
| `capacity_tariff_15min` | +0.94 % | +0.19 % |
| `tariff_plus_two_zone` | +0.80 % | -0.19 % |
| `winter_two_zone_dhw`, peak today | +1.10 % | +1.21 % |
| `winter_single_dhw`, peak today | +1.31 % | -0.17 % |
| `extreme_prices`, peak today | +0.63 % | -0.05 % |
| `shoulder_two_zone`, peak today | -0.02 % | +0.08 % |
| mean of rows | **+0.95 %** | +0.15 % |

| row, month's threshold and a priced start | M32 out: the descent takes the score's rule | both rules replaced by the descent's |
|---|---|---|
| `winter_two_zone_dhw` | +2.22 % | +0.14 % |
| `extreme_prices` | +0.96 % | +0.60 % |
| `winter_single_dhw` | +0.48 % | +0.39 % |
| `shoulder_two_zone` | -0.13 % | +0.61 % |

The last column is the other way to have one smoothing: the tie blend gone, and the score smooth like the descent. It is not taken, because it makes supported rows worse: +1.21 % (standard error 0.36) and +0.60 % (0.07). Without a priced start it gains, up to -2.4 % on `winter_two_zone_dhw` against the month's threshold, so it is a lead for the solver's owner and not a rule for this group.

**Combination matrix.** The one change is upstream of the plant: it can reach a plan only through the threshold of a window and the live guard's threshold, and both are equal for every input. No zone, emitter, valve, store, heat source, actuator, cooling or sensor axis enters either, so every row of the matrix stays as it is today.

**Rules and constants added:** none. Lines: 1 changed; branches: 1 removed.

**Tests changed:** `tests/guard_pins.py`, the `#4663` tracker pin. A day without a billed peak read `None`; it now reads 0 kW, and a new assertion holds that it lifts no threshold. The two ledger pins of the removed expression go with it, and the new line's mutant is pinned.

## Head

`3e6c2b6c9ff36f67912289961e6e7bf463390bc2`

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/tariff.py:422 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

## Null control

- The tree against itself reads 0.00 % on all seven rows.
- Planted: the descent on the plain billed sum reads +1.6, +0.7 and +0.2 % on three of the four rows with a priced start, over three draws; the fourth is inside its scatter (standard error 0.7).
- For M30, a planted 8 kW peak today changes the charge in 2154 of the 4000 cases.

## Figures

- the two tables: `python3 dev/audit/harnesses/r12_simplify_p10_exact_bill.py`, arms `tree,exact,blend,smooth`, rows `proof` and `month`, draws 0 to 9, then its `--table`
- M30's 4000 cases: `python3 dev/audit/harnesses/r12_simplify_p10_exact_bill.py --day-peak`
- ratchets: `python3 tests/structure.py`, green, no budget raised; `python3 tests/typing_ruler.py` and `python3 tests/class_ratchet.py`, green

## Red checks

Measured on batch D2's head `ca2af75a9dacc7068d1746f81383be35eba31db9` as well, so none of these comes from this change:

- `tests / stress`: `tests/stress.py` fails 4 of 136 checks (production calls, warm calls, warm simulate steps, memory peaks) in `thermal_model.py`, `valve_store.py` and `zone_solver.py`. The untouched D2 head fails the same four; one memory reading differs by 0.1 MiB. It is D2's to repair or record. No cheaper detector: the counts need the solves.
- `mutation`: 504 unpinned sites and the stale pins are D2's against main. `ci_predict.py` against D2's head names no unpinned site for this change. The bot pins them once D2 is in main.
- `tests / closures`: `ci_predict.py` against main names D2's `published_plan.py` as under-scoped in five recordings (`backtest`, `edge`, `optimality`, `stress`, `validate`). Against D2's head it named two entries for this change's harness, and both are in the diff.
- `arch-score`: the scorer does not finish on D2's tree. Its metric `hub_solve_writes` does not settle in its call-propagation step within 100 s, and a full run was killed for memory at about 14 GB; main scores in 48 s. See Architecture score.

**Not verified:** `tests/entities.py` gave no result. It was killed for memory twice beside other scripts and has not been run alone. `tests/arch_score_head.py` was killed the same way, on the scorer above. Every other script the scope names is green at the merge; `tests/harness_headers.py` was red there on the new harness's thread pins and is green since the repair.

## Unpinned sites

None is this change's: its one new site is pinned by `tests/guard_pins.py`. The rest are D2's against main and leave this list when D2 merges.

## Architecture score

dS 0 against D2's head on the 14 measurements that finish, each read on both trees, no gate rise. `hub_solve_writes` is unread; the change adds no write and no call.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
