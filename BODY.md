A solve now has one objective and one record of its plan (group R13-SEAM-SOLVE-RECORD, ADR-R13-005).

- One plan's price is row 0 of the batch's, so the two cannot differ. The scalar twins of the comfort, end and peak terms are gone; for a house with a heated slab on both floors the scalar one left the upper slab out. Closes #5348
- The plan, its status, score, availability, hot-water requirement, walk and end come back together in a frozen record. No stage saves and restores attributes of the optimizer, so a refused re-plan leaves nothing behind. Closes #5198 Closes #5486
- A space solve whose objective raises ends as a failed plan with an infinite score, instead of raising a second time in its own fallback. An objective that raises at every point still ends the whole solve as an error, which its caller turns into the same failure. Closes #5222
- The saving settles the heat of the published walk's last row, with a learned approach too. The reference thermostat now reads the learned heat from people of each step's hour, as the plan does. Closes #5119
- Where a bill averages fewer peaks than the horizon offers, a descent takes the smooth mean of the peaks, which has a slope at every tie, and plans are ranked by the exact bill. Closes #5259
- Ten loose figures of the sensor ranking travel as `GapTerms`, seven of the result as the record, and `make_sample` is gone. Closes #5408
- Of the removals P08 and P09 the early end of the hot-water tank's walk is made here. Two are measured and not made: without the first descent under a lifted supply ceiling a mild house's warm solve took 2 to 13 times the solver work for the same plan, and without the store of COP columns a hot-water solve with a priced stop made 1.18 times the production calls. `tests/stress.py` refuses the first, and the checks of R13-STRESS-GUARD the second.

## Head

4e684befd1fe389da9aeb944b882b115f7b3a273

## Mutation proof

Every mutant `tests/mutation_table.py` makes on the lines this change adds or edits is killed and pinned in `tests/mutation_ledger/`; none is left. The fix broken on purpose, each in one edit:

- the base's tree under the finders' own rules: see Figures, left of the arrow
- the reference stepped without the hour: FAIL "a learned day of people's heat at one level saves what the same configured heat does" (2.17 and 2.25 of saving, where 0.09 and 0.17 stand now)
- `_committed_ends` without its tie case: FAIL "every end is kept where a start costs or peaks can tie, the winner alone elsewhere"
- `reference_day`'s second pass, or the what-if's reference, without the hour: FAIL "a day of people's heat learned at one level prices as the same heat configured does"
- a charge that warms nothing tried again: FAIL "a charge that warms nothing is taken back and not tried again, and a later step is still bought"

## Null control

The base against itself, same box: 0 of 106 houses and 0 of 50 goldens move. The base against this head, 30-minute steps:

- goldens: 0 of 50 move, nothing is claimed.
- 134 houses over 12 h (zones, tanks, valve modes, hot water, emitters, pins, caps, blocked channels, second source, combi stores): 18 move, each of a kind this change names: a heated slab upstairs 8, peaks whatever their day 4, learned heat from people 4, a learned approach 2. None has a higher objective; in the last two kinds the saving alone moves. Most under the floor than before 0.004 K h; the tank 0.084 K h under its tap minimum.
- a low supply ceiling, 96 houses: 0 move.
- bills that average several hours whatever the day, 128 houses over 24 h, read with the exact bill: 1.69 lower in the mean, 71 better and 10 worse, all 16 kinds better in the mean. The worst single house is 3.16 higher, and one is 0.48 K h further under its floor: another of several minima.
- process time over the 134 houses, after over before: 1.043, where the base against itself reads 1.039 in the same order. `tests/stress.py` passes, and with R13-STRESS-GUARD f6e6776b98 merged into both sides all of its 158 checks do.

## Figures

`none` registered; the numbers above and below come from these, run from the root with the base checked out beside it:

- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_solve_record.py --before <base> --after . --only houses --hours 12`; `--only "golden "`; `--only outlets`; `--only "peaks " --hours 24`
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

Each lands in its group's entry in `dev/programme/rosters/wave-r13-groups.json`.

- the three signatures still over ten parameters are the step input's. Carry: R13-STEP-INPUT
- the second continuation of a zone-group solve stays, by the plan; so do the lifted first descent and the store of COP columns, until something makes them needless at the same work. Carry: R13-SEAM-OBJECTIVE
- the thermostat's demand, its held start (`_held_reference`) and the settlement's caps still read the configured heat from people where a learned day is known; what is left in the saving is under 0.3 in nine of ten houses. Carry: R13-SEAM-OBJECTIVE
- a level a hair over the running threshold counts as a start and books the learned entry draw; the base does the same. Carry: R13-SEAM-OBJECTIVE
- suspected, no house shown: `_refused_heat` replays the shipped power and not the draw a learned approach takes, so a full tank's refusal could be missed. Carry: R13-SEAM-OBJECTIVE
- a first plan dearer than the base's from the same facts, one house with a learned approach and several peaks. Carry: dismissed: its kind is 2.1 to 6.9 cheaper in the mean over 8 houses each

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
