7bd0663738878fcb7050eecd8ee77c709d2cd305

# r13-derived-done-3

Head on `handoff-wip/r13-derived-done-3`, from bbe40a7bbf. Commits: A = 267c0610d2 (all items), B = 7bd0663738 (one test-helper line). No pull request.

| item | commit | test | red without it |
|---|---|---|---|
| C1 ring holds nothing | A | roster_lib: "a ring of two holds nothing" | ring guard off: RecursionError |
| C1 chain A to B to C reads done | A | roster_lib: "a chain A to B to C reads done" | moved-on text not followed: red |
| C1 a text its destination keeps counts | A | roster_lib: "a moved carry counts where its destination holds the text" | `kind != "moved" or` removed: red |
| C2 row 1, carry moved to no group is kept | A | plan_audit: "keeps a carry moved to no group" | `to not in known` removed: red |
| C2 row 2, carries-open group's moved carry dropped | A | plan_audit: "drops a carries-open group's carry moved to a dropped group" | `carries-open` removed: red |
| C2 `OUT` in the fixture | A | the existing reduced-roster test | - |
| C3 done_group_branches derives | A | prune_refs: "only a proven group's branch is a done branch" | raw read: red |
| C3 main derives | A | prune_refs: "main names an unproven group's branch" | raw read: red |
| C3 record-commit sha test | A | roster_edit: "record-commit refuses what is not a sha" | test removed: red |
| C3 missing origin/main | A | roster_lib: "a clone without origin/main" | test removed: red |
| 4 mark-carry replaces a mark that does not prove its group, old mark kept | A | roster_edit: "replaces a mark on main that touches none of the group's files" | `not unproven(...)` removed: red |
| 4 a proving mark is still kept | A | roster_edit: "keeps an implemented mark whose sha is on main" | `old[1] == arg` alone: red |
| 4 `mark_unproven`: no history says nothing; a ref name is not a sha | A | roster_lib: "mark_unproven: ..." | either condition removed, or "touches none" dropped: red |

`off_main` is replaced by `roster_lib.mark_unproven`; `done_why` and it share `_proof_why`. The page `instruments/roster_lib.py.md` names the case.
B: the new drop-carry steps leave a group with no carry list under plant C6, which crashed the `derived` helper; it now reads that as an empty list.

## Runs
- Self-tests rc 0 at A: roster_lib, plan_audit, roster_edit, prune_refs, beat_jobs, closeout, loop_ledger, orchestrator_tick, postmerge, round_metrics, sweep_gantt, roster_queue, roster_sync, replan, group_costs; check_scopes (`--repo . --self-test`). brief_lint has no self-test: a plain run, rc 0. r10_roster_sync_mutants rc 0, 29 plants, none bad.
- r10_roster_ops_mutants, full run at A: rc 1, 113 plants, no FAIL line for C6, T5, W11. Those three alone at head B: C6 fails=3; T5 and W11 crash with no FAIL line, the same as at bbe40a7bbf. The full run was not repeated at B.
- At B: roster_edit self-test 346 checks 0 failed; `tests/structure.py` rc 0; `policy_lint.mjs` rc 0.
- The in-tree rosters (4 files) read through `load_roster_file` equal to their raw JSON.
- Not run: the gate, prepr.sh, the lint with `--pr-body` (red history not read).
