inconclusive

Since #5026 a two-floor or grouped solve runs one eased descent per raw start and descends from the best two, on top of every raw descent; before, it ran one family or the other. That is the whole slowdown: 1.58x to 2.15x the evaluations on every row with real work. No candidate tested here is green everywhere, so none is offered for merge, and I have no proof that none exists.

**The other team's claim is false as stated.** Patches A and D, with no special case, clear both tests/stress.py's CPU budgets on the red rows and the tests/optimality.py:397 ftol check. Each fails a different check.

**Decision this supports:** keep the revert for round 12. Build the start change again in round 13, from patch B.

## The candidates

A row is one general rule for every house of several zones. No budget, bar or size threshold was touched.

| rule | red rows' CPU (limits 207 / 212 / 138) | ftol gap (needs 1.03 %) | certificates | 8 equal groups with hot water, -18 C (at most +1.8 %) | misses |
|---|---|---|---|---|---|
| main: every start eased, best 2 beside all raw starts | 348 / 341 / 194, all over | 1.08 % | pass | +0.43 % | CPU |
| A: the lowest end eased | 174 / 184 / 107 | 2.07 % | 2 gaps, 0.79 % and 0.30 % | **+6.86 %** | certificates, groups |
| B: the lowest start and the lowest end eased, beside the raw starts | **224 / 217** / 124, a second run 214 / 213 / 122 | 2.07 % | pass, both kernels | +0.43 % | CPU, by 0.4 % to 8 % |
| D: as B, the lowest start eased in its place | 182 / 170 / 108 | 1.36 % | **0.65 % gap on winter_extreme on CI's kernel**, pass on Haswell | +0.43 % | one certificate; dearer plans, below |

- The CPU figures are stress.py's own ratio on the SkylakeX kernel, which reproduces CI's red (CI read 317 / 311 / 146 on main). The first run of each is shown. D's second run read far lower (118 / 126 / 87) while its counts were identical, so the box's clock moved. Trust the evaluation counts over any single ratio.
- 8d240c4ff5c reads 168 / 166 / 101. Evaluations on winter/tariff+cycle on that kernel: old 2146, main 4602, A 2288, B 2784, D 2330.

## 1. Where the evaluations come from

Haswell kernel; `nfev` per phase, and the total as stress.py counts it (nfev + njev).

| row | tree | eased runs | descents | polish | commit | total |
|---|---|---|---|---|---|---|
| winter/tariff+cycle | old | 0 | 721 (8 runs) | 191 | 110 | 2044 |
| | main | 1029 (8) | 779 (11) | 192 | 46 | 4092 |
| winter/pv | old | 0 | 503 (7) | 331 | 0 | 1668 |
| | main | 466 (7) | 531 (9) | 358 | 0 | 2710 |
| winter/2z/space, plan unchanged | old | 577 (6) | 63 (2) | 23 | 0 | 1326 |
| | main | 577 (6) | 458 (8) | 128 | 0 | 2326 |
| winter/1z/dhw, one zone, unchanged | both | 0 | 38 (6) | 6 | 0 | 78 |

- With hot water #5026 added the eased runs. Without hot water it added the raw descents.
- Which starts ship, over 35 multi-starts on main: an eased start is among the winners in 25; raw starts alone win 10. Four of those are summer rows where nearly all raw starts tie; the other six are tariff rows, won by rank 1, 5 or 7.
- The raw ends are needed even where an eased one wins, because the commit stage chooses among all ends. Dropping all but one raw start costs 6.4 % on shoulder/tariff+cycle and 3.8 % on shoulder/pv+cycle.

## 2. What #5026 gained

- Stress rows without hot water: nothing. The plans are the same to 1e-6, at 1.75x to 2.15x the evaluations.
- Stress rows with hot water: -0.81 % to +0.38 %.
- Certificate houses with hot water: 0.29 % to 1.1 % cheaper (winter_moderate 106.86 to 105.67). This closed the two gaps whose claims #5026 removed from tests/optimality.py.
- Null, every price up by one millionth: plans move by up to 0.37 % on the old tree's stress rows, and by up to 1.1 % on its group houses. Smaller single differences mean little.
- Not measured: the old and new plans on each tests/backtest.py case. That script passes 25 of 25 on A and B.

