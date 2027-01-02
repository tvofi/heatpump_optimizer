Second review: no blocking finding bbb2e9ca3c84d99cba4f392d061e64f53918ae99

R13-STRESS-GUARD, merge base 4989674191b5. Whole diff read at 07e2daddffde, then every delta: 5a72a6300d36, ff15f9991a27, 4109d68443c2, 61c318de150d, 75133833ceb4, bbb2e9ca3c84. Times are CPU over the reference solve beside them; "at x5" is a Pi 4 by the file's own factor.

## Blocking findings, each sent when proven, all settled
1. A kind of house whose plan did not change was never judged on its time: 1.79x the work at 1.40x the cost, 2.5x together, passed in 9 of 10 kinds. Settled 5a72a6300d36 (judge_kind_time sums every kind). The base has the gap.
2. Six kinds of house the change's own house_kind names stood in no row (zone groups with each of five stores, two zones with one tank for both); the options forms accept those I tried. Settled ff15f9991a27 with a check over zones x stores.
3. A scenario without a row stopped --record-budgets itself with a KeyError: 77 of 77 at ff15f9991a27, 0 of 77 at 4109d68443c2. Settled.
4. A harmless change turned the guard red: the quick solve of shoulder/one-store/dhw takes 70 evaluations, and 108 to 208 when every price moves by 1 to 12 units in its last place; 23 of 24 draws over the 1.414x limit. Settled 61c318de150d: quick solves are printed, not graded.
5. Two kinds (one zone and zone groups with 35 l behind a valve) stood only on solves a work budget cuts short, which fix the number of evaluations. Settled 75133833ceb4: every kind has a solve without a budget, and a check asks for it.
6. Eight of sixteen kinds have no heating day solved to the end. A solver that stops later (tolerances / 1000) makes a winter day 2.2x to 3.1x as long in the six of them I measured (two on six hours) and the guard says nothing; it fires in five of the six other kinds with a store or zone groups. Settled as a stated limit in bbb2e9ca3c84, owed by R13-SEAM-SPEED.

## To carry to later groups
- R13-SEAM-SPEED: a winter day of 24 h solved whole for these eight, for its one limit per kind. Measured, whole, at x5: zone groups with 35 l 286 s, two zones with 35 l 141 s (223 s with hot water and a tariff), one zone with 35 l 49 s, zone groups with one tank for both 24 s, with a tank 20 s, two zones with one tank for both 17 s. The first two are over 60 s today.
- R13-QUICK-SOLVE: judge the SUM of five draws (prices moved by 0 to 4 units in the last place) on both trees: false red 0.13 percent or less, a real 2x always seen. Solve the three kinds with little water without the budget: the printed seconds are the budget's, the true quick solve took 6.2, 5.1 (11.5 with hot water and a tariff) and 3.5 s at x5.

## Every limit: origin, what slips past, what harmless change trips it
- Recorded cost x3.0, tests/stress_budgets.json: creep slips past. summer/1z/space/valve took 58 ms at the commit that recorded it and 99 ms now on one server (34 and 30 evaluations); the base has it too. Another processor can trip it: that row reads 4.2x against a limit of 4.62x on an unchanged tree.
- Evaluations and steps x1.80 (measured movement, #1208) against the merge base solved beside it: 1.79x and a re-planned scenario slip past, the latter printed. No second look: a price change of 1e-12 took summer/2z/small-tank from 36 to 100 evaluations on the same plan; 0 of 24 did at the last place.
- Step cost x1.80 with three more solves in doubt; the hot-water kernel apart, silent under 5 ms of baseline (it reads 11 to 13 ms today).
- Time per scenario, per kind, per day part, median and sum x1.414 (root of the 2.0 to be seen): 1.40x slips past each time. Second look: a 2x dearer cheap scenario still reads 1.69x to 2.07x there.
- Production calls +5 percent, cold and warm, on the cheapest member of each of 41 families, so mostly on summer days.
- At least 40 judged scenarios, a literal: with 80 rows a change may re-plan half the sweep and the counts stay green.
- Two harmless solver changes (a sum of the objective, a factor of the room step in another order) leave every channel green: 93 and 96 solves.

## Limits move down only
All 55 rows of the base are unchanged, 25 are new, no factor moved. A raised or dropped row, or a lowered floor, is refused by budget-raise-gate without the owner's approving review or a mandated one with its justification; tests/stress.py is the owner's by CODEOWNERS, and no workflow sets a STRESS_ variable. The sweep's recorded cost goes from 2613x to 3589x.

## Invented slowdowns
Fires: one kind 1.45x per evaluation; one kind 1.79x evaluations; both factors together; every solve after a restart (each row is one); warm solves only; hot-water steps doubled; a limit raised in the same change (the comparison beside it and the gate); a row dropped.
Silent: only the first solve of a process; only under a machine's work budget, beyond the five cut-short days; more evaluations on a heating day in the eight kinds; several steps of 1.40x; one re-planned scenario up to 2.9x in a large kind (printed); hot water with a small tank (no row); waiting instead of computing; a slow merge whose own run was cancelled, because the next compares with its parent.
Moved to another place: a second solve or work in the coordinator's cycle is counted by tests/cycle_lane.py and tests/replay.py, not here.

## Beside the first reviewer
Both: no heating day of zone groups and of a wood tank solved whole at 61c318de150d. First alone: no small tank in the sweep; a kind without a covered scenario passed in silence; a half re-planned kind judged on its summer row; less work judged slower; a wanted cost had no way through; the recorded cost red on one server. I alone: findings 1 to 4, the evaluations in 5, the eight kinds in 6, the creep, the seconds of whole winter days.
Two of my own statements I corrected to the fixer: "nearly every solver change" trips 4 (two did not), and "a shoulder day each" for 6 (three of five do not heat enough then).

## Followed to the end and found right
The second look solves only scenarios over the factor, and that is enough for a sum; every descent passes the counted call; a base tree without the new arguments is solved and not refused; a house of one zone with a wood tank is planned as one zone with a tank, as the change says of the two kinds it leaves out; warm solves, 38 families with 8 last-place draws each, none over 1.80x; no graded kind is without a baseline row in silence; the quick rows leave no trace in the graded sums; the merge with origin/main 33fe6194ce6a is clean.

## Not done
tests/stress.py was not run whole by me, and GitHub's run of this head is not read. The recorded memory of the new rows is not measured. tests/closures.json does not list tools/audit/enumerate.py for tests/stress.py yet; the closure recorder adds it.
Left: GitHub's run of the final head once it has a pull request; the eight winter days (R13-SEAM-SPEED); the quick solve's limit on five draws (R13-QUICK-SOLVE).
