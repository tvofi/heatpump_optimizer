VERDICT: INCOMPLETE

# fix-r12-archscore-c15-growth: diagnosis, no repair

Tool measured: 2c2573aae300af1034f8486210f57f7fe40d44b0 (no tool change is committed; this commit adds RESULT.md and experiments/).

## Planned commands
| command | state |
|---|---|
| step 1 cell (tool 2c2573aae3, D2 tree) | ran, process rc 0, MemoryError: does not answer |
| failing self-test case | NOT RUN |
| repair in the tool | NOT MADE: no candidate meets 60 s and 1 GB |
| oracle, every metric of vector.measure on 3 trees | NOT RUN (only hub_solve_writes, for one experiment) |
| tool self-test | NOT RUN |
| hub_solve_writes on D2 under 60 s / 1 GB, with writers | NOT MET; writers NOT RUN |

D2 tree used: refs/heads/probe/r12-d2-bld4 1f34d55233de19630be960add65566d213abaa20 (contains 622c2fd7). The brief's refs/heads/handoff-wip/r12-d2-bld4 does not exist on origin.

## Cells (hub_solve_writes, one process, ulimit -v 4 GB)
exp = the tool with patches from experiments/.

| tool | tree | value | wall | peak RSS kB |
|---|---|---|---|---|
| 2c2573aae3 | D2 1f34d55233 | MemoryError | 4:21.80 | 4113448 |
| 2c2573aae3 | 0b8e18b7 | MemoryError | 3:40.96 | 4131624 |
| exp7 | D2 | MemoryError | 5:50 | 4111552 |
| exp6+exp3+exp4 | D2 | 18 | 8:09 | 2699000 |
| 2c2573aae3 | main 381da76e | 0 | 0:16 | 406472 |
| exp6+exp3+exp4 | main 381da76e | 0 | 0:14 | 379296 |
| 2c2573aae3 | v11.1.0 638ef80f | 0 | 0:16 | 405912 |
| exp6+exp3+exp4 | v11.1.0 | 0 | 0:13 | 378572 |
| 2c2573aae3 | round start 8178ae9f | 0 | 0:28 | 501324 |
| exp6+exp3+exp4 | round start | 0 | 0:12 | 358828 |

The two exp cells on D2 ran side by side, so their wall times may be higher than alone. The value 18 comes from an unreviewed tool that reads less than the original in three ways; it is not a measurement of D2.

## What grows
- The return memo of `common.Engine` (`_returns_memo`, with `_env_memo` beside it). Its key is the callee plus the exact role sets of its arguments and captured names. On D2 after 60 s: about 30000 return entries and 32000 environments, 1264 distinct results. On main the whole run ends at 8777 and 10907.
- The contexts are successive snapshots of growing sets. One probe (experiments/probe4.py, tool with exp6+exp3+exp4, 80 s): parameter `h` takes 74 values in `_avoid_priced_switches` for 6 results; `solve_space` has 872 contexts for 6 results.
- The sets are large because numbers carry objects: parameters such as `dT_buf` and `T_buf` of `valve_store.tank_charge_rate` hold built objects of many classes, and callables. `ev` passes roles through every binary operator, and through `float()` and `map(float, ..)`.
- 0b8e18b7 already fails, so a bisection of the commits after it would not find the trigger.

## Tried, none sufficient (D2)
- join the role sets at call boundaries: still about 28000 entries at 90 s.
- an attribute store only on classes that have the attribute: no help.
- exp3 (scalar constructors give numbers), exp4 (a parameter annotated a number keeps only a bare hub), exp6 (only + and | carry roles): fewer roles per set; only the three together were run to the end.
- one context per callee (arguments accumulated): about 6000 entries, but main no longer ends in 140 s.
- exp7, one context per class-shape of the arguments: 8560 entries at 80 s, then MemoryError.

## Where a repair would go (a proposal, not measured)
Take the object's attributes out of the context key and the call's value: a table of attributes per allocation, grown to a fixpoint by one worklist, so that a grown set re-runs its readers instead of making a new context. That changes the engine, not a memo line, and its values must be compared on the three trees.

## How to repeat
`bash experiments/cell.sh <tool tree> <measured tree> <out file>`; `python3 experiments/expN.py <tool tree>` patches that tree's common.py; `PYTHONPATH=tests/hastub python3 experiments/probe4.py <tool tree> <measured tree> <seconds>`.
