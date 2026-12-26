Fix review: blocked 5227631d76 replay-over-limits: tests/replay.py is red on install-away and synthetic-dhw-only under the unchanged limits of 638ef80f, so binding condition 4 does not hold
pending-ci: gate

Round 2. Own diff read against fa4cebecc866c65898c444af7b823637e8886d04, the main merged into the head. Head re-read before posting: unchanged, 5227631d76bb7f7e10136706d098f05c36b0eed8. It merges cleanly with main 5b44b10d95, which moved during the review.

Everything asked for holds except replay. Nothing else here blocks.

## Binding conditions, each measured in this box

| # | Condition | Result |
|---|---|---|
| 1 | Old records in `tests/cycle_budgets.json`, lane green | Met. 8621, 8716, 9071, 8709, 9071; the file equals 638ef80f's. 25 of 25 pass: 12239, 12311, 12632, 12309, 12632 against 12932, 13074, 13606, 13064, 13606 |
| 2 | P11 is 19 | Met: flagged 19, recorded 19 |
| 3 | Retained bytes near 37 to 83 | Met, and lower: 12 to 61 a cycle |
| 4 | Replay green on both houses, limits of 638ef80f | NOT met: red on both, finding 1. The limits are unchanged |
| 5 | The published plan never carries the previous cycle's readings | Met, see "Stale readings" |

`next_optimization` is taken as accepted by the coordinator.

## Findings

1. **Blocks. Replay is over the limits on both houses.** Graded lane, `python3 tests/replay.py --fixture ...`, three trees side by side in one box.

   | install-away | 638ef80f | main fa4cebecc8 | here | limit |
   |---|---|---|---|---|
   | cycle CPU ratio | 982.1 | 1260.0 over | 1178.5 over | 1064.7 |
   | loop share | 0.2854 over | 0.4123 over | 0.3550 over | 0.2503 |
   | reference ms, CPU and loop | 29.5, 96.0 | 29.0, 93.7 | 29.5, 94.4 | |
   | cycle CPU ms, loop ms | 28959, 27.4 | 36528, 38.7 | 34752, 33.5 | |

   | synthetic-dhw-only | 638ef80f | main fa4cebecc8 | here | limit |
   |---|---|---|---|---|
   | cycle CPU ratio | 2.677 | 3.009 over | 2.694 | 2.708 |
   | loop share | 0.2103 over | 0.3014 over | 0.2224 over | 0.1838 |

   - What this decides. The references agree within 2.5 percent this time, so the trees can be compared, which round 1 could not do. On `install-away` 638ef80f is inside the CPU limit and this head is 11 percent over it, 20 percent above 638ef80f. That is not the box.
   - What it does not decide. The loop limit reads red on 638ef80f too, so this box reads the loop high. On the synthetic house the head is 6 percent above 638ef80f, and a quieter runner may pass it: round 1's box did pass the blocked head. On `install-away` the loop is 24 percent above 638ef80f.
   - Where it comes from. Not this part: it costs less than main on every figure (install-away CPU 5 percent and loop 13 percent less in milliseconds). The rise came with v11.2.0, as the body says. The condition is worded against the limits, not against main, so it still fails.
   - What would clear it. Either the cycle gets cheaper: at this box's reference about 31400 ms CPU and 23.6 ms loop, from 34752 and 33.5. Or GitHub's `replay` job reads green on this head. No check has run on it: its check-run list is empty. Or tvofi changes the condition, for example to "no dearer than main". Raising a limit is not a repair.
   Carry: R12-CLASS-CLOSE-PRODUCT

2. Note: figure: the body gives this head's `install-away` as 1435.6 and 0.4433, and its CPU as equal to main's. Here it is 1178.5 and 0.3550, and below main's. The body's two references differed by 28 percent between its trees; these did not. The conclusion (red, at main too) is the same.
   Carry: dismissed: the difference is the reference clock and changes no conclusion

## The earlier verdict's findings, 9ad9937c2e

1. Stale readings beside the new plan: **resolved**. The overlay on the last payload is deleted and a whole build is published.
2. Replay on `install-away` not established: **not resolved**. It is now established, and red: finding 1.
3. `next_optimization` set before the what-if: **resolved** by the coordinator's acceptance; the body names it as the one exception.
4. Carries that name the part's own group: **resolved**. The body is published, and both entries carry a reason.

## Stale readings

My own probe, not the fixer's check. Real coordinator and real solver, four cycles 35 minutes apart; the price series, tank, outdoor and indoor readings change in every cycle. Five installs: one zone; with hot water; two zones with hot water; wood with hot water; hot water with a fuse limit. Each was run as a fast and as a slow machine.

- The first publication of each cycle after the first, which goes out before the pump's write, was compared key by key with a full build at that instant. Only `sensor_advisor` differs, in all 30, as on main.
- Price and tank are this cycle's in all of them, for example price 0.7585 (previous 0.6833) and tank 52.3 (previous 54.0).
- The keys that still equal the previous cycle's end and move later in the cycle are the same as on main fa4cebecc8, on all five installs run fast. They are the cost and energy counters, `accuracy`, `contract_comparison`, `recent_kwh_price`, `next_optimization`, and `fuse_advisor` in the cycle that asks for it. They are booked at the cycle's end.

## Combination matrix and no setup worse

- `r12_whatif_fit.py matrix`, here and on main: 73 of 73 rows of the covering array have the same plan and the same payload, and all 73 paced figures equal the whole solve's. With identical plans the bill plus comfort differs by 0 on every row, so no separate plant comparison was run.
- The new rule that leaves out a cap the pump cannot reach: the whole what-if answer with the rule and with it switched off is the same on 73 of 73 rows, with the cap set at the pump's own maximum.
- The vectorised heat prices against main's code, on the real part-load law: 20000 generated cases, 0 different.

## Other checks

- Mutation, by this review: `_took_interval` returning False turns 3 checks of `tests/features_plan.py` red, then stops it. The previous cycle's price and tank put back into the early publication turns 6 red. A price row that covers a minute instead of its hour turns 1 of `tests/features_model.py` red. A cap at half the maximum treated as unreachable turns 8 of `tests/features_plan.py` red.
- Unmutated: `features_plan.py` 520 pass, `features_model.py` 687 pass, the structure ratchet passes.
- `env_drift.py --all fa4cebecc8`: 57 scenarios, no unclaimed drift, no stale fixture. Version, notes, manifest, goldens, claim files, `tests/replay.py` and its fixtures are untouched.
- Architecture score: dS +0.0417, improves, as the body says.
- Card: the degree row in its four states, light and dark, 1280 and 390 pixels, English, with German and Finnish for two states. The text is right in each and nothing overflows. Danish, Norwegian and Swedish were not rendered.
- Simple and general (tvofi, 25 December): no special case found. Slowness is a measured time against the user's interval, and the cap rule is the pump's own limit.

## Not re-taken

The body's slow-day table, the typing ruler, `stress.py`, `tests/entities.py`, `tests/features.py`, and the count of unpinned sites.

## Harness

The probes for stale readings, the cap rule and the heat prices were built for this review and are not in the tree. They are a disclosed reviewer's instrument. The matrix is the fixer's harness, run at both ends.
