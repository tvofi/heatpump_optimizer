A solve now has one objective and one record of its plan (group R13-SEAM-SOLVE-RECORD, ADR-R13-005).

- One plan's price is row 0 of the batch's, so the two cannot differ. The scalar twins of the comfort, end and peak terms are gone; for a house with a heated slab on both floors the scalar one left the upper slab out. Closes #5348
- The plan, its status, score, availability, hot-water requirement, walk and end come back together in a frozen record. No stage saves and restores attributes of the optimizer, so a refused re-plan leaves nothing behind. Closes #5198 Closes #5486
- A space solve whose objective raises ends as a failed plan with an infinite score, instead of raising a second time in its own fallback. An objective that raises at every point still ends the whole solve as an error, which its caller turns into the same failure. Closes #5222
- The saving settles the heat of the published walk's last row, with a learned approach too. The reference thermostat now reads the learned heat from people of each step's hour, as the plan does. Closes #5119
- Where a bill averages fewer peaks than the horizon offers, plans are ranked by the exact bill, and levels descend on the smooth mean of the peaks, which has a slope at every tie. Where no start has a price, that smooth descent is held to the starts of the plan the solve finds without it: a bill that is a little lower buys no extra start. Closes #5259
- Ten loose figures of the sensor ranking travel as `GapTerms`, seven of the result as the record, and `make_sample` is gone. Closes #5408
- Of the removals P08 and P09 the early end of the hot-water tank's walk is made here. Two are measured and not made: without the first descent under a lifted supply ceiling a mild house's warm solve took 2 to 13 times the solver work for the same plan, and without the store of COP columns a hot-water solve with a priced stop made 1.18 times the production calls. `tests/stress.py` refuses the first, and the checks of R13-STRESS-GUARD the second.

## Head

393ba9020ca8dbd96f0a3b5515ebd01c09629ee3

## Mutation proof

Every mutant `tests/mutation_table.py` makes on the lines this change adds or edits is killed and pinned in `tests/mutation_ledger/`; none is left. The fix broken on purpose, each in one edit:

- the base's tree under the finders' own rules: see Figures, left of the arrow
- the reference stepped without the hour: FAIL "a learned day of people's heat at one level saves what the same configured heat does" (2.17 and 2.25 of saving, where 0.09 and 0.17 stand now)
- `_committed_ends` without its tie case: FAIL "every end is kept where a start costs or peaks can tie, the winner alone elsewhere"
- the first descent on the smooth peaks, as at 4e684befd1: FAIL "five billed hours, one zone, a cold day in 15-minute steps: no more starts than v12.0.0's one, two with hot water, and a lower objective than its plan's" (15 and 10 starts)
- ends with any number of starts kept: FAIL "of a multi-start's ends the plan the true objective scores lowest with no more starts than the winner is committed, beside hot water and without"
- levels re-solved without holding the runs: FAIL the five hours again (14 starts), and "an end's levels are re-solved with its running steps running and its pauses kept"
- no level re-solved: FAIL the same two, by the objective
- `reference_day`'s second pass, or the what-if's reference, without the hour: FAIL "a day of people's heat learned at one level prices as the same heat configured does"
- a charge that warms nothing tried again: FAIL "a charge that warms nothing is taken back and not tried again, and a later step is still bought"

## Null control

The base against itself, same box: 0 of 106 houses and 0 of 50 goldens move. The base against this change, 30-minute steps:

- goldens: 0 of 50 move, nothing is claimed.
- 134 houses over 12 h (zones, tanks, valve modes, hot water, emitters, pins, caps, blocked channels, second source, combi stores): 18 move, each of a kind this change names: a heated slab upstairs 8, peaks whatever their day 4, learned heat from people 4, a learned approach 2. None has a higher objective; in the last two kinds the saving alone moves here. With a stronger learned profile of people's heat (0.2 to 1.2 kW) the plan moves too, because the reference's power is one of a solve's starting points: objective 60.784 to 60.869, with hot water 70.474 to 70.485. Most under the floor than before 0.004 K h; the tank 0.084 K h under its tap minimum.
- a low supply ceiling, 96 houses: 0 move.
- the same 134 houses and 50 goldens, 4e684befd1 against this head: 0 move. What bounds the starts touches only bills on several peaks without a start price.

Bills that average several hours, no start price, v12.0.0 against this head, each plan priced by the exact bill:

