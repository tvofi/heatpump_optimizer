On a machine where a price tile or the weekly fuse advice needs a whole update interval, v11.1.1 cut the extra solve off every cycle and started it again every cycle: computed for nothing. Such a machine now finishes them, one solve per interval, a few times a day. A plan always goes first. A machine where they fit behaves as v11.1.1, with one named exception: `next_optimization` (see Null control).

Base: written on v11.1.1's last head 95d258172f, which merged as ca2ac50516. Main is merged in twice: v11.2.0 (ab7f45c2ad) and, for this round, its tip fa4cebecc866c65898c444af7b823637e8886d04, on which this head stands. This part's own change is the diff against main. The merge met five conflicts:

- `published_plan.py`: main's rewrite replaces this part's version. It unwrapped every plan value by a call of its own, 2,700 a cycle; a column is now unwrapped in one pass, with the same values.
- The what-if snapshot carries both sides' fields, and is pinned with the solve record main hands it.
- `tests/features_plan.py`: the mold-floor check of v11.2.0 replaced the gate's admission by `True`. The gate now hands out a turn, so the check asks the real gate.

What changes for the user:

- **Price tiles on a slow machine.** Each shows its last finished figure with the time it was calculated, says it is being calculated before the first, and says why where none will come. A figure a day old goes. Six languages.
- **Fuse advice that fails** is asked for once a day. After a month change v11.1.1 asked in every cycle.
- **Fuse advice on a slow machine** is finished over three intervals, two where the smaller fuse still carries the pump's maximum. It stays weekly: refreshing it with every day's prices would solve more on the slow machine than on a fast one.
- **A Repairs notice** where no plan is out two intervals after a start, in six languages. The first plan, or a mode without plans, takes it down.
- **Next optimization** shows the cycle's own due time during and after an extra solve, not a full interval after it.

## Round 2: what the blocked head 9ad9937c2e got wrong, and the repair

- **Finding 1, stale readings beside the new plan.** The publication ahead of the pump's write was a partial build laid over the last published payload. It is a whole build again, as on v11.1.1: `landed=`, `_LANDING_DROPS` and the overlay are deleted, not repaired, so no list of keys has to be kept right. `sensor_advisor` alone stands as last published, as on v11.1.1: it is ranked at the cycle's end.
- **Paid by work saved, on every publication.** The records of `loop_calls` are untouched. A heat price read each of its values through `finite_float`, about 1,700 calls a cycle: a series of plain floats, which is what a solve hands over, is now checked in one pass, and anything else still goes through `finite_float` (`heat_price._finite`). The price lookup turned each row's start to UTC again for every plan step; now once a row (`price_model.known_prices_for`).
- **The speed cure** (`whatif._can_bind`). The steady pair behind the fuse advice (and the cap tile) solves the plan without and with the cap. A cap at or above the pump's own maximum is no bound: the solver takes the lower of the two, so the second problem is the first. It is not solved again. The diagnosis (`probe/diag-r12-d1-speed`) also offered a wider rule, any cap the first plan happens to stay under. Not taken: the solve is not convex, so a cap below the maximum can lead to another plan, and the figure could move.
- **Finding 3** is accepted by the coordinator in tvofi's place: see Null control.

Overlap with part 4 (`fix-r12-class-close-product-p4`, not handed off yet; read at its work snapshot c5a4351ee992): both parts edit `coordinator.py`, `dhw_learning.py`, `optimizer.py`, `payload.py`, `published_plan.py`, `whatif.py`, the card, the seven text files and `tests/entities.py`, `features.py`, `features_model.py`, `features_plan.py`, `guard_pins.py`. `git merge-tree` of that snapshot onto this work reports no conflict, so no line is shared today. The speed cure is this part's.

## Rules and constants added

One rule: a machine is slow while a what-if measured in the last day took the whole interval.