## 3. The brief's candidates

- **Repeated starts, and a start at a finished end:** 0 of 219 descents. Nothing to save.
- **A memo shared by all descents:** it already exists within one call. An eased run has another objective, so it cannot share it.
- **Stopping descents that cannot win:** no early-stop rule was built. Keeping only the best raw start stands in for it: up to 6.4 % worse, as above.
- **One tolerance for every size:** coarse passes at 1e-3 or 1e-4, then the best 2 or 3 at 1e-6, leave an ftol gap of 0.00 % to 0.37 %. Refused.
- **Easing the lowest 2 starts:** 1.54x on winter/tariff+cycle. Refused on cost.

D's dearer plans against the old tree: winter/cycle +0.77 %, the ftol house +0.72 % (107.24 against 106.47), and winter_extreme with hot water +0.29 % on CI's kernel. B's worst stress row is winter/cycle, +0.30 %.

## 4. The project's own scripts

| script | A | B | D | main |
|---|---|---|---|---|
| tests/optimality.py | 116 pass with the two claims put back, 2 fail without | 116 pass | 1 of 116 fail (a count, below) | 116 pass |
| tests/backtest.py | 25 pass | 25 pass | 25 pass | not run |
| tests/features_plan.py | 3 of 708 fail | 2 of 708 fail | 2 of 708 fail | 2 fail (those two checks run alone) |
| tests/features.py | 6440 pass | 6440 pass | 6440 pass | not run |
| tests/structure.py | within every budget | within every budget | within every budget | within every budget |

- The two features_plan failures shared by every tree are main's own: the check wants a plan's starts to move with the booked reference, and `_start_anchor`, which main still has, keeps them level.
- D's one optimality failure is the test's own count: it adds one for every eased start, and D puts one in a raw start's place. On CI's kernel D also fails the winter_extreme certificate; that was run with the certificate alone.
- These scripts ran on the Haswell kernel.
- tests/features_model.py run by itself fails on main and on A alike (it stops on a missing name), so it says nothing about the patches.
- **For whoever merges the revert:** stress.py judged against main fails relative checks for any large cut in work. The old start rule put back on main fails 4 of 140 and A fails 6; none is an absolute budget. They compare a branch with main: production calls fall less than evaluations, and too many rows are re-planned to cover the floors. I expect them to clear once main is the new baseline; I did not run that.

## 5. For round 13

- **Start from B.** It is the only cheap rule here that passed every plan-quality check on both kernels, and it is over the CPU limit by 0.4 % to 8 %.
- **Pay for it in the polish.** Every descent is run a second time from its own end. That is 14 % of main's evaluations, and 89 of 231 such runs improved by more than the keep threshold. Polishing only ends that can still ship should cover B's overrun. This is a proposal, not a measurement, and tests/optimality.py currently pins one polish per start.
- **Add the eight-group house to stress.py.** The sweep has no row with zone groups, and only features_plan caught A.

## Limits

- One box. About 18 rules were tried against the same few houses, so a narrow pass may be luck; B and D deserve fresh houses.
- Claims from the orchestrator's note: 2.09x on shoulder/2z/space, 1.93x on summer/2z/dhw, 2.58x on valve-direct-slab and 2.36x on wood-two-tank are all confirmed. The 106.11 plan without `_start_anchor` was not tested.
- B and D have not had a full stress.py run on CI's kernel. B had one on Haswell: 7 of 140 failed, six of them the relative kind (against 8d240c4ff5c) and one light_new/winter, a one-zone row whose evaluations the patch does not change.
- The full stress.py runs of A and of the old rule on main were on CI's kernel, the latter beside other work.

## Files

`patch-A.diff`, `patch-B.diff`, `patch-D.diff` (each with its test, red on main), `harness/`, `tables/`. In the harness `late1` is A, `early1late1` is B, `early1inplacelate1` is D; the scripts' switches need the experiment tree, `experiment-tree.diff`.