| houses | more starts | starts a day, mean | objective, mean | dearest by the objective |
|---|---|---|---|---|
| 72 on 2 to 10 hours, 15 min | 0 (4e684befd1: 41) | 2.74 to 2.65 (5.01) | -3.10 (-3.90) | 0.00 (+1.51) |
| 96 of 21 kinds, 30 min | 0 (20) | 1.93 to 1.88 (2.91) | -3.63 (-4.09) | +0.08 (+4.61) |
| 64 under a fuse limit, 30 min | 0 (19) | 3.19 to 3.12 (3.52) | -0.50 (-0.72) | 0.00 (+2.85) |
| 96 with and without a learned approach, 15 min | 0 | 3.46 to 3.43 | | |
| the same 96, 30 min | 0 | 3.30 to 3.25 | | |

With a start price, 96 such houses, by the exact bill: every kind is 0.1 to 1.7 better in the mean than in v12.0.0 at 30 min, and 0.05 to 2.2 at 15 min but for one zone with a learned approach, 0.04 dearer by one house of 12 at +1.67. What bounds the starts does not run there.

What the bound costs: 11 to 30 % of the gain in the objective. A second, smooth multi-start under the same bound would win most of it back for 1.9 to 2.2 times v12.0.0's work, and is left out. The five hours on a cold day, one zone, 15 min: v12.0.0 1 start, 4e684befd1 15, here 1, objective 438.6 by v12.0.0's plan, 421.9 and 425.6. Solver work is 1.08 to 1.12 times v12.0.0's in these houses. One two-zone house is 0.42 K h further under its floor over a day than in v12.0.0 (0.39 at 4e684befd1); no kind is colder in the mean.

## Figures

`none` registered; the numbers above and below come from these, run from the root with the base checked out beside it. The first three rows of the table are the review's own houses and script, kept on its evidence ref, the last two `--only "peaks " --hours 24` with `--step 15` and 30 and v12.0.0 as `--before`:

- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_solve_record.py --before <base> --after . --only houses --hours 12`; `--only "golden "`; `--only outlets`; `--only "peaks " --hours 24 --step 15`, which counts starts
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_solve_record_findings.py`, in each tree, base -> head: leaked_state 3 -> 0 (#5198, #5486); escaped 1 -> 0 (#5222); end_slab_diff_k 0.527 -> 0 (#5119); fd_down 0 -> 9.587 (#5259); upper_slab_gap 23.77 -> 0 (#5348); params_over_10 6 -> 3 (#5408). The control beside each reads the same in both trees.
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_order_coupling.py`: seams 4 -> 0, each exit named now and not the first alone

## Architecture score

Architecture score: dS +0.8074 IMPROVES

params_over_10 falls from 6 to 3; duplication_copies and every tripwire stay.

## Unpinned sites

`none`

## Red checks

The red history of earlier pull requests was not read here: the box's body lint could not reach it.

`none` known at this head.

## Forward-carry

- the three signatures still over ten parameters are the step input's; this and the next go to their groups' entries in `dev/programme/rosters/wave-r13-groups.json`. Carry: R13-STEP-INPUT
- the second continuation of a zone-group solve stays, by the plan; so do the lifted first descent and the store of COP columns, until something makes them needless at the same work. Carry: R13-SEAM-OBJECTIVE
- the thermostat's demand, its held start (`_held_reference`) and the settlement's caps still read the configured heat from people where a learned day is known; what is left in the saving is under 0.3 in nine of ten houses. Carry: R13-SEAM-OBJECTIVE
- a level a hair over the running threshold counts as a start and books the learned entry draw; the base does the same. Carry: R13-SEAM-OBJECTIVE
- suspected, no house shown: `_refused_heat` replays the shipped power and not the draw a learned approach takes, so a full tank's refusal could be missed. Carry: R13-SEAM-OBJECTIVE
- a first plan dearer than the base's from the same facts, one house with a learned approach, several peaks and a start price. Carry: dismissed: its kind is 0.04 dearer in the mean of 12 and the others are cheaper
- a second, smooth multi-start beside the first where several peaks are billed without a start price, under the same bound on starts: -3.70, -4.53 and -0.91 in the first three rows, at twice the work. Carry: R13-SEAM-OBJECTIVE
- with a start price, where several peaks are billed, one house of 100 plans one start more than v12.0.0 by the exact ranking: its person has priced the start. Carry: dismissed: the objective says what a start is worth

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