| Rule or constant | Reason | Without it |
|---|---|---|
| Slow is a what-if's own measured time against the interval in force | The interval is a user setting, the time a measurement. The plan's time is not used: a what-if solve measures 0.6 to 5.8 plans (`r12_whatif_fit.py fit`), so any factor would be a guess | v11.1.1: cut off and restarted every cycle |
| `MEASURED_FOR_S`, one day | The prices and weather it was measured over are a day's. It is also the pause before a solve that alone took the interval is tried again | One busy hour would mark the machine slow until a restart |
| One solve per interval, inputs pinned at the start, finished solves kept | The parts of a tile must price the same moment | A tile of three 11-minute solves never fits 15 minutes |
| Started over when the prices' last day, the mode or the comfort asked for changes | Those are what a tile is asked under | Old and new inputs mixed in one figure |
| A tile is due on those same changes, else after `STEADY_REFRESH_HOURS` (6, already there) | The owner's rhythm | Solves in every interval |
| `PRICE_PERIOD_HOURS`, one day | One solve prices one day | A stale figure shown as current |
| A power cap at or above `max_electrical_power` is left out of the steady pair's ask | Physics: the pump cannot reach it, and the solver's bound is the lower of the two | The fuse advice solves the same problem twice wherever the smaller fuse still carries the pump's maximum (the cap tile asks 0.75 of the maximum, so it is always solved) |
| A degree tile reads the thermostat's cost without the descent, on a slow machine only | That cost is all its figure reads, and it is the solve's to the last bit on all 73 install rows. The degree-cooler solve measures 1.2 to 5.8 plans | That tile alone, 33 minutes, never finishes |

For the slow-device fallback: slowness is measured in one function, `solve_gate._took_interval`; `SolveGate.slow` and `too_slow` read it and nothing else measures. Its Pace replaces that function's body. The tiles' and the fuse advice's admission, repetition and texts are this part's.

The turn is in memory: a restart drops at most the finished parts of one what-if. The figures themselves are stored.

## Head

5227631d76bb7f7e10136706d098f05c36b0eed8

The figures of round 2 were taken at 7fd72013d8abea29f9249326eab78f4877eae68e. This head adds only the merge of main fa4cebecc866c65898c444af7b823637e8886d04, which changes the architecture-score tool and its tests, no file of the integration; the score, structure, the ledger, `tests/entities.py` and the score's own tests were re-run on it.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/price_model.py:830 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Finding 1's own revert is the blocked head: `tests/features_plan.py` of this head, run on 9ad9937c2e, reads red on

```
FAIL the publication ahead of the write equals a full build of that cycle, key by key (hot water)
FAIL it carries this cycle's readings and new plan, none of the cycle before's (hot water)
FAIL the publication ahead of the write equals a full build of that cycle, key by key (two zones, no tank)
FAIL it carries this cycle's readings and new plan, none of the cycle before's (two zones, no tank)
```

From round 1:

The rule switched off in `solve_gate._took_interval` (`return False`), which is v11.1.1's rhythm. `tests/features_plan.py`, section "R12-CLASS-CLOSE-PRODUCT part 2", then reads red and stops:

```
FAIL 9-minute plans and 11-minute what-if solves: each tile is finished, a degree by its reference alone and the cap tile over three intervals, and then nothing runs
FAIL what the cycle knows is published ahead of a what-if that runs, and only then  [4]
FAIL a publication that fails costs the what-if nothing
```

The repeated fuse ask, before its repair: 480 asks in 480 cycles where last month's verdict is held and the ask fails; after it, one a day.

## Null control

- **Installs.** `python3 dev/audit/harnesses/r12_whatif_fit.py matrix` at main (`--repo`) and here, re-taken in round 2: all 73 rows have the same plan and the same full payload, and every tile's paced figure is the whole solve's.
- **What is published before the write**, which the matrix does not hash: `tests/features_plan.py` drives three cycles 15 minutes apart with a price, a tank and an outdoor reading that move, and compares every key with a full build of that instant, on hot water and on two zones without a tank. No key differs; `sensor_advisor` stands as last published. On 9ad9937c2e the same checks read 13 and 11 differing keys with hot water and 9 and 8 with two zones, `current_price`, `dhw_temperature` and `input_ages_at` among them.
- **The one exception, accepted by the coordinator in tvofi's place:** `next_optimization` is set before the what-if, not after it, so it names the cycle's own due time during and after a what-if. v11.1.1 showed a full interval after the what-if's end. The new value is the right one; it belongs in the release line.
- **The heat prices and the price lookup** against the code they replace: 60,000 and 4,000 generated cases (None, text, NaN, infinities, booleans, an integer past a double, short and empty series; three time zones, both clock changes, unsorted rows): 0 different. A disclosed one-off, not in the tree; the edge values are checks in `tests/features_model.py`.
- **The unreachable cap**, rule in place against rule patched out: the whole answer is the same on one zone and on two zones with hot water, with one solve against two; just under the maximum both solve twice.
- **A day where every what-if fits** (`day --plan-min 0.1 --fuse`), at main and here: 96 plans and the same refreshes per tile, 32, 31 and 3. 74 what-if solves against 75: the fuse cap the pump cannot reach. The degree tiles read 252.67 and 295.44 against 252.73 and 295.50. That is the clock, not the rule: the cycle with the fuse ask ends one what-if solve sooner. With the solve skipped but its time let pass, 74 solves give main's figures to the last digit; with the rule patched out, 75 solves do too.
- **Goldens:** `python3 tests/env_drift.py --all 659aa761a9d82437857193287e2270798c9fe431`: 57 scenarios, no unclaimed drift, no stale fixture, re-taken in round 2. No claim file is touched.

