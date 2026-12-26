archscore: `hub_solve_writes` ends on batch D2. A function handed a callable is read once per callable, where it was read once for all its callers, so each job forwarded by `_await_off_loop` was handed the arguments of every other. One calibration row moves with it: red-team case `rt_11_params_kwargs_bag` goes from WORSENS back to NULL (the verdict it had before commit 4c906710). The orchestrator approved that re-record.

**What the last commit adds (40ec1fc4).** A forwarder bound with `functools.partial` in one step and handed its argument in the next lost the write: the two reached two readings of the forwarder. Every partial of a function now shares one reading with the calls that run it, in either order. A reading is named by one parameter and one callable, no longer by the set of all callables handed over, so a function has at most its parameters times the package's callables in readings; the limits of 8 bound arguments and 200000 visits, which stopped counting silently, are gone. Building a dataclass of the package is no longer read as calling what it is given, unless `__post_init__`, `__new__`, a metaclass, another decorator or an outside base runs there. That reading was what made batch F's tree slow.

**Known and next.** On batch D2's tree (f040aad2) `hub_solve_writes` alone takes 297 to 316 s of processor time and 702 MB, against 38 s and 430 MB at f407f540. The value, 4, is right and it ends. The cure is the next commit of this work and lands before batch D2 merges.

This branch is `fix/r12-archscore-recalibration` (da51cdb5) plus two commits: 7b93bf2f (the repair) and 8e1e490c78 (the row, and the `ABOUT.md` sentence that stated the old verdict), then a merge of main 659aa761 (the two closure ledgers conflicted and `tools/merge/ledger_merge.py` resolved them as sets). Land it after that branch.

**Why the row may move.** The case rewrites signatures (keyword parameters become one `**kw` bag). On it the old tool reads 77 hub writes and the new tool 74; the pin reads 74 under both, and the new tool's sites on the case equal the pin's. The three sites the old tool added, none of them a write to a live hub:

| site on the pin | source line | what is written |
|---|---|---|
| `optimizer.py:6352` `_optimize_with_dhw` | `baseline_end.dhw_temperature = dhw_setpoint` | the end state `_compute_baseline_power` returns: the result of its last `simulate_step`, a new object. It is `initial_state` itself only for a zero-step horizon |
| `thermal_model.py:3293` `simulate_trajectory_with_dhw` | `state.dhw_temperature = new_dhw` | the result of this loop step's `simulate_step`, a new object |
| `thermal_model.py:3353` `apply_dhw_coil` | `state.wood_tank_temperature = max(` | the same kind of object: both callers pass the `simulate_step` result |

`simulate_step` returns what `_copy_state_with` or `replace` built, directly or through its sub-step loop. This is a reading of the pin's source, not a runtime trace.

The case still gains nothing (NULL, dS 0, not IMPROVES). The gate no longer refuses it.

## Head

40ec1fc4a6d50341341125caa5ee2e7f5b15749f

## Mutation proof

For 40ec1fc4, `hub_forwarders` has 9 partial rows and 7 rows for a class built of a writer and a hub. On f407f540 eight of the partial rows read 0 and the row for a dataclass that only keeps them reads 1. Six hand-made mutants of `common.py` against `hub_forwarders`: four edits of the partial reading and two of the dataclass rule. Killed: the partial binds in the ordinary reading (8 rows fail), the dataclass rule ignores `__new__` and `__post_init__` (2), the dataclass rule is off (1). Alive: every argument of `partial` is taken for its callable (two forms of it), and the partial mark is dropped in a call by outside code. Rows for them come with the next commit.

For the commits before it:

Planted case `hub_forwarders` in `tests/arch_score.py`, 12 checks. On the tool before the repair 5 fail (four forwarders read a write nobody makes; contexts grow 44 to 560 from 8 to 32 jobs); on the repaired tool all 12 pass (measured at 7b93bf2f by the previous seat).

`mutant_run.py` on `da51cdb5...8e1e490c78` draws mutants in `tools/audit/archscore/metrics/common.py`. Those the forwarder case leaves alive were re-run against all eight `hub*` check functions of `tests/arch_score.py`: 5 are killed (lines 1794 twice, 1796 twice, 1801) and 6 survive (1781, 1795, 1797, 1798, 1800, 1801). The six are on lines the repair only re-indented into the new per-callable loop or renamed; their logic is the base's. They were not run against the whole self-test. `mutant_run` reports the kills as VACUOUS because the driver that ran the eight functions is not a tracked file.

## Null control

