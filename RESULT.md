head=44af6f9a4e6cf2e303d5b2633dae28f788ab5532
target=44af6f9a4e6cf2e303d5b2633dae28f788ab5532
main=00464f7d189530109b083af32c4485c156c2e817
merged-tree=none (merge of origin/main into the PR head conflicted; no tree)
run.sh rc=not run (CONFLICT)
selftests rc=not run (CONFLICT)
structure rc=not run (CONFLICT)
policy_lint rc=not run brief_lint rc=not run
VERDICT: CONFLICT

`git merge --no-edit origin/main` at the PR head, with the claim merge driver installed
(`tests/env_drift.py --install-merge-driver`), left one unresolved file:

git diff --name-only --diff-filter=U:
tests/features_model.py

One conflict hunk, opening at tests/features_model.py:1835 (HEAD side begins with
`_in_cop_runs = {"one probe": ...}` and the R11-OUTSIDE-COP-SOURCE part 2 section).
No check was run and nothing in the pull request was changed.