## Figures

A simulated day, 9-minute plans, what-if solves of 11 minutes (33 for a degree cooler), a 15-minute interval: `python3 dev/audit/harnesses/r12_whatif_fit.py day`, with `--repo` for the base.

| Install | Tree | What-if solves started, finished | Refreshes: a degree cooler, warmer, power cap | Fuse advice |
|---|---|---|---|---|
| no tank | v11.1.1 | 46, 23 | 0, 20, 0 | none set |
| no tank | here | 13, 12 | 4, 4, 4 | none set |
| hot water | v11.1.1 | 46, 23 | 0, 20, 0 | none set |
| hot water | here | 13, 12 | 4, 4, 4 | none set |
| wood and hot water | v11.1.1 | 46, 23 | 0, 20, 0 | none set |
| wood and hot water | here | 13, 12 | 4, 4, 4 | none set |
| fuse limit | v11.1.1 | 118, 59 | 0, 0, 0 | never |
| fuse limit | here | 16, 15 | 4, 4, 4 | given |
| fuse limit and hot water | v11.1.1 | 118, 59 | 0, 0, 0 | never |
| fuse limit and hot water | here | 16, 15 | 4, 4, 4 | given |

Every row lands 60 plans, 24 minutes apart, at both ends. The one unfinished solve here is the first, which measures the machine as slow.

Cycle cost, limits of v11.1.0 restored in `tests/cycle_budgets.json` and unchanged in round 2; 25 of 25 checks pass:

| `python3 tests/cycle_lane.py`, `loop_calls` | whole build, not paid for (the review's figure) | here | limit |
|---|---|---|---|
| winter/1z/space | 13957 | 12239 | 12932 |
| winter/1z/dhw | 14057 | 12311 | 13074 |
| winter/2z/dhw | 14598 | 12632 | 13606 |
| heavy_old/shoulder | 14049 | 12309 | 13064 |
| winter/cycle | 14598 | 12632 | 13606 |

Retained bytes a cycle are 20 to 73. v11.1.1's 237 to 248 (the coordinator's reading) were the cancelled timer of every cycle's time limit, which the loop keeps until its time; it is now armed only when a what-if runs.

Replay, graded, main (659aa761a9) and here side by side in one box, `python3 tests/replay.py --fixture tests/replay/install-away.json`. Milliseconds are the lane's ratio times its own reference time, and they are the comparison: the two references ran at different speeds.

| install-away | main: ratio, reference ms, ms | here: ratio, reference ms, ms | limit, ratio |
|---|---|---|---|
| cycle CPU | 1127.8, 27.67, 31203 | 1435.6, 21.66, 31098 | 1064.7 |
| loop share | 0.4104, 93.13, 38.2 | 0.4433, 68.87, 30.5 | 0.2503 |

In that box `install-away` is red here on both limits, and so is main, in the same single check (1 of 209).** This head costs the same CPU as main and 20 % less loop time. To be green in this box the loop would have to fall to about 17 ms. A profile of the loop finds no single cause left: the three payload builds of a cycle are a third of it, the price list is parsed 11 times a cycle, the pump's settings reader is built 33 times. The rise came with v11.2.0, and GitHub skipped the `replay` job on main's last three heads, so whether main is green there is not known.

**Replay is still red on both houses, as on main. The repair is part 2b.** The condition this part lands under is: no dearer than main on both replay houses, in one box. It is met. The review's reading (`probe/pre-class-close-product-p2-5227631d-local` at `1a9a7fb056be`), three trees side by side, graded lane, limits of `tests/replay.py` unchanged:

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

The figures below are the earlier readings of this part's own box; the two `install-away` references there ran 28 percent apart.

`synthetic-dhw-only`, three trees at once, median of four rounds of `python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json`:

