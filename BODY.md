On a machine where a price tile or the weekly fuse advice needs a whole update interval, v11.1.1 cut the extra solve off every cycle and started it again every cycle: computed for nothing. Such a machine now finishes them, one solve per interval, a few times a day. A plan always goes first. A machine where they fit behaves as v11.1.1.

Base: written on v11.1.1's last head 95d258172f, which merged as ca2ac50516. Main (v11.2.0, ab7f45c2ad) is merged in, so this part's own change is the diff against main. The merge met five conflicts:

- `published_plan.py`: main's rewrite replaces this part's version. It unwrapped every plan value by a call of its own, 2,700 a cycle; a column is now unwrapped in one pass, with the same values.
- The what-if snapshot carries both sides' fields, and is pinned with the solve record main hands it.
- `tests/features_plan.py`: the mold-floor check of v11.2.0 replaced the gate's admission by `True`. The gate now hands out a turn, so the check asks the real gate.

What changes for the user:

- **Price tiles on a slow machine.** Each shows its last finished figure with the time it was calculated, says it is being calculated before the first, and says why where none will come. A figure a day old goes. Six languages.
- **Fuse advice that fails** is asked for once a day. After a month change v11.1.1 asked in every cycle.
- **Fuse advice on a slow machine** is finished over three intervals. It stays weekly: refreshing it with every day's prices would solve more on the slow machine than on a fast one.
- **A Repairs notice** where no plan is out two intervals after a start, in six languages. The first plan, or a mode without plans, takes it down.
- **Next optimization** shows the cycle's own due time during and after an extra solve, not a full interval after it.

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
| A degree tile reads the thermostat's cost without the descent, on a slow machine only | That cost is all its figure reads, and it is the solve's to the last bit on all 73 install rows. The degree-cooler solve measures 1.2 to 5.8 plans | That tile alone, 33 minutes, never finishes |

For the slow-device fallback: slowness is measured in one function, `solve_gate._took_interval`; `SolveGate.slow` and `too_slow` read it and nothing else measures. Its Pace replaces that function's body. The tiles' and the fuse advice's admission, repetition and texts are this part's.

The turn is in memory: a restart drops at most the finished parts of one what-if. The figures themselves are stored.

## Head

9ad9937c2e3ddaf51ae1e34cf39773f3ab435973

## Mutation proof

The rule switched off in `solve_gate._took_interval` (`return False`), which is v11.1.1's rhythm. `tests/features_plan.py`, section "R12-CLASS-CLOSE-PRODUCT part 2", then reads red and stops:

```
FAIL 9-minute plans and 11-minute what-if solves: each tile is finished, a degree by its reference alone and the cap tile over three intervals, and then nothing runs
FAIL what the cycle knows is published ahead of a what-if that runs, and only then  [4]
FAIL a publication that fails costs the what-if nothing
```

The repeated fuse ask, before its repair: 480 asks in 480 cycles where last month's verdict is held and the ask fails; after it, one a day.

## Null control

- **Installs.** `python3 dev/audit/harnesses/r12_whatif_fit.py matrix` at main (`--repo`) and here: all 73 rows have the same plan and the same full payload, and every tile's paced figure is the whole solve's.
- **A day where every what-if fits** (`day --plan-min 0.1 --fuse`): same plans, solves, refreshes per tile and figures at both ends.
- **Goldens:** `python3 tests/env_drift.py --all ab7f45c2ad693af71ac60614e56cfc76a5e91581`: no unclaimed drift, no stale fixture. No claim file is touched.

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
| fuse limit | here | 17, 16 | 4, 4, 4 | given |
| fuse limit and hot water | v11.1.1 | 118, 59 | 0, 0, 0 | never |
| fuse limit and hot water | here | 17, 16 | 4, 4, 4 | given |

Every row lands 60 plans, 24 minutes apart, at both ends. The one unfinished solve here is the first, which measures the machine as slow.

Cycle cost, limits of v11.1.0 restored in `tests/cycle_budgets.json`:

| `python3 tests/cycle_lane.py`, `loop_calls` | here | limit |
|---|---|---|
| winter/1z/space | 11387 | 12932 |
| winter/1z/dhw | 11482 | 13074 |
| winter/2z/dhw | 11933 | 13606 |
| heavy_old/shoulder | 11475 | 13064 |
| winter/cycle | 11933 | 13606 |

Retained bytes a cycle are 26 to 76. v11.1.1's 237 to 248 (the coordinator's reading) were the cancelled timer of every cycle's time limit, which the loop keeps until its time; it is now armed only when a what-if runs.

Replay, main (v11.2.0) and here side by side in one box, `python3 tests/replay.py --one tests/replay/<house>.json`. Milliseconds are the lane's ratio times its own reference time; they are the comparison, because the two references of `install-away` ran at different speeds (45.5 ms at main, 28.9 ms here) while the whole runs took the same time (2202 s and 2212 s):

| House, figure | main: ratio, ms | here: ratio, ms | limit, ratio |
|---|---|---|---|
| install-away, loop share | 0.2278, 40.0 | 0.3806, 34.9 | 0.2503 |
| install-away, cycle CPU | 935.7, 42578 | 1472.5, 42490 | 1064.7 |
| synthetic-dhw-only, loop share | 0.2955, 27.0 | 0.2038, 18.7 | 0.1838 |
| synthetic-dhw-only, cycle CPU | 2.920, 83.9 | 2.566, 74.7 | 2.708 |

**`install-away` reads over both limits here, and `synthetic-dhw-only` over its loop limit.** In milliseconds this part costs no more than main on any row. On v11.1.1 (main then v11.1.0) this part read `install-away` at 0.2383 and 943, inside the limits: the rise came with v11.2.0. GitHub's `replay` job has to say whether main itself is over.

- `python3 tools/audit/classes/ratchet.py --class P11`: 19, as before v11.1.1.
- `/opt/hpo/venv-ha/bin/python tests/typing_ruler.py --mypy`: errors did not grow.

## Architecture score

`python3 tools/audit/archscore/score.py --diff ab7f45c2ad`: dS +0.0408 IMPROVES (coord_footprint 2482 to 2469, card_clone_copies 87 to 85). v11.1.1 alone reads -0.4227 against v11.1.0.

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

none: each site the diff adds has a kill in `tests/mutation_ledger`.

## Red checks

Not yet run in CI; here, at this head's code:

- `replay`: both houses read over a limit in this box, at a cost no higher than main's, see Figures. A red there is v11.2.0's own cost; cheaper detector: none, the lane is it.
- `pr-contract`, carry arm (predicted), and `tools/pr/prepr.sh`, step `carry`: refuse both carries below, because they read the newest roster on main, which is round 11's. `python3 -I tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r12-roster check --body <this body>` routes both. Both pass by themselves once `wave-r12-groups.json` is on main.

## Forward-carry

- All entries and the card's own what-if share one worker. A paced solve that waits behind another job can be cut without having had the interval, and its tile then says "too slow" for a day. Two slow entries in one Home Assistant can meet it daily; v11.1.1 finishes nothing there. `custom_components/heatpump_optimizer/coordinator.py` (`_await_process`) would have to say when the worker took the job. Carry: R12-CLASS-CLOSE-PRODUCT
- With an interval above 30 minutes, a what-if solve over the worker's own 30-minute limit ends as an error, not as a measurement, and a whole one is tried again every rotation. Read, not measured: `custom_components/heatpump_optimizer/coordinator.py`, `PROCESS_REPLY_TIMEOUT_S`. Carry: R12-CLASS-CLOSE-PRODUCT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
