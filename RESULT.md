main=ed93672c04138000de371b57df5c5c09f228bab3
w1b=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
VERDICT: same work

No scenario rises: all 54 sweep scenarios have the same solves, scipy evaluations, scalar objective evaluations, batch calls, batch rows,
simulate steps, objective value and plan digest on both trees. A CPU difference between the two sweeps is therefore not more solver work.

## 1. Are the sweeps the same?
Yes. `tests/stress.py` is byte-identical in both trees and the 54 scenario specs are equal. The 133 against 124 checks fits a gated block, not a
longer sweep: exactly nine checks (`tests/stress.py:5500`-`5572`) sit under `if _calls_here is not None`, so they run only when a baseline tree was captured.
When GOLDEN_REF resolves to the tree under test, as origin/main does on main, `baseline_worktree` refuses and those nine are skipped.
In that case the run also skips the baseline sweep and the production-call captures, so its total wall time is shorter.
Read from the code: I did not see the two run logs. To confirm, look for `solver-work baseline: NONE` in main's log.

## 2. Controls
- Main counted twice: identical in all 54 scenarios, for the work counts and for the production-call counts.
- Planted change on main (L-BFGS-B ftol 1e-6 to 1e-7): scipy evaluations +38.43 %, batch rows +35.88 %, simulate steps +35.83 %. The counter sees extra work.

## 3. Beyond the scoring functions: production calls
Counted with `stress.production_calls` over all 54 scenarios: 116036326 on main, 116040299 on w1b, +0.0034 %. The largest single scenario is +0.080 %
(summer/2z/space, 107327 to 107413). By file: const.py +3003, entry_config.py +1404, thermal_model.py -434.

## 4. Each production head alone merged on main
Nothing rises, so no pull request adds solver work. Counted anyway; each is identical to main in all 54 scenarios. All five merged without conflict.
#4852 0e78eaec, #4851 fbebb2f2, #4857 b570a55d, #4842 0cef5d1f, #4853 27de281a.

## Limits
Cold solves only, as the sweep runs them; the warm re-solve was not counted. Counts cannot see a call that became slower at the same count.
CPU time was not measured.