| Tree | loop ratio, ms | cycle CPU ratio, ms |
|---|---|---|
| main | 0.3067, 26.6 | 2.835, 82.3 |
| 9ad9937c2e (blocked) | 0.2184, 18.8 | 2.553, 72.3 |
| here | 0.2425, 19.8 | 2.691, 73.7 |
| limit | 0.1838 | 2.708 |

This box reads every tree high: the blocked head, 0.2184 here, was graded 0.1396 and green in the review's box. The readings that are right again cost 1 ms a cycle against it. In this box the graded lane is red on this house too, on both trees (1 of 218 each).

- `python3 tools/audit/classes/ratchet.py --class P11`: 19, as before v11.1.1.
- `python3 tests/features_plan.py`: 520 checks pass; `tests/features_model.py`: 687; `tests/features.py`: 6488; `tests/entities.py`: 3357.
- `python3 tests/mutation_table.py --scope changed --max 0`: 471 unpinned sites here, 471 at main.
- `/opt/hpo/venv-ha/bin/python tests/typing_ruler.py --mypy`: errors did not grow.

## Architecture score

`python3 tools/audit/archscore/score.py --diff fa4cebecc8`: dS +0.0417 IMPROVES (coord_footprint 2542 to 2527, card_clone_copies 87 to 85). v11.1.1 alone reads -0.4227 against v11.1.0.

Paid with: the hot-water setpoint sweep moved to `dhw_learning.py`, the fuse verdict to `whatif.py`, the tile choice to `price_tiles.py`; the repair's writer is `issues.py`. No budget is raised.

## Combination matrix

Rows are `tests/generality_matrix.py`'s covering array over `check_scopes.py --population`: layouts, emitters, one and two zones, tanks and combi stores, wood, mixing valves, pump duty and modulation, price sources, operation modes, units, and each optional sensor present and absent. Each row runs with price tiles and a fuse limit on.

| Axis reached | Behaviour | Test |
|---|---|---|
| any install, plan and payload | byte-identical to main, so the bill plus comfort differs by exactly 0 on every row | `r12_whatif_fit.py matrix` |
| any store, tiles on a slow machine | each figure is the whole solve's | the same |
| tiles off | the stored tiles are cleared, no status | `features.py`, price tiles gate |
| no fuse, or no smaller one | no fuse advice asked for | `features.py`, fuse advisor |
| pump mode that blocks a channel | fuse advice waits; tiles go on after one cycle | `features_plan.py`, part 2 |
| comfort, boost or off | nothing solves; the interrupted what-if books no time | the same |
| fast machine | v11.1.1's rotation, whole solves, no status | the same, and the day above |

## Unpinned sites

none added: 471 unpinned sites at main and here. Round 2's eleven new sites are pinned. One mutant of this round survives and is equivalent: the reverted import line of `solve_gate.py`, whose extra name is unused.

## Red checks

Not yet run in CI; here, at this head's code:

- `replay`: still red on both houses, as on main, at a cost no higher than main's in the same box (the review's table under Figures). The repair is part 2b of R12-CLASS-CLOSE-PRODUCT. No limit is changed. Cheaper detector: none, the lane is it.
- `stress.py`: 1 of 136 checks red in this box, the recorded cost of `winter/tariff+cycle` and `winter/tariff+pv+cycle` (233.0 and 251.8 times the reference, budgets 207.3 and 212.0). Main, run beside it, is red on the same two (252.9 and 267.2). The check against main's own solver work passes. Expected green on GitHub's runners.

## Forward-carry

- All entries and the card's own what-if share one worker. A paced solve that waits behind another job can be cut without having had the interval, and its tile then says "too slow" for a day. Two slow entries in one Home Assistant can meet it daily; v11.1.1 finishes nothing there. `custom_components/heatpump_optimizer/coordinator.py` (`_await_process`) would have to say when the worker took the job. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT (handoff/audit-r12-roster at d855b02a0eb9), a roster that is not on main yet
- With an interval above 30 minutes, a what-if solve over the worker's own 30-minute limit ends as an error, not as a measurement, and a whole one is tried again every rotation. Read, not measured: `custom_components/heatpump_optimizer/coordinator.py`, `PROCESS_REPLY_TIMEOUT_S`. Carry: dismissed: routed on the round 12 roster to R12-CLASS-CLOSE-PRODUCT (handoff/audit-r12-roster at d855b02a0eb9), a roster that is not on main yet

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
