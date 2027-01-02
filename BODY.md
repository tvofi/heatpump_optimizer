A home that reloaded or stopped Home Assistant could lose what it had just measured or learned. A mode chosen while the next plan was being worked out could be overrun by that plan. The cause was one and the same: each module had its own idea of when its last save runs, when a load may start and what may still happen after a wait.

Now the entry has one list of last saves, run once at an unload and once at a stop. A store asks for its document when it writes, after every read in flight has landed. A solve that waits goes on only if the entry still lives and its mode still plans.

Closes #5144
Closes #5197
Closes #5308
Closes #5309
Closes #5314
Closes #5316
Closes #5318
Closes #5322
Closes #5377
Closes #5487
Closes #5493
Closes #5499
Closes #5500
Closes #5501

Part of #5307, #5317, #3744, #3784 and #4767: these collect a class of faults. The instances named above are closed; each class stays open for its own check.

## What changed

**The end of a run** (`entry_tasks.py`)

- Each module hands its last save to the entry (`EntryTasks.at_end`). They run side by side, once, at the unload or as a shutdown job at a stop, which unloads nothing. The debug collection, the slab, the tanks, the rooms, the fault record and the energy books are all there. #5500, #5501
- The interval that a reload or a stop cuts is booked up to that moment, then the totals and the ledger are saved. A house with a second source gets its share from a replay. If that replay takes longer than half of the end's wait, the interval stays unbooked and the saves are made. #5493
- A setup that fails writes no heartbeat, so a power cut before it is still seen by the next one.
- Finished work is let go, and a coordinator that is torn down is not held by its own solve gate. #5318, #5499

**The store** (`store.py`)

- A save waits for every read of its file, not for the newest alone, and takes its document then. #5144

**The solve** (`solve_pipeline.py`, `coordinator.py`)

- Every wait inside a solve goes through one rule (`_still`). A fixed mode set during it is commanded at once, and nothing of the old plan is. #5308, #5309
- No load or refresh starts inside the constructor, and none of them starts a solve while setup runs. #5314
- A context kept from before publishes on the live one. `publish` and `publish_config` keep their form. #5487
- A tank reading that the unload overtakes ends there. #5322
- The process worker is always reaped, and the wait for it is bounded. #5316

**Advice and records**

- Advice on the main fuse comes back after a restart with its due date. Advice about another fuse than the configured one does not. #5377
- The room report works on a copy of the history. #5197
- The plan shown after a changed setting carries `first_solve_pending_since` and its bound, as the empty plan did.

## The plan's carries, built or measured

Built here from the plan's carries: the log line's one decimal; no next-room prediction during an experiment; an options save during a reset; an age limit for fan flags that poll; the silent handlers named by the finder's detector; the mark and bound on a republished plan; the plan hub beside the pipeline (`_plan_hub`).

Measured and closed: the held current hour over zones, valves and hot water (no cell colder); the negative age of a source leg (already refused, a check added).

## Head

`dd7d0225f3834f476b8d239ab1398586b1ef147a`

Base: main at `15423b9ab7`, which holds R13-FIX-STORE-SAVE and the small repairs for v12.0.1. R13-REPLAY-HOME is merged in at `08c11494b8`, not copied; its branch owns that change. The figures below were read against `84e9033049`, the same two before main took the first; of the integration only the debug collection differs between them.

## Mutation proof

Each planted by hand in the production file, with the check in `tests/features_surface.py` that refuses it. Without the fix each check fails.

| planted | refused by |
|---|---|
| the replay at the end has no bound | a replay slower than half the end's wait costs its interval alone |
| the bound is twice the end's wait | the same check |
| the settings of a reset are not written, or are read before the unload | an options save that lands while a settings reset unloads the entry is kept |
| the last reading of the meter is dropped at the end | the interval an entry's end cuts is booked once, as metered |
| advice about another fuse is taken back | advice about another main fuse than the configured one |
| the mark is left out beside a plan, or beside none | the plan sensor gives the marker beside that plan as beside none |
| a late last save drops the next run's record | a run's late last save lets go of its own fault record |
| `publish` or `publish_config` writes on the kept context | a publish through a context kept from before |
| finished work counts as running at the end | an end with nothing left to wait for waits for nothing |
| the solve writes to another plan hub than the views read | the plan a coordinator shows is the one its solve writes |
| a reload does not republish its plan | the plan a reload republishes says it waits for the first solve |

Every guard, removable return and bound this diff adds is pinned under `killed_by`: `python3 tests/mutation_table.py --scope changed --max 0` passes on an empty pool. Rows whose line is gone are deleted.

