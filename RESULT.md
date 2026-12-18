head=1b46448eaa2bf18ec8031edeef73cf5d048d94de
target=1b46448eaa2bf18ec8031edeef73cf5d048d94de
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=n/a (merge conflicted)
run.sh rc=n/a not run
selftests rc=n/a not run
structure rc=n/a not run
policy_lint rc=n/a brief_lint rc=n/a
closure-no-copies rc=n/a not run
VERDICT: CONFLICT

git merge origin/main into HEAD, after tests/env_drift.py --install-merge-driver (MERGE-CLAIM: already-installed), left a conflict the drivers could not resolve.
git diff --name-only --diff-filter=U:
tests/golden/claimed_drift.txt

TOKENS input_tokens=14 output_tokens=3629 cache_creation_input_tokens=35791 cache_read_input_tokens=370424 turns=6
METER started=2026-12-18T13:22:41Z finished=2026-12-18T13:25:05Z wall_s=144 logs_bytes=0 model=claude-sonnet-5-5
