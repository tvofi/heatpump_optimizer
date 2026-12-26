archscore: a module that a case does not change is read once per process

One commit on top of 7d02d97e (`handoff/r12-archscore-c15-speed`), for the time of the `arch-instrument` job, which took 44 minutes in job 160356731757 against a limit of 60. No case, control, limit or recorded verdict is touched.

**Where the time went.** In that job `tests/arch_score.py` took 2403 s, `tests/arch_score_head.py` 105 s, the checkout 81 s and the runner's speed probe 27 s. The script measures the pinned package once for each of the 222 planted and red-team cases, in four processes. Most of the cases change one of its sixty-odd modules; each measurement parsed every module anew for every reader, and walked it anew.

**What changes.**
- `common.parsed` gives every reader the same tree for the same text at the same path. `common.remembered` keeps, with a module, class or function of such a tree, what depends on it alone: its walk, its statement windows, its shape, its unread names, its reflective writes. The key holds everything else the result depends on. The store starts anew at 200 modules.
- `ast.iter_child_nodes` is replaced for a measurement as `ast.walk` already was, by one that gives the same nodes in the same order.
- The scan for unloaded package imports is left out of the structure rows, as the in-function copies are: no score metric reads either. `tests/structure.py` itself is unchanged and keeps its own ratchet on both.

## Head

bf4db539b6a5db7b4ae60ccb850a41a5bce5fd7b

## Mutation proof

New checks in `tests/arch_score.py`: `remembered_trees` (three) and two more in `flat_walk`. Three mutants of `common.parsed`, each fails a check: the path is not in the key; the text is not in the key; the store never starts anew.

## Null control

Five small trees that differ by one module read the same one after another in a process as each does alone, and the same when the store holds only three modules. On the pin, the flat children are those of `ast.iter_child_nodes` for every node, and a remembered walk is `ast.walk`'s the first time and the second.

## Figures

One process on one Mac under load, processor time and peak memory:

| tree | 7d02d97e | here |
|---|---|---|
| the pin, measured first | 33.4 s, 402 MB | 23.4 s, 177 MB |
| case `rt_57_footprint_static_wrap`, measured after it | 32.3 s, 468 MB | 16.7 s, 222 MB |

Every value of both trees is the same.

One cloud box with four cores (`ciproxy/archtime-7d02d97e-bf4db539`): every value of the pin and of all 222 cases is identical, old against new (`cmp`). Measuring them took 1422 s at 7d02d97e and 966 s here. The whole of `tests/arch_score.py` took 988 s here, all 654 checks passed; 890 s of it is the case measurements. Carried over to the CI job this is an estimate of 26 to 30 minutes instead of 44; no CI job has run at this head.

What is left, per case after the first on the pin (18.5 s of processor time on the Mac): the metrics of `tests/structure.py` 6.3 s, `hub_solve_writes` 4.9 s, `shared_inplace_writes` 2.2 s, `untyped_payload_keys` 1.7 s, the rest under 1 s each.

`structure.py`, `comment_ratchet.py`, `class_ratchet.py` and `ci_predict.py` pass at this head.

## Red checks

none: no pull request exists for this head, and the red history was not read.

## Forward-carry

none

## Approval

Pending: no approving review is given on this head.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
