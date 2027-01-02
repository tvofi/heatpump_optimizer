# State: fix-r13-hot-water-step
Stopped at a clean point on the orchestrator's note (2 January, 02:00Z). No run is open.
- Code: handoff-wip/r13-hot-water-step-wip at @WIP@; it holds handoff-wip/r13-solve-record-wip at 9ae3728030 and main 33fe6194ce. All commits are `wip:`; coordinator.py is not touched.
- Green on the last whole run of each: features (2039 s), features_plan, features_model, features_dhw, features_actuation, features_surface, features_cycle, features_inputs, entities, doc_claims, guard_pins, block_duty, optimality, rolling, validate, edge, physics_metamorphic, generality_matrix, config_flow_steps; mypy clean. After those runs only these changed: two loops became ranges, `level > plan[k]` lost its 1e-6, one clip test, pins. 26 houses over five sets plan the same bits across the loops; the 1e-6 was not compared.
## Next, in order
1. Mutants: @MUT@
   `python3 tests/mutation_table.py --scope changed --base origin/<solve record> --pin-killed --jobs 3 --scripts tests/guard_pins.py,tests/block_duty.py,tests/features_dhw.py`, then a triage for the true ties, then `--max 0`. dhw_charges.py, the `if` in `tried`: two comparisons on one line share an anchor; split it in two.
2. `git merge` the newest solve record head; if its product code moved, run the houses again (`dev/audit/harnesses/r13_hot_water_step.py`).
3. `tests/stress.py` alone on the box, under the lease.
4. Scoped gate; `tests/structure.py --record` only if the solve record has not recorded its own gains; env_drift `--all origin/main` (17 claims stand).
5. Two clean commits: all but the objective, then optimizer.py with `dhw_charges_kw` and its tests. `tools/split.py FINAL BASE` here writes the first tree; it has not been run. Prove each green alone.
6. Fill BODY.md's @FIELDS@ (HEAD, SOLVE, MAIN, PROOF, ARCH, TAIL), prepr scoped, push handoff-wip/r13-hot-water-step, `Fix done:`.
## Ruled out
- A tank walk per distinct draw: 35 s in one house. One walk at the first row's level: breaks lockstep's rule.
- "Misses no more" without the planners' 0.05 K: surplus 3.05 in place of 1.66, 5 redundant steps.
## Live review (probe/pre-t-review-r13-hot-water-step)
F1 fixed (602 random houses, no charge loses its start), F2 to F5 answered. It also names two ledger rows of `_published_walk` in optimizer.py whose line stands again: the solve record's branch has none of them either, so they are its to restore.
## Helpers here, tools/
`compat.py HARNESS ARGS` runs a round-13 finder's harness on a tree with the solve record (H72=1 for #5115); the harnesses lie on handoff-wip/finder-r13-D0-s1..s3 and probe/r13-find-D2-s1-neon, -D9-s1-neon. `same.py TREE OUT` plans 26 houses; `carries.py TREE` the unmeasured carries.
