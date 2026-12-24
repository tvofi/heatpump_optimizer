Fix review: merge c3c7aabb45c962627f9be7728c2287d75ffb5114

pending-ci: gate

The starts of a multi-start descend side by side and share their batches. Base: the peak bisection at 2206bc36. Read: `lockstep.py`, the change in `optimizer.py`, `tests/guard_pins.py`, `tests/features.py` and the dropped mutation records. The review was made at c5dff1e8 (commit c8ab3f31); since then three commits, all read. One adds two lines to the module map in `docs/architecture.md`. The other lowers the cap on `no cover` marks from 10 to 9, which is the count in the tree, and drops one survivor record whose line no longer stands in the code. The last, c3c7aabb, changes tests only: the route meter in `tests/replay.py` now marks its routes in the context, which a run's thread inherits, and `features.py` keeps its length. Its `base` and `fallback` arms count every kernel call on the right route; against 2206bc36 only the number of batch calls differs (6 to 11, and 3 to 5). The other arms were not run. Everything measured below is from c5dff1e8, whose code is the same.

**The conditions I set on the first version (2cbdcd4c), each checked again**
- *One BLAS limit.* One limit now stands around the whole multi-start. With threadpoolctl's real limiter on a stand-in library set to 4 threads, a solve leaves 4 behind and runs 0 of 384 batches with 4. Before: 1 left behind, 39 of 342.
- *No thread left.* I stopped the caller in a batch, set an exit on the solving thread from outside, and let the third thread fail to start: no thread is left in any of them. The first version left 3, 2 and 2.
- *One start uses no thread.* Holds.
- *Grouping by objective and arguments.* Holds.

**Is running the first start alone a rule or a fit?** A rule. Once one start ends on refused heat, every later start must run under the supply ceiling's law; that was so before this change. If all starts run at once, each later one has then run for nothing. The first start is the best-scoring one, so it is the cheapest way to learn which way the solve goes. I drew 30 houses with low supply ceilings, 42 multi-starts:

| | multi-starts | starts run twice |
|---|---|---|
| no start turned | 33 | 0 |
| the first one turned: the rule saves the work | 7 | 0 |
| a later one turned: the rule guessed wrong | 2 | 6 |

All 30 plans have the same hash as one start after the other. The evaluations are 24,641 against 23,597, 4 % more, all from the two wrong guesses. In my 20 combi cells no start turned, and plans and evaluations are equal (read at 3820b3da, whose plans equal this head's in the 30 houses).

**Tests.** The four lockstep pins pass. I planted 7 faults (all starts at once, an overtaken start not run again, all under the law, no clean-up, grouping by objective alone, no outer limit, a thread for one start) and each turns a pin red (ev/pins-and-faults.txt).

**Cost.** 448 to 915 hand-overs to a run per solve and as many back, 4 or 6 threads. Processor time on my machine: two floors 3.1 to 1.8 s, with hot water 2.3 to 1.3 s, one floor 1.0 to 0.7 s, on a busy machine.

**Architecture rows of `ci_ratchet.py`:** 24 of 25 are inside their budgets. `coordinator_private_reach` reads 6 against 2, inherited from batch B; its repair is in batch D from db95a7dd on.

**Notes**
- "Same evaluations" is true of the author's scenarios, not of every house: say "same plans" and give the 4 % above. Carry: R12-NZONE-SOLVER
- Three mutation records of rewritten `optimizer.py` lines are dropped here, and three of `tariff.py` before it. The new lines, `lockstep.py`'s among them, must be pinned in batch D's proof run. Carry: R12-NZONE-SOLVER
- Tank credit's work limit counts evaluations in `_Descents`. Here each start has its own, and an overtaken start runs twice. The join must count the kept runs only, as one start after the other would, or the limit moves and plans with it. Carry: R12-NZONE-SOLVER
- No Raspberry Pi was measured. Carry: dismissed: the hand-overs are counted, and one cost 45 microseconds of processor time here, under 3 % of a solve

Not run: `tests/guard_pins.py` and `tests/features.py` as scripts, `tests/stress.py`, `tests/entities.py`, `tests/structure.py`, the goldens, the mutants. The author's 54 stress scenarios are the author's reading.
