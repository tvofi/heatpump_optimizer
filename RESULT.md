head=72390eed4829a132586aa1f0c901f0d9cd72f9eb
main=a5dbe3d3a034ea81adbedcbfd967bed407465dd1
merged-tree=none (merge of origin/main into head conflicted)
run.sh rc=not run MODE: not run
selftests rc=not run
structure rc=not run
policy_lint rc=not run brief_lint rc=not run
VERDICT: CONFLICT

git diff --name-only --diff-filter=U:
tests/closure.py

(merge driver tests/env_drift.py --install-merge-driver reported MERGE-CLAIM: already-installed; tests/closure.py conflict is content, not resolved by drivers; tests/closures.json auto-merged)
