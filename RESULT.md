Fix review: merge f6e6776b980f6d139786868f1c569652d688b91e

R13-STRESS-GUARD, merge base 4989674191b5. Whole diff read; the delta since the last reviewed head (bbb2e9ca3c84) is one closure row and three self-checks. No blocking finding. No earlier blocking finding is open.
Changes what a home has or does: no. A repair of the tests only: custom_components, VERSION, notes and goldens are byte-identical to the base.

Alone: cde2198ea123 (combi rows) can go by itself: one file, 73 of 73, 36 rows repaired. The rest does not hold it back, and nothing holds the rest back either, so merge the whole.

## Planted slowdowns, whole sweep against this head itself
1. Every house with one tank for both (three kinds): same plan and counts, extra time outside the kernels. 2.20x (one zone), 2.14x (two zones), 1.76x (zone groups): red per kind and in all four scenarios.
2. Two zones with a wood tank: descents stop later (ftol 1e-6 to 1e-9). 2.07x for the kind: red, also in the count checks (22 to 40 evaluations) and the recorded cost (332x against 251x).
The twelve kinds of house and all days left alone read 0.83x to 1.16x: none red. The second look solved the slow scenarios on both trees and confirmed them.

## Unchanged tree
- Against main, beside other runs (load 4 to 6): 158 of 158.
- Against this head itself, beside the planted run and four busy loops on 4 cores (load 6 to 10): every kind 0.89x to 1.16x, median 0.978x over 80 of 80, nothing over a factor. One red of 158, note 1, in a check this branch does not touch.
- Setup matrix 73 of 73 at both ends, in the short run and with --all (39 and 40 s). Stored data of the 73 rows: 49 change, each in combi_store alone; 24 are the same to the byte.
- Joined with main 4a56951fdb79 (moved during this review; no solver code): merges clean, matrix 73 of 73, the self-checks before the sweep 0 red, structure passes. The whole sweep was not run on the join.

## Both ends, my own counts (the finders' files were run by the first reviewer; the code they read has not moved)
- Rows that name a combination tank and can be one: 55; planned as two tanks 36 at the base, 0 here.
- Solve calls inside the solver reached: 18 by the base's 55 rows, 28 of 29 by the 80 here; the one left is the worker's entry, exempt by name.
- The call watcher costs a timed solve nothing I can read: 35.9 to 37.2 ms, 87.5 to 83.2 ms.
- One kind at 1.43x is red and at 1.40x green in all sixteen. Its dearest row alone fires from 1.42x to 1.86x, but from 3.93x and 4.64x in the two kinds without a tank, which hold 24 and 29 rows; the body states that limit.

## Mutants of my own
Red, 10: kinds of day not judged; hot-water floor 500 ms; scenario ratios held at 1; a tank for both called a tank; sub-steps always one; no missing kind named; the second look on the wrong row; the raw tank kind written again (36 rows); the one-store and valve shapes without their setting (2 rows each).
Quiet, 5: notes 2 and 3. The body's own mutants were not repeated.

## Notes, none blocking
Note 1: the base's check "its report costs less than one reference solve" reads wall clock and goes red on a loaded box: 226 ms against 27 in the sweep; alone beside eight busy loops 7 of 7 readings at the base and 7 of 7 here. CPU time would end it. Carry: R13-QUICK-SOLVE
Note 2: no self-check notices when second_look solves this tree on both sides (every slow reading would then be cleared), when the hot-water second look is dropped, when "own solar" is no kind of day, or when lines_reached reports every line. The planted run and my row-by-row count show all but the hot-water one working today. Carry: R13-QUICK-SOLVE
Note 3: a tank-in-tank row stored as layered passes the matrix; the base had no such check either. It is still planned as one tank. Carry: R12-OWNER-SETUP-TESTS
Note 4: eight kinds have no heating day solved whole, as the body says. Carry: R13-SEAM-SPEED
Note 5: carry-missing: the body's two points for the quick solve (call it from solve_again; judge a sum of five draws) are not in that group's roster entry yet. Carry: R13-QUICK-SOLVE
Note 6: on the first push to main eleven of sixteen kinds are printed as not judged, because the parent has no such rows; from the next push on all are. Carry: dismissed: inherent and printed

Body: 0 errors in the body lint (red history not read here). Figures I re-derived agree. tests/README.md needs the owner's review, as the body says.
Docs: sweep size 55 to 80 | 55, fifty-five, combinations, stress.py in README, docs, tests/README.md, governance | none
