Fix review: merge 3ed2458768ee7a2e8758b5c4382ce1450415bfcc

First review round of this commit. Base 0d0f03a973, main e834e0ea32. Nothing ran on GitHub.

1. tests.yml: the step's own script, read from the file, run with git's fetch and Python stubbed. Dispatched `skip`: rc 1 `HEAD: unbound variable` at the merge base, rc 0 at the commit, which passes the real head SHA to `changed`. Dispatched `scoped`: still refused (rc 1), now by the step's own check and not by the unbound variable. `pull_request` skip, `pull_request` full, `merge_group` skip, and a dispatch with no origin/main: same result at both ends. The diff is one added line inside the dispatch branch. With the real closure.py and a commit that changes only CODE_OF_CONDUCT.md: rc 1 at the base, rc 0 at the commit; with a commit that changes const.py the commit refuses (`scoped`).
2. closure.py: the refusal itself is not new; it stands in `shard_join` at the merge base, and the diff adds only its selftest case. A folder with an old recording: rc 1, `already holds recordings`, old file kept, nothing copied. Harmless, all joined with 6 recordings: an empty folder; a folder with only check.txt and a .out log; a folder with a json one level down. Selftest: 187 of 187 at the base, 188 of 188 at the commit. With the refusal disabled: 1 of 188 fails, exactly the new case.
3. ci-autofix.md: true, read against the workflow. A failed shard makes the join exit 1, so `closures` fails, so `closures-autofix` runs (same-repository pull request) with no `closure-recordings` to download and fails; `autofix-report` with an empty status also exits 1. The shard upload has `overwrite: true`, so a re-run of one shard replaces its artifact. `rules_sync.mjs --check` and `policy_lint.mjs --budgets` pass, at the commit and on the merged tree.
4. `git merge-tree --write-tree origin/main`: clean, rc 0. The merged tree's closure selftest passes 188 of 188.
5. BODY.md: carry_audit rc 0. The lint had one error, the unticked licence box; ticked in the copy here, 0 errors. Red history was not read here (UNCHECKED). tests/structure.py passes. VERSION and RELEASE_NOTES.md are untouched; no budget, golden or claim file moves.

Notes, none blocking:

- Note: wording: a shard can also fail for a lasting reason (a script that leaves no recording, a dead lane, the time limit). Then a re-run fails again and its log is what to read; the sentence does not say so.
  Carry: dismissed: the sentence is true as written, and a second red sends the reader to the shard's log
- Note: wording: the next sentence, "A red autofix job means no bot commit comes", holds until that shard is re-run; a green re-run can bring a bot commit.
  Carry: dismissed: the clause predates this change and describes the red run itself

Not covered: the autofix path in point 3 was read, not run on GitHub. The step's other jobs were not run, as the diff does not touch them. The owner's review is still owed for tests.yml and ci-autofix.md.

The licence box was ticked because the review brief orders it; the submitter still owns that certificate.
