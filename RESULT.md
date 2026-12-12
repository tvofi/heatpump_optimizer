head=177eb68a3bbc718d7bf8e97705c1422c67ca13e4
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=none (merge of origin/main into HEAD conflicted; no merge commit was made)
run.sh rc=not-run MODE: not-run (stopped at step 2)
selftests rc=not-run
structure rc=not-run
policy_lint rc=not-run brief_lint rc=not-run
VERDICT: CONFLICT

Conflicting paths (git diff --name-only --diff-filter=U):
tests/golden/claimed_drift.txt

Driver output (tests/env_drift.py --merge-claim-file, re-run by hand on base/ours/theirs stages):
MERGE-CLAIM: refused tests/golden/claimed_drift.txt
CONFLICTING CLAIMS: both sides changed claims under different 'claims-for:' stamps
(base 10.4.1, this branch 10.4.1, incoming 10.4.2). Resolution is by hand.

Steps 3a-3e were not run because step 2 stopped on the conflict.
METER started=2026-12-12T20:58:39Z finished=2026-12-12T21:00:29Z wall_s=110 logs_bytes=0 model=claude-haiku-5-5
