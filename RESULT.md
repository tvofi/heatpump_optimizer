head=086f44ce1c85ed0909b2489396ed740f61128938
target=HEAD
main=b6d3339453a3f6c1506da57cf74d2e717871498e
merged-tree=3864cdd5b1dc189f41b66a233eac32b3cf78b06a (not a merged tree: the merge stopped on conflict, so HEAD is still the PR head)
run.sh rc=not-run (merge conflict, no merged tree to test)
selftests rc=not-run
structure rc=not-run
policy_lint rc=not-run brief_lint rc=not-run
VERDICT: CONFLICT
Conflicting paths (git diff --name-only --diff-filter=U, merge of origin/main into the PR head):
  .github/workflows/tests.yml
  tests/replay.py
  tests/replay_cost_draws.tsv
None of these is a claim file, so no merge driver applies; the conflicts need resolving by the PR author before the gate can run.
METER started=2026-12-12T16:28:41Z finished=2026-12-12T16:31:05Z wall_s=144 logs_bytes=0 model=withheld-by-system-rule
