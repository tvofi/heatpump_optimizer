Fix review: merge 019f403f1567e6a8eb37391b40ba30e9f9c1cb52
pending-ci: gate

Second review round, a delta review from 992a9923286198fcdd7785510611c6448e82e45e. All three blocking findings of e72f195c are resolved. The branch does not merge into main as it stands (last note but one); this verdict is on the change itself.

Harness: the branch's own `dev/audit/harnesses/r12_slow_device_cycles.py` (the design's; an owner report has no finder's harness). I drove its `play1` from a small driver of mine, not committed. It adds a settled start (two days of the pump alone before the measured day), and prints the tank's shortage per step. "Number" is the harness's one number: bill, comfort terms at the product's weights, end heat priced. Lower is better. Budget 18750 units, solves every half hour, unless said.

## The three prior blocking findings

1. **A day 2 K colder: resolved.** Row 21 (1.0 kW/K): 61.27 alone, 54.64 planned (55.27 with prices off by a millionth), 0 K·h under the floor. The same holds in three other plant houses (`SEED` 2, 3, 4): 5.8 to 7.2 better, 0 under. Rows 5 and 45 at 0.7 kW/K and row 60 at 0.7 and 1.0 were not in the body: 25 to 47 better, 0 under. The rest of rows 5, 13, 39, 45 and 63 at 0.7 or 1.0 are refused as `pump_too_small`.
2. **Row 21's hot water: resolved.** Short of what is asked, right forecast: 0 K in all four plant houses, own prices and one null draw, against 0.63, 1.98, 0 and 2.22 for the pump alone. On the colder day it is 0 to 0.17 against 0.64 to 3.96. Row 36 is short by 0.70 with its own prices and 0.21 in the null draw, against 0.63: inside its own null spread, as ruled. In the three other houses it is never shorter than the pump alone.
3. **Part 0 in full solves: resolved.** It runs only under a budget. `env_drift.py --all 4a44a6f34277`, run on this head: 57 scenarios, no unclaimed drift, no stale fixture.

**Row 21 against v11.2.0's full solve**, both replayed here:

| | v11.2.0, full | this head, full | this head, shortened | pump alone |
|---|---|---|---|---|
| right forecast: number / hot water short, K | 42.83 / 2.06 | 42.69 / 2.06 | 41.57 / 0 | 47.33 / 0.63 |
| 2 K colder: number / short, K / under, K·h | 116.5 / 3.15 / 1.18 | 118.0 / 3.15 / 1.20 | 54.64 / 0 / 0 | 61.27 / 2.89 / 0 |

A healthy computer gets the release's result here: the 1.5 on the colder day is far inside the release's own null spread (116 to 138). The shortened plan is better than both.

## The two houses with a dearer plan: an open row for the coordinator, not a block

Judged under the ruling of 26 December: accepted, no band limit and no condition. Both use the program's own settings; the floor, and row 21's heat loss, are the only values set by hand. In the table, "rise" is the number above the pump alone, for own prices and two null draws. "Left" is what remains after the gained hot water is paid at the price of making it. Gained hot water is the tank's heat short of what is asked, summed over the short steps; the plan is short of nothing in any line.

| house | day | start | solve every | pump alone | rise | gained, kWh | left |
|---|---|---|---|---|---|---|---|
| row 21 at 0.3 kW/K | 2 K colder | settled | 30 min | 19.96 | 0.78, 0.90, 0.83 | 0.28 | 0.67 to 0.79 |
| | 2 K colder | settled | 2 h | 19.96 | 0.91, 0.55, 0.85 | 0.28 | 0.45 to 0.81 |
| | right | settled | 30 min | 15.79 | 0.09, 0.50, 0.51 | 0.12 | 0.05 to 0.47 |
| | right | settled | 2 h | 15.79 | 0.75, 0.36, 0.73 | 0.12 | 0.32 to 0.71 |
| row 72, floor 20 °C | 2 K colder | settled | 30 min | 20.35 | 1.17, 2.17, 1.88 | 0.95 | 0.92 to 1.93 |
| | 2 K colder | settled | 2 h | 20.35 | 1.05, 0.87, 1.20 | 0.95 | 0.63 to 0.96 |
| | right | settled | 30 min | 18.33 | 0.58, 0.28, 0.62 | 1.68 | -0.15 to 0.19 |
| | right | settled | 2 h | 18.33 | -0.17, 0.12, 0.22 | 1.68 | -0.60 to -0.21 |

