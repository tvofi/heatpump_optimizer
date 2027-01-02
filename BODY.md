The speed check could not see some kinds of house at all, and it let a solve twice as slow pass when only some kinds were hit. It now solves every kind and judges each one. The setup matrix also runs the combination tanks it names. No product code changes.

Closes #5249

Closes #5365

Closes #5366

Closes #5367

Closes #5368

Closes #5369

Closes #5370

Closes #5371

## What changes

**The setup matrix (`tests/generality_matrix.py`).** 36 of the 55 rows that name a combination tank were planned as two separate tanks, and the matrix said 73 of 73. The tank's kind is now translated to how it stores heat, in one place. A row that names such a tank and is not planned as one fails. (#5249)

**What the speed check solves (`tests/stress.py`).** The sweep grows from 55 to 80 scenarios:

- One house per shape of solve it never ran: zone groups, a valve that can be held back, a coil in the wood tank, one tank for both. They stand in `tests/profiles.py`. The matrix puts each through the options forms and checks that it is planned as its name says.
- Two solves a plain day never needs: a manual plan whose pins are released round by round until none is left, and a learned stop at a switch between heating and hot water.
- Every kind of house there is: one zone, two zones or zone groups, with each kind of store.
- Little water behind a valve, the house of #5434, on a whole winter day: a 35 l tank in one zone, in two and with zone groups; two tanks of 100 l; a second heat source with 60 l. Its walk takes four to nine sub-steps a step, and every valved house before took one. Solved whole, these days cost about as much as the sweep, so a work budget cuts them short, as the product does on a slow machine. They show what each evaluation costs. How many there are shows only in a summer day of the same house, solved whole.
- A heating day for the five other houses with a store or zone groups.

Two new checks say so when something is not solved. One names every solve call inside the solver module that no scenario ran; the worker's own entry is its one exemption. The other names every kind of house that has no row solved whole; one zone with a wood tank is exempt, because the model plans it as a plain tank. (#5365, #5369)

**How it judges time.** At the sweep's own factor of 1.414:

