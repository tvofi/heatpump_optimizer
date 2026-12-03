Fix review: merge dfc7910b0d71d94c441fe26ad01da579e7b1e114

bus-nonce: f5522f5068ee2a1be41da859f4fbd4ef
pending-ci: gate

## Scope

Re-fire. The earlier verdict (probe/rev-4021-rev4021-, tip 724029df20) reviewed a53a2deb01 and blocked it on `introduced-red`. This review covers `git diff a53a2deb dfc7910b` and whether that verdict's findings are resolved. Between the two heads, the PR's own change is one commit, dfc7910b0d (`tools/pr/ci_predict.py`, `tests/closure.py`, `tests/closures.json`). Everything else in that range comes from origin/main merges (302f880b, which brings in #4006, #4012 and the v10.1.16 stamp). pr-contract.yml has not changed since a53a2deb.

## Findings

- Residual: the comment at pr-contract.yml:211 still says "Every GitHub read in this job goes through gh_read_run.py". The file is byte-identical to a53a2deb, so the earlier verdict's residual still stands. Programs this job spawns still read GitHub outside gh_read's rule: `codescan_wait.py` via `ghapi.py`, and the single-attempt `policy_lint.mjs` `ghGet`, `outside.py` `api()` and `carry_audit.py` `gh_json`, which the earlier seat located but did not trace. `_grr_census` counts only `gh` command words, so it cannot see those reads. Either narrow the comment to the job's `gh` command words, or put the spawned readers in the class and give each a disposition. Carry: #2731

## Evidence

- Head reviewed: dfc7910b0d71d94c441fe26ad01da579e7b1e114 (ev/HEAD.txt). The PR API read it back as the PR's head before this was written.
- Earlier block resolved. At this head, `python3 -I tools/pr/ci_predict.py --self-test` gives `ci_predict self-test: 0 failed`, rc 0, on Linux venv-ci (ev/ci_predict-selftest-head.log). The `No closing quotation` crash is gone. The body says five local-environment FAIL rows appear on macOS. None appear here, which is consistent with that claim.
- Body claim "main's workflows parse byte-identically" checked independently (ev/parse_compare.py, ev/parse-compare.txt). The old quote-blind parser was copied verbatim from the a53a2deb code and compared with the new `pinned_runs` over every workflow at origin/main: 20 workflows, 45 runs, 0 files differ. Over the head's workflows, only pr-contract.yml differs, because the old parser raises `No closing quotation` on it. The new parser reads 53 runs there.
- Mutation proof (ev/mutants.sh, ev/mutants.log). Each mutant was applied to ci_predict.py in a detached worktree of the head, then `graders_self_test` was run. Unmutated: rc 0.
  - M1: `)` removed from RUN_ENDS. Result: `ValueError: No closing quotation`, rc 1. Killed.
  - M2: `run_argv` reverted to the old cut at `[;&|\n]` then `>`. Result: `No closing quotation`, rc 1. Killed.
  - M3: `grader_runs` no longer filters GRADER_EXEMPT_PROGS. Result: 2 FAIL rows ("the arm makes every pinned run..." and the new "retried gh reads grade no file" row). Killed.
  - M4: `grader_gaps` no longer filters GRADER_EXEMPT_PROGS. Result: 2 FAIL rows (8 RUN_TOKENS gaps naming each `gh_read_run.py` read, plus the new row). Killed.
- The new quoted-split self-test row carries an unquoted `| sort` null control, which ends the run at `('--x', 'a | b')`. The exemption row's null control is that `preflight.sh` is still graded. Both rows are live under M1–M4.
- Closure repair: `tools/audit/seat/gh_read_run.py` moves from the INERT read list into entities.py's recorded closure, and joins `INERT_EXCEPT` beside `gh_read.py`. The closures.json diff is that one line moved, nothing else.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at head: `ALL 2854 ENTITY CHECKS PASSED` (ev/entities-head.txt). The body's Darwin `2 of 2853` is a different environment. On Linux the head passes all checks.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tests/closure.py select`: `MODE: FULL -- every test script runs`, as the body says, because the diff edits tests/closure.py.
- `git merge-tree --write-tree origin/main dfc7910b` exits 0, so it merges cleanly (ev/merge-tree.txt).
- VERSION, the manifest version and the RELEASE_NOTES heading are not touched in the three-dot diff. Their two-dot change comes from main's v10.1.16 stamp merged in. No claim files change in the PR's own diff.
- Not re-derived at this head: field_coverage's `RESULT read=62 ... declared_none=40`, doc_claims' 449 and gh_read_run's 13 self-test checks. The files those figures come from are unchanged since a53a2deb, where the earlier seat re-derived the 13 and the 2854.
- Approval: pr-contract.yml is code-owned, so this PR merges only on the owner's approving review at its head.
- CI: `merge_train.py classify dfc7910b0d71d94c441fe26ad01da579e7b1e114 --pr 4021` printed `WAIT dfc7910b0d71d94c441fe26ad01da579e7b1e114 pending: gate red: none` for about 30 minutes of polling (01:57 to 02:26 UTC, ev/classify-rc.log, ev/classify.log). No red is at this head, so no `## Red checks` answer is owed. The relay posts this verdict once gate is green at this head.

## Notes

- Note: carry-missing: the body's `## Forward-carry` says `none`. The residual above, first raised in the unrelayed verdict on a53a2deb, is carried to #2731, which this PR refs and does not close.
