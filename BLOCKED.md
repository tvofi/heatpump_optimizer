Question: tests/structure.py's module_excess_loc stays 23 lines over main's cap after the verdict's repair and every sound payment found. Does the owner (or the reviewer, under mandate 6893738184's budget-raise scope) approve a raise to the merged tree's measurement, or name a payment? Brief step 4 forbids pushing the raise, so this seat stops here.

Seat: fixer-r11-nightly-slow-lane-4183-rewrap. PR #4183, group R11-NIGHTLY-COLD-RANK.
Started from the PR head 4d2afa151e99d762387b9f0d8d51b1e62d4ae30c, confirmed by REST at start, mergeable_state blocked.
Code tip (this commit's parent): see `git log -1 --format=%H HEAD~1` on this ref.
origin/main merged at 8938c1bc223d61509b662a87c15188e9ba3813ff (the head lacked it; merge-tree had reported no conflict).

## Done (brief steps 1-3)
1. Merged origin/main into the head, merge drivers installed.
2. Applied verdict/4183's evidence/rewrap_restore.patch: main's wrapping is back in all eleven hunks.
3. Deleted the no-op `self._space_avail = scope[3]` in `_solve_space`'s `_OFF` branch. `scope[3]` is `opt._space_avail` as `_space_scope` returns it (optimizer.py, `return headroom, (bounds, objective, objective_batch, opt._space_avail)`), and nothing writes it between the two.
+ `dev/audit/harnesses/r11_nightly_cold_rank_p2.py section` (PYTHONPATH=tests/hastub:custom_components:tests): `ALL 14 ALL-OFF ARM SECTION CHECKS PASSED` at the code tip.

## The refusing command and its last lines, at the code tip
    $ python3 tests/structure.py
    RESULT class_excess_loc=16802 count
    RESULT module_excess_loc=21584 count
    FAIL class_excess_loc 16802 > 16796 (+6)
    FAIL module_excess_loc 21584 > 21557 (+27)
    2 STRUCTURE BUDGET(S) BREACHED

The branch's recorded 16796 and 21557 are the ledger merge's minimum of the two sides, and the head side was paid by the re-wrap. Measured against origin/main 8938c1bc (its tree runs `python3 tests/structure.py`: class_excess_loc=16828, module_excess_loc=21561, STRUCTURE RATCHET PASSED):
- class_excess_loc 16802 <= 16828: no raise relative to main, only a re-record at the merged tree's value.
- module_excess_loc 21584 > 21561: +23. All of it is optimizer.py, `git diff origin/main --stat -- custom_components/`: 93 insertions, 70 deletions.

## Payments tried (each measured with `python3 tests/structure.py` and `python3 tools/audit/archscore/score.py --diff <ref>`)
- P1, taken: drop the no-op avail write (verdict finding). Pays 1 line, no score change.
- P2, taken (commit "refactor: build the solve paths' start lists with extra_starts in one expression"): `starts = [*(h.extra_starts or ()), guess]` in `_solve_space` and `[*(h.extra_starts or ()), *starts]` in `_optimize_space_only`, replacing two `if h.extra_starts: starts = list(h.extra_starts) + starts` copies. Pays 4 lines (module 21588 -> 21584, class 16806 -> 16802). Architecture score: dS +1.1207 IMPROVES (duplication_copies 11 -> 10), code tip vs origin/main.
- P3, not taken: collapse `_solve_space`'s with-DHW start block (two `np.minimum(_price_ranked_start(...), headroom)` appends and the 0.5 headroom seed, 17 lines) into a three-line comprehension. Pays 14 lines (module 21570). Architecture score: dS +0.0000 NULL vs the code tip. It is a re-flow of unchanged executable code, the shape fixer.md step 17 and verdict/4183 refuse, and it would still leave module_excess_loc 9 over main.
- P4, not taken: share the two solve paths' remaining clone window (`fuel_cost = _planned_fuel_sek(h)` and the `savings` line, `_optimize_space_only` and `_optimize_with_dhw`, found by `tests/structure.py`'s `duplicate_clones` over `module_trees()`). A helper costs more lines than the two 2-line copies it replaces, so it pays nothing.
- P5, not taken: trim the PR's own added docstrings (`_lowest_arm`, `_walk_inputs`, `_dhw_shortfall_k`, `_off_breaches_hot_water`, `_published_walk`, `arm_through`). That would cut at most one or two lines each, against 23 owed, and it deletes the ranking and withdrawal contract those docstrings state. Not measured.
- Dead code: a scan of every function in a custom_components module over MODULE_LOC_LIMIT (2000) with one textual occurrence package-wide found only config_flow's `async_step_*` handlers, which HA dispatches by name. Nothing to delete.

## Not run (the stop came first)
Brief steps 5-8: PROOF restatements, closure check/no-copies, GATE_SCOPE=auto run.sh, mutation_table --pin-killed, prepr, body, handoff push. No raise was recorded and handoff/ and handoff-body/ were not pushed.