## 5. Table, main against w1b (a single number means equal)
mainA 54 scenarios, w1b 54; specs identical: True; rows identical: True
| scenario | solves | nfev | obj_evals | batch_calls | batch_rows | sim_steps | plan |
|---|---|---|---|---|---|---|---|
| flat/1z/dhw | 10 | 346 | 15 | 333 | 32301 | 3111778 | same |
| flat/1z/space | 10 | 350 | 15 | 335 | 32495 | 3121344 | same |
| flat/2z/dhw | 14 | 763 | 21 | 731 | 70907 | 6814241 | same |
| flat/2z/space | 15 | 813 | 22 | 788 | 76436 | 7340352 | same |
| heavy_old/shoulder | 12 | 508 | 15 | 463 | 44911 | 4321105 | same |
| heavy_old/winter | 12 | 393 | 17 | 380 | 36860 | 3547774 | same |
| light_new/shoulder | 10 | 157 | 15 | 143 | 13871 | 1337190 | same |
| light_new/winter | 10 | 400 | 15 | 391 | 37927 | 3650834 | same |
| shoulder/1z/dhw | 10 | 387 | 16 | 374 | 36278 | 3488358 | same |
| shoulder/1z/space | 10 | 268 | 13 | 258 | 25026 | 2404128 | same |
| shoulder/2z/dhw | 14 | 677 | 22 | 647 | 62759 | 6031110 | same |
| shoulder/2z/space | 15 | 656 | 20 | 635 | 61595 | 5915424 | same |
| shoulder/cycle | 17 | 660 | 20 | 637 | 56625 | 5443302 | same |
| shoulder/pv | 14 | 1258 | 22 | 1247 | 120959 | 11619048 | same |
| shoulder/pv+cycle | 17 | 1377 | 22 | 1366 | 126693 | 12170760 | same |
| shoulder/tariff | 14 | 1106 | 16 | 1019 | 98843 | 9494790 | same |
| shoulder/tariff+cycle | 17 | 1035 | 15 | 944 | 88712 | 8523174 | same |
| shoulder/tariff+pv | 14 | 1048 | 25 | 1037 | 100589 | 9663816 | same |
| shoulder/tariff+pv+cycle | 17 | 1585 | 26 | 1567 | 150865 | 14491656 | same |
| summer/1z/dhw | 10 | 31 | 6 | 22 | 2134 | 210616 | same |
| summer/1z/dhw/fuse-cap | 10 | 31 | 6 | 22 | 2112 | 208591 | same |
| summer/1z/space | 10 | 22 | 5 | 13 | 1261 | 121920 | same |
| summer/1z/space/valve | 10 | 19 | 8 | 11 | 1067 | 103680 | same |
| summer/2z/dhw | 14 | 21 | 8 | 8 | 776 | 80440 | same |
| summer/2z/dhw/pin-off | 14 | 21 | 8 | 8 | 768 | 79672 | same |
| summer/2z/space | 15 | 21 | 7 | 8 | 776 | 75552 | same |
| summer/2z/space/valve-direct-slab | 15 | 49 | 7 | 36 | 3492 | 336384 | same |
| summer/2z/space/wood-two-tank | 13 | 23 | 14 | 15 | 1455 | 141504 | same |
| summer_negative/1z/dhw | 10 | 31 | 6 | 22 | 2134 | 211146 | same |
| summer_negative/1z/space | 10 | 22 | 5 | 13 | 1261 | 121920 | same |
| summer_negative/2z/dhw | 14 | 21 | 8 | 8 | 776 | 80970 | same |
| summer_negative/2z/space | 15 | 21 | 7 | 8 | 776 | 75552 | same |
| typical_slab/shoulder | 10 | 672 | 17 | 647 | 62759 | 6030630 | same |
| typical_slab/winter | 10 | 39 | 6 | 30 | 2910 | 288338 | same |
| winter/1z/dhw | 10 | 37 | 6 | 28 | 2716 | 269714 | same |
| winter/1z/space | 10 | 33 | 6 | 24 | 2328 | 224448 | same |
| winter/1z/space/pin-off | 10 | 33 | 6 | 24 | 2304 | 222144 | same |
| winter/2z/dhw | 14 | 784 | 24 | 753 | 73041 | 7022642 | same |
| winter/2z/space | 15 | 568 | 18 | 543 | 52671 | 5058528 | same |
| winter/cycle | 22 | 1216 | 22 | 1172 | 107628 | 10345490 | same |
| winter/pv | 14 | 784 | 24 | 753 | 73041 | 7022642 | same |
| winter/pv+cycle | 22 | 1216 | 22 | 1172 | 107628 | 10345490 | same |
| winter/tariff | 14 | 886 | 18 | 839 | 81383 | 7819129 | same |
| winter/tariff+cycle | 17 | 900 | 17 | 847 | 81977 | 7877305 | same |
| winter/tariff+pv | 14 | 886 | 18 | 839 | 81383 | 7819129 | same |
| winter/tariff+pv+cycle | 17 | 900 | 17 | 847 | 81977 | 7877305 | same |
| winter_extreme/1z/dhw | 10 | 36 | 6 | 27 | 2619 | 260168 | same |
| winter_extreme/1z/space | 10 | 42 | 6 | 33 | 3201 | 308256 | same |
| winter_extreme/2z/dhw | 14 | 799 | 24 | 774 | 75078 | 7217960 | same |
| winter_extreme/2z/space | 15 | 967 | 24 | 944 | 91568 | 8793216 | same |
| winter_mild/1z/dhw | 10 | 423 | 12 | 406 | 39382 | 3786222 | same |
| winter_mild/1z/space | 10 | 436 | 11 | 417 | 40449 | 3884544 | same |
| winter_mild/2z/dhw | 14 | 786 | 24 | 763 | 74011 | 7111758 | same |
| winter_mild/2z/space | 15 | 690 | 21 | 667 | 64699 | 6213504 | same |
| TOTAL | 709 -> 709 (+0.00%) | 27253 -> 27253 (+0.00%) | 796 -> 796 (+0.00%) | 26038 -> 26038 (+0.00%) | 2498193 -> 2498193 (+0.00%) | 240136693 -> 240136693 (+0.00%) | |
