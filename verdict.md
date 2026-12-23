Fix review: merge 8a63618709fe043498f71d1b6f85c50d6559d277

First round, full scope. The empty-window null control of the `since-ref` shape in `tools/policy/policy_lint_envmatrix.mjs` now asks for `origin/main..origin/main`, which is empty whatever `HEAD` is, instead of `HEAD..origin/main`. The expected count is tightened from any number to 0. `tools/policy/policy_lint.mjs` is unchanged.

pending-ci: gate. The CI runs at this head were cancelled in `prelude`, so `governance / env-matrix` has not judged it.

## Evidence

The six-shape matrix builds its own clones. I ran the `since-ref` block alone, verbatim from each version of the file, over a disposable clone (`ev/harness/since_ref.mjs`, mine and not a finder's; results in `ev/since_ref.txt`).

- RESULT the defect, main's block with `HEAD` at 8178ae9f36 and `origin/main` at 89df4c1b29, four merges without delivery rows between them: the null control fails, rc 1, `RECORD: 4 merged pull request(s) in HEAD..origin/main`.
- RESULT this head's block on the same clone: all 3 rows pass. With `HEAD` at `origin/main`: all 3 pass.
- RESULT mutants of `policy_lint.mjs`, 3 of 3 killed by this head's block. A count of 1 printed at rc 0 fails the null control, which the old pattern would have accepted. A guard that refuses every ref fails the null control. A guard that accepts every ref fails both refusal rows.
- The check loses nothing by the change. The refusal rows still use a ref that does not resolve, and a non-empty window is still judged by `governance / record`, whose code is not touched.
- One-seam class: this is the only window in the file that ran from `HEAD`.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0; the branch already contains it.
- `VERSION`, the notes, budgets, goldens, claim files and closures are untouched.
- Not run: the full `policy_lint_envmatrix.mjs`, the `policy_lint.mjs` acceptance, `tests/structure.py`, `tests/entities.py`, `ci_predict.py`, the gate.

## Findings

None.

The file is code-owned, so tvofi's approving review is owed.