## Null control

- 32 kinds of house (one and two zones, with and without a valve, with and without hot water, with and without a fuse), two cycles each, base against head: 177660 values compared. Every plan, cost and command is identical. Two fields differ, the count and the time of the weekly snapshot, because that harness never runs the store's read.
- `python3 tests/env_drift.py --all`: every golden scenario is the same as on the merge base. Both claim files are as on the base.
- A house whose end cuts no interval, and one whose gap is too long to pair, book nothing.

## Figures

The finders' own harnesses, base then head. They are on the finders' refs of round 13, not in this tree. Two of them were given the new arguments of `watch_tank`, `_new_record` and `async_close`, and one ends the entry through `EntryTasks.end` where it only set the flag before.

| finding | base | head |
|---|---|---|
| stale command after a mode change in a solve, cells | 2 | 0 |
| wrong supply after it, cells | 2 | 0 |
| refreshes inside the constructor | 1 | 0 |
| waits of a solve without the two checks | 4 | 0 |
| room history torn by a report | 2 | 0 |
| coordinator kept after a failed setup | 1 | 0 |
| finished tasks kept | 2 | 0 |
| tank reading that acts after the unload | 1 | 0 |
| save let through by the second of two reads | 1 | 0 |
| worker not reaped | 3 | 0 |
| parameters overwritten by a kept context | 1 | 0 |
| coordinators held by their gate | 5 | 0 |

Not moved, and no finding of this group: `early_cutoff` wiring 1, `fault_log` save after a release 1, two savers that harness calls clobbered. The tank record there holds a newer real reading, which by design replaces the stored one; its made-up room history is no document the reader accepts, so the read brings nothing back.

A hybrid house whose replay takes 6 s: the unload takes 2.5 s and its totals and heartbeat are saved. Before the bound it took 5.0 s and they were not.

`python3 dev/audit/harnesses/r13_outdoor_replan.py hour`: 24 cells, 0 colder. `python3 dev/audit/harnesses/r13_outdoor_replan.py ended`: 20 cells, 3 colder (see Forward-carry).

## Architecture score

Architecture score: dS +0.0011 WORSENS (inadmissible: coord_footprint 2069->2097)

- `coord_footprint` 2069 -> 2097: 18 of the 28 statements are `_book_open_interval`. No release before booked the interval a restart cuts, and booking it reads the coordinator's own meters, context and pending interval. 4 are the list of last saves, which has to be made where the saves live.

Paid against it: the bound of the replay moved to `EntryTasks.in_time`, the unheard reading to `CycleDraw.cut`, and the reading of stored fuse advice to `FuseWatch`. The coordinator class is 46 lines shorter, one attribute is gone and one is written in fewer places. No budget is raised; five rows of `tests/structure_budgets.json` are lower.

## Red checks

none

## Forward-carry

Left, each with its place:

- The card's words for an old plan. The sensor gives both keys beside a plan now; `startupPhase` in the card reads them only without one. Carry: R13-CARD-HOUSE
- An outdoor forecast that has ended. Three cells without a thermometer, or with weather that turns and passes, are colder than without the rule: one zone 8.07 K·h against 0 and two zones 1.16 against 0 where it turned cold and stays; one zone 1.43 against 0 where it turned mild and passes. That rule is on main already and is not changed here. Carry: R13-SEAM-FEEDS
- An interval's draw priced at the mean price of its hours: 1.7 % off on average, 4.3 % at most. Carry: R13-HONEST-SAVING
- A holiday tomorrow is unknown until midnight (0.36 K). It needs a calendar query. Carry: R13-CALENDAR-AND-SMALL
- A meter that never repeats its value has no age limit. It needs a design. Carry: R13-SEAM-READINGS
- An unreadable grid fee: the price shown has no fee, the plan uses the fixed part. What to show is an open choice (#4487 against P07). Carry: R13-SEAM-FEEDS
- The undo of a factory reset runs no migration step. There is none to run in this tree; the first one comes with the comfort weight. Carry: R13-COMFORT-MONEY
- The rooms design gives back through a release function that the hold ledger removes. Carry: R13-NZONE-ACTUATION
- `R12-CLASS-CLOSE-PRODUCT` 15, 17, 18, 20, 21 and 22 stand in the plan's first entry and no longer in the roster's. Nothing is built for them here. Carry: dismissed: withdrawn from the roster entry
- The record of the tank's hold at temperature is not saved at a stop. `legionella.py` states it: a stop starts the hold over, not the cycle. Carry: dismissed: stated behaviour

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
