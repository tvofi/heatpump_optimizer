head=42e3dcb660e00b6ba02b0deb067442390b7d3e45
target=42e3dcb660e00b6ba02b0deb067442390b7d3e45
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=92c522a46a4b60242dacb1ce807aefcef9255df6
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out. (37 passed, 5 scoped out and not run)
selftests rc=0 selftest_scope.py select: MODE: SCOPED -- 82 step(s) run; all 84 selected steps (82 + launch + unread) rc 0. Note: the first pass ran without the scope step, so the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) and unread failed on a missing selftest-scope.txt (seat harness error, not the PR); they were re-run with launch after writing it and all passed rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Merge of origin/main into HEAD was already up to date (no conflict). owed-reds printed:
  pr-contract / pr-contract
  tests / arch-instrument
  tests / briefs
  tests / browser
  tests / closure-scope
  tests / closures
  tests / coverage
  tests / coverage-ratchet
  tests / fast (3.14)
  tests / mutation
  tests / typing
  validate / validate-hacs