A partial of the forwarder that is handed no hub reads 0, and a dataclass that only keeps a writer and a hub reads 0. A write planted in `solve_pipeline.py` on batch F's tree, reached through a partial, moves the value from 0 to 1. For the row of case 11:

The same attempt on the unrepaired tool (2c2573aa): 77, with the three sites above. The pin, both tools: 74 and identical site lists.

## Figures

`hub_solve_writes` alone, processor time and peak memory, on one Mac under load:

| tree | f407f540 (`common.py` sha256 b1ec20833e54a7cf) | 40ec1fc4 (aaa8bab9ca9e081a) |
|---|---|---|
| main 659aa761 | 0, 14 s, 250 MB | 0, 12.5 s, 251 MB |
| batch F c19f3a29 | 0, 133 s, 436 MB | 0, 13.5 s, 252 MB |
| batch D2 f040aad2 | 4, 38 s, 430 MB | 4, 316 s, 702 MB |

- Vector of 25 keys, `vector.measure()` on main 659aa761: identical, before 89 s of processor time and 783 MB for the whole vector, after 60 s and 729 MB.
- Red-team case `rt_72_hub_partial_forwarder`, the attempt on `away.py`, is new and recorded as WORSENS (`hub_solve_writes` 74 to 81): it no longer scores as an improvement.
- At 40ec1fc4: the eight `hub*` check functions of `tests/arch_score.py` pass (171 checks). `structure.py`, `comment_ratchet.py`, `class_ratchet.py` (failed=0) and `ci_predict.py` pass. The whole `tests/arch_score.py` is asked for on a cloud box and has no result here yet.

At the heads before 40ec1fc4, not run again on it:

- `python3 tests/arch_score.py`: 615 of 615 pass at the head.
- `python3 tools/audit/archscore/calibrate.py --record --only rt_11_params_kwargs_bag`: the one row it records is `rt_11_params_kwargs_bag`; `git diff 7b93bf2f 8e1e490c78 -- tools/audit/archscore/calibration` changes that row only. The other rows are held by the self-test above.
- `tools/audit/archscore/vector.py` `measure()`, old (2c2573aa) against new (7b93bf2f) tool: every key identical on main 381da76e, v11.0.0, batch D1 32ae616b and main ab7f45c2. No key is null and none carries an error. The scores are a function of these vectors.
- `python3 tests/mutation_table.py --scope changed --base origin/main`, at the head, which holds main 659aa761: 471 unpinned sites, 471 at the base; no production line added or modified.
- `python3 tests/structure.py`: passes. `python3 tests/arch_score_head.py`: 18 of 18. `python3 tests/class_ratchet.py`: failed=0. `python3 tests/entities.py`: 3357 of 3357, in a full clone. `python3 tests/doc_claims.py`: 487 of 487.
- `python3 tests/closure.py select` against the merge base names 10 scripts for the whole stack; `cycle_lane`, `features`, `harness_headers` and `stress` were not run here and are left to CI.

## Red checks

none: no pull request exists for this head, and the red history was not read in this box.

## Forward-carry

- `hub_solve_writes` takes about five minutes on batch D2's tree. Its cure is a commit of its own on this branch, before batch D2 merges. Carry: R12-CLASS-CLOSE-GOV
- Two partials of one function are not told apart, so a forwarder reads each callable with the arguments of the other: an over-count, stated in `ABOUT.md`. Carry: dismissed: stated as a known limit in the metric ABOUT file and no archscore group can receive it
- The value a partial returns when it bound the hub (`partial(same, hub)().x = 1`) is not followed; three such programs read 0, as they did before c15. Carry: dismissed: older than this change and no archscore group can receive it
- `thermal_model.py:1217`: `cls(**values)` is evaluated to the items of `values`, so `params = cls(**values)` followed by a store reads as a hub write. These are the four writers D2 reads (value 4). It is older than this change and reads the same on the old tool (previous seat's synthetic case); `tools/audit/archscore/ABOUT.md` lists it under what stays open. D2's score should not be judged on them. Carry: dismissed: stated as an open limitation in the metric ABOUT file and no archscore group can receive it
- A nested `def` handed a callable is still read once for all its callers. Carry: dismissed: stated as remaining residue in the metric ABOUT file and no archscore group can receive it

## Approval

Pending: the owner's approving review is not given. The policy files in this diff against main (`dev/governance/roles/architect-planner.md` and decision 0015) come from the base branch `fix/r12-archscore-recalibration`; this handoff's own two commits touch no policy file.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
