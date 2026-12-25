archscore: `hub_solve_writes` ends on batch D2. A function handed a callable is read once per callable, where it was read once for all its callers, so each job forwarded by `_await_off_loop` was handed the arguments of every other. One calibration row moves with it: red-team case `rt_11_params_kwargs_bag` goes from WORSENS back to NULL (the verdict it had before commit 4c906710). The orchestrator approved that re-record.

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

f407f5403815100f0fa1fb33304596c7249d100a

## Mutation proof

Planted case `hub_forwarders` in `tests/arch_score.py`, 12 checks. On the tool before the repair 5 fail (four forwarders read a write nobody makes; contexts grow 44 to 560 from 8 to 32 jobs); on the repaired tool all 12 pass (measured at 7b93bf2f by the previous seat).

`mutant_run.py` on `da51cdb5...8e1e490c78` draws mutants in `tools/audit/archscore/metrics/common.py`. Those the forwarder case leaves alive were re-run against all eight `hub*` check functions of `tests/arch_score.py`: 5 are killed (lines 1794 twice, 1796 twice, 1801) and 6 survive (1781, 1795, 1797, 1798, 1800, 1801). The six are on lines the repair only re-indented into the new per-callable loop or renamed; their logic is the base's. They were not run against the whole self-test. `mutant_run` reports the kills as VACUOUS because the driver that ran the eight functions is not a tracked file.

## Null control

The same attempt on the unrepaired tool (2c2573aa): 77, with the three sites above. The pin, both tools: 74 and identical site lists.

## Figures

- `python3 tests/arch_score.py`: 615 of 615 pass at the head.
- `python3 tools/audit/archscore/calibrate.py --record --only rt_11_params_kwargs_bag`: the one row it records is `rt_11_params_kwargs_bag`; `git diff 7b93bf2f 8e1e490c78 -- tools/audit/archscore/calibration` changes that row only. The other rows are held by the self-test above.
- `tools/audit/archscore/vector.py` `measure()`, old (2c2573aa) against new (7b93bf2f) tool: every key identical on main 381da76e, v11.0.0, batch D1 32ae616b and main ab7f45c2. No key is null and none carries an error. The scores are a function of these vectors.
- `python3 tests/mutation_table.py --scope changed --base origin/main`, at the head, which holds main 659aa761: 471 unpinned sites, 471 at the base; no production line added or modified.
- `python3 tests/structure.py`: passes. `python3 tests/arch_score_head.py`: 18 of 18. `python3 tests/class_ratchet.py`: failed=0. `python3 tests/entities.py`: 3357 of 3357, in a full clone. `python3 tests/doc_claims.py`: 487 of 487.
- `python3 tests/closure.py select` against the merge base names 10 scripts for the whole stack; `cycle_lane`, `features`, `harness_headers` and `stress` were not run here and are left to CI.

## Red checks

none: no pull request exists for this head, and the red history was not read in this box.

## Forward-carry

- `thermal_model.py:1217`: `cls(**values)` is evaluated to the items of `values`, so `params = cls(**values)` followed by a store reads as a hub write. These are the four writers D2 reads (value 4). It is older than this change and reads the same on the old tool (previous seat's synthetic case); `tools/audit/archscore/ABOUT.md` lists it under what stays open. D2's score should not be judged on them. Carry: dismissed: stated as an open limitation in the metric ABOUT file and no archscore group can receive it
- A nested `def` handed a callable is still read once for all its callers. Carry: dismissed: stated as remaining residue in the metric ABOUT file and no archscore group can receive it

## Approval

Pending: the owner's approving review is not given. The policy files in this diff against main (`dev/governance/roles/architect-planner.md` and decision 0015) come from the base branch `fix/r12-archscore-recalibration`; this handoff's own two commits touch no policy file.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
