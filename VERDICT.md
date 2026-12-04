Fix review: merge 6cb6bf072342849591bd0706a22b87370efc95c8

bus-nonce: 7bcbff025cab1cc03134200397c1ce33
pending-ci: gate

## Evidence

Round 2, delta review over the reviewed head 73ce3c7d220f89676809ddf7b108ca605c3d7204 (packet `## Review scope: delta`). Head reviewed: 6cb6bf072342849591bd0706a22b87370efc95c8 (ev/HEAD.txt).

- RESULT: The delta 73ce3c7d22..6cb6bf0723 is two merges of origin/main (8779b57824 with e648b60aae, 9c5b0bf658 with 6c57eb2ee6), the merge 6cb6bf0723 of the authored head d9b9830a9c, and one authored commit d9b9830a9c. `git show --remerge-diff` shows no hand resolution. The only resolutions are the ledger driver's own: `structure_budgets.json` and `closures.json` (ev/remerge.txt). 6cb6bf0723 and d9b9830a9c have the same tree, 787e2100e0.
- RESULT: The PR's own diff is unchanged where it matters. I compared 69c36b4448..73ce3c7d22 with 6c57eb2ee6..6cb6bf0723. Both change the same 19 files, +147/-143. Their added and removed lines are identical under `custom_components/`, `.github/` and `tools/`. The only difference is in `tests/`: the `structure_budgets.json` rows re-based onto the new main (ev/effective_diff_compare.txt). There is no production delta, so the review is not widened (fix-review.md step 12).
- RESULT: d9b9830a9c records `class_excess_loc` 17045 -> 17044 and nothing else, downward only. `tests/structure.py` at the head reads `class_excess_loc` 17044 <= 17044 and `module_excess_loc` 21794 <= 21794, rc=0 (ev/structure_head.txt). The body's null control holds: at origin/main 6c57eb2ee6 the reads are `class_excess_loc` 17045 and `module_excess_loc` 21797, STRUCTURE RATCHET PASSED (ev/structure_base_6c57eb2e.txt). No budget is raised.
- RESULT: The previous verdict at 73ce3c7d22 had no findings, so none needed resolving.
- RESULT: `git merge-tree --write-tree origin/main 6cb6bf0723` against origin/main bac2033c91 returns rc=0, tree fdbbdba9cf (ev/merge_tree.txt).
- RESULT: Head runs under `PYTHONPATH=tests/hastub`: `tests/config_flow_steps.py` ALL 763 checks PASSED (ev/cfs_head.log) and `tests/entities.py` ALL 2867 ENTITY CHECKS PASSED (ev/entities_head.log). The `FAIL` and Traceback lines in the entities log belong to self-tests' negative cases. The summary line is the measurement. The count is 2867 rather than the body's 2857 because main's merged checks were added since; the body's 2857 was read at an earlier head.
- RESULT: Mutation proof at this head, re-derived because the main merges could have moved the tests. Each mutant was planted in its own detached worktree:
  - config_flow.py:3431 GUARD_OFF (`if identity := identity_update(...)` -> `if False:`): config_flow_steps.py rc=1, 1 of 763 checks FAILED ("and so does the same edit saved with close (D10-s1-01)") (ev/mutant_guard_off.diff, ev/mut_guard_off_cfs.log).
  - config_flow.py:635 RETURN_DEL (`return {"unique_id": unique_id}` -> `pass`): config_flow_steps.py rc=1, TypeError in `async_step_reauth_confirm` ("argument after ** must be a mapping, not NoneType") (ev/mutant_return_del_635.diff, ev/mut_return_del_cfs.log).
  - Both kills match the ledger's new `killed_by` pins.
- RESULT: CI. `merge_train.py classify 6cb6bf0723 --pr 4052` printed `WAIT 6cb6bf072342849591bd0706a22b87370efc95c8 pending: gate red: none` (rc=3) on every run from 04:10 to 04:41 UTC (ev/classify.txt), so this verdict carries `pending-ci: gate`. Live check runs are in ev/checks_live.txt. `tests / nightly-status` is red and is not in `owed-reds` (ev/owed_reds.txt), so it is not answered.

## Red checks

- `tests / mutation` (job 144807546888) is in owed-reds. Its run printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 2 not started for --budget-minutes`. Both mutants, config_flow.py:3431 GUARD_OFF and config_flow.py:635 RETURN_DEL, were `NOT RUN ... it would have overrun --budget-minutes` after a 334 s `tests/env_drift.py` baseline (ev/mutation_job_tail.txt). Nothing survived, and nothing in this delta's code caused the red: the job's scheduling ran out of budget before starting either mutant. I measured both mutants by hand above, and both are killed. Classify still reads WAIT, not RED, so the relay's CI-green condition decides whether this posts.

## Findings

none

## Friction

- After the seat's setup tools ran, the checkout held an untracked directory named `.git` plus a trailing newline, holding `hpo-unread.json` (3 bytes, written 04:08 UTC). The stop hook asked for it to be committed and pushed. I did neither, because the brief allows writing only to the return ref.