- Each kind of house, and each kind of day, is held to the time it takes: its scenarios' solve CPU, summed on both trees. Hot water, a power tariff, own solar, priced starts, pinned steps, a power cap and a second heat source are kinds of day. (#5366)
- Each scenario with an unchanged plan is held to its solve CPU per unit of counted work. (#5367)

A scenario over the factor is solved three more times on both trees, and the medians decide. A kind the base never solved is printed as not judged. The kind verdict is stricter than the count channels on purpose. A change that means to cost more passes on the owner's approving review of the red check, as the production-call check already does.

**Work saved.** The cost verdicts divided by the work ratio also where it was under one, so a solver that dropped evaluations read as slower. That ratio is never under one now, for the kernel, the solve CPU and the production calls alike.

**Hot water.** The hot-water kernel has its own steps, its own seconds and its own verdict on each. (#5370)

**The quick solve.** Each kind of house gets one more row beside its full solve: the day a degree warmer, from the plan in hand, with one start. The row is read on both trees and printed, not graded. How many evaluations one descent takes hangs on the last bit of a price: the reviewer measured 70, or 108 to 208, on one house. Graded, it would turn harmless changes red. The product has no quick solve yet; R13-QUICK-SOLVE brings it with its limit.

**Settled by a sentence, as the plan says.** #5368: the kernels know nothing of how a solve starts, so a dearer kernel shows in the cold solves too. #5371: two growths that multiply are refused for a whole kind of house. One scenario may still take 2.5x the time where its kind's sum does not show it.

**What it still does not see.** A heating day that takes more evaluations, in eight of the sixteen kinds of house: the three with a small tank behind a valve, zone groups with any other store, and two zones with one tank for both. They have a summer day solved whole. Their winter days cost 150 to 2600 reference solves each, against 3589 for the whole sweep. One re-planned scenario is held only through its kind's sum and its own 3.0x budget. Such a scenario over the factor is printed and not graded.

## A departure from the plan

The plan says the houses come from the setup matrix. They stand in `tests/profiles.py`, which the matrix and the speed check both read, and the matrix checks them. Reading them from `tests/generality_matrix.py` would load the config flow and the coordinator into the speed check, and every surviving mutant of those files would then run it.

## Head

`f6e6776b980f6d139786868f1c569652d688b91e`

## Mutation proof

Each line broken by hand in a scratch copy, and the self-checks of `tests/stress.py` run. Unbroken: 0 red.

| broken | red |
|---|---|
| the hot-water kernel judged in the sum again | "a hot-water kernel twice as dear per call fires ..." |
| a kind's time read off the base alone | 3 checks, the first "twice the solve CPU on every scenario with a power tariff fires ..." |
| the second look ignored | "...a reading the second look does not confirm fires nothing ..." |
| the quick solve keeps every start | "a quick solve descends from fewer starts ..." |
| work saved lowers the allowance | "a solver that drops evaluations and gets cheaper fires no cost verdict ..." |
| a kind over the factor is not solved again | "a dearer heating day fires for its kind beside a cheap day left as it was ..." |
| the hot-water steps not judged | "... twice the hot-water steps fire the work one" |
| a kind of house left out of the sweep | "every kind of house house_kind can name is in the sweep ..." |
| no solve call is ever named | "solve-call coverage: a call nothing ran is named ..." |
| the tank's kind written to `combi_store` again | 36 rows of the setup matrix |

Each of the four new houses without the one setting that makes it its shape is no longer planned as that shape.

## Null control

- This tree against itself, at `bbb2e9ca3c`: all 156 checks of that run green. The commits after it change a comment, two self-checks and the closure row. Two readings over a factor were cleared by the second look. The kinds read 0.72x to 1.14x; the low end is noise in the base's own reading.
- An earlier run of the same kind, while the machine ran 40 % slower, had one red, of a check and a row this change does not touch: `shoulder/tariff+cycle` read too cheap against its recorded ratio. The reviewer saw a check and row of the base red in the same way, `summer/1z/space/valve` over its 3.0x budget. Both compare with a ratio recorded on another machine, and stay as they are.
- A solver held to its best start, on five scenarios with an unchanged plan: 0.27x to 0.60x of the CPU, and nothing fires. Before the repair the same change fired.
- The injection harness at factor 1.0, beside four other processes: six readings over the factor, all cleared by the second look; nothing fires.
- No product file changes, so no plan moves. The migrated combi configurations `tests/setup_outcomes.py` builds from the matrix rows are the same 73 before and after, by hash.

## Figures

Base `4989674191`, one 4-core Linux box.

| | base | here | command |
|---|---|---|---|
| combi rows planned as two tanks | 36 | 0 | the finder's `h72_generality_matrix_combi.py` |
| scenarios with zone groups / a held valve / a wood coil | 0 / 0 / 0 | 9 / 1 / 3 | the finder's `shape_2x.py` |
| solve calls nothing runs, of 34 | 15 | 5, all in the worker, the what-if page and the coordinator | the finder's `m2_d9_solves_reach.py` |
| verdicts that fire when the 8 tariff scenarios cost twice the CPU | 0 | the kind, three kinds that hold the same rows, and all 8 scenarios | base: the finder's `family_cpu_2x.py`; here: `dev/audit/harnesses/r10_i1_solve_cpu_2x.py --only "a power tariff"` |
| the same for one scenario, `shoulder/pv` | not run alone | that scenario | `dev/audit/harnesses/r10_i1_solve_cpu_2x.py --only shoulder/pv` |

**Seconds added.** 207 s: `tests/stress.py` took 439 s at the base and 646 s here, each against itself, run at the same time on one 4-core box. About 27 s of that were second looks, which depend on the machine's noise. It falls only where the speed check runs: pushes to main, the nightly, and pull requests that touch it. Until this is on main the base lacks the new houses, and the run took 591 s.

**Budgets.** No budget is raised: `tests/stress_budgets.json` gains 25 rows for the 25 new scenarios, and no row that was there changed.

**The quick solve beside the full one.** Each kind's dearest scenario, from the run of this tree against itself, as seconds of a Pi 4 at the assumed 5 times this box:

| kind of house | day | quick | full |
|---|---|---|---|
| one zone, no tank | winter, 16 h | 4.0 | 6.3 |
| one zone, a tank | winter | 1.1 | 27.7 |
| one zone, a small tank behind a valve | winter, cut short | 7.7 | 8.9 |
| one zone, a tank for both | spring | 3.0 | 13.0 |
| two zones, no tank | spring | 3.6 | 16.2 |
| two zones, a tank | spring | 2.5 | 15.3 |
| two zones, a small tank behind a valve | winter, cut short | 3.6 | 11.6 |
| two zones, a wood tank | winter, cut short | 3.5 | 14.8 |
| two zones, a coil in the wood tank | spring | 3.8 | 10.7 |
| two zones, a tank for both | summer | 0.6 | 1.5 |
| zone groups, no tank | spring | 0.5 | 7.1 |
| zone groups, a tank | summer | 0.3 | 1.3 |
| zone groups, a small tank behind a valve | summer | 1.0 | 6.4 |
| zone groups, a wood tank | summer | 0.4 | 2.2 |
| zone groups, a coil in the wood tank | summer | 1.7 | 3.5 |
| zone groups, a tank for both | summer | 0.6 | 1.7 |

A summer day and a day cut short say little about the time at home. A winter day of the two-zone house with a 35 l tank, solved whole, took 42.2 s here, about 211 s of a Pi 4, and its quick solve 1.3 s, about 7 s.

## Architecture score

Architecture score: dS +0.0000 NULL

## Approval

Pending: the owner's review. `tests/README.md` changes in one number, the size of the sweep (55 to 80), which `tests/entities.py` compares with the tree. No rule changes.

## Red checks

`none`

## Forward-carry

- The quick solve here is the check's own, one start forced from outside. When the product has one, `solve_again` in `tests/stress.py` should call it, and the limit needs a reading that the last bit of a price does not move: the reviewer's sum over five days, their prices 0 to 4 units in the last place apart, gave 0.13 % false reds and saw every 2x. Carry: R13-QUICK-SOLVE
- The list of kinds over 60 s of a Pi 4 has its place beside the printed seconds per kind. It needs a winter day solved whole for the eight kinds named above; `shoulder/tariff+cycle`, `shoulder/tariff+pv` and `shoulder/pv+cycle` could pay for part of it, and dropping a row needs the owner's approval. Carry: R13-SEAM-SPEED

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
