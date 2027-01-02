INCOMPLETE
# Live review of R13-SEAM-SOLVE-RECORD at 7638c5c4005a75ac15828a812ad29d30a25ddbdd against 28f623414d6d (no `Fix done:` yet; that base and 6b675afc88 have the same production code)
No blocking finding is open. Three went early and are settled; of five notes three are settled, F6 is so in part, F8 is new and was not sent. Times and checks: FOUND.tsv. Docs: no line owed so far.

## Blocking, settled by my own runs (base 28f623414d6d against the named head, same machine)
- F1, a house with learned heat of people: the saving counted it in the plan's end and not in the reference's (49.445 for 45.991). Right since f1081b5bf5.
- F2, a bill of several hours whatever their day: plans dearer by the exact bill. At 50cd7ce74c, objective: 48 houses without a start price mean -1.093 (-0.98 %), 23 better, 1 worse (+0.045 of 71.40), cpu 129.9 to 134.0 s; 16 with one, mean -0.062, none worse; 16 with planned levels clamped, mean -0.053, none worse beyond the null spread; 16 with the least work budget (18750), mean -1.951 (-1.68 %), none worse, cpu 9.9 to 15.0 s.
- F3, F2's first cure left the learned approach out of that descent. At 50cd7ce74c, 16 houses with one: mean -1.388 (-1.25 %), 5 better, 1 worse (+0.146 of 65.35), cpu 92.6 to 82.1 s.

## Notes
- F4 settled: tests/features.py, section "Capacity tariff (item 8)", 31 checks, 0 failed. F5 settled: the tests and harnesses use the option's word "radiators". F7 settled: the new n_order_coupling.py names four seams in the base's code (the early returns at optimizer.py:4082 and 4086, and the except for two attributes), none in the head's; its controls pass.
- F6 in part: disinfection_solve.py answers again (my run). Open, by reading: dev/audit/harnesses/r12_slow_device_cycles.py:333 (`own._dhw_requirement`, met by the first solve of every house `play` plays) and r11_honest_dhw_runs.py:169 (arm `fixtures`) still read the requirement off the optimizer, which has none after a solve (probes/req.py).
- F8, not sent: three lines of this change can go without a test noticing. The mutants pass the 20 pins and the group's section at the head; the whole suite was not run against them.
  - optimizer.py:286 `_committed_ends` without `or _peaks_can_tie(opt)`: of several ends the one the smooth bill ranks first ships, which is F2's kind of fault.
  - optimizer.py:5579-5580 `reference_day`, and whatif.py:211 `_price_reference`, without the hour: two of the three callers F1 was cured at; the third is pinned.

## Reported, no fault by the plan's own rule
- The lifted supply ceiling is gone (P09). It alone moves 5 of 46 random houses, all with a low outlet, all worse in the objective: +0.32 of 51.16, +0.088 of 74.65, +2.72 of 437.54, +0.038 of 293.85, +0.087 of 83.51. For the last four the base without the lift gives the head's plan. The fixer's 96 houses read mean -0.057.

## The group's findings at both ends, by my own reader (probes/settled.py at 50cd7ce74c; probes/upper.py)
- #5119: published and settled end 0.249 K (room) and 0.469 K (slab) apart, now 0; two zones 0. #5198: a repeated and a raising re-plan left 1 and 2 attributes changed, now none. #5486: 20 real re-plans given up, none leaves the requirement changed (base 3 of 12). #5222: an objective that raises ends as a failed plan with an infinite score (base: escapes, or scores 0.0). #5259: a descent has a slope at a tie under a higher peak, the ranking is exact. #5408: the second sample form is gone.
- #5348: gap between the two forms 25.08, now 0. In the objective that counts the upper slab, 32 solves of 24 h (two lower emitters, valve or none, hot water or not, two days, prices as they are and moved by a millionth): the head's plan is never worse than the base's, at best -1.850 of 16.6, and the cost with its stored heat settled then falls by 1.29 of 17.1.

## Mutants
- 14 of my own in this change: the group's section kills 9, the published walk read off the shipped levels dies in the section of R11-OUTSIDE-START-APPROACH, `>=` in `_peaks_can_tie` in the new pins, three are F8. 15 in the decisions the new pins name: all killed.

## Paths followed to the end and found right
- A failed solve's score to the published one; the switch pass, the self-priced descent and rounds, the published walk, `judge_runs`' replays, `_co_optimize`'s exits, the cap repair and the pins' release steps: each carries the availability and the requirement the base gave it. The multi-start's cap, polish and memo; `direct_limits` and its callers; the greedy planner's charges; `house_tracks`; `build_cycle_sample`; the worker's pickle; lockstep.py.
- A bill by day changes only where it averages fewer peaks than the horizon touches days; the default (three peaks, a horizon to 48 h) keeps the base's rule to the bit. Nothing of the group is stored: a restart or an update from v12.0.0 meets no old data.
- `tariff.peak_cost`'s shorter bound on k gives the same sum for every k. tests/structure.py passes at the head. 7638c5c400 differs from 71af840365 in the mutation ledger alone.

## Where this group and R13-SOLVE-INPUTS (d5b45ea6c6) meet: what the later one must change
1. tests/features_cycle.py, section #5184: `_solve_hubs` has no `banded` any more. Three calls `_solve_hubs(4, banded=True)` become `_solve_hubs(4)`; `[c._solve_hubs(4, banded=away)[0].money_level for away in (False, True)]` becomes `[c._solve_hubs(4)[0].money_level]`, expected `[_CL_EUR]`. As merged 6 of its 11 checks fail; so changed all 11 pass, and both groups' own sections pass in the joined tree (14 and 10 checks).
2. tests/closures.json and tests/structure_budgets.json are the only conflicts: record both again on the joined tree, never by hand.
3. whatif.py merges clean; `_price_reference` must keep `step_hours=h.step_hours` (F8: no test holds it).

## Not read
- tests/closures.json, the ledger's rows (46 added, 90 deleted, 21 renamed), the neighbour's test commits, whole test scripts on the joined tree.

Left: F6's two reads and F8's tests; at the frozen head the delta, the scoped gate's result, the emitter houses counted again, the ledger and the verdict.