- **Within the null spread? No, on the colder day.** Every draw is dearer there, at both intervals. The number still rises once the gained hot water is counted. This is the open row.
- On a right forecast row 72's rise goes once the hot water is counted, or nearly. Row 21's stays, at 0.05 to 0.71.
- Both houses stay over their floor in every play, and miss no hot water where the pump alone does.
- **Does a general physical condition name them? I found none.** The reserve is 0.25 to 0.30 K of a 4 K band in the first and 0.13 to 0.16 K of 1 K in the second, so it does not separate them. Neighbours of the first with more loss, and of the second with a lower floor, are better than the pump alone. A limit on the band would be fitted to rows.
- The bill itself is lower by about half (19.4 to 6.8 and 13.0 to 6.1). The rise comes from the end of the day: the plan leaves house and tank cooler, and that is charged.
- Row 9 with the same 1 K band scatters from 6.5 cheaper to 5.6 dearer on prices off by a millionth. It is not a third case.
Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

## Judged and not blocking

- Combination matrix, my own sample of rows on a right forecast: 20 of the matrix, installs and extra rows, 12 crossed, and 17 played (3 refused) of the fast-losing houses, which the body shows only on the colder day. All are better than the pump alone and none is shorter of hot water. Eight zone-group rows with a store on the colder day: all better, up to 0.26 K·h under the floor. The groups without a store, and those whose store makes the hot water, are refused.
  Carry: dismissed: confirmed by replay
- Crossed row 807 with the better pump ends 0.08 to 0.52 K·h under its floor on a right forecast, where the pump alone ends at 0. Its number is 19 to 21 better. A full solve does the same (0.21 and 0.50), so this is the planner in that two-floor house and not the shortening. The body's crossed line gives the total only.
  Carry: dismissed: same as the full solve
- Row 21's tank falls from 43 to 40 °C in the last quarter hour of the hourly draw, 08:45 to 09:00, just after the window the user set (to 08:30), in some draws. The product asks nothing of the tank there, and the null draw does not show it.
  Carry: dismissed: outside the asked hours
- The admission condition is one rule on what house and tank hold: the reserve against the user's band, one step's draw against the tank. Both limits come from the user's settings and the house's own figures. A 60 L tank at 350 L a day is refused; 80 L is admitted and better. That it refuses no matrix row is stated in the body. The ruling's own wording was measured and dropped, and the body says why.
  Carry: dismissed: general and measured
- The reserve reads the loss as learned, all the mass, the slab's lag and the gate's own interval, and adds to margins already given. The 2 K miss is the only constant, from the ruling.
  Carry: dismissed: sound as built
- Mutation proof: 17 edits, 10 of them the body's kind and 7 more (combi stores held too, early charge kept, a 1 K miss, the band read against the ceiling, a fixed step length, the refusal not asked, the tank left out of the day rule). Each fails a named check. The unedited sections pass 35 of 35; all of `tests/features_plan.py` passes, 741 checks.
  Carry: dismissed: nothing survived
- `structure.py`, `typing_ruler.py` and `doc_claims.py` pass, and `--claims-only` is ok. `VERSION`, the manifest version and the notes heading are untouched. The one budget file moves down only.
  Carry: dismissed: checks are clean
- The fall-back's forward-carry for the refused combi stores and the zones without a store (osd-4, osd-5) names its own group. That is right only while a ruling is pending or a split is planned; the coordinator should confirm which.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- **The branch conflicts with main** in 21 files, 4 of them production code (`coordinator.py`, `optimizer.py`, `sensor.py`, `solve_gate.py`). The base, batch D, conflicts by itself in 11. The body names the join and what it must settle (`gate.trailing`, `end_solve`, the two payload keys). The merged result is a new diff and this verdict does not carry to it.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- Architecture score not measured by the fixer (over 4 GB of memory on the base too), and not by me. The owner's order of 25 December asks for it before and after, so it is owed at the join.
  Carry: R12-CLASS-CLOSE-GOV

## Not checked
`tests/entities.py`, the card tests and the gate were not run; the gate decides them. The red history was not read here. The sampled matrix rows were played once each, without null draws. The power-cap and half-power rows, and the 75000-unit rows, were not replayed.
